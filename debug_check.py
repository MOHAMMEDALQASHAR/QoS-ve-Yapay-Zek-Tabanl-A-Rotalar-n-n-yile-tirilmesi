
import os
import sys

def kontrol_et():
    print("--- SISTEM KONTROLU BASLIYOR ---\n")
    
    # 1. Kütüphane Kontrolü
    kutuphaneler = ['networkx', 'pandas', 'numpy', 'flask', 'tqdm']
    eksik = []
    for lib in kutuphaneler:
        try:
            __import__(lib)
            print(f"[OK] Kutuphane yuklu: {lib}")
        except ImportError:
            print(f"[HATA] Kutuphane EKSIK: {lib}")
            eksik.append(lib)
            
    if eksik:
        print("\nLutfen eksik kutuphaneleri yukleyin: pip install " + " ".join(eksik))
        return

    # 2. Dosya Kontrolü
    dosyalar = [
        "BSM307_317_Guz2025_TermProject_NodeData.csv",
        "BSM307_317_Guz2025_TermProject_EdgeData.csv",
        "BSM307_317_Guz2025_TermProject_DemandData.csv",
        "app.py",
        "network_generator.py",
        "genetic_algorithm.py"
    ]
    
    print("\n--- DOSYA KONTROLU ---")
    for dosya in dosyalar:
        if os.path.exists(dosya):
            print(f"[OK] Dosya mevcut: {dosya}")
        else:
            print(f"[UYARI] Dosya BULUNAMADI: {dosya}")

    # 3. Import ve Mantık Kontrolü
    print("\n--- MODUL TESTI ---")
    try:
        from network_generator import AgOlusturucu
        from data_loader import ag_verisini_yukle
        
        print("[OK] Moduller basariyla import edildi.")
        
        ag = AgOlusturucu()
        nodes, edges, demands = ag_verisini_yukle()
        print(f"[OK] Veri yukleme basarili. Dugum Sayisi: {len(nodes)}")
        
        graf = ag.veriden_yukle(nodes, edges)
        print(f"[OK] Ag olusturma basarili. Node: {len(graf.nodes)}, Edge: {len(graf.edges)}")
        
    except Exception as e:
        print(f"[HATA] Modul testi sirasinda hata olustu: {e}")
        import traceback
        traceback.print_exc()
        return

    print("\n>>> HER SEY YOLUNDA GORUNUYOR! `python app.py` ile baslatabilirsiniz. <<<")

if __name__ == "__main__":
    kontrol_et()
