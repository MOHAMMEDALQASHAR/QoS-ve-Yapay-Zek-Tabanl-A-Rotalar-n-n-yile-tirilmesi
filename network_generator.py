"""
Ağ Oluşturucu Modülü
Verilen node ve edge dosyalarından ağı oluşturur ve networkx grafiği olarak sunar.
"""

import networkx as nx
import numpy as np
import pandas as pd
from typing import Dict, Tuple
import math

import random

class AgOlusturucu:
    """Ağ topolojisini ve düğüm/bağlantı özelliklerini yöneten sınıf"""
    
    def __init__(self):
        """Ağ oluşturucuyu başlat"""
        self.graf = nx.Graph()
        
    def veriden_yukle(self, dugumler_df: pd.DataFrame, kenarlar_df: pd.DataFrame) -> nx.Graph:
        """
        DataFrame verilerini kullanarak ağı oluşturur.
        
        Parametreler:
            dugumler_df: Düğüm verileri
            kenarlar_df: Kenar verileri
            
        Dönüş:
            nx.Graph: Oluşturulan graf
        """
        print("Veriler okunuyor ve ağ oluşturuluyor...")
        
        self.graf.clear()
        
        # Düğümleri ekle
        for _, satir in dugumler_df.iterrows():
            # CSV'de 'node_id' sütunu var
            dugum_id = int(satir['node_id'])
            
            # Koordinatları al - CSV'de yoksa RASTGELE üret
            if 'lat' in satir and not pd.isna(satir['lat']):
                enlem = float(satir['lat'])
            else:
                enlem = random.uniform(-60, 60) # Kutuplardan kaçın
                
            if 'lng' in satir and not pd.isna(satir['lng']):
                boylam = float(satir['lng'])
            else:
                boylam = random.uniform(-180, 180)
            
            # Gerekli özellikleri al (CSV sütun isimleri: s_ms, r_node)
            islem_suresi = float(satir['s_ms']) if 's_ms' in satir else 0.0
            guvenilirlik = float(satir['r_node']) if 'r_node' in satir else 0.99
            
            # AgOrtami'nin beklediği Türkçe isimler ve hesaplamalar
            guv_maliyeti = -math.log(guvenilirlik) if guvenilirlik > 0 else 100
            
            self.graf.add_node(dugum_id, 
                             lat=enlem, 
                             lng=boylam,
                             islem_suresi=islem_suresi,
                             guvenilirlik=guvenilirlik,
                             guv_maliyeti=guv_maliyeti,
                             # Frontend ve geriye dönük uyumluluk için İngilizce kopyalar
                             processing_delay=islem_suresi,
                             reliability=guvenilirlik)
            
        # Kenarları ekle
        for _, satir in kenarlar_df.iterrows():
            ozellikler = {}
            # CSV sütun isimleri: capacity_mbps, delay_ms, r_link, cost (opsiyonel)
            
            if 'capacity_mbps' in satir: 
                ozellikler['bant_genisligi'] = float(satir['capacity_mbps'])
                ozellikler['bandwidth'] = ozellikler['bant_genisligi']
                # Kaynak maliyeti hesabı
                ozellikler['kaynak_maliyeti'] = 1000.0 / ozellikler['bant_genisligi'] if ozellikler['bant_genisligi'] > 0 else float('inf')
                
            if 'delay_ms' in satir: 
                ozellikler['gecikme'] = float(satir['delay_ms'])
                ozellikler['delay'] = ozellikler['gecikme']
                
            if 'r_link' in satir: 
                ozellikler['guvenilirlik'] = float(satir['r_link'])
                ozellikler['reliability'] = ozellikler['guvenilirlik']
                # Güvenilirlik maliyeti
                ozellikler['guv_maliyeti'] = -math.log(ozellikler['guvenilirlik']) if ozellikler['guvenilirlik'] > 0 else 100
                
            if 'cost' in satir: 
                ozellikler['maliyet'] = float(satir['cost'])
            
            self.graf.add_edge(int(satir['src']), int(satir['dst']), **ozellikler)
            
        print(f" {self.graf.number_of_nodes()} adet düğüm başarıyla yüklendi.")
        print(f" {self.graf.number_of_edges()} adet bağlantı başarıyla yüklendi.")
        
        if self.baglanti_dogrula():
            print("Bilgi: Ağ sorunsuz oluşturuldu. Tüm düğümler birbirine erişebilir.")
        else:
            print("UYARI: Ağ kopuk! Bazı düğümler arasında yol yok.")
            
        return self.graf

    def baglanti_dogrula(self, kaynak=None, hedef=None) -> bool:
        """Ağın bağlı olup olmadığını veya iki nokta arası yol olup olmadığını kontrol eder"""
        if self.graf is None or self.graf.number_of_nodes() == 0:
            return False
            
        if kaynak is not None and hedef is not None:
             return nx.has_path(self.graf, kaynak, hedef)
             
        return nx.is_connected(self.graf)
    
    def agi_kaydet(self, dosya_adi: str):
        """Ağı dosyaya kaydeder"""
        if self.graf is not None:
            # write_gpickle deprecated olabilir, pickle kullanalım veya warning'i yoksayalım
            # Şimdilik userspace'de kullanılan halini koruyoruz
            try:
                nx.write_gpickle(self.graf, dosya_adi)
            except AttributeError:
                # NetworkX yeni versiyonlarında gpickle kaldırıldı, yerine pickle kullanılır
                import pickle
                with open(dosya_adi, 'wb') as f:
                    pickle.dump(self.graf, f)
    
    def agi_yukle(self, dosya_adi: str):
        """Ağı dosyadan yükler"""
        try:
            self.graf = nx.read_gpickle(dosya_adi)
        except AttributeError:
            import pickle
            with open(dosya_adi, 'rb') as f:
                self.graf = pickle.load(f)
