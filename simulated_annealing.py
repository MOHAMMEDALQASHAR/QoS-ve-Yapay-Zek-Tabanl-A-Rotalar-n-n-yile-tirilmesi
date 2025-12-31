import random
import math
import networkx as nx
from typing import List, Tuple, Dict

# network_model.py dosyasının bu dosya ile aynı klasörde olduğundan emin olun.
try:
    import network_model
except ImportError:
    # Arayüzde hata yakalamak için exception fırlatıyoruz, program çökmesin diye.
    pass 

class BenzetilmisTavlama:
    """
    Simulated Annealing (Benzetilmiş Tavlama) Algoritması.
    Arayüz için düzenlenmiş versiyon.
    """
    def __init__(self, graf, kaynak, hedef, baslangic_sicaklik=1000.0, soguma_orani=0.95, iterasyon_sayisi=50, iterasyon_basina=5):
        self.graf = graf
        self.kaynak = kaynak
        self.hedef = hedef
        self.sicaklik = baslangic_sicaklik
        self.soguma_orani = soguma_orani
        self.iterasyon_sayisi = iterasyon_sayisi
        self.iterasyon_basina = iterasyon_basina
        
        self.agirliklar = {'gecikme': 0.33, 'guvenilirlik': 0.33, 'kaynak': 0.34}
        self.ag_olusturucu = None
        self.talep = 0
        
        # AgOrtami başlat (network_model modülünden)
        if 'network_model' in globals():
            self.ag_ortami = network_model.AgOrtami()
            self.ag_ortami.set_graf(self.graf)
        else:
            self.ag_ortami = None

    def set_weights(self, weights):
        if 'delay' in weights: self.agirliklar['gecikme'] = weights['delay']
        if 'reliability' in weights: self.agirliklar['guvenilirlik'] = weights['reliability']
        if 'resource' in weights: self.agirliklar['kaynak'] = weights['resource']
        
        if 'gecikme' in weights: self.agirliklar['gecikme'] = weights['gecikme']
        if 'guvenilirlik' in weights: self.agirliklar['guvenilirlik'] = weights['guvenilirlik']
        if 'kaynak' in weights: self.agirliklar['kaynak'] = weights['kaynak']

    def set_network_generator(self, ag_olusturucu):
        self.ag_olusturucu = ag_olusturucu
        
    def set_demand(self, talep: float):
        self.talep = talep
    
    def _maliyet_hesapla(self, yol):
        """Yolun maliyetini hesapla"""
        if not yol or not self.ag_ortami:
             return float('inf')
             
        maliyet, _, _, _ = self.ag_ortami.yol_maliyeti_hesapla(yol, istenen_bw=self.talep)
        return maliyet
    
    def _baslangic_cozumu(self):
        """Başlangıç çözümü (en kısa yol)"""
        try:
            return nx.shortest_path(self.graf, self.kaynak, self.hedef)
        except:
            return [self.kaynak, self.hedef]
    
    def _komsu_bul(self, mevcut_yol):
        """Mevcut yoldan komşu bir çözüm üret"""
        if len(mevcut_yol) < 2:
            return mevcut_yol[:]
        
        yeni_yol = mevcut_yol[:]
        degisiklik = random.randint(0, 3)
        
        if degisiklik == 0 and len(yeni_yol) > 2:
            silinecek_idx = random.randint(1, len(yeni_yol) - 2)
            yeni_yol.pop(silinecek_idx)
            
        elif degisiklik == 1:
            if len(yeni_yol) >= 2:
                ara_idx = random.randint(1, len(yeni_yol))
                onceki = yeni_yol[ara_idx - 1]
                
                komsular = list(self.graf.neighbors(onceki))
                komsular = [n for n in komsular if n not in yeni_yol[:ara_idx]]
                
                if komsular:
                    yeni_dugum = random.choice(komsular)
                    yeni_yol.insert(ara_idx, yeni_dugum)
        
        elif degisiklik == 2 and len(yeni_yol) > 3:
            idx1 = random.randint(1, len(yeni_yol) - 3)
            idx2 = random.randint(idx1 + 2, len(yeni_yol) - 1)
            try:
                segment = nx.shortest_path(self.graf, yeni_yol[idx1 - 1], yeni_yol[idx2])
                yeni_yol = yeni_yol[:idx1] + segment[1:]
            except:
                pass
                
        else:
            if len(yeni_yol) > 3:
                idx1 = random.randint(1, len(yeni_yol) - 2)
                idx2 = random.randint(1, len(yeni_yol) - 2)
                if idx1 != idx2:
                    yeni_yol[idx1], yeni_yol[idx2] = yeni_yol[idx2], yeni_yol[idx1]
                    
        return self._yolu_onar(yeni_yol)
    
    def _yolu_onar(self, yol):
        """Yolu onar (geçerli ve bağlı hale getir)"""
        if not yol or len(yol) < 2:
            try:
                return nx.shortest_path(self.graf, self.kaynak, self.hedef)
            except:
                return [self.kaynak, self.hedef]
        
        # Başlangıç ve bitişi kontrol et
        if yol[0] != self.kaynak: yol.insert(0, self.kaynak)
        if yol[-1] != self.hedef: yol.append(self.hedef)
        
        # Tekrarları temizle
        gorulen = set()
        tekil = []
        for dugum in yol:
            if dugum not in gorulen:
                gorulen.add(dugum)
                tekil.append(dugum)
                
        # Bağlantı sağla
        onarilmis = [tekil[0]]
        for i in range(1, len(tekil)):
            mevcut = onarilmis[-1]
            hedef = tekil[i]
            if mevcut == hedef: continue
            
            if self.graf.has_edge(mevcut, hedef):
                onarilmis.append(hedef)
            else:
                try:
                    kopru = nx.shortest_path(self.graf, mevcut, hedef)
                    onarilmis.extend(kopru[1:])
                except:
                    continue
                    
        if onarilmis[-1] != self.hedef:
            try:
                kopru = nx.shortest_path(self.graf, onarilmis[-1], self.hedef)
                onarilmis.extend(kopru[1:])
            except:
                try: return nx.shortest_path(self.graf, self.kaynak, self.hedef)
                except: return [self.kaynak, self.hedef]
                
        return onarilmis
    
    def _kabul_olasiligi(self, mevcut_maliyet, yeni_maliyet, sicaklik):
        if yeni_maliyet < mevcut_maliyet: return 1.0
        if sicaklik <= 0: return 0.0
        try:
            return math.exp(-(yeni_maliyet - mevcut_maliyet) / sicaklik)
        except OverflowError:
            return 0.0

    def optimize(self):
        if not self.ag_ortami: return [], float('inf'), {}
        
        # Grafı güncelle (önemli)
        self.ag_ortami.set_graf(self.graf)
        
        mevcut_yol = self._baslangic_cozumu()
        mevcut_maliyet = self._maliyet_hesapla(mevcut_yol)
        
        en_iyi_yol = mevcut_yol[:]
        en_iyi_maliyet = mevcut_maliyet
        
        sicaklik = self.sicaklik
        gecmis = [] 
        
        for _ in range(self.iterasyon_sayisi):
            for _ in range(self.iterasyon_basina):
                yeni_yol = self._komsu_bul(mevcut_yol)
                yeni_maliyet = self._maliyet_hesapla(yeni_yol)
                
                olasilik = self._kabul_olasiligi(mevcut_maliyet, yeni_maliyet, sicaklik)
                if random.random() < olasilik:
                    mevcut_yol = yeni_yol
                    mevcut_maliyet = yeni_maliyet
                    
                    if mevcut_maliyet < en_iyi_maliyet:
                        en_iyi_yol = mevcut_yol[:]
                        en_iyi_maliyet = mevcut_maliyet
                        
            sicaklik *= self.soguma_orani
            gecmis.append(en_iyi_maliyet)
            
        return en_iyi_yol, en_iyi_maliyet, gecmis

