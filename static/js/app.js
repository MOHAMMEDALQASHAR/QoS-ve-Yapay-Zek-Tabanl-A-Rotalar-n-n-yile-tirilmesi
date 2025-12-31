// Ağ Yolu Optimizasyonu - Frontend JavaScript

class AgOptimizeEdici {
    constructor() {
        this.agVerisi = null;
        this.dunya = null; // globe
        this.mevcutYol = null;
        this.seciliDugumler = new Set();

        this.baslat();
    }

    baslat() {
        this.dinleyicileriAyarla();
        this.sliderlariAyarla();
        this.gorsellestirmeyiBaslat();

        // Pencere yeniden boyutlandırma
        window.addEventListener('resize', () => {
            if (this.dunya) {
                const kapsayici = document.getElementById('network-canvas');
                this.dunya.width(kapsayici.clientWidth);
                this.dunya.height(kapsayici.clientHeight);
            }
        });
        
        // Sayfa açılınca ağı otomatik yüklemeyi dene
        this.agOlustur();
    }

    dinleyicileriAyarla() {
        document.getElementById('btn-generate').addEventListener('click', () => this.agOlustur());
        document.getElementById('btn-optimize').addEventListener('click', () => this.yoluOptimizeEt());
        document.getElementById('btn-compare').addEventListener('click', () => this.algoritmalariKarsilastir());
        document.getElementById('btn-run-tests').addEventListener('click', () => this.testleriCalistir());
    }

    sliderlariAyarla() {
        // Ağırlık sliderları
        const gecikmeSlider = document.getElementById('weight-delay');
        const guvenilirlikSlider = document.getElementById('weight-reliability');
        const kaynakSlider = document.getElementById('weight-resource');

        const gecikmeDeger = document.getElementById('delay-value');
        const guvenilirlikDeger = document.getElementById('reliability-value');
        const kaynakDeger = document.getElementById('resource-value');
        const toplamGosterge = document.getElementById('weights-sum');

        const agirliklariGuncelle = () => {
            const gecikme = parseFloat(gecikmeSlider.value);
            const guvenilirlik = parseFloat(guvenilirlikSlider.value);
            const kaynak = parseFloat(kaynakSlider.value);

            gecikmeDeger.textContent = gecikme.toFixed(2);
            guvenilirlikDeger.textContent = guvenilirlik.toFixed(2);
            kaynakDeger.textContent = kaynak.toFixed(2);

            const toplam = gecikme + guvenilirlik + kaynak;
            toplamGosterge.textContent = toplam.toFixed(2);

            // Toplam 1.0 ise rengi değiştir
            if (Math.abs(toplam - 1.0) < 0.01) {
                toplamGosterge.style.color = 'var(--accent-cyan)';
            } else {
                toplamGosterge.style.color = 'var(--accent-pink)';
            }
        };

        gecikmeSlider.addEventListener('input', agirliklariGuncelle);
        guvenilirlikSlider.addEventListener('input', agirliklariGuncelle);
        kaynakSlider.addEventListener('input', agirliklariGuncelle);
    }

    gorsellestirmeyiBaslat() {
        const kapsayici = document.getElementById('network-canvas');

        this.dunya = Globe()
            .globeImageUrl('//unpkg.com/three-globe/example/img/earth-blue-marble.jpg')
            .bumpImageUrl('/static/img/globe/earth-topology.png')
            .backgroundImageUrl('/static/img/globe/night-sky.png')
            .width(kapsayici.clientWidth)
            .height(kapsayici.clientHeight)
            // Yay (Arc) yapılandırması
            .arcColor('renk')
            .arcDashLength(0.4)
            .arcDashGap(0.2)
            .arcDashAnimateTime(0)
            .arcStroke(0.5)
            // Nokta (Point) yapılandırması
            .pointColor('renk')
            .pointAltitude(0.01)
            .pointRadius(0.5)
            .pointsMerge(true)
            .pointResolution(8)
            // Etiket yapılandırması
            .labelsData([])
            .labelLat('enlem')
            .labelLng('boylam')
            .labelText(d => '' + d.id)
            .labelSize(1.5)
            .labelDotRadius(0.0)
            .labelColor(() => '#ffcb21')
            .labelAltitude(0.05)
            .labelResolution(1)
            // Etkileşim
            .onPointClick((nokta, olay) => {
                this.dugumSeciminiDegistir(nokta);
            })
            (kapsayici);

        // Dünyayı döndür
        this.dunya.controls().autoRotate = true;
        this.dunya.controls().autoRotateSpeed = 0.5;
    }

    dugumSeciminiDegistir(dugum) {
        if (this.seciliDugumler.has(dugum.id)) {
            this.seciliDugumler.delete(dugum.id);
        } else {
            this.seciliDugumler.add(dugum.id);
        }
        this.etiketleriGuncelle();
    }

    etiketleriGuncelle() {
        if (!this.agVerisi) return;

        let gosterilecekler = new Set(this.seciliDugumler);
        if (this.mevcutYol) {
            this.mevcutYol.forEach(id => gosterilecekler.add(id));
        }

        const gorunurEtiketler = this.agVerisi.dugumler.filter(n => gosterilecekler.has(n.id));
        this.dunya.labelsData(gorunurEtiketler);
    }

    async agOlustur() {
        const dosyadanYukle = true;

        const btn = document.getElementById('btn-generate');
        btn.disabled = true;
        btn.innerHTML = '<span class="loading"></span> Oluşturuluyor...';

        try {
            const yanit = await fetch('/api/ag_olustur', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    dosyadan_yukle: true
                })
            });

            const veri = await yanit.json();

            if (veri.basari) {
                this.agVerisi = veri;
                this.agiGorsellestir(veri);
                this.istatistikleriGuncelle(veri);
                
                // Talepleri de otomatik yükle
                this.talepleriYukle();

                this.bildirimGoster('Dosyadan başarıyla yüklendi! (BSM307...)', 'success');

                // Input max değerlerini güncelle
                document.getElementById('source-node').max = veri.dugum_sayisi - 1;
                document.getElementById('dest-node').max = veri.dugum_sayisi - 1;
                document.getElementById('dest-node').value = veri.dugum_sayisi - 1;

            } else {
                this.bildirimGoster('Hata: ' + veri.hata, 'error');
            }
        } catch (hata) {
            this.bildirimGoster('Sunucu ile iletişim hatası', 'error');
            console.error(hata);
        } finally {
            btn.disabled = false;
            btn.innerHTML = 'Ağ Oluştur';
        }
    }

    agiGorsellestir(veri) {
        // Düğümleri haritala
        const dugumler = veri.dugumler.map(dugum => ({
            ...dugum,
            label: `Düğüm ${dugum.id}`,
            renk: this.dugumRengiGetir(dugum.guvenilirlik),
            boyut: 0.5,
        }));

        const dugumHaritasi = new Map(dugumler.map(n => [n.id, n]));

        // Kenarları sınırla
        const MAX_KENAR = 300;
        let gosterilecekKenarlar = veri.kenarlar;

        if (gosterilecekKenarlar.length > MAX_KENAR) {
            gosterilecekKenarlar = gosterilecekKenarlar
                .sort(() => 0.5 - Math.random())
                .slice(0, MAX_KENAR);
        }

        const kenarlar = gosterilecekKenarlar.reduce((acc, kenar) => {
            const kaynakDugum = dugumHaritasi.get(kenar.kaynak);
            const hedefDugum = dugumHaritasi.get(kenar.hedef);

            if (!kaynakDugum || !hedefDugum) return acc;

            acc.push({
                startLat: kaynakDugum.enlem,
                startLng: kaynakDugum.boylam,
                endLat: hedefDugum.enlem,
                endLng: hedefDugum.boylam,
                renk: ['rgba(102, 126, 234, 0.3)', 'rgba(102, 126, 234, 0.3)'],
                inme: Math.sqrt(kenar.bant_genisligi) / 100,
                orijinalVeri: kenar
            });
            return acc;
        }, []);

        this.dunya
            .pointsData(dugumler)
            .arcsData(kenarlar)
            .arcStroke('inme')
            .pointLabel(d => `
                <div style="background: rgba(0,0,0,0.8); padding: 8px; border-radius: 4px; color: white;">
                    <b>Düğüm ${d.id}</b><br/>
                    Güvenilirlik: ${d.guvenilirlik.toFixed(3)}<br/>
                    İşlem Süresi: ${d.islem_suresi.toFixed(2)} ms
                </div>
            `)
            .labelsData([]);

        this.dunya.controls().addEventListener('start', () => {
            this.dunya.controls().autoRotate = false;
        });
    }

    dugumRengiGetir(guvenilirlik) {
        if (guvenilirlik > 0.99) return '#00f2fe';
        if (guvenilirlik > 0.97) return '#667eea';
        return '#f5576c';
    }

    async yoluOptimizeEt() {
        if (!this.agVerisi) {
            this.bildirimGoster('Önce ağı oluşturmalısınız', 'error');
            return;
        }

        const kaynak = parseInt(document.getElementById('source-node').value);
        const hedef = parseInt(document.getElementById('dest-node').value);
        const algoritma = document.getElementById('algorithm').value;
        
        // --- YENİ EKLENEN: Bant Genişliği Okuma ---
        const bwInput = document.getElementById('bandwidth-input');
        let requestedBw = 0;
        if (bwInput && bwInput.value) {
            requestedBw = parseFloat(bwInput.value);
        }

        const agirliklar = {
            gecikme: parseFloat(document.getElementById('weight-delay').value),
            guvenilirlik: parseFloat(document.getElementById('weight-reliability').value),
            kaynak: parseFloat(document.getElementById('weight-resource').value)
        };

        const toplam = agirliklar.gecikme + agirliklar.guvenilirlik + agirliklar.kaynak;
        if (Math.abs(toplam - 1.0) > 0.01) {
            this.bildirimGoster('Ağırlıkların toplamı 1.0 olmalıdır', 'error');
            return;
        }

        const btn = document.getElementById('btn-optimize');
        btn.disabled = true;
        btn.innerHTML = '<span class="loading"></span> Optimize Ediliyor...';

        try {
            const yanit = await fetch('/api/optimize_et', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    kaynak,
                    hedef,
                    algoritma,
                    agirliklar,
                    bant_genisligi: requestedBw // Backend'e gönderiyoruz
                })
            });

            const veri = await yanit.json();

            if (veri.basari) {
                this.sonuclariGoster(veri);
                this.yoluVurgula(veri.yol);
                this.bildirimGoster('En uygun yol bulundu!', 'success');
            } else {
                this.bildirimGoster('Hata: ' + veri.hata, 'error');
            }
        } catch (hata) {
            this.bildirimGoster('Sunucu ile iletişim hatası', 'error');
            console.error(hata);
        } finally {
            btn.disabled = false;
            btn.innerHTML = 'Optimize';
        }
    }

    yoluVurgula(yol) {
        if (!this.agVerisi) return;

        this.mevcutYol = yol;

        const guncelDugumler = this.agVerisi.dugumler.map(dugum => {
            const yolDugumuMu = yol.includes(dugum.id);
            const kaynakMi = dugum.id === yol[0];
            const hedefMi = dugum.id === yol[yol.length - 1];

            let renk = this.dugumRengiGetir(dugum.guvenilirlik);
            let yukseklik = 0.01; 
            let yaricap = 0.5; 

            if (yolDugumuMu) {
                renk = '#00f2fe';
                yukseklik = 0.04;
                yaricap = 0.8;
            }

            if (kaynakMi) {
                renk = '#4facfe';
                yaricap = 1.2;
                yukseklik = 0.06;
            } else if (hedefMi) {
                renk = '#f5576c';
                yaricap = 1.2;
                yukseklik = 0.06;
            }

            return {
                ...dugum,
                renk, 
                yukseklik, 
                yaricap, 
                label: `Düğüm ${dugum.id}`
            };
        });

        const dugumHaritasi = new Map(guncelDugumler.map(n => [n.id, n]));
        const yolKenarlari = [];

        for (let i = 0; i < yol.length - 1; i++) {
            const kaynakId = yol[i];
            const hedefId = yol[i + 1];

            const kaynakDugum = dugumHaritasi.get(kaynakId);
            const hedefDugum = dugumHaritasi.get(hedefId);

            if (kaynakDugum && hedefDugum) {
                yolKenarlari.push({
                    startLat: kaynakDugum.enlem,
                    startLng: kaynakDugum.boylam,
                    endLat: hedefDugum.enlem,
                    endLng: hedefDugum.boylam,
                    renk: ['#00f2fe', '#00f2fe'],
                    inme: 1.5,
                    dashLength: 1,
                    dashGap: 0.1,
                    dashAnimateTime: 500,
                    yukseklik: Math.min(0.8, Math.max(0.2, Math.sqrt(Math.pow(kaynakDugum.enlem - hedefDugum.enlem, 2) + Math.pow(kaynakDugum.boylam - hedefDugum.boylam, 2)) / 100))
                });
            }
        }

        const arkaPlanKenarlari = [];
        this.agVerisi.kenarlar.forEach(kenar => {
            let yolKenariMi = false;
            for (let i = 0; i < yol.length - 1; i++) {
                if ((kenar.kaynak === yol[i] && kenar.hedef === yol[i + 1]) ||
                    (kenar.kaynak === yol[i + 1] && kenar.hedef === yol[i])) {
                    yolKenariMi = true;
                    break;
                }
            }

            if (yolKenariMi) return;

            const kaynakDugum = dugumHaritasi.get(kenar.kaynak);
            const hedefDugum = dugumHaritasi.get(kenar.hedef);

            if (!kaynakDugum || !hedefDugum) return;

            arkaPlanKenarlari.push({
                startLat: kaynakDugum.enlem,
                startLng: kaynakDugum.boylam,
                endLat: hedefDugum.enlem,
                endLng: hedefDugum.boylam,
                renk: ['rgba(102, 126, 234, 0.1)', 'rgba(102, 126, 234, 0.1)'],
                inme: Math.sqrt(kenar.bant_genisligi) / 200,
                dashLength: 0.4,
                dashGap: 0.2,
                dashAnimateTime: 1500,
                yukseklik: Math.min(0.3, Math.max(0.05, Math.sqrt(Math.pow(kaynakDugum.enlem - hedefDugum.enlem, 2) + Math.pow(kaynakDugum.boylam - hedefDugum.boylam, 2)) / 200))
            });
        });

        const MAX_ARKA_KENAR = 300;
        let gosterilecekArkaPlan = arkaPlanKenarlari;
        if (gosterilecekArkaPlan.length > MAX_ARKA_KENAR) {
            gosterilecekArkaPlan = gosterilecekArkaPlan
                .sort(() => 0.5 - Math.random())
                .slice(0, MAX_ARKA_KENAR);
        }

        const guncelKenarlar = [...yolKenarlari, ...gosterilecekArkaPlan];

        this.dunya
            .pointsData(guncelDugumler)
            .pointAltitude('yukseklik')
            .pointRadius('yaricap')
            .pointColor('renk')
            .arcsData(guncelKenarlar)
            .arcColor('renk')
            .arcStroke('inme')
            .arcDashLength('dashLength')
            .arcDashGap('dashGap')
            .arcDashAnimateTime('dashAnimateTime')
            .arcAltitude('yukseklik')
            .labelsData(guncelDugumler.filter(n => yol.includes(n.id)));

        if (yol.length > 0) {
            const baslangic = guncelDugumler.find(n => n.id === yol[0]);
            if (baslangic) {
                this.dunya.pointOfView({ lat: baslangic.enlem, lng: baslangic.boylam, altitude: 2.5 }, 1000);
            }
        }
    }

    sonuclariGoster(veri) {
        document.getElementById('results-container').style.display = 'block';

        document.getElementById('result-algorithm').textContent = veri.algoritma.toUpperCase();
        document.getElementById('result-path-length').textContent = veri.yol.join(' → ');
        document.getElementById('result-cost').textContent = veri.maliyet.toFixed(4);
        document.getElementById('result-delay').textContent = veri.metrikler.toplam_gecikme.toFixed(2) + ' ms';
        document.getElementById('result-reliability').textContent = (veri.metrikler.toplam_guvenilirlik * 100).toFixed(2) + '%';
        document.getElementById('result-resource').textContent = veri.metrikler.kaynak_maliyeti.toFixed(4);
        document.getElementById('result-time').textContent = veri.calisma_suresi.toFixed(3) + ' saniye';

        // Yeni: Kullanılan Bant Genişliği
        const bwEl = document.getElementById('result-bandwidth');
        if (bwEl) {
             const bwText = veri.kullanilan_bant_genisligi ? veri.kullanilan_bant_genisligi + " Mbps" : "Belirtilmedi (0)";
             bwEl.textContent = bwText;
        }

        document.getElementById('stat-time').textContent = veri.calisma_suresi.toFixed(2) + 's';
    }

    async algoritmalariKarsilastir() {
        if (!this.agVerisi) {
            this.bildirimGoster('Önce ağı oluşturmalısınız', 'error');
            return;
        }

        const kaynak = parseInt(document.getElementById('source-node').value);
        const hedef = parseInt(document.getElementById('dest-node').value);
        
        // --- YENİ EKLENEN: Bant Genişliği Okuma ---
        const bwInput = document.getElementById('bandwidth-input');
        let requestedBw = 0;
        if (bwInput && bwInput.value) {
            requestedBw = parseFloat(bwInput.value);
        }

        const agirliklar = {
            gecikme: parseFloat(document.getElementById('weight-delay').value),
            guvenilirlik: parseFloat(document.getElementById('weight-reliability').value),
            kaynak: parseFloat(document.getElementById('weight-resource').value)
        };

        const btn = document.getElementById('btn-compare');
        btn.disabled = true;
        btn.innerHTML = '<span class="loading"></span> Karşılaştırılıyor...';

        try {
            const yanit = await fetch('/api/algoritmalari_karsilastir', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ 
                    kaynak, 
                    hedef, 
                    agirliklar, 
                    bant_genisligi: requestedBw // Backend'e gönderiyoruz
                })
            });

            const veri = await yanit.json();

            if (veri.basari) {
                this.karsilastirmaSonuclariniGoster(veri.sonuclar);
                this.bildirimGoster('Karşılaştırma başarıyla tamamlandı!', 'success');
            } else {
                this.bildirimGoster('Hata: ' + veri.hata, 'error');
            }
        } catch (hata) {
            this.bildirimGoster('Sunucu ile iletişim hatası', 'error');
            console.error(hata);
        } finally {
            btn.disabled = false;
            btn.innerHTML = 'Karşılaştır';
        }
    }

    karsilastirmaSonuclariniGoster(sonuclar) {
        const kart = document.getElementById('comparison-card');
        kart.style.display = 'block';

        const tbody = document.getElementById('comparison-results');
        tbody.innerHTML = '';

        let maksMaliyet = 0;
        for (const veri of Object.values(sonuclar)) {
            const maliyet = veri.maliyet;
            if (maliyet > maksMaliyet) maksMaliyet = maliyet;
        }

        for (const [algo, veri] of Object.entries(sonuclar)) {
            const row = document.createElement('tr');

            const maliyet = veri.maliyet;
            const metrikler = veri.metrikler;
            const gecikme = metrikler.toplam_gecikme;
            const guvenilirlik = metrikler.toplam_guvenilirlik;
            const sure = veri.calisma_suresi;
            const yol = veri.yol;

            const yuzde = maksMaliyet > 0 ? (maliyet / maksMaliyet) * 100 : 0;

            row.innerHTML = `
                <td><strong>${algo}</strong></td>
                <td style="width: 50%;">
                    <div style="display: flex; align-items: center; cursor: pointer;" onclick="alert('Detaylar:\\nMaliyet: ${maliyet.toFixed(4)}')">
                        <div style="background: linear-gradient(90deg, var(--accent-cyan), var(--accent-pink)); height: 12px; width: ${yuzde}%; border-radius: 6px;"></div>
                        <span style="font-size: 0.8rem; margin-left: 10px; color: var(--text-secondary);">${maliyet.toFixed(4)}</span>
                    </div>
                </td>
                <td>${gecikme.toFixed(2)} ms</td>
                <td>${(guvenilirlik * 100).toFixed(2)}%</td>
                <td>${metrikler.kaynak_maliyeti.toFixed(4)}</td>
                <td>${sure.toFixed(3)}s</td>
                <td style="font-size: 0.8rem; color: var(--text-secondary); max-width: 200px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;" title="${yol.join(' → ')}">
                    ${yol.join(' → ')}
                </td>
            `;
            tbody.appendChild(row);
        }

        kart.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    }

    async testleriCalistir() {
        if (!this.agVerisi) {
            this.bildirimGoster('Önce ağı oluşturmalısınız', 'error');
            return;
        }

        let testSayisi = parseInt(document.getElementById('num-tests').value);
        if (testSayisi > 20) testSayisi = 20;

        const btn = document.getElementById('btn-run-tests');
        btn.disabled = true;
        btn.innerHTML = '<span class="loading"></span> Yürütülüyor...';

        try {
            const yanit = await fetch('/api/testleri_calistir', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ test_sayisi: testSayisi })
            });

            const veri = await yanit.json();

            if (veri.basari) {
                this.testSonuclariniGoster(veri);
                this.bildirimGoster('Testler başarıyla tamamlandı!', 'success');
            } else {
                this.bildirimGoster('Hata: ' + veri.hata, 'error');
            }
        } catch (hata) {
            this.bildirimGoster('Sunucu ile iletişim hatası', 'error');
            console.error(hata);
        } finally {
            btn.disabled = false;
            btn.innerHTML = 'Testleri Çalıştır';
        }
    }

    testSonuclariniGoster(veri) {
        const kart = document.getElementById('testing-card');
        kart.style.display = 'block';

        const kapsayici = document.getElementById('testing-results');
        const istatistikler = veri.istatistikler;

        kapsayici.innerHTML = `
            <div style="margin-bottom: 1.5rem;">
                <h3 style="color: var(--accent-cyan); margin-bottom: 1rem;">
                    ${veri.test_sayisi} Test Sonuçları
                </h3>
            </div>
            
            <table class="comparison-table">
                <thead>
                    <tr>
                        <th>Algoritma</th>
                        <th>Ortalama Maliyet</th>
                        <th>Standart Sapma</th>
                        <th>En Düşük</th>
                        <th>En Yüksek</th>
                        <th>Ort. Süre</th>
                    </tr>
                </thead>
                <tbody>
                    ${Object.entries(istatistikler).map(([algo, stats]) => `
                        <tr>
                            <td><strong>${algo}</strong></td>
                            <td>${stats.karsilik_maliyet.toFixed(4)}</td>
                            <td>${stats.std_sapma.toFixed(4)}</td>
                            <td>${stats.min_maliyet.toFixed(4)}</td>
                            <td>${stats.maks_maliyet.toFixed(4)}</td>
                            <td>${stats.ort_sure.toFixed(3)}s</td>
                        </tr>
                    `).join('')}
                </tbody>
            </table>
        `;

        kart.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    }

    istatistikleriGuncelle(veri) {
        document.getElementById('stat-nodes').textContent = veri.dugum_sayisi;
        document.getElementById('stat-edges').textContent = veri.kenar_sayisi;

        const maxKenar = (veri.dugum_sayisi * (veri.dugum_sayisi - 1)) / 2;
        const yogunluk = (veri.kenar_sayisi / maxKenar) * 100;
        document.getElementById('stat-density').textContent = yogunluk.toFixed(1) + '%';
    }

    async talepleriYukle() {
        const tbody = document.getElementById('demand-list-body');
        tbody.innerHTML = '<tr><td colspan="4" style="text-align: center; color: var(--text-secondary); padding: 2rem;"><span class="loading"></span> Talepler yükleniyor...</td></tr>';

        try {
            const yanit = await fetch('/api/talepler');
            const veri = await yanit.json();

            if (veri.basari) {
                this.talepleriGoster(veri.talepler);
            } else {
                tbody.innerHTML = `<tr><td colspan="4" style="text-align: center; color: var(--accent-pink); padding: 1rem;">Hata: ${veri.hata}</td></tr>`;
            }
        } catch (hata) {
            console.error(hata);
            tbody.innerHTML = `<tr><td colspan="4" style="text-align: center; color: var(--accent-pink); padding: 1rem;">Sunucu hatası</td></tr>`;
        }
    }

    talepleriGoster(talepler) {
        const tbody = document.getElementById('demand-list-body');
        tbody.innerHTML = '';

        if (!talepler || talepler.length === 0) {
            tbody.innerHTML = '<tr><td colspan="4" style="text-align: center; color: var(--text-secondary); padding: 1rem;">Veri bulunamadı</td></tr>';
            return;
        }

        talepler.forEach(talep => {
            const kaynak = talep.src !== undefined ? talep.src : talep.kaynak;
            const hedef = talep.dst !== undefined ? talep.dst : talep.hedef;
            const miktar = talep.demand_mbps !== undefined ? talep.demand_mbps : talep.miktar;

            const satir = document.createElement('tr');
            satir.innerHTML = `
                <td>Düğüm ${kaynak}</td>
                <td>Düğüm ${hedef}</td>
                <td>${miktar} Mbps</td>
                <td>
                    <button class="btn btn-sm btn-primary" 
                            style="padding: 0.2rem 0.6rem; font-size: 0.75rem;" 
                            onclick="uygulama.talepSecVeTestEt(${kaynak}, ${hedef}, ${miktar})">
                        Test Et
                    </button>
                </td>
            `;
            tbody.appendChild(satir);
        });
    }

    talepSecVeTestEt(kaynak, hedef, miktar) {
        document.getElementById('source-node').value = kaynak;
        document.getElementById('dest-node').value = hedef;
        
        // --- YENİ EKLENEN: Talep seçilince kutuya da yazsın ---
        const bwInput = document.getElementById('bandwidth-input');
        if (bwInput) {
            bwInput.value = miktar;
        }

        document.getElementById('source-node').scrollIntoView({ behavior: 'smooth', block: 'center' });

        this.bildirimGoster(`Seçildi: ${kaynak} -> ${hedef} (${miktar} Mbps). Optimize et butonuna basabilirsiniz.`, 'success');
    }

    bildirimGoster(mesaj, tur = 'success') {
        const toast = document.getElementById('toast');
        const mesajEl = document.getElementById('toast-message');

        mesajEl.textContent = mesaj;
        toast.className = `toast ${tur} show`;

        setTimeout(() => {
            toast.classList.remove('show');
        }, 3000);
    }
}

// Global örnek
let uygulama;
document.addEventListener('DOMContentLoaded', () => {
    uygulama = new AgOptimizeEdici();
});