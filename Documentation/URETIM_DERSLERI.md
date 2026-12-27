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

## Cilt 3 (sahibin Türkçe rehberi, 4 sayfa, 27 Aralık 2026 21:24; baştan sona okundu)
| Ders | Bizde ne çıktı | Karar |
|---|---|---|
| Her paketin `.pdb` sembolleri saklansın | **Eksikti:** bugüne kadarki paketlerin sembolü saklanmadı, eski bir çökmenin satırı bulunamaz | v45'ten başlayarak `Aether9_Semboller\vNN` klasörüne kopyalanır (GitHub'a gitmez) |
| Sahip olunan her `UObject*` `UPROPERTY()` olsun | Bütün başlık dosyaları tarandı: Florida kodunda eksik yok; eski kodda 8 yardımcı işaretçi var (A9Touch, A9CabinToys, A9BaseSite, A9Lounge). Gösterdikleri parçalar aktörün kendi parçası olduğu için silinmez | Eski dünyalar korumalı: dokunulmadı, buraya yazıldı |
| GAS mı hafif bileşen mi | Hafif bileşen + sayı tablosu kullanıyoruz | Aynen kalır, oyun tek oyunculu |
| Çok oyunculu sonradan eklenmez | Oyun tek oyunculu; ELDEN ELE aynı oyuncunun kişi değiştirmesidir | Çok oyunculu istenirse ayrı ve büyük bir karardır, sahibine sorulur |
| Niagara: sabit sınır, pişmiş duman | Kodda Niagara sistemi yok; kalkış dumanı gelince uygulanacak | 6. aşama (rampa) |
| Alt + 7 ışık çakışması | Yeni haritada tek gerçek ışık Güneş; oda ve sokak lambaları pişmiş | Sokak lambaları da gölge düşüren ışık olmayacak |
| Oyuncunun okuduğu her yazı `FText` | Yazılar kendi dil tablomuzdan (EN/DA/TR) geliyor | Yeni haritanın yazıları eklenirken aynı tablo |

## Cilt 4 (sahibin araştırma özeti, 4 sayfa, 27 Aralık 2026 21:28; baştan sona okundu)
| Bulgu | Bizde | Karar |
|---|---|---|
| Takılma üç ayrı derttir; **aynı yol iki kez arka arkaya geçilir**: ikincide kayboluyorsa gölgelendirici, aynı yerde sürüyorsa yükleme ya da işlemci | Bugüne kadar yalnız ortalama ve %1 düşük ölçüldü | v45 ölçümüne girer: soğuk bellekle aynı tur iki kez |
| `r.PSOPrecache.*` adları sürümde doğrulanmalı | 5.8.4'te hangi adların gerçekten var olduğu oyunun konsolundan sorulacak; bulunmayan ad yazılmaz | sıradaki sınama |
| `r.TSR.ThinGeometryDetection`: ince yaprak titremesini azaltır | Bitki gelince işe yarayabilir; bedeli ölçülmeden açılmaz | PCG denemesinden sonra |
| PCG 5.6'da daha az bellek yer | 5.8.4 bunun üstünde | geçerli |
| Lumen ve sanal gölge haritası 4 GB kartta ağır | İkisi de kapalı, ışık pişmiş | aynen kalır |

Kaynakların sayfaları tek tek açılıp doğrulanmadı; tablo yalnız kitabın yazdığına ve kendi ölçümümüze dayanır.

## AAA Masterclass (sahibin teknik kütüphanesi, 286 satır, 10 bölüm, 27 Aralık 2026 21:48; baştan sona okundu)
Aslı bilgisayarda: `Documentation/El_Kitaplari/Aether9_UE5_AAA_Masterclass.md`. Dış bağlantıları tek tek açılmadı.

| Konu | Bizde | Karar |
|---|---|---|
| **450 MB, oyunun bütün bellek sınırı olamaz** | Doğru. Bizim 450 MB'ımız yalnız akışsız doku + akış havuzudur; ölçüm dosyasındaki "toplam grafik" çok daha büyüktür (22 Aralık'tan beri iki sayı ayrı yazılıyor) | Raporda iki sayı da yazılır; toplam için tavan 3.200-3.500 MB |
| -dx11 ve -dx12 karşılaştırması | Hiç ölçülmedi | v45'te aynı turla denenir; paket DX11 gölgelendiricisi taşımıyorsa bu açıkça yazılır |
| CSM Shadow Depth Reuse, %37 küçük TSR tamponu | Yalnız 5.9'da; biz 5.8.4'teyiz ve FSR eklentisi 5.8'e kadar destekli | Şimdi geçilmez. v45'ten sonra KOPYA projede denenir (sahibin "sandbox" kuralı) |
| GPU Lightmass kartımızda çalışmaz | Işığı Blender Cycles'ta, işlemcide pişiriyoruz; saate göre dört ayrı ışık | aynen kalır |
| PCG düzenleyicide pişirilir, oyunda üretilmez; uzak WPO ve ot gölgesi kapalı | Deneme tam böyle kuruldu | uygulanıyor |
| Dokunma: `PhysicsHandle` sertliği kütleye ters; kilitli kol 5 derece oynar ve tıkırdar | Kapı ve çekmecelerimiz açıyla sürülüyor, kilitli kapı tepkisi yok | 5. aşama: Bakkal'dan başlayarak kilitli kapı ve dolap |
| Sesin sertliği çarpma hızı ve kütleden; ayak sesi yüzeyden | Var (kendi kodumuz) | aynen |
| Steam Audio (Apache 2.0), Game Animation Sample, Megascans (yeniden ücretsiz) | Hiçbiri indirilmedi | İndirmeden önce ad, kaynak ve boyut sahibe yazılır; Connie ve Bakkal için aday |
| Kendi kendini denetleyen araç yalnız okur, önerir | Sahibin eski kuralıyla aynı | aynen |

## Çakışan yüzeyler (27 Aralık 2026, sahibin gördüğü parlayan lokanta zemini)
Belirti: zemin kendi kendine, aralıklarla parlar ve söner; pişmiş ışığı kapkaradır. Sebep: iki yüzey aynı düzlemde ve üst üste (lokantada iç zemin ile dış kabuğun taban levhası, 64,8 m2, z = 0).
Kural: bir binanın içi ve kabuğu Unreal'a gitmeden önce birlikte `python3 Tools/a9_cakisma.py iç.fbx kabuk.fbx yer.fbx` ile denetlenir. Farklı iki dosya arasında çakışma kalırsa bina gönderilmez. Araç eski hatayı buldu (64,8 m2), düzeltilmiş kabukta iki dosya arası çakışma yok.