# =============================================================================
# ARAYÜZ (UI) ENTEGRASYON FONKSİYONU
# =============================================================================
def run_simulation(ag_yoneticisi, src: int, dst: int, bw: float, 
                   initial_temp=1000.0, cooling_rate=0.95, 
                   num_iterations=50, iterations_per_temp=5) -> Dict:
    """
    UI Tarafından çağrılacak sarmalayıcı (wrapper) fonksiyon.
    Algoritmayı başlatır ve sonuçları JSON/Dictionary formatında döner.
    """
    
    # Sınıfı başlat (Parametreleri UI'dan gelenlerle eşleştiriyoruz)
    # Not: ag_yoneticisi'nden grafı alıp sınıfa veriyoruz.
    sa = BenzetilmisTavlama(
        graf=ag_yoneticisi.graf, 
        kaynak=src, 
        hedef=dst,
        baslangic_sicaklik=initial_temp,
        soguma_orani=cooling_rate,
        iterasyon_sayisi=num_iterations,
        iterasyon_basina=iterations_per_temp
    )
    
    # Talebi ayarla (Maliyet fonksiyonu için kritik)
    sa.set_demand(bw)

    # Optimizasyonu Çalıştır
    en_iyi_yol, en_iyi_fitness, gecmis = sa.optimize()

    # Sonuçları Formatla
    sonuc = {
        "success": False,
        "path": [],
        "fitness": float('inf'),
        "metrics": {
            "delay": 0,
            "reliability_percent": 0,
            "resource_cost": 0
        },
        "history": gecmis
    }

    if en_iyi_fitness != float('inf'):
        # UI'da detay göstermek için metrikleri tekrar hesaplatıyoruz
        # (BenzetilmisTavlama sınıfı içinde ag_ortami nesnesi var, onu kullanabiliriz
        # ya da parametre gelen ag_yoneticisi'ni kullanabiliriz)
        _, gecikme, guv_maliyeti, kaynak_maliyeti = ag_yoneticisi.yol_maliyeti_hesapla(
            en_iyi_yol, istenen_bw=bw
        )
        
        # Güvenilirlik maliyetini yüzdeye çevir
        guvenilirlik_yuzde = math.exp(-guv_maliyeti) * 100

        sonuc["success"] = True
        sonuc["path"] = en_iyi_yol
        sonuc["fitness"] = en_iyi_fitness
        sonuc["metrics"]["delay"] = round(gecikme, 2)
        sonuc["metrics"]["reliability_percent"] = round(guvenilirlik_yuzde, 4)
        sonuc["metrics"]["resource_cost"] = round(kaynak_maliyeti, 2)

    return sonuc

# =============================================================================
# TEST BLOĞU
# =============================================================================
if __name__ == "__main__":
    print("--- Test Modu ---")
    try:
        # Ağı kurup test edelim
        if 'network_model' in globals():
            ag = network_model.AgOrtami()
            ag.verileri_yukle_ve_agi_kur()
            talepler = ag.talep_listesini_getir()
            
            if talepler:
                t = talepler[0]
                print(f"Test Talebi: {t['kaynak']} -> {t['hedef']}, {t['miktar']} Mbps")
                
                # UI fonksiyonunu dene
                data = run_simulation(ag, t['kaynak'], t['hedef'], t['miktar'])
                print("Sonuç:", data)
            else:
                print("Talep bulunamadı.")
        else:
            print("network_model modülü bulunamadığı için test yapılamadı.")
            
    except Exception as e:
        print(f"Hata oluştu: {e}")