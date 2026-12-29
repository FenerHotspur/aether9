# Oyun tasarımı kitabının projeye uyarlanması (sahip, 28 Aralık 2026 20:29)

## Alınanlar
| Kitaptan | Bizde karşılığı | Durum |
|---|---|---|
| Dört perde: hazırlık, iş, bozulma, sonuç (s. 17) | Ağır Kurtarma: Earl'ün sabahı / vinç, zincir, yol / buhar, ikinci çekici, rüzgâr / BAY 3 ve damga | tasarım tuttu |
| "Görev başarısız" yerine fizikî sınır (s. 17) | Koni ıskalanınca kaldırılıp yeniden indirilir, motor ezilirse BAY 3'te görülür | var |
| Her bozulmanın en az bir gerçek çıkışı (s. 17) | Kelepçeyi sık, erken dur, ikinci çekici | var |
| Uyarı tek kanaldan verilmez: renk + biçim + yazı + ses (XAG 103) | BAY 3 fişleri hem renkli hem yazılı; su göstergesi hem ibre hem buhar hem ses. Vincin sınır uyarısı denetlenecek | kısmen |
| Dokunulan her şey elde de duyulur (s. 28, haptik) | `UA9Ears::Strike`: kol boyundaki her vuruş gamepad'i kısa titretir, şiddeti var olan titreşim ayarına bağlı | kod yazıldı, denenmedi |
| Yardım katmanları fiziği değiştirmez (s. 24) | Kolay düzeyde vincin sarkacı için girdi yumuşatma (input shaping); Zor düzeyde yok | YAPILACAK |
| Yaşayan insanın durumu davranış ağacında değil, kendi verisinde durur (KCD dersi, s. 8) | `YASAYAN_INSANLAR.md`: ev, iş, saat tablosu kayıtta; saat ilerleyince kişi doğru yerde bulunur | kural oldu |
| Vardiya düdüğü 06, 14, 22 (s. 21) | Limanın düdüğü: Earl'e ve oyuncuya saati ekransız söyler | YAPILACAK |
| Kalıcı iz: tahtaya tebeşirle tarih, tekerlek izi, konuşulan geçmiş (s. 21) | Rıhtım kulübesinin kartı, BAY 3 defteri, fişler; bisiklet bırakıldığı yerde kalır | kısmen |
| Uzakta görünen siluet sonra oynanan yer olur (Alyx, s. 8) | Bisikletten görülen vinç, rampa kulesi ve BAY 3 aynı görevde gezilir | var |
| Ölçüm yalnız paketli sürümde; Unreal Insights izi (s. 30) | v45 ölçümüne `-trace=cpu,gpu,frame,bookmark` koşusu eklenir | YAPILACAK (25. iş) |
| PSO ön derleme ayarları (s. 30) | v45'te açık/kapalı karşılaştırılır, takılma sayılır | YAPILACAK (25. iş) |
| Kalıcı kimlik: `ActorGUID` yalnız düzenleyicide vardır (s. 26) | Kayıtlarımız zaten kendi adlarımızla tutulur, buna dokunulmaz | uygun |

## Alınmayanlar ve sebebi
- **Yeni sınıf düzeni** (`UAether…`, `IAetherInteractable`, görev veri varlığı): bizde aynı işi gören, denenmiş `AA9House::Use`, `AA9Handy`, `UA9Recovery` var. Çalışan düzen yıkılmaz.
- **ChaosWheeledVehicle:** kendi çekicimiz, dorsemiz ve hava frenimiz gerçek kütleyle çalışıyor (ak1, gy1).
- **Mass Entity:** yüzlerce işçi içindir; bizde az ve özenli insan olacak.
- **Doku havuzu 1200-1800 MB:** kitabın kendisi "öneri" diyor. Bizimki ölçülmüş değerdir.
- **GTA VI ve benzeri haber niteliğindeki satırlar:** oyuna etkisi yok, doğrulanmadı.
- **1960'ların liman vinci ölçüsü:** kitap da bulamamış; bizimki KABUL olarak kalır.
