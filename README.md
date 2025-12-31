# Ağ Optimizasyon Projesi (Network Optimization Project)

Bu proje, bir ağ topolojisi üzerinde çeşitli algoritmalar (Genetik Algoritma, Q-Learning, Benzetilmiş Tavlama, Tabu Arama) kullanarak en uygun yolu bulmayı ve karşılaştırmayı amaçlar.

## Kurulum ve Hazırlık

1.  Gerekli Python kütüphanelerini yükleyin:
    ```bash
    pip install flask flask-cors networkx pandas numpy tqdm
    ```

2.  Veri dosyalarının (`.csv`) proje klasöründe olduğundan emin olun:
    - `BSM307_317_Guz2025_TermProject_NodeData.csv`
    - `BSM307_317_Guz2025_TermProject_EdgeData.csv`
    - `BSM307_317_Guz2025_TermProject_DemandData.csv`

## Çalıştırma

Uygulamayı başlatmak için terminalde şu komutu çalıştırın:

```bash
python app.py
```

Uygulama başladığında tarayıcınızdan `http://localhost:5000` adresine giderek arayüzü kullanabilirsiniz.

## Özellikler

- **Ağ Oluştur:** CSV dosyalarından ağ topolojisini yükler ve görselleştirir. Eğer koordinat verisi yoksa rastgele atar.
- **Yolu Optimize Et:** Seçilen iki düğüm arasında, belirtilen kriterlere (gecikme, güvenilirlik, kaynak) göre en iyi yolu bulur.
- **Algoritmaları Karşılaştır:** Aynı güzergah için 4 farklı algoritmayı çalıştırır ve süre/maliyet/performans karşılaştırması yapar.
- **Testleri Çalıştır:** Toplu test senaryoları çalıştırarak algoritmaların genel başarısını ölçer.

## Algoritmalar

- **GA:** Genetik Algoritma (Genetic Algorithm)
- **QL:** Q-Learning
- **SA:** Benzetilmiş Tavlama (Simulated Annealing)
- **TS:** Tabu Arama (Tabu Search)
