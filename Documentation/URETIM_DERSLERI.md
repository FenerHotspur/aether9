# Üretim dersleri (sahibin iki el kitabı: "Production Lessons & Hygiene", 10 sayfa, ve "Vital Production Lessons Vol. 2", 6 sayfa; 27 Aralık 2026 21:13)
İkisi de baştan sona okundu. Kitabın metni kopyalanmadı; burada yalnız bizde ne olduğu ve ne değiştiği durur.

## Hemen uygulanan
| Ders | Bizde ne çıktı | Ne yapıldı |
|---|---|---|
| Kayıt dosyası ilk günden sürümlü olsun | **Gerçek hata:** Florida kaydında sürüm vardı, ama sürüm değişince eski kayıt ATILIYORDU. İlk güncellemede oyuncu yerini kaybederdi | `UA9FloridaSave::Migrate()`: eski sürüm bugünküne çevrilir. Derlenmesi ve sınanması sıradaki işte |

## Zaten böyle olan
- **Küçük dilim önce:** 2 × 2 km, tek kasaba, bina bina; 4 × 4 km onaysız yok.
- **İki kopya, arka planda kayıt, işaretçi yerine ad:** var.
- **Statik anahtar patlaması:** malzemelerde statik anahtar kullanılmıyor; saat ve lambalar sayı olarak veriliyor.
- **Kod C++'ta, Blueprint'te ağır iş yok; `GetAllActorsOfClass` kodda hiç geçmiyor.**
- **Doku havuzu karta sınırlı** (`LimitPoolSizeToVRAM=1`), dikim ve taş gibi şeyler Tick'siz ve toplu çizimli (HISM).
- **Son ölçüm hep pakette;** v45'te bir de soğuk gölgelendirici belleğiyle koşacak.

## Sıraya konan
| Ders | İş | Ne zaman |
|---|---|---|
| Yedek, boş klasöre geri kurulmadan kanıtlanmış sayılmaz | Fab paketleri GitHub'da YOK (lisans); bu yüzden boş klon tek başına oyunu kuramaz. Geri kurma listesi (hangi paket, nereden) yazılıp denenecek | v45'ten sonra |
| `memreport -full`, `stat gpu` her aşamada saklansın | Ölçüm betiğine eklenecek | v45 |
| Ayrı etkileşim izleme kanalı | Çim ve taş zaten çarpışmasız; kasaba kalabalıklaşınca ölçülüp karar verilecek | 5. aşama sonu |
| Uzaktaki insanın canlandırması seyrek hesaplansın (URO) | Connie'den başlayarak bütün kişilerde açık olacak | 10. aşama |
| Tuş yazısı sabit olmasın | Ekranda yazı istemiyorsun; menüdeki tuş listesi bağlanan tuştan okunuyor mu, bakılacak (menünün görünüşüne dokunmadan) | 11. aşama |
| Örnek haritalar pakete girmesin | v45 paket günlüğünde bakılacak | v45 |

## Bizde farklı kalan, nedeni
- **"UE 5.4-5.7'de kal":** proje 5.8.4'te sabit ve paketleniyor. Geri dönülmez, 5.9'a da geçilmez: dersin asıl kuralı (sürümü sabitle) budur.
- **"Karmaşık çarpışmayı basit yerine kullanma":** yalnız duran binalarda ve elle açılan kapı, çekmecede kullanılıyor; odalar gerçekten gezilebilsin diye. Araçlarda ve atılan eşyada kullanılmaz.
- **`_ORM` dokusu, `BP_` klasör adları:** bizim odalar tek dokuda renk + pürüz taşıyor, daha az bellek yer. Adları şimdi değiştirmek çalışan bağları koparır.
- **Forward Shading:** Ay ve Mars'ın malzemelerini yeniden derler; korumalı.
