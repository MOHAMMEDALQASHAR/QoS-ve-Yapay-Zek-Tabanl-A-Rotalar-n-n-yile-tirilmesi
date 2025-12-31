import pandas as pd
import os

def ag_verisini_yukle(base_path='.'):
    """
    CSV dosyalarından ağ verilerini yükler ve yapılandırılmış veriyi döndürür.
    
    Args:
        base_path (str): CSV dosyalarının bulunduğu dizin
        
    Returns:
        tuple: (dugumler_df, kenarlar_df, talep_df)
    """
    
    # Dosya yolları
    dugumler_dosyasi = os.path.join(base_path, 'BSM307_317_Guz2025_TermProject_NodeData.csv')
    kenarlar_dosyasi = os.path.join(base_path, 'BSM307_317_Guz2025_TermProject_EdgeData.csv')
    talep_dosyasi = os.path.join(base_path, 'BSM307_317_Guz2025_TermProject_DemandData.csv')
    
    # Dosyaların varlığını kontrol et
    if not all(os.path.exists(f) for f in [dugumler_dosyasi, kenarlar_dosyasi, talep_dosyasi]):
        raise FileNotFoundError("Bir veya daha fazla ağ veri dosyası eksik.")
        
    # DataFrameleri yükle (; ayırıcı ve , ondalık ayracı ile)
    dugumler_df = pd.read_csv(dugumler_dosyasi, sep=';', decimal=',')
    kenarlar_df = pd.read_csv(kenarlar_dosyasi, sep=';', decimal=',')
    talep_df = pd.read_csv(talep_dosyasi, sep=';', decimal=',')
    
    return dugumler_df, kenarlar_df, talep_df
