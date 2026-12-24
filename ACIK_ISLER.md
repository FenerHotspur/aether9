# Aether9: açık işler
Tarama: 23 Aralık 2026, 18:50. Kaynak: 22 direktif, `Documentation/` ve kök belgeler, kod, kayıtlar, laptoptaki dosyalar. Durumlar koddan doğrulandı; belge ile kod ayrıldığında kod esas alındı.
Boy: **K** birkaç saat, **O** yaklaşık bir gün, **B** birkaç gün, **D** haftalar. Tahmindir.

## 0a. Güncelleme: 24 Aralık 2026, 17:00
Bu bölüm aşağıdaki iki taramanın üstündedir. **Görüldü** = çalışan oyunun karesinde (editör) görüldü. **Yazıldı** = kod ya da model hazır, laptopta daha derlenmedi. **Pakette** = v31'de denendi.

**23 Aralık listesinden kapananlar:** A (gemide sohbet), B'nin on kişilik kısmı (bedenler v31'de), C (spor odası), 18 (gemi içi; dört yan oda da görüldü), 34'ün bağlantısı (FSR yazıldı, çalıştırılmadı), 25'in ekip kısmı (nöbet, öğün, uyku).

**Bugün başlayıp bitmeyenler**
| # | İş | Var | Eksik |
|---|---|---|---|
| 49 | Demo v32 | Paket ve ölçüm betikleri | Derleme, paket, dokuz ölçüm, paketli test |
| 50 | Mars'a motorlu iniş (MHLV) | Oyunda görüldü: otomatik iniş işarete 0,2 m, sert inişte gemi kaybı | Giriş, ısı kalkanı, frenleme aşamaları; aracın içi |
| 68 | Mars kalkış aracı (karar 24 Aralık: ARES yalnız iner, ayrı araç önden gidip bekler) | Tasarım temeli `ITV01_RESEARCH.md` | Model, yüzeyde oksijen dolumu, kalkış fiziği, ITV-01 ile buluşma; araç hazır değilken inişe izin verilmemesi |
| 52 | Drone sistemi | Sekiz araçtan ikisi uçuyor (Ay iticili, Mars pervaneli), dört kamera, rota, sinyal | Altı araç; hangar, şarj, bakım; görüntü içinde görüntü; ekip konuşması; itici tozu; harita |
| 53 | SCI-02 laboratuvarı | Altı deney, teleskop, sera görüldü | Işık ve duvar düzeltmelerinin görülmesi; jeoloji masası |
| 54 | Gemi yan odaları | Dört oda görüldü | Daire biçimli salon; dışarıdan görünüş; ITV kütle tablosu; konsol aralarındaki gri üçgenler |
| 55 | İstasyon dış parçaları | Güneş kanatları | Çanak, kubbe, kenetlenme halkası, radyatör |
| 56 | Yakıt ikmali, roket, rampa | Dağıtıcı ünite | Manifold, borular, hortum; üç kademeli roket ve rampa |
| 57 | Üs eşyası | Çoğu | Tulum masası, iletişim rafı, yemek ısıtıcısının kullanılması, yatak yanı eşyaları, tork anahtarı |
| 58 | Efektler | Duman, ark, toz, alev | Toz üfürmesi, itici kıvılcımı, donma kristali |
| 59 | Araçların dış yüzü | Kırık gezici | İniş aracı folyosu, M-02 paletli, tulum biçimi (kare vizör kalır) |
| 60 | Mars bölgeleri | Bir yer | Vadi, kutup, kaya kemeri; yörüngeden Mars; Deimos |
| 61 | Ay yüzeyi 7-13 km arası bulanık ("tenis topu") | - | Orta uzaklık dokusu |
| 62 | Bellek | v31'de istasyon dokuları 524 MB | 450 MB sınırının altına inmesi |
| 67 | Sanayi paketinin kalanı | Ay kazıcısı ISRU-1, Mars kepçesi, tesis | Ay cevher tesisi, damperli araç, 40 kW reaktör, dik güneş kuleleri, elektrik efektleri |
| 63 | Hareket yakalama paketleri 03 ve 07 | Hesap ve adres | İndirme |

| 64 | Otonomi | Ay üssü ve Mars sahası komutsuz çalışıyor; A-G senaryoları kural testinde geçti; mürettebat bitirdiği işi anlatıyor (`Documentation/AUTONOMY_REPORT.md`) | Ekip toplantısı, tek tek eşya, gemi ve istasyon ekibine görev, birden çok Mars sahası, araçların birbirinden kaçması |
| 65 | Kitaplık | HAB-01'de raf, 19 kitap, okuma ekranı, kalınan yer | Geminin ve Mars'ın okuma köşesi; Savaş Sanatı için telifi bitmiş bir çeviri; Türkçe ve Danca metin |
| 66 | Hava | Mars toz cephesi, eğri hortum, ince buz bulutu oyunda görüldü | Dünya havası: yeri fırlatma ve dönüş sahneleri olur, henüz yapılmadı |

**Hâlâ açık, eski numaralarıyla:** 2, 7, 8, 9, 10, 11, 12, 13, 14 (aşama 3 ve 4), 15, 17 (istasyon), 19-21, 26-33, 35-40, 48.
**Sahibinin kararı:** 41-47; iki ücretli Fab paketi; ithaf adları; diğer laptopun kayıt dosyası; sistem şemasının yeri (kimyasal motor gösteriyor).

## 0. Güncelleme: 23 Aralık 2026, 21:40
Bu bölüm aşağıdaki 18:50 taramasının üstündedir. "Editörde denendi" paketli oyunda denendi demek değildir.

**Taramadan sonra bitenler (editörde denendi):** 1 ve 3 (sertifikalı ekip bildirir, onarır, üste yaşar), 5 (arızaların nedeni var), 6 (ısı artık radarı bozuyor), 18 (geminin ilk üç odası oyunda), 24 (elbise soğutması, dönüş sınırı, gezici bataryası), 4'ün sertifikaları, 11'in büyük kısmı.

**Yarım, üzerinde çalışılan**
| # | İş | Var | Eksik |
|---|---|---|---|
| A | Gemide sohbet | Motor, hafıza, seçim, altyazı; oyunda denendi | Genişletilmiş kütüphane denenmedi; bedenler ve dudak yok |
| B | Mürettebatın MetaHuman yüzleri | İki yüz (Aksel, Nermin), üretim hattı | 22 kişi, beden, giysi, oyuna aktarma, hız ölçümü |
| C | Spor odası (gemi ve üs) | Model | Işık, kod, deneme |
| D | Demo v25 | Betikler | Paket, denemeler, ölçüm. Bugünün hiçbir işi pakette denenmedi |
| E | Ares Gate filmi | 50 sn'lik ilk kurgu | 23 planın 3'ü var |

**Yarım, sırada:** 2, 4 (yalıtım ve Mars eğitimi), 7, 8 (arıza sesleri), 9, 10, 11 (birkaç satır), 12, 13, 14, 15, 16, 17, 19, 20, 21, 22.
**Başlamamış:** 23, 25-34, 48. **Sahibinin kararı:** 41-47.

## 1. Yarım kalanlar: başladı, bitmedi
| # | İş | Var olan | Eksik | Boy |
|---|---|---|---|---|
| 1 | Mürettebatın etkisi | Seçim, eğitim, sertifika, kayıt | Uçuşta tek etki Bara B süresi. Arıza bildirimi, örnek, sağlık ve üs etkisi yok | O |
| 2 | Beş oynanabilir astronot testi | Aşırı yük arızası hazır | Simülatör, elektrik, tıp, yalıtım ve kriz testleri | B |
| 3 | Üs mürettebatı ile adayların birleşmesi | Mira, Tomas, Ines sabit | Üste seçilen kişiler çalışmıyor; üs işleri deneyim defterine girmiyor | O |
| 4 | Adlı sertifikalar, liderlik, yalıtım ve Mars eğitimi | On beceri, tazeleme | EVA, Ay ve Mars sertifikaları; insan becerileri gelişmiyor | O |
| 5 | Nedene bağlı arızalar | Bara B aşırı yükü, üs aşınması | Yolculukta bara B her seferinde 8. saatte düşüyor. İniş aracında radar, itki ve 1202 kurayla. Bara A'nın nedeni yok | O |
| 6 | Gövde ısısı | Gösterge ve hesap | Hiçbir şeyi etkilemiyor | K |
| 7 | Eller | Düğme, şalter, kadran, taşıma | Vana, sigorta, kapak, kablo, belge, iki elle iş | O |
| 8 | Ekip tepkisi ve arıza sesleri | Houston önce konuşuyor | Ekip fark edip bildirmiyor; her arızanın sesi yok | O |
| 9 | Sağlık, 3. aşama | Uyku, egzersiz, radyasyon | Beslenme, su, kilo, göz kontrolü, dönüşte toparlanma | O |
| 10 | Sesle konuşma | Whisper, üç dilde yanıt | Yanıt 4-5 sn; kısa Danca cümle yanlış; Türkçe ve gerçek insan sesi denenmedi; "daha basit anlat" çalışmıyor | O |
| 11 | Dil | Menü, kokpit, sefer, üs, Codex, ekip | Kariyer, görevler, mektuplar, filmler, istasyon, radyo, arşiv, Dünya'ya dönüş: yaklaşık 1.000 satır. Danca ve Türkçeyi anadili olan biri okumadı | B |
| 12 | Ses | Kokpitte yedi makine uzamsal | Üs, istasyon, gezici ve elbise düz ses; Mars sesi yok; kulakla karışım hiç yapılmadı | O |
| 13 | Codex | 70 sayfa | Ekip, sağlık ve yeni arızalar için sayfa eksikleri; Mars'a bağlı üç paragraf bekliyor | K |
| 14 | OPS-01 | Aşama 1 ve 2 | Radar konsolu ve telsiz rafı yalnız dekor; aşama 3 ve 4 yok | B |
| 15 | Zaman | Üç gezegen saati, takvim, gece | Vardiya, günlük plan, dinlenme dışında zaman denetimi, Mars gecikmesi | O |
| 16 | Ay gecesi | Güç güneşi izliyor | Üs dışında zemin görüntüde fazla karanlık | K |
| 17 | Malzeme ve ışık | Seyir odası, OPS-01 pişmiş ışıklı | Üs binaları ve istasyon | O |
| 18 | ITV-01 içi | Üç odanın Blender taslağı | Oyunda yok: ışık, malzeme, süzülme, dört oda daha | B |
| 19 | ITV-01 | Yapım, yakıt, denemeler | Kalkış ve yolculuk | B |
| 20 | Mars Odyssey | 210 gün yazılı, yol hesaplı | Hiçbir gün oynanmıyor | D |
| 21 | Kenetlenme ve alçalma | Konum ve hız hesaplı | Kenetlenmede araç dönmüyor; yörüngeden 900 m'ye iniş hazır profil | O |
| 22 | Demo v24 hız ölçümü | Dört sahne | Menü, üs, seyir odası, istasyon. Yörüngede en düşük %1 53,6'dan 47,0'a indi, nedeni bilinmiyor | K |

## 2. Hiç başlanmamış
| # | İş | Boy |
|---|---|---|
| 23 | Mars: zemin, gökyüzü, giriş, iniş, üs | D |
| 24 | Elbise ve gezici: batarya, soğutma, karbondioksit, geri dönüş sınırı | O |
| 25 | Üs için günlük plan | O |
| 26 | Serbest rota planlayıcı | O |
| 27 | Komuta modülü içi (kalkış ve yolculuk hâlâ iniş aracının kokpitinde) | B |
| 28 | Kurtarma görevi ve güneş tutulması | B |
| 29 | İkinci iniş bölgesi | B |
| 30 | 1957 Zarya-1 bölümü (yalnız kısa geri dönüş var) | B |
| 31 | Meridian'da oksijen deposu ve yük uçuşu, yörünge tersanesi (Ares Gate) | B |
| 32 | Tuş atama, yazı boyu, renk körlüğü denetimi. Steam için gerekli | O |
| 33 | Shipping derlemesi. Bütün demolar Development | O |
| 48 | Sıçrayan keşif araçları (Ay). Sahibinin kararı, 23 Aralık: ileride; oyunda COMING SOON görünür. Plan: `Documentation/HOPPER_SCOUTS.md` | B |
| 34 | AMD FSR: UE 5.8 desteği ve lisansı, sonra ölçüm | K |

## 3. Yapıldı ama denenmedi
| # | İş |
|---|---|
| 35 | Gerçek DualSense ya da Xbox kumandası |
| 36 | Kulaklıkla ses, gerçek mikrofonla konuşma |
| 37 | Bir insanın baştan sona oynaması: Guided, Standard, Advanced |
| 38 | 1969 iniş ayağı izi, OPS-01'in sekiz görevinin tamamı |
| 39 | Üssün uzun testi (us1) donduruldu; sürdürülebilir |
| 40 | Paketli sürümde eski kayıtlar, üç dilin tamamı, 1080p üstü ekranlar |

## 4. Sahibinin kararını bekleyenler
| # | Karar |
|---|---|
| 41 | GitHub'a gönderme ve ana dala birleştirme. Son gönderimden beri 67'den fazla kayıt var |
| 42 | Geliştirme defteri ve site: 67 kaydın hiçbiri işlenmedi |
| 43 | Yaklaşık 700 MB oyun varlığı herkese açık depoya konsun mu |
| 44 | Radyo istasyonları için yazılı izinler |
| 45 | Steam hesabı, ücret, kapak görseli. Xbox geliştirme kiti |
| 46 | Yeni Gemini videoları ve fragman |
| 47 | Android dosya sunucusu anahtarı herkese açık depoda (oyun kullanmıyor) |

## 5. Önerilen sıra
1. 41: yedek ve gönderim izni. 22: eksik ölçüm ve yörünge farkı.
2. 1, 3, 5, 6: seçilen ekip ve arızalar gerçekten birbirine bağlansın.
3. 18: geminin ilk üç odası oyuna girsin.
4. 24, 25: elbise, gezici ve günlük plan.
5. 19, 20: kalkış ve ilk on gün.
6. 11, 32, 33: dil, tuş atama, Shipping.
7. 23: Mars.

## 6. Taramada düzeltilen belge kayıtları
- `AETHER9_ALYX_AUDIT.md`: eller "çalışırken görülmedi" yazıyordu, artık pakette denendi.
- `REALISM_REGISTER.md`: Kolay düzey, dönüş sapması ve Bara B yardımı "denenecek" yazıyordu, 23 Aralık'ta oyunda denendi.
- `AETHER9_MASTER_COMPLETION_REGISTER.md` 22-23 Aralık öncesini anlatıyor; güncel liste bu dosyadır.
