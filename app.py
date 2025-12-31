"""
Flask Backend API for Network Path Optimization
"""

from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import json
import time
import numpy as np
import math

# Yeni Türkçe Sınıflar
from network_generator import AgOlusturucu
from genetic_algorithm import GenetikAlgoritma
from q_learning import QLearningAlgoritmasi
from simulated_annealing import BenzetilmisTavlama
from tabusearch import TabuSearchAlgoritmasi # DÜZELTİLDİ: Wrapper sınıfını kullanıyoruz
import data_loader

app = Flask(__name__)
CORS(app)

# Global ağ yöneticisi
ag_yoneticisi = None
graf = None
talep_verisi = None
talep_listesi = None 

@app.route('/')
def index():
    """Ana sayfayı sunar"""
    return render_template('index.html')


@app.route('/api/ag_olustur', methods=['POST'])
def ag_olustur():
    """Yeni ağ oluşturur"""
    global ag_yoneticisi, graf, talep_verisi, talep_listesi
    
    try:
        veri = request.json
        dosyadan_yukle = True
        ag_yoneticisi = AgOlusturucu()
        
        if dosyadan_yukle:
            try:
                dugumler_df, kenarlar_df, talep_df = data_loader.ag_verisini_yukle()
                
                if talep_df is not None:
                    talep_verisi = talep_df.to_dict('records')
                    talep_listesi = talep_verisi 
                    print(f"CSV dosyalarından ağ yükleniyor... {len(talep_verisi)} talep yüklendi.")
                
                graf = ag_yoneticisi.veriden_yukle(dugumler_df, kenarlar_df)
            except Exception as yukleme_hatasi:
                return jsonify({
                    'basari': False,
                    'hata': f"CSV dosyaları yüklenemedi: {str(yukleme_hatasi)}"
                }), 400
        
        dugumler_veri = []
        for dugum in graf.nodes():
            dugumler_veri.append({
                'id': int(dugum),
                'enlem': float(graf.nodes[dugum]['lat']),
                'boylam': float(graf.nodes[dugum]['lng']),
                'islem_suresi': float(graf.nodes[dugum]['islem_suresi']),
                'guvenilirlik': float(graf.nodes[dugum]['guvenilirlik']),
                'lat': float(graf.nodes[dugum]['lat']),
                'lng': float(graf.nodes[dugum]['lng'])
            })
        
        kenarlar_veri = []
        for kenar in graf.edges():
            kenarlar_veri.append({
                'kaynak': int(kenar[0]),
                'hedef': int(kenar[1]),
                'bant_genisligi': float(graf.edges[kenar]['bant_genisligi']),
                'gecikme': float(graf.edges[kenar]['gecikme']),
                'guvenilirlik': float(graf.edges[kenar]['guvenilirlik']),
                'source': int(kenar[0]),
                'target': int(kenar[1]),
                'bandwidth': float(graf.edges[kenar]['bant_genisligi'])
            })
        
        return jsonify({
            'basari': True,
            'dugumler': dugumler_veri,
            'kenarlar': kenarlar_veri,
            'dugum_sayisi': len(dugumler_veri),
            'kenar_sayisi': len(kenarlar_veri),
        })
    
    except Exception as e:
        return jsonify({'basari': False, 'hata': str(e)}), 500


@app.route('/api/optimize_et', methods=['POST'])
def yolu_optimize_et():
    """Optimizasyon algoritmasını çalıştır"""
    global ag_yoneticisi, graf, talep_listesi
    
    if ag_yoneticisi is None or graf is None:
        return jsonify({'basari': False, 'hata': 'Ağ oluşturulmadı. Lütfen önce ağı oluşturun.'}), 400
    
    try:
        veri = request.json
        
        kaynak = int(veri.get('kaynak'))
        hedef = int(veri.get('hedef'))
        algoritma = veri.get('algoritma', 'GA')
        agirliklar = veri.get('agirliklar', {'gecikme': 0.33, 'guvenilirlik': 0.33, 'kaynak': 0.34})
        
        if 'delay' in agirliklar: agirliklar['gecikme'] = agirliklar.pop('delay')
        if 'reliability' in agirliklar: agirliklar['guvenilirlik'] = agirliklar.pop('reliability')
        if 'resource' in agirliklar: agirliklar['kaynak'] = agirliklar.pop('resource')

        if kaynak not in graf.nodes() or hedef not in graf.nodes():
            return jsonify({'basari': False, 'hata': 'Geçersiz kaynak veya hedef düğüm'}), 400
        
        if not ag_yoneticisi.baglanti_dogrula(kaynak, hedef):
            return jsonify({'basari': False, 'hata': 'Kaynak ve hedef arasında yol yok'}), 400
        
        # --- BANT GENİŞLİĞİ MANTIĞI GÜNCELLENDİ ---
        talep_mbps = 0
        
        # 1. Önce Arayüzden manuel değer gelmiş mi ona bak
        manuel_bw = veri.get('bant_genisligi') 
        if manuel_bw is not None and float(manuel_bw) > 0:
            talep_mbps = float(manuel_bw)
            print(f"Manuel bant genişliği kullanılıyor: {talep_mbps} Mbps")
        
        # 2. Manuel değer yoksa, CSV listesine bak
        elif talep_listesi:
            for kalem in talep_listesi:
                k = kalem.get('src', kalem.get('kaynak'))
                h = kalem.get('dst', kalem.get('hedef'))
                t = kalem.get('demand_mbps', kalem.get('miktar', 0))
                
                if k == kaynak and h == hedef:
                    talep_mbps = t
                    print(f"CSV'den talep bulundu: {talep_mbps} Mbps")
                    break
        
        # Algoritmayı Başlat
        baslangic_zamani = time.time()
        algo = None
        
        if algoritma == 'GA':
            algo = GenetikAlgoritma(graf, kaynak, hedef)
        elif algoritma == 'QL':
            algo = QLearningAlgoritmasi(graf, kaynak, hedef)
        elif algoritma == 'SA':
            algo = BenzetilmisTavlama(graf, kaynak, hedef)
        elif algoritma == 'TS':
            # DÜZELTME: Wrapper sınıfı kullanılıyor
            algo = TabuSearchAlgoritmasi(graf, kaynak, hedef)
        else:
            return jsonify({'basari': False, 'hata': f'Bilinmeyen algoritma: {algoritma}'}), 400
        
        algo.set_weights(agirliklar)
        algo.set_network_generator(ag_yoneticisi)
        algo.set_demand(talep_mbps) 
        
        en_iyi_yol, en_iyi_maliyet, gecmis = algo.optimize()
        calisma_suresi = time.time() - baslangic_zamani
        
        # Maliyet Hesapla
        algo.ag_ortami.set_graf(graf)
        sonuc_maliyet, toplam_gecikme, toplam_guv_maliyeti, kaynak_maliyeti = algo.ag_ortami.yol_maliyeti_hesapla(en_iyi_yol, istenen_bw=talep_mbps)

        import math
        toplam_guvenilirlik_yuzde = math.exp(-toplam_guv_maliyeti) if toplam_guv_maliyeti != float('inf') else 0.0
        
        return jsonify({
            'basari': True,
            'yol': [int(dugum) for dugum in en_iyi_yol],
            'maliyet': float(sonuc_maliyet),
            'metrikler': {
                'toplam_gecikme': float(toplam_gecikme),
                'toplam_guvenilirlik': float(toplam_guvenilirlik_yuzde),
                'kaynak_maliyeti': float(kaynak_maliyeti)
            },
            'calisma_suresi': float(calisma_suresi),
            'algoritma': algoritma,
            'kullanilan_bant_genisligi': talep_mbps 
        })
    
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'basari': False, 'hata': str(e)}), 500


@app.route('/api/talepler', methods=['GET'])
def talepleri_getir():
    """Yüklenen talepleri listele"""
    global talep_listesi
    if talep_listesi is None:
        try:
            _, _, talep_df = data_loader.ag_verisini_yukle()
            if talep_df is not None:
                talep_listesi = talep_df.to_dict('records')
        except:
            return jsonify({'basari': False, 'hata': 'Talep verisi yüklenemedi'}), 500
    if talep_listesi:
        return jsonify({'basari': True, 'talepler': talep_listesi})
    else:
        return jsonify({'basari': False, 'hata': 'Talep verisi bulunamadı'}), 404


@app.route('/api/algoritmalari_karsilastir', methods=['POST'])
def algoritmalari_karsilastir():
    """Tüm algoritmaları karşılaştır"""
    global ag_yoneticisi, graf, talep_listesi
    
    if ag_yoneticisi is None or graf is None:
        return jsonify({'basari': False, 'hata': 'Ağ oluşturulmadı'}), 400
    
    try:
        veri = request.json
        kaynak = int(veri.get('kaynak'))
        hedef = int(veri.get('hedef'))
        agirliklar = veri.get('agirliklar', {'gecikme': 0.33, 'guvenilirlik': 0.33, 'kaynak': 0.34})
        
        sonuclar = {}
        # DÜZELTME: TS Wrapper
        algoritmalar = {
            'GA': GenetikAlgoritma,
            'QL': QLearningAlgoritmasi,
            'SA': BenzetilmisTavlama,
            'TS': TabuSearchAlgoritmasi 
        }
        
        talep_mbps = 0
        manuel_bw = veri.get('bant_genisligi')
        
        if manuel_bw is not None and float(manuel_bw) > 0:
            talep_mbps = float(manuel_bw)
        elif talep_listesi:
            for kalem in talep_listesi:
                k = kalem.get('src', kalem.get('kaynak'))
                h = kalem.get('dst', kalem.get('hedef'))
                t = kalem.get('demand_mbps', kalem.get('miktar', 0))
                if k == kaynak and h == hedef:
                     talep_mbps = t
                     break
        
        for algo_adi, AlgoritmaSinifi in algoritmalar.items():
            baslangic_zamani = time.time()
            algo = AlgoritmaSinifi(graf, kaynak, hedef)
            algo.set_weights(agirliklar)
            algo.set_network_generator(ag_yoneticisi)
            algo.set_demand(talep_mbps)
            
            en_iyi_yol, en_iyi_maliyet, gecmis = algo.optimize()
            calisma_suresi = time.time() - baslangic_zamani
            
            algo.ag_ortami.set_graf(graf)
            final_maliyet, toplam_gecikme, toplam_guv_maliyeti, kaynak_maliyeti = algo.ag_ortami.yol_maliyeti_hesapla(en_iyi_yol, istenen_bw=talep_mbps)
            
            import math
            toplam_guvenilirlik_yuzde = math.exp(-toplam_guv_maliyeti) if toplam_guv_maliyeti != float('inf') else 0.0

            sonuclar[algo_adi] = {
                'yol': [int(node) for node in en_iyi_yol],
                'maliyet': float(final_maliyet),
                'metrikler': {
                    'toplam_gecikme': float(toplam_gecikme),
                    'toplam_guvenilirlik': float(toplam_guvenilirlik_yuzde),
                    'kaynak_maliyeti': float(kaynak_maliyeti)
                },
                'calisma_suresi': float(calisma_suresi)
            }
        
        return jsonify({
            'basari': True,
            'sonuclar': sonuclar,
            'kullanilan_bant_genisligi': talep_mbps
        })
    
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'basari': False, 'hata': str(e)}), 500


@app.route('/api/testleri_calistir', methods=['POST'])
def testleri_calistir():
    """Kapsamlı testleri yürüt"""
    global ag_yoneticisi, graf, talep_listesi
    
    if ag_yoneticisi is None or graf is None:
        return jsonify({'basari': False, 'hata': 'Ağ oluşturulmadı'}), 400
    
    try:
        veri = request.json
        test_sayisi = veri.get('test_sayisi', 5)
        test_senaryolari = []
        
        if talep_listesi:
            print("CSV Talep Dosyası Kullanılıyor...")
            for satir in talep_listesi:
                test_senaryolari.append({
                    'kaynak': int(satir.get('src', satir.get('kaynak'))),
                    'hedef': int(satir.get('dst', satir.get('hedef'))),
                    'miktar': float(satir.get('demand_mbps', satir.get('miktar', 0)))
                })
        else:
            import random
            dugumler = list(graf.nodes())
            for _ in range(test_sayisi):
                import random
                k = random.choice(dugumler)
                h = random.choice([n for n in dugumler if n != k])
                if ag_yoneticisi.baglanti_dogrula(k, h):
                    test_senaryolari.append({'kaynak': k, 'hedef': h, 'miktar': 0})
        
        sonuclar = {'GA': [], 'QL': [], 'SA': [], 'TS': []}
        # DÜZELTME: TS Wrapper
        algoritmalar = {'GA': GenetikAlgoritma, 'QL': QLearningAlgoritmasi, 'SA': BenzetilmisTavlama, 'TS': TabuSearchAlgoritmasi}
        agirliklar = {'gecikme': 0.33, 'guvenilirlik': 0.33, 'kaynak': 0.34}
        
        for idx, senaryo in enumerate(test_senaryolari):
            if idx >= test_sayisi: break
            kaynak = senaryo['kaynak']
            hedef = senaryo['hedef']
            miktar = senaryo['miktar']
            
            for algo_adi, AlgoritmaSinifi in algoritmalar.items():
                start = time.time()
                algo = AlgoritmaSinifi(graf, kaynak, hedef)
                algo.set_weights(agirliklar)
                algo.set_network_generator(ag_yoneticisi)
                algo.set_demand(miktar)
                
                en_iyi_yol, _, _ = algo.optimize()
                sure = time.time() - start
                
                algo.ag_ortami.set_graf(graf)
                final_maliyet, toplam_gecikme, toplam_guv_maliyeti, kaynak_maliyeti = algo.ag_ortami.yol_maliyeti_hesapla(en_iyi_yol, istenen_bw=miktar)
                
                yol_kapasitesi = float('inf')
                durum = "Başarılı"
                reason = ""
                
                if en_iyi_yol and len(en_iyi_yol) > 1:
                     for i in range(len(en_iyi_yol) - 1):
                         u, v = en_iyi_yol[i], en_iyi_yol[i+1]
                         if graf.has_edge(u, v):
                             bw = graf[u][v].get('bant_genisligi', 0)
                             if bw < yol_kapasitesi: yol_kapasitesi = bw
                
                if not en_iyi_yol:
                    durum = "Başarısız"
                    reason = "Yol bulunamadı"
                elif miktar > 0 and yol_kapasitesi < miktar:
                    durum = "Başarısız"
                    reason = f"Yetersiz Bant Genişliği ({yol_kapasitesi:.2f} < {miktar})"
                
                sonuclar[algo_adi].append({
                    'test_id': idx, 'kaynak': kaynak, 'hedef': hedef, 'maliyet': float(final_maliyet),
                    'sure': float(sure), 'yol_uzunlugu': len(en_iyi_yol), 'durum': durum, 'neden': reason
                })
        
        istatistikler = {}
        for algo_adi in algoritmalar.keys():
            maliyetler = [r['maliyet'] for r in sonuclar[algo_adi]]
            sureler = [r['sure'] for r in sonuclar[algo_adi]]
            istatistikler[algo_adi] = {
                'karsilik_maliyet': float(np.mean(maliyetler)) if maliyetler else 0,
                'std_sapma': float(np.std(maliyetler)) if maliyetler else 0,
                'min_maliyet': float(np.min(maliyetler)) if maliyetler else 0,
                'maks_maliyet': float(np.max(maliyetler)) if maliyetler else 0,
                'ort_sure': float(np.mean(sureler)) if sureler else 0
            }
        
        return jsonify({'basari': True, 'test_sayisi': min(len(test_senaryolari), test_sayisi), 'sonuclar': sonuclar, 'istatistikler': istatistikler})
    
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'basari': False, 'hata': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000, use_reloader=False)