# ============================================================
# SENİN ORİJİNAL KODLARIN (HİÇ DOKUNULMADI)
# ============================================================
import networkx as nx
from network_model import AgOrtami  # Wrapper içinde nesne oluşturmak için gerekli

def komsu_yollar_uret(graf, mevcut_yol):
    komsular = []
    if len(mevcut_yol) < 3:
        return komsular
    for i in range(1, len(mevcut_yol) - 1):
        onceki = mevcut_yol[i - 1]
        sonraki = mevcut_yol[i + 1]
        # Ortak komşuları bul (yolu değiştirmek için)
        alternatifler = set(graf.neighbors(onceki)).intersection(graf.neighbors(sonraki))
        for dugum in alternatifler:
            if dugum not in mevcut_yol:
                yeni_yol = mevcut_yol[:i] + [dugum] + mevcut_yol[i + 1:]
                komsular.append(yeni_yol)
    return komsular

def tabu_search(ag_objesi, kaynak, hedef, istenen_bw, iterasyon=50, tabu_boyutu=10):
    graf = ag_objesi.graf
    try:
        mevcut_yol = nx.shortest_path(graf, kaynak, hedef)
    except nx.NetworkXNoPath:
        return None

    en_iyi_yol = mevcut_yol
    # Senin network_model.py içindeki fonksiyonu kullanıyoruz
    # Not: yol_maliyeti_hesapla bazen çoklu değer döner, ilkini (skor) alıyoruz
    sonuc = ag_objesi.yol_maliyeti_hesapla(mevcut_yol, istenen_bw)
    en_iyi_skor = sonuc[0] if isinstance(sonuc, (list, tuple)) else sonuc
    
    tabu_listesi = []

    for _ in range(iterasyon):
        komsu_yollar = komsu_yollar_uret(graf, mevcut_yol)
        en_iyi_komsu = None
        en_iyi_komsu_skor = float('inf')

        for yol in komsu_yollar:
            if yol in tabu_listesi: continue
            
            # Maliyet hesabı
            sonuc_komsu = ag_objesi.yol_maliyeti_hesapla(yol, istenen_bw)
            skor = sonuc_komsu[0] if isinstance(sonuc_komsu, (list, tuple)) else sonuc_komsu
            
            if skor < en_iyi_komsu_skor:
                en_iyi_komsu = yol
                en_iyi_komsu_skor = skor

        if en_iyi_komsu is None: break
        
        mevcut_yol = en_iyi_komsu
        tabu_listesi.append(mevcut_yol)
        if len(tabu_listesi) > tabu_boyutu: tabu_listesi.pop(0)

        if en_iyi_komsu_skor < en_iyi_skor:
            en_iyi_yol = en_iyi_komsu
            en_iyi_skor = en_iyi_komsu_skor

    return en_iyi_yol

# ============================================================
# ARAYÜZ İÇİN GEREKLİ WRAPPER (BAĞLANTI KATMANI)
# ============================================================
class TabuSearchAlgoritmasi:
    def __init__(self, graf, kaynak, hedef, iterasyon=50, tabu_boyutu=10):
        self.graf = graf
        self.kaynak = kaynak
        self.hedef = hedef
        
        # Arayüzden gelen parametreleri alıyoruz
        self.iterasyon = iterasyon
        self.tabu_boyutu = tabu_boyutu
        
        # Senin fonksiyonun bir 'ag_objesi' bekliyor.
        # Bu yüzden burada bir AgOrtami nesnesi yaratıp grafiği ona yüklüyoruz.
        self.ag_ortami = AgOrtami()
        self.ag_ortami.set_graf(self.graf)
        self.talep = 0

    def set_weights(self, weights):
        # Tabu Search içinde ağırlıklar doğrudan kullanılmıyor, ortam hesaplıyor.
        pass

    def set_network_generator(self, ag_olusturucu):
        pass

    def set_demand(self, talep: float):
        self.talep = talep
        
    def optimize(self):
        # 1. Grafiği güncelle (Her ihtimale karşı)
        self.ag_ortami.set_graf(self.graf)
        
        # 2. Senin yazdığın tabu_search fonksiyonunu parametrelerle çağır
        en_iyi_yol = tabu_search(
            ag_objesi=self.ag_ortami,
            kaynak=self.kaynak,
            hedef=self.hedef,
            istenen_bw=self.talep,
            iterasyon=self.iterasyon,
            tabu_boyutu=self.tabu_boyutu
        )
        
        # 3. Sonuç Kontrolü
        if en_iyi_yol is None:
            return [], float('inf'), []
            
        # 4. Maliyeti hesapla (Arayüze göndermek için)
        sonuc = self.ag_ortami.yol_maliyeti_hesapla(en_iyi_yol, istenen_bw=self.talep)
        maliyet = sonuc[0] if isinstance(sonuc, (list, tuple)) else sonuc
        
        # 5. Metadata (Arayüzde ekstra bilgi göstermek istersen)
        metadata = [
            {"key": "Algoritma", "value": "Tabu Search"},
            {"key": "İterasyon", "value": self.iterasyon},
            {"key": "Tabu Boyutu", "value": self.tabu_boyutu}
        ]
        
        # Arayüzün beklediği formatta dönüş: (Path Listesi, Maliyet, Metadata)
        return en_iyi_yol, maliyet, metadata

# ============================================================
# LOCAL TEST (HATA VAR MI DİYE DENEMEK İÇİN)
# ============================================================
if __name__ == "__main__":
    ag = AgOrtami()
    ag.verileri_yukle_ve_agi_kur()
    talepler = ag.talep_listesini_getir()
    
    if talepler:
        talep = talepler[0]
        print(f"Test Talebi: {talep['kaynak']} -> {talep['hedef']} (Miktar: {talep['miktar']})")
        
        # Wrapper üzerinden testi başlat
        ts_algo = TabuSearchAlgoritmasi(
            graf=ag.graf, 
            kaynak=talep['kaynak'], 
            hedef=talep['hedef'],
            iterasyon=100,
            tabu_boyutu=10
        )
        ts_algo.set_demand(talep['miktar'])
        
        yol, maliyet, meta = ts_algo.optimize()
        
        if yol:
            print(f"✅ Rota Bulundu: {yol}")
            print(f"💰 Maliyet: {maliyet:.4f}")
        else:
            print("❌ Rota Bulunamadı.")