# Açık dünya dersleri (sahibin el kitabı: "UE5 Open World Development Encyclopedia", 14 sayfa, 27 Aralık 2026 20:09)
14 sayfanın hepsi okundu. Burada yalnız Aether9'a uygulanan karar durur; kitabın metni kopyalanmadı.

| # | Ders | Aether9'da ne değişiyor | Ne zaman |
|---|---|---|---|
| 1 | Takılmayı, ekran kartının hazır gölgelendirici belleği gizler; `-clearPSODriverCache` ile ölçülmeli | Paketli ölçüm iki kez koşar: normal ve temiz bellekle. Bugüne kadarki ölçümler yalnız "ısınmış" olabilir; ilk açılış takılması ÖLÇÜLMEDİ | v45 paketi |
| 2 | Uzaktaki binalar HLOD ile hafif kopyaya döner; yalnız durağan ve HLOD'a dahil edilen parça girer | Bina parçaları şimdi hep yüklü (`is_spatially_loaded=False`). Kasaba 3-4 binayı geçince: kabuk HLOD'a, içi yalnız yakında yüklenir | 5. aşama, 4. binadan önce |
| 3 | Dönem değişimi Data Layer ile: yüklenmeyen katman bellek yemez | 1960, 1969, 1978 tabela, araç ve eşyaları ayrı katmanda; binanın kendisi ortak | 5. aşama sonu, 11 |
| 4 | Arazi katmanları ayrı tutulur: ham, yol, bina zemini | Zaten böyle: `arazi.r16` (ölçülmüş, dokunulmaz) → `yollu` → `ev` → `kasaba` | uygulanıyor |
| 5 | Kalabalık: yakındaki kişi tam aktör, uzaktaki hafif kopya; oturacak yer Smart Object ile ayrılır | Lokantanın 13 oturma yeri şimdiden parça listesinde; insanlar gelince aynı yerler ayrılabilir olacak | 10 |
| 6 | Ses: içeri girince dışarısı alçak geçiren süzgeçle kısılır; Audio Modulation bunu tek yerden yönetir | Evde ve lokantada kendi kodumuzla var (`Openness`); kalkış sesi gelince Audio Modulation'la karşılaştırılacak | 11 |
| 7 | Kayıt arka planda yapılır (`AsyncSaveGameToSlot`), araçtan inerken ve yer değişince | Florida haritasında kayıt YOK. Yer, saat, açık kapılar ve ışıklar yazılacak | 5. aşama içinde |
| 8 | 4 GB bütçe örneği: doku 1.500, model 550, hedefler 650, gölgelendirici 350, ses 250, boşluk 796 MB | Oyunun kendi payı bugün çok altında (v44: doku havuzu 182 + akışsız 146 MB). Tavan olarak kullanılır | her paket |
| 9 | Metal ya 0 ya 1; parlaklığı yalnız pürüzlülük belirler | Bizim odalarda metal alfa ile seçiliyor; yeni malzemelerde aynı kural | uygulanıyor |

## Bizde farklı kalan, nedeni
- **Forward Shading**: bütün malzemeleri yeniden derler; Ay ve Mars korumalı. Yerine: Lumen/Nanite kapalı, pişmiş ışık.
- **PCG ile serpme**: kuralsız serpme yok (sahibin "No random" kuralı). Kuralları gerçek veriden alan PCG (yükseklik, suya uzaklık, toprak) 9. aşamada denenecek; yerleşim önceden hesaplanır, oyun sırasında üretilmez (27 Aralık 20:52'de sahibe anlatıldı). Ev bahçesi ve kasaba tek tek yerleştirilir.
- **Water ve Volumetric Cloud**: kendi denizimiz ve bulutumuz çalışıyor, v44'te ölçüldü.
- **UE 5.4-5.7 öneriliyor**: proje 5.8.4'te ve paketleniyor; geri dönülmez.
- **Işık haritası için GPU Lightmass**: kartımızda ışın izleme yok; bizimki Blender Cycles'ta pişiyor, saate göre dört ayrı ışıkla.
