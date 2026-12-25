# Aether9 asset hafızası (sahibin kararı, 2026-12-25 15:08: "birebir uygula")

## Değişmez kurallar
- Dönem: 1960'ların sonu, 1970'lerin başı; Apollo / Kennedy Uzay Merkezi gerçekliği.
- Görüntü: fotogerçekçi, 35 mm film dokusu, nemli Florida havası, yıpranmış ve yağlı beton, perçinli çelik, soyulmuş sarı-siyah çizgiler, analog gösterge ve şalter.
- Yasak: modern teknoloji, LED ekran, dokunmatik panel, modern araç, bilim kurgu ve cyberpunk.
- Her aracın dışı yetmez: direksiyon, gösterge paneli, koltuklar, vites ve kumanda kolları, sürücü gözünden iç mekân tam olur.
- Yeni asset grubu: fotogerçekçi görseller, `prompts.txt` ve hepsini içeren `.zip`; promptlar İngilizce ve eksiksiz.
- Aşağıdaki 14 paket yeniden üretilmez; yalnızca eksik parça ya da sonraki aşama yapılır.
- Türkçe mesaja Türkçe, İngilizce mesaja İngilizce yanıt.
- Eskiden beri geçerli: gerçek kurum amblemi ve bayrak oyuna girmez, yerine Aether9 işaretleri gelir (resimlerde olsalar da).

## Paketler
1. apollo_a7l_assets (5) 2. pressurized_habitat_assets (10) 3. nasa_1969_launch_facility_assets (6) 4. nasa_1969_facility_props_pack (14)
5. aether9_exterior_environment_pack (14) 6. aether9_road_bicycle_atmosphere_pack (4 + video) 7. Güneşli yaz günü (4) 8. aether9_earth_base_bonus_pack (6)
9. aether9_van_interior_and_housing_pack (6) 10. aether9_fuel_truck_and_crane_pack (6) 11. aether9_crawler_transporter_pack (4)
12. aether9_living_world_pack (6) 13. aether9_spacecraft_rovers_suitup_pack (8) 14. aether9_silo_hangars_pack (4)

## 12, 13 ve 14 oyunda nereye gider (hepsi AÇIK, henüz modellenmedi)
| Resim | Yer |
|---|---|
| 12/01 altı kişi | Üssün insanları: görev kontrol, rampa, Kapı 3, basın yeri |
| 12/02 hayvanlar | Lagün ve çimenlik; martı zaten var, ak balıkçıl ve timsah yeni |
| 12/03 ev içi | Lojman sokağında girilebilen ilk ev |
| 12/04 küçük eşyalar | Brifing odası, bakım hangarı; hepsi ele alınır |
| 12/05 buhar, ikaz lambası, su birikintisi | Rampa ve yağmurlu kalkış |
| 12/06 gece rampası | Gece kalkışının ışık düzeni |
| 13/01 ay arabası, 13/04 bilim kiti | Ay yüzeyi görevleri; önce var olan modellerle karşılaştırılır |
| 13/02, 13/03 Mars aracı | Mars yüzeyi; 2029 bölümünün aracıdır, 1960'lar ekran yasağı ona uygulanmaz |
| 13/05, 13/06 roket ve kapsül | Var olan modeller için karşılaştırma resmi |
| 13/07 giyinme odası | Koridordaki dolabın yanındaki oda |
| 13/08 kontrol listesi, plaka, gösterge | Kokpit ve üs dokuları; okunur yazı bizden |
| 14/01 montaj binası | Montaj binasının içi, paletli taşıyıcının çıkış yeri |
| 14/02 yeraltı deposu | Tünelin arka ucu |
| 14/03 bakım hangarı | Minibüs, vinç ve kamyonetlerin garajı |
| 14/04 gömülü silo | Yeni dış mahalle, yakıt sahasının ötesi |

## Araç sesi (sahibin isteği, 14:56: "gerçek mekanik motor sesi")
`Tools/a9_motor_ses.c` ve `.py`: üç motor silindir silindir hesaplanır; 24 döngü, marş, duruş, yol sesi. Kayıt değil hesaptır. Oyunda dinlenmedi, derlenmedi.
Gerçek kayıt adayı: freesound.org craigsmith 487161 (CC0, eski büyük kamyon, 1:37); çalışma ortamı o siteye erişemiyor.

## 15. aether9_modular_roads_yellow_markings_pack (6 resim, 2026-12-25 15:18)
| Resim | Oyunda |
|---|---|
| 01 tek sarı çizgi, 03 sürekli çizgi ve bariyer | Asfalt ve boya dokusu bu ikisinden (`Tools/a9_dv_yol_rek.py`); ana yolun çizgileri, çelik bariyer |
| 02 çift sarı çizgi | Kingfisher Caddesi |
| 04 kesik çizgi | Hava alanı yolu (3,05 m çizgi, 9,15 m boşluk); lagün üstündeki uzun yol AÇIK |
| 05 sarı kenar çizgisi, orta refüjlü yol | AÇIK: üssün dışına çıkan uzun yol |
| 06 kavşak | Kingfisher kavşağı: STOP, dur çizgisi, yaya geçidi, ok, hız yazısı, boyalı bordür, ızgara, taralı alan |

## 16. aether9_weathering_damage_pack (4 resim, 2026-12-25 15:26)
| Resim | Oyunda |
|---|---|
| 01 çukur, kırık bordür | Altı çukur, yalnız ağır araç yollarında (`Pothole`: tekerlek girince sarsıntı, yavaşlama, ses); park girişinde kırık bordür köşesi ve demiri |
| 02 paslı çelik, yanık ızgara | AÇIK: bakım hangarı ve rampa ızgarası |
| 03 hurdalık | `Tools/a9_dv_hurda.py`: şantiyenin ve lojmanın arkasında; levhalardaki kurum adı Cape Halcyon oldu |
| 04 zemin ve duvar kiri | Hurdalığın döşemesi; duvardaki pas akıntısı ve yosun AÇIK |

## 17. aether9_nasa_bicycle_fpp_pack (4 resim, 2026-12-25 15:32, sahibin isteği: "bu görevi başa al")
Bisiklet: `Tools/a9_dv_bisiklet.py` (model), `A9BikeSim.h` (fizik), `A9ExpeditionBike.cpp` (oyun), `Tools/a9_bisiklet_ses.py` (sesler), `Tools/a9_bisiklet_test.cpp` (sınama). Kadroda kurum adı yerine CAPE HALCYON yazar; seleye marka konmadı.
Hazır Fab sistemleri incelendi, kullanılmadı: çoğu üçüncü şahıs animasyonu üzerine kurulu, biz birinci şahıs his ve kendi yol yüzeyimizi istiyoruz.

## 18. Göl ve sahil resimleri (10 resim, 2026-12-25 15:44 ve 15:49)
Sahibin sözü: "göl çok önemli benim için bisiklet ile gidip oturmak istiyorum orada. Radyo dinleyerek, kitap okumak isterim gölde." ve "göl yaşasın istedim".
Göl: `Tools/a9_dv_gol.py` (arazi, su, iskele, bitki), `A9ExpeditionLake.cpp` (oturma, radyo, kitap, kefal), `Tools/a9_dv_gol_ses.py` (sesler). Üs caddesinin güney ucunda.
Sahile ayrılanlar (deniz işi, gölde kullanılmaz): sargassum, deniz kabukları, çıplak ayak izleri, kum tepesi çiti, şezlong. Resimlerdeki kurum amblemli bina kullanılmadı.

### Hangar kararı (2026-12-25 15:58, sahibin sorusu: "o devasa hangarı o ölçülerde ve o araç zenginliği ile yapmak mümkün mü?")
Cevap: evet, gerçek ölçüde; üçü aynı anda bellekte durmaz (kapı, tünel, asansör arasında yüklenir). Sıra (16:02, sahibi en çok Silo-4ü sevdi): 1 Silo-4 (yeraltı; örtülü Ay modülü ve komuta modülü, bisikletle geçilen raylı koridor, pişmiş ışık), 2 bakım hangarı (vinç, minibüs sürülür), 3 montaj binası (roket, köprü vinci). Akıcılık: ölçülecek (Needs Measurement).
Yol (16:17): üs -> raylı tünel -> Silo-4 -> yan kapı ve yük asansörü -> bakım hangarı -> sürgülü kapı -> üs. Yükleme tünelde ve asansörde olur.

## 19. aether9_space_museum_assets (4 resim, 2026-12-25 16:19)
Uzay müzesi: mimari (terrazzo, kalıplı beton, ceviz, pirinç), araçlar (Mercury, Gemini, F-1, Apollo CM ve LM, iki giysi), vitrin ve mobilya, tabela ve poster.
Karar: müze oyuncunun geçmişiyle dolar. Boş kaideler görevler tamamlandıkça dolar; levhalar uçuş günlüğündeki gerçek kayıtları yazar (tarih, iniş hızı, kalan yakıt, getirilen taşlar). Gerçek tarihin parçaları (Mercury, Gemini, Apollo) ayrı kanatta ve gerçek tarihleriyle durur; oyunun kurgusuyla karıştırılmaz.
"EXPLORATION" posterindeki uzay mekiği 1981'de uçtu: 1969 bölümünde asılmaz. Kurum amblemleri kullanılmaz. Sıra: göl, Silo-4, bakım hangarı, sonra müze.

## 20. Göl suyu resimleri ve ikinci göl (2 resim, 2026-12-25 16:38)
İstek: "Üs'den uzakta büyük deniz gibi büyüklükte devasa bir göl daha... adını sen seç Historical accurate olsun."
Ad: ULUMAY LAGOON. Banana River'ın eski haritalardaki adı (Indian River Lagoon maddesi, "Original place names on the map"; indianriverlagoonnews.org "Banana River").
Gerçek değerler: hafif tuzlu, ortalama derinlik 1,2 m, genişlik 0,8-8 km, gelgitten çok rüzgârla hareket eder (sjrwmd.com). Üs kurgusal olduğu için lagün de kurgusal kıyıda, gerçek adı ve özellikleriyle durur.
11_su_pbr: sol üst kum dalgaları ve kehribar su, sağ üst rüzgârlı yüzey, sol alt yosun ve köpük, sağ alt ışık ağları. İki gölün de dip ve kıyı malzemesi. Sıra: önce küçük göle eklenir.

## 21. Orman yolu (4 resim, 2026-12-25 16:44)
Sahibin sözü: "İnsanlar bu escapism, meditasyon tarzı şeyleri seviyor, bu bisiklet ile yolculukları gerçek gibi yapmanı istiyorum, her anlamda ses, toprak effekti, rüzgar, güneş, kuşlar etc."
Karar: 3 km asfalt + 1 km toprak, sonu Ulumay Lagünü; bisikletle yaklaşık 11 dakika (21 km/s). Müzik yok. Rüzgâr sesi hıza bağlı; lastik sesi zemine bağlı; kuşlar yönlü ve ürkek; çam ile palmiye ayrı ses; toprakta iz kolay, ortadaki ot yavaş; kuru yerde toz, birikintide su sesi; direkler eşit aralıklı; son virajda manzara açılır.
Sincap (05_sincap, 16:49; beş poz: dört ayak, dikilme, koşu, tırmanma, palamut): orman yolunda ve gölde yaşar. Uzaktayken kemirir, yaklaşınca dikilir, sonra koşup ağaca çıkar ve gövdenin arkasına geçer; bankta uzun süre kıpırdamadan oturana kendiliğinden yaklaşır.

## 22. Kadro (25 Aralık 17:03, 3 pafta, 12 kişi)
`Paketler_2412/kadro/prompts.txt`. Mühendis, güvenlikçi (güney kapısı), müze rehberi, biletçi, hademe, temizlikçi, teknisyen ve şefi (Silo-4, hangar), yol işçisi, hatçı, korucu (göl ve orman yolu), süpürgeci. Herkesin gün programı ve bilinen bir yeri olur; önce iki kişiyle denenir. Armalar kurgusal Cape Halcyon armasıdır.

## 23. Tarihi görevler (18 resim, 2026-12-26 01:00) `Paketler_2512/tarihi_gorevler`
T01 Soyuz kaplaması ve M01/M02 bozkırları Soyuz kabininde. T02-T08, M03-M05 ve R01-R05 Apollo 1, Challenger ve Columbia görevlerini bekler. Manzaralar 1493x640: yalnız küçük pencere ve uzak ufuk. R resimlerinin ölçüsü ve düğme yeri gerçek değildir, yalnız örnektir.

## 24. Kumaşlar (8 resim, 2026-12-26 01:09) `Paketler_2512/kumas`
K01, K02, K04, K05 çalışanların kıyafetinde iplik kabartısı (`Tools/a9_kms_kur.py`). AÇIK: K03 bekçi, K06 bot, K07 iş eldiveni, K08 uzay eldiveni parmakları.

## 25. Hareket kayıtları (2026-12-26 01:17)
Anderson Rohr 03 "Talking and Interacting", 07 "Everyday Actions 2": ticari kullanım serbest, tek başına dağıtılmaz; depoya konmaz. Oyunda: etrafa bakış, ayakta ve oturarak sohbet. AÇIK: kitap okuma, araç sürme, uyanma, yatma, kahvaltı.

## Ses kararı (2026-12-26 01:17)
Thomas Marlow'un sesi 1 numaradır (sahibin seçimi).
