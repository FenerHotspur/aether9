# City Sample denetimi (sahibin isteği, 27 Aralık 2026 00:04; tam metin gorev_citysample_2026-12-27.txt)
Durum: paketler laptopta görülmedi; hiçbir parça alınmadı. Aşağıdaki "beklenen" sütunu paket açılmadan yazıldı, ölçüm değildir.

Lisans: "UE-Only Content". Unreal Engine ürününde ticari kullanım serbest; parçaları tek başına satmak, depoda (GitHub açık!) dağıtmak ya da motor dışında kullanmak yasak. Kaynak: fab.com sayfaları, forums.unrealengine.com/t/city-sample/2710810 (Epic'in cevabı).
Sonuç: City Sample dosyaları ve onlardan türeyen model ve dokular .gitignore'da kalır.

Epic'in önerdiği sistem: 12 çekirdek, 64 GB RAM, 8 GB VRAM, RTX 2080. Bizde 4 çekirdek, 16 GB, 4 GB: büyük şehir haritası açılmayacak; paketler tek tek, boş bir projede denetlenecek.

| Paket | İçinde | 1969 Florida'ya beklenen uygunluk | Karar |
|---|---|---|---|
| Buildings | 24 yapı takımı, 44 örnek bina, 2.000'den çok parça, 2K-8K doku | Büyük şehir binası; alt katlar, tuğla cepheler, kapı ve pencere çerçeveleri, çatı donanımı aday | önce bu |
| Vehicles | 13 araç | Günümüz araçları; dışı 1969'a uymaz | dış görünüş alınmaz; fizik düzeni incelenir |
| Crowds | 6 gövde, 12 baş, 10 saç, giysiler | Baş ve gövde aday; giysi günümüz | baş, gövde, saç denenir |
| Tam City Sample | yol, kaldırım, sokak eşyası, kalabalık ve trafik sistemi | Yol ve eşya yalnız burada; Mass, Lumen, Nanite ister | en son, yalnız yer varsa |

Yöntem: Aether9'a doğrudan eklenmez. Ayrı boş proje -> liste (üçgen, doku, sınıf) -> Nanite'siz model ve LOD ölçüsü -> 1969 süzgeci -> seçilen parça A9 adıyla aktarılır -> oyunda kare ve FPS -> karar.

## Sonuç (27 Aralık 01:14)
Crowds indi: D:\Oyunlarim\CitySampleDepo, 5,7 GB, 1.601 dosya. UE 5.8'de açılıyor (paket 5.3 için). 135 iskelet model (12 yüz, 6 beden kitlesi, gömlek-kravat, yelek, balıkçı yaka, etek, makosen), 151 hareket, 21 saç, 520 doku. Oyuna alınan: yok.
Buildings kütüphanede; editörün Fab penceresi donduğu için indirme başlamadı.

## Ücretsiz mağaza taraması (27 Aralık 01:14; sayfa özetlerinden, dosyalar açılmadı)
| Kaynak | Neden | Dikkat |
|---|---|---|
| Quixel Megascans, tümü (Fab) | 23.000'den çok gerçek tarama; Kasım 2026'da yeniden ücretsiz; Standard lisans | doku boyutu küçültülür |
| Edith Finch: House Grounds (sahibin hesabında) | 316 model, LOD'lu, UE4 dönemi: Nanite istemez | UE-Only; Pasifik kıyısı evi, Florida'ya uyarlanır |
| Edith Finch: House Common Areas, Barbara, Molly, Classrooms | dönem eşyası, mutfak, oda | biçimi hafif masalsı |
| Megaplants | ücretsiz bitki | deneysel, Nanite bitki akışı: 4 GB karta uygun değil |
| Kuş paketleri | ücretsiz ve gerçekçi olanı bulunamadı | kendi kuşlarımız kalır, tarama sürer |

## Deney Evi (sahibin kararı, 27 Aralık 01:39 ve 01:41)
"UE ASSETLERİni de modifiye et, bizim Half-Life Alyx art anlayışımıza göre." / "Şehrin dışında bir evde deney kur oda oda, kaldırım etc. Orada geliştir assetleri."
Kasabanın dışında, yol kenarında ayrı bir ev. Sıra: kaldırım ve bahçe, mutfak, oturma odası, yatak odası, garaj. Her parça: 1969'a uyum, ortak malzeme tablosu, sebebi olan yıpranma, pişmiş ışık, dokununca kendi sesi. Beş dokunma kuralından geçmeyen ve sahibin onaylamadığı oda kasabaya yayılmaz.

## FUTURE CITY (sahibin kararı, 27 Aralık 01:43)
"Şehrin dışında Future City adında bir banliyö olsun, orada bütün ASSETLERİ test et, UE de ki."
Oyunda gerçek bir yer: 1960'ların yarım kalmış örnek mahallesi, boş arsalar, örnek evler, iyimser tabela. Her arsa bir paketin deneme yeri; Deney Evi ilk evidir. Kabul edilmeyen parça sökülür. Beyaz haritada yuvası olacak.

## İnsanlar (City Sample Crowds, 27 Aralık 07:15)
Kaynak: Epic Games, "City Sample Crowds", ücretsiz, yalnız Unreal Engine içinde kullanılır; dosyaları ve türevleri GitHub'a konmaz. Araç: `Tools/a9_cs_insan.py` (dışa alma), `Tools/a9_cs_kisi.py` (kurma).
Alınan: 11 yüz, gömlek, balıkçı yaka, ceket, yelek, kravat, etek, kumaş pantolon, oxford, loafer, babet; saç kartları. Renk ve desenler 1960'lar için yeniden boyandı.
Alınmayan (1969'da yok): kapüşonlu, kot ceket, spor ayakkabı, sırt çantası, kulaklık, telefon.
Bedenler: 70-77 Future City, 78 Aksel Holm. Kişi başı 42-55 bin üçgen, tek LOD: ekranda en çok 8 kişi.
