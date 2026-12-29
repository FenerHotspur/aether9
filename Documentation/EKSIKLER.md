# Eksikler: harita ve oynanış (sahip, 29 Aralık 2026 00:06: "tüm eksiklerimizi bul, tespit et")

Ölçü: Half-Life: Alyx. Oyuncunun neyi en çok hissedeceğine göre sıralı. Kaynak: v45 paketi, son sınamalar, kod, `Tools/a9_bosluk.py`. Kapanan satır silinmez, durumu yazılır.

## Oynanış
| # | Eksik | Kanıt | Durum |
|---|---|---|---|
| O1 | İlk görev paketlenmiş oyunda baştan sona hiç oynanmadı; ikinci yarı (balon, helikopter, koni, BAY 3) tek koşuda hiç birleşmedi | YIRMIYEDI_IS 8, 10-12, 14 | ikinci yarı tek koşuda bitti (ik1, 29 Aralık 00:35: balon, helikopter, koni, BAY 3); baştan sona koşu sırada |
| O2 | Oyun sırasında eşzamanlı yükleme ve donma: 10 saniyede 14'e kadar geç yükleme, bir kez 1,1 sn donma | v45, ppk1 | adıyla yazan kayıt eklendi, ölçülecek |
| O3 | Haritada insan yok: hiçbir iş arkadaşı bedeniyle görünmüyor | bütün kareler | Connie ve Eddie sahibin onayını bekler |
| O4 | Teslimden sonra oyun durur: uyanış, telefon, montaj salonu ve laboratuvar yok | iş 13 | açık |
| O5 | Yazılmış ama oyunda hiç denenmemiş mekanikler: tulumba, bostan, tavuklar, işbaşı kartı, eldiven, zil, elde tutulan eşya, yüzme derinliği, zemin etkisi | ESYA_MEKANIKLERI, HAREKET_KITABI | tek tek sınanacak |
| O6 | Motosikletin sürülebildiği oyunda kanıtlanmadı | mt1 (29 Aralık 00:24) | sürüldü, frenledi, indi: geçti |
| O7 | Frenler (ısınma, gecikme) ve vincin titreşimi oyunda ölçülmedi | fr1 koşmadı; tc1'de kumanda takılı sayılmadı | sıradaki iş |
| O8 | Görevin ortasında bırakıp gitme (açık dünya kuralı) sınanmadı | ad1 (29 Aralık 00:29) | geçti: oyuncu 850 m uzağa gitti, iş olduğu yerde bekledi. Kusur: el freni çekilmemiş çekici 100 saniyede 1,6 m kaydı |
| O9 | Kolay düzeyde vincin salınımına yardım | OYUN_KITABI | yazılmış (`A9Crane.cpp` Tick, bomun ucu yükü izler); etkisi oyunda ayrıca ölçülecek |
| O10 | Öteki araçların farı, stopu, sinyali | iş 22 | geçen araçlara far ve stop yazıldı (29 Aralık 04:52), ge1 ile denenecek; sinyal ve park eden arabalar açık |

## Harita
| # | Eksik | Kanıt | Durum |
|---|---|---|---|
| H1 | **34,2 km yolun 31,0 km'sinde 120 m içinde hiçbir bina ya da iş yok.** Güney mahallesinin bütün sokakları evsiz | a9_bosluk.py | kusur değil: sahip boşluğu seviyor (29 Aralık 00:28); yalnız gerekli binalar gelir |
| H2 | İlk görevin yolunda (A1A kuzey) 910 m'lik boşluk | a9_bosluk.py | KAPALI: sahip 29 Aralık 00:28, boş yol kusur değildir |
| H3 | BAY 3: düz ve fazla parlak ışık, boş duvar; ibreli ölçü aletinin yüzü görünmüyor | ba1 (28 Aralık 23:32) | ölçü aleti: yüzü ters pişmişti, bakış noktaları düzeltildi, yeniden pişiyor. Işığa karşıtlık verildi, sınanacak. İlk teşhis (zemin lekeleri ve duvar çizimleri ters) yanlıştı: ters görünenler ince parçaların altıydı |
| H4 | Yol çizgisi yer yer siliniyor, desen yürüdükçe kayıyordu | cz1 | düzeltildi, v45'te |
| H5 | Benzinci, tamirhane, motel, çarşı taslak | iş 20 | açık |
| H6 | Uzaktaki binaların hafif kopyası (HLOD) yok | HIZ_KITABI | açık |
| H7 | Gece kasabası, yağmurda ıslak zemin, sirende kasabalı | iş 18, 24 | açık |

## Sıra
O2, O5-O8 (sınama) ve H3 birlikte koşar. Sonra O1. Sonra H2: görev yolunun boş 910 metresi. Sonra O4. H1 kasabanın kendi işidir; bir bina bitmeden öteki başlamaz.

## İstendi ya da eskiden vardı, yeni haritada yok (29 Aralık 00:13, sahip: "her şeyi ben mi sana hatırlatmak zorundayım?")
Bu bölüm sahibin isteklerinin, paketlerinin (`PAKET_LISTESI.csv`) ve eski dünyanın kodunun yeni harita koduyla karşılaştırılmasından çıktı. Yeni istek geldiğinde aynı gün buraya yazılır. Her binadan ve görevden önce okunur.

| Ne | Eski dünyada | Yeni haritada | Durum |
|---|---|---|---|
| Postacı | yok | yalnız posta kutuları | izi var, bedeni yok: çalışan kutu, bayrak, mektuplar yazıldı (A9Mailbox), denenecek. Oyuncunun evindeki kutu daha değişmedi. açık. Sahip 29 Aralık 00:46: **iki postacı, biri genç biri yaşlı** (`Florida/Posta/sahip/03, 04`); bedenleri Eddie onaylanınca. Yaşlı kasabayı yürür, genç kırı araçla dolaşır; kutunun bayrağını oyuncu kaldırır, postacı indirir |
| Gazeteci çocuk | yok (gazete var) | gazete okunuyor, getiren yok | gazetenin kendisi yazıldı (A9Rounds: sabah sundurmaya düşer, 14-16 Temmuz sayıları), denenmedi. Bedeni sonra |
| İsmænd (dondurma arabası) | sürülüyor, çanı çalıyor, satış penceresi var | üç araç, turları, levha, altı dondurma yazıldı | YAZILDI, oyunda denenmedi (`A9IceCream.cpp`, is1). Sahil 10.30-17.30, okul 11-18, liman 13-20; kapalı havada satış yok; güneşte erir. Şoför insanlar onaylanınca |
| Otobüs ve durağı | sürülüyor | yok | açık: tek hat, ev, okul, liman, üs |
| Traktör ve römork | sürülüyor | yok | açık; Earl'ün tarlasına |
| Polis arabası, minibüs, sedan, steyşın | var | geçen araç olarak kısmen | açık: park eden, evinden işine giden |
| Yağmur ve kar | var | gök yalnız bulutlanıyor | açık: Florida yaz sağanağı, ıslak zemin |
| Balık tutma, iskele | var | yok | açık |
| Huey (deniz kurtarma) | uçuluyor | yalnız vinç helikopteri | açık |
| Hangar, SILO-4, yemekhane, görev kontrol | var | yok | iş 21 |
| Demiryolu, istasyon, havaalanı | kısmen | yok | iş 23 |
| İtfaiye, ambulans | araç resimleri var | yok | itfaiyenin resmi geldi (29 Aralık 00:50); karakoldan sonra |
| Evi Alia'nın aletleri ve düğmeleri çok jenerik (sahip, 29 Aralık 00:54) | BAY 3 arabası, ölçü aleti, kutu, damga masası | basit kutular | 9 istem yazıldı (EVI_ALET_ISTEMLERI.txt); resimler gelince yeniden modellenir |
| Vejlesø ve Holte Havn birebir, 1960'lardaki hâliyle (sahip, 29 Aralık 01:03, 01:21) | yok | yok | İPTAL (sahip, 29 Aralık 01:27): "Oyunun gerçekçilik hedefini bozmayalım" |
| MAY yakıt şirketi: garajlar, tankerler, gerçek teslimat | var | yok | açık; MAY için söz sahibindir |
| Halcyon Park, çeşme, kafe, sinema | park ve kabuklar | yalnız yollar | bekler: sahip boşluğu seviyor (29 Aralık 00:28), yalnız gerekli binalar |
| Kasabalılar: Morty, Ömeriye, Sunny, Calvin, Noel Baba, kaslı adam | yazıldı | yok | iş 17; önce Connie ve Eddie |
| Uzakta denize inen kapsül, gökten geçen uçaklar, uzak kalkış | bir kısmı | yok | açık |
| Okul | yalnız kabuk | yok | sıradaki binalardan: ölçülmüş yol verisindeki "Okul" caddesi; mahallenin ortasında, ana yoldan içeride. 1969'da orada olduğu DOĞRULANMADI |
| Karakol | yok | yok | sıradaki binalardan: ana yolda, itfaiyenin yanında (`SEHIR_PLANI.md`) |
| Liman | yok | rıhtım, vinç, işçi kulübesi | var; eksikleri tamamlanacak |
| SILO-4'ün yeni haritadaki yeri | eski üste | yok | açık: rampanın yanında, tel örgü içinde. KURGU yer: gerçek silolar LC-31/32 28,4525 K, haritanın yaklaşık 6 km kuzeyinde (dtic.mil ADA526603) |
| Su kulesi | yok | yok | açık (Ada'nın önerisi): yön bulmak için uzaktan görünen işaret |
| Görünmez duvarlar | vardı | `a9.Duvar` ile taranır | sürekli kural: her yeni binada denenir (sahip, 29 Aralık 00:28) |
| Resimler (sahip 29 Aralık 00:30: "eksik tüm assetleri yaz bana") | bir kısmı | eksik | 23 resim istendi, istemleri `EKSIK_RESIMLER.txt`; eldeki polis arabası resimleri 1970'lerin ortasındandır, 1969'a uymaz |
| Sevdiği araçlar (sahip 29 Aralık 00:40: "fırsat buldukça mükemmelleştir") | var | var | sürekli iş: her boşlukta bir araç, bir parça |
| Evin önündeki kamyonet (sahip 29 Aralık 00:38: "en son ürettiğimiz truck neden orada değil") | yeni model var | eski model duruyordu | düzeltildi, oyunda görülecek (`a9_mp_ev.py`; `a9_fl_kur.py` de artık yenisini koyar) |
| İstenen resimler: dondurma 3, okul 4, karakol 4, SILO-4 3, posta 4, durak 1, su kulesi 1, liman 2, itfaiye 1 | yok | geldi, 29 Aralık 00:34-00:50 | dondurma kullanıldı; ötekiler sırasını bekler. Posta kutuları da geldi (00:55): 23 resmin hepsi tamam |
| Her eşya Evi'nin aletleri seviyesinde (sahip, 29 Aralık 01:29: "bazı telefonlar görüyorum oyunda sürükle bırak Asset gibi hepsini düzelt. Tüm Assetleri") | yok | telefonlar kutudan yapılmış, tuşsuz | sürekli kural. Sıra: telefonlar (6 yerde), sonra oda oda: Earl, BAY 3, garaj, siren odası, lokanta, oyuncunun evi. Liste `ESYA_STANDARDI.md` |
| Eksik resim listesi (sahip, 29 Aralık 01:31) | yok | 11 resim istendi | 11 resmin hepsi geldi (`AgirKurtarma/kucuk_sahip`, `kapi_sahip`, `baglama_sahip`, `baglanti_sahip`, `motor_sahip`, `yol_arizasi_sahip`). Modellenen: 6, 8. İstemler `EKSIK_RESIMLER_2.txt` |
| Oyunun ilk sahnesi gazeteci çocuk (sahip, 29 Aralık 01:46: "Bisiklette başlasın, oyun, gazete dağıtalım, sonra motor ile limana gidelim Ed.. ile?") | gazete, bisiklet, motosiklet var | Earl uyanarak başlıyor, bisikletle gidiyor | kabul edildi, BAY 3 denemesinden sonra yapılır; tasarım `AGIR_KURTARMA.md` son bölüm |
| Oyunda normal bir insan yok (sahip, 29 Aralık 01:57: "Oyunda hiç normal bir insan, NPC göstermedin") | kapsül ekibi, Connie denemesi | hiç yok | Eddie öne alındı: gazeteci çocuktan önce, çekicinin yanında; ilk hâli kötü de olsa oyundan gösterilir |
| İnsan görüntüsü çözülecek (sahip, 29 Aralık 02:00: "UE 5 store fab da derin araştırmalar yap bu NPC görüntüsünü çözmemiz lazım ... insanlar Doom 0 gibi") | MetaHuman 5.8 ve verisi diskte, Python hattı `D:\Oyunlarim\Aether9_MetaHuman` | oyundaki insanlar küçük dokulu tek parça | araştırma yapıldı: `Documentation/INSAN_KITABI.md`. Eddie (A9_64) MetaHuman üzerinden yapılıyor |
| Karakter ve hareket raporu (sahip, 29 Aralık 02:20: "OKU BUNU") | bakış, nefes, iki kemikli kol ve ayak vardı | rapor okunmamıştı | 15 sayfa okundu, `Documentation/INSAN_KITABI.md` tablosu; Eddie ile uygulanıyor |
| Yaşam destek takımı resimleri (sahip, 29 Aralık 02:22): sırt çantası, acil oksijen, CO2 kabı | eski modeller var, karşılaştırılmadı | geldi, `Kaynak_Varliklar/Uzay/YasamDestek_sahip` | sırasını bekler: Dünya'daki giyinme odası. Ay'a dokunulmaz |
| Miğfer, basınçlı eldiven, bilek listesi ve kronometre resimleri (sahip, 29 Aralık 02:25) | eski modeller var, karşılaştırılmadı | geldi, `Kaynak_Varliklar/Uzay/YasamDestek_sahip` | sırasını bekler: Dünya'daki giyinme odası. Ay'a dokunulmaz |
| Ay çizmesi, telsiz başlığı, göğüs kumandası resimleri (sahip, 29 Aralık 02:29) | eski modeller var, karşılaştırılmadı | geldi, `Kaynak_Varliklar/Uzay/YasamDestek_sahip` | sırasını bekler: Dünya'daki giyinme odası. Ay'a dokunulmaz |
| 70 mm fotoğraf makinesi, film kaseti, 16 mm kamera resimleri (sahip, 29 Aralık 02:35) | eski modeller var, karşılaştırılmadı | geldi, `Kaynak_Varliklar/Uzay/Kamera_sahip` | sırasını bekler: eğitimde gerçekten fotoğraf çekilir. Ay'a dokunulmaz |
| Commodore 64 tarzı küçük oyun (sahip, 29 Aralık 02:36-02:38: "bunu oyunun çok çok ileri bir zamanında yaparız") | yok | fikir | en son; öneri: oyunun içindeki bir bilgisayarda çalışan iniş oyunu |
| Direk, taş kutusu, numune torbası resimleri (sahip, 29 Aralık 02:43) | eski modeller var, karşılaştırılmadı | geldi, `Kaynak_Varliklar/Uzay/Ay_Aletleri_sahip` | sırasını bekler: Dünya'daki eğitim. Ay'a dokunulmaz |
| Mavi Tuna valsi, C64 sesiyle (sahip, 29 Aralık 02:43: "C64 Elite oyunu müziğini remake yapabilir misin?") | yok | ilk hâli yazıldı, sahip 02:54: "bayıldım"; oyunda değil | Yer: üssün bilgisayar odası, gece; "DANUBE" yazılı delikli kart destesi okuyucuya konunca makine çalar. 1969: C64 değil, büyük bilgisayar hoparlörü. Strauss 1867, serbest; kendi düzenlememiz. Elite'in açılış müziği yapılmaz (telifli) |
| Eddie sürekli gelişir (sahip, 29 Aralık 02:57: "fırsat buldukça geliştir, daha çok yolu var onun") | ilk hâli oyunda | sürüyor | yüz, saç, el, tulum yakası, yürüyüş, nefes, konuşma; her biri oyunda görülerek |
| Radyolar ve kalan kutu eşyalar (sahip, 29 Aralık 03:18: "hâlâ sürükle bırak assetler görüyorum, radyolar falan, sana çok fazla fotorealistik eşya verdim") | basit kutular | yapılıyor | önce onun resimleri aranır; oyuncunun evi, Earl, garaj, siren odası, bisiklet; sonra oda oda |
| Bisiklette eller yamuk (sahip, 29 Aralık 03:32) | eller elcikte yan duruyor, bilek kırık | yapılıyor | elcik ekseni ile avuç hizalanır, oyunda yakından görülür |
| Görüntü teknolojisi raporu (sahip, 29 Aralık 03:41: "ilginç bir şey buldum, okusana") | yoktu | okundu, `HIZ_KITABI.md` son bölüm | denenecek: kabartmalı yüzey, temas gölgesi, kumda iz; laptopta ölçülmeden oyuna girmez |
| Kabartmalı yüzey, ince temas gölgesi, kumda gerçek iz (sahip, 29 Aralık 03:49: "bunu yap, görmek isterim, BAY 3 ve SILO 4'de") | yok | yapılıyor | önce BAY 3, sonra eski üsteki SILO-4 (yedekli, ayarla kapanır); önce/sonra aynı kameradan, hız laptopta ölçülür |
| MetaHuman ve hareket araştırması (sahip, 29 Aralık 03:52: "bunu da oku") | yoktu | okundu, `INSAN_KITABI.md` son bölüm | sıradaki insan işi: Eddie'nin sesten konuşan yüzü, canlı göz |
| Epic'in 500 hareketlik yürüyüş paketi (sahip, 29 Aralık 03:56: "indir") | F:\Aether9_Hareket içinde, 4,5 GB | İNDİRİLDİ 04:05; Eddie'ye yürüyüş, durma, dönme aktarılıyor | Game Animation Sample; C diskine konmaz, ayrı proje olarak durur, oyuna yalnız seçilen hareketler girer |
| Eski şehir deney alanı (sahip, 29 Aralık 04:26: "Orada radikal herşeyi yapabilirsin") | kural yazıldı | SÜRÜYOR: ilk deneme SILO-4'te derin beton (iş 130), sonra ıslak zeminde ayak izi ve toprakta lastik izi | yedek alınır; Ay ve Mars'a dokunulmaz |
| Kabartma ışığı bozmasın (sahip, 29 Aralık 04:16) | ışık haritası ayrı kattan (UV1) okunur | kodda doğrulandı, oyunda bakılacak | yalnız renk ve pürüz kayar |
| Ay deneyleri 063-065 (sahip, 29 Aralık 04:35): sismometre, lazer aynası, güneş rüzgârı folyosu | resimler `Uzay/Ay_Aletleri_sahip` içinde | SIRADA: Dünya eğitim odası ve kum sahası, her biri çalışır | Ay haritası ayrıca izin ister |
| UE5 Master Knowledge Database okundu (sahip, 29 Aralık 04:40) | `HIZ_KITABI.md` son bölüm | SIRADA: beş maddelik ölçüm listesi | uzaklık alanı, doku havuzu, PSO, AgX, videodan hareket |
| SILO-4 su birikintisinin kenarında parlak beyaz çizgi; varil, dolap ve ilk yardım aletleri fazla karanlık; derz içinde kumlanma | sl6 kareleri, 29 Aralık 04:40 | SIRADA: eski şehir test alanı | kabartma ışığa dokunmadı (50,97 / 50,79) |
| Sıradan videodan beden hareketi (sahip, 29 Aralık 04:42): Epic işaretsiz yakalama eklentisi | izin verildi | SIRADA: indir, RX 560X üstünde dene | kaynak: hakkı serbest 1960lar filmleri (tek tek kontrol) ve sahibin kendi çekimi; başkalarının YouTube videoları kullanılmaz |
| Ay güç ve haberleşme takımı 066-068 (sahip, 29 Aralık 05:06) | resimler `Uzay/Ay_Aletleri_sahip` içinde | SIRADA: 063-065 ile aynı kum sahası, tek zincir halinde çalışır | Ay haritası ayrıca izin ister |
| Komuta modülü içi 082-084 (sahip, 29 Aralık 05:10): koltuk, sekstant, su tabancası ve yemek torbası | resimler `Uzay/Komuta_Modulu_sahip` içinde | SIRADA: Dünya eğitim kabini | onaylı kokpitlere dokunulmaz; koltuğun yatış açısı kaynaktan |
| Kabartmalı yüzey (POM) yeni şehre giremez, eski şehirde yalnız SILO-4 (sahip, 29 Aralık 05:16: "katı kural koy") | SILO-4: deney sürüyor | BAY 3 kodundan ve dokusundan söküldü | KURAL: `a9_standart.py` 7. madde; laptopta 133. işle kalkar |

## YENİ ŞEHRİ BİTİR (sahip, 29 Aralık 2026 04:45: "Yeni şehri mükemmel hale getir, yarım kalan işlerin hepsini tespit et ve bitir. Half-life Alyx AAA ışık, mekanikler, gameplay istiyorum senden. Full otonom yetki sende.")
Yeni bina yok; önce başlanmış olanlar biter. Bir satır ancak oyundan alınan kareyle kapanır.

| Sıra | Yarım iş | Eksiği | Durum |
|---|---|---|---|
| 1 | Oyunun açılışı: gazeteci çocuk | eller doğal, 3 sundurma da vuruldu, Earl kapıya vuran gazeteyle uyanıyor: hepsi oyunda GÖRÜLDÜ (gz5). Oda gün doğumunda fazla pembeydi, azaltıldı | GEÇTİ (pembelik iş 136'da bakılacak) |
| 2 | Eddie | konuşma, ağız (ed6), saç telleri ve kirpik (ed7) GÖRÜLDÜ. Yaka altı kenarı tırtıklı | YAPILIYOR, bitti sözü sahibinin |
| 3 | BAY 3 | motor, ışık, duvarlar ve iki mavi çizim GÖRÜLDÜ (ba4) | GEÇTİ |
| 4 | Earl'ün evi ve çiftliği | yeni tulumba, kova, posta kutusu, su GÖRÜLDÜ (cva). Bostanda ıslak toprak sırtın içinde kalıyordu, düzeltildi | YAPILIYOR (iş 138) |
| 5 | İsmænd | satın alma, yeme, ısırık, tutan el ve bardak GÖRÜLDÜ (is6) | GEÇTİ |
| 6 | Garaj, siren odası, işçi kulübesi | Walt'ın garajı: dolap (çekmecesi açılıyor), tezgâh, mengene, V8, variller, kompresör, raf resimlerinden yapıldı ve GÖRÜLDÜ (hg2, hg3). Siren odası (od1) ve işçi kulübesi (hg3) iyi. Kalan: tezgâhtaki bezler parlak, yeniden pişiyor | GEÇTİ, bezler açık |
| 7 | Oyuncunun evi | yeni ışık, yeşil leke yok, ekmek kutusu GÖRÜLDÜ (ye7) | GEÇTİ |
| 8 | Bütün dünya: ince temas gölgesi, kumda ve toprakta iz | kumda ayak izi artık açıkça GÖRÜLDÜ (iz3); temas gölgesi 0,16 ms | GEÇTİ |
| 9 | İlk görev baştan sona, tek koşu, sonra paketli | gazeteciden ertesi sabaha TEK KOŞUDA sonuna kadar gitti (tam2, 08:34-09:00, 26 dakika, otomatik oyuncu). İki posta direği çekicileri oyalıyordu: artık devriliyorlar. Kalan: paketlenmiş oyunda aynı koşu | EDİTÖR YAPISINDA GEÇTİ, paket sırada |
| 10 | Teslimden sonra: uyanış, telefon, montaj salonu | vinç helikopteri, koni halkaya, atölye, kayıt defteri: adım adım sona kadar oyunda GÖRÜLDÜ (sn1, otomatik el). Montaj salonu yeni binadır, bekler | GEÇTİ, salon bekler |
| 11 | Araç farları, stop, sinyal; park eden arabalar | far, stop, sinyal gece GÖRÜLDÜ (ge2). Park eden arabalar iyi bir sedan modeli bekliyor | GEÇTİ, park edenler açık |
| 12 | Yağmur, ıslak yol, gece kasabası | yağmur, birikinti, deniz (yg3, dz1) ve gece ağaçları (iz3) GÖRÜLDÜ | GEÇTİ |
| 13 | Yoldaki 910 m boşluk, uzak bina kopyaları, benzinci taslağı | H2, H5, H6 | SIRADA |
| 14 | Donma ve bellek ölçümü, yeni paket | O2 | SIRADA |

## 29 Aralık 2026 sabahı, sahibin sözleri

| No | İstek | Kaynak | Durum |
|---|---|---|---|
| Z1 | Eddie'nin omuzları ve tulumu şekilsiz | sahip 10:17 | YAPILIYOR: kumaş bedenin üstüne gerçek kumaş gibi düşürülüyor |
| Z2 | BAY 3'ün ölçüm dolapları ve basınç panosu yalnız dekor: vana ibreyi kaldırmalı, kalem çizmeli; iki kahverengi kutu belirsiz | sahip 10:21 | OYUNDA GÖRÜLDÜ (iş 149, ba6, 14:30): on küçük saatin onu aydınlık, vana 1. hattı kaldırır, kalem çizer, kara pano düzeldi; paket turu kaldı |
| Z3 | Kenetlenme sondası, hunisi, tünel kilit halkası (085-087) | sahip 10:31 | BEKLİYOR: Dünya'daki eğitim odası; sonda huniye girer, üç tırnak yakalar, piston çeker, on iki mandal kapanır |
| Z4 | Kurtarma seti 088-090: bağımsız, 4K haritalı üç nesne | sahip 10:38 | YAPILIYOR: `Tools/uretim/a9_ur_08x.py` |
| Z5 | Apollo dönemi uzay kompleksi: bağımsız binalar ve ekipman, kimlik kartlı; Dünya'da üret, test et, paketle, yükle (Ay'a dokunmadan) | sahip 10:37, 10:39 | YAPILIYOR: dokuz binanın resmi geldi (10:49, 10:52), üç büyük makinenin resmi geldi (10:56), lojistik L01-L05 geldi (11:07); 17 resmin hepsi tamam (`FLORIDA_KOMPLEKS_PROMPTLARI.txt`) |
| Z6 | İkinci çekici, birinci kamyonun arkasında yolun kenarındaki elektrik direğine çarpıp kalıyor | sahip 11:01 | DÜZELTİLDİ (iş 141, dr1: ikinci çekici aynı yerden geçti, kamyonu çekti); baştan sona tur iş 142'de; gazeteciden ertesi sabaha kadar kesintisiz tur geçti (iş 148, tam2, 13:55-14:18, sınama şoförü, editör; gazete evlerine komutla gidildi); bisikletin gerçek tuşlarla sürülmesi ve paket turu kaldı: pim ilk denemede tuttu, BAY 3, rüzgâr, helikopter, Evi; hat ve dikenli tel yoldan çekildi; kapıya YOL BOŞ kuralı eklendi |
| Z7 | Kontrol merkezi konsolu, kulaklık ve anahtar kutusu, telemetri bağlantı panosu (CTRL 055-057) | sahip 11:08 | BEKLİYOR: 002 fırlatma kontrol binasının ilk odası; kablo doğru yuvaya takılınca telsiz hattı açılır |
| Z8 | Bant sürücü, delikli kart okuyucu, operatör sandalyesi (CTRL 058-060) | sahip 11:12 | BEKLİYOR: DANUBE bilgisayar odası; kart destesi okuyucuya konur, bant döner, makine Mavi Tuna'yı çalar |
| Z9 | Çizim masası, pafta dolabı, pafta tüpleri (ENG 061-063) | sahip 11:16 | BEKLİYOR: 007 laboratuvarın çizim odası; masa çarkla eğilir, cetvel telde kayar, çekmeceden çıkan pafta masaya serilip okunur |
| Z10 | Eddie arızalı kamyondan inip damına sıçrıyor, sürekli inip biniyor | sahip 11:16 | DÜZELTİLDİ ve oyunda görüldü (iş 142, dr2): çekilirken oturur, durunca yolda ayakta, dama çıkmaz |
| Z11 | Osiloskop arabası, güç kaynağı ve ölçü aleti, havya takımı (LAB 064-066) | sahip 11:24 | BEKLİYOR: 007 laboratuvarın elektronik ayar tezgâhı; güç düğmesi gerçek gerilimi verir, ölçü aletinin ibresi ve osiloskopun çizgisi ona göre oynar, havya ısınınca kopuk tel lehimlenir |
| Z12 | Stereo mikroskop, muayene tepsisi, azot tabancası (LAB 067-069) | sahip 11:27 | BEKLİYOR: 007 laboratuvarın temiz tezgâhı; pul cımbızla alınır, azotla tozu üflenir, mikroskopta netlik çarkıyla çatlak aranır, bozuk parça ayrılır |
| Z13 | Elektrik dağıtım panosu, yüksek gerilim şalt dolabı, taşınır transformatör (IND 001-003) | sahip 11:32 | BEKLİYOR: üretim binalarının elektrik odası; ana kol inince ibreler düşer, o hattaki lambalar ve makineler gerçekten durur, sigorta aşırı yükte atar |
| Z14 | Beton kaideli transformatör, pompa kulübesi, kablo sehpası (INFRA 065, 068, ARCH 061) | sahip 11:32 | BEKLİYOR: kompleksin teknik avlusu; transformatör EP01 panosunu besler, kulübedeki kırmızı vana su baskınını açar, sehpa kabloyu rampaya taşır |
| Z15 | Etkin görevin yeri: kâğıt harita ve her oynanan kişinin kendi cep defteri, 4K, fotoğraf gibi, "sıfır sırıtma payı" | sahip 11:35, 11:38 | OYUNDA GÖRÜLDÜ (iş 146 ve 147, 29 Aralık 12:49-13:06): yedi defter ve pilotun diz tahtası açılıp kapanır, yazı büyütüldü, kırmızı lamba gece yanar; kâğıt harita sekiz kattan açılır, on iki iğne gerçek model, kalem işaretler. Kalan: baştan sona görevde tuşla denemek (iş 148), Eddie'nin klipsi, Evi'nin kapak kalemi, soldaki yol krokisi, takılana ok (G). 09, 10, 11 (kapsül, Huey, dalgıç) denizden kurtarma görevini bekler: o görev daha oynanmıyor |
| Z16 | Temiz oda girişi (Batch64, LAB 070-072): giysi dolabı, üstünden geçilen sıra ve galoş kutusu, hava duşu paneli; tulum giyilir, galoş alınır, hava duşu zamanlayıcısıyla çalışır | sahip 12:22 | RESİM GELDİ, bekliyor: temiz oda binasının sırası gelince; kadranın sayıları yeniden basılacak |
| Z17 | Araçlarda küçük direksiyon hareketi kayboluyor: çubuk yüzde 17 istenince teker 0 derece kalıyor | sınama dr4, 29 Aralık 12:28 | SEBEBİ BULUNDU: kıpırtısız duran küçük çubuk (yüzde 24'ün altında, bir saniye) eskimiş çubuğun ortası sayılıp siliniyor. Sınama şoförünün eline titreme verildi. Gerçek elde de uzun, hafif virajda olabilir: eşik ortak kumanda kodunda, Ay'ı da etkiler, sahibin onayına bağlı |
| Z18 | Takılan oyuncuya isteyince ok: cep pusulası (G). İbre kuzeyi, bileziğin kırmızı işareti gidilecek yeri gösterir; ekranda ok yok | sahip 11:35, Ada'nın önerisi 13:52 | RESİM GELDİ (15:05), yapılıyor: kadranın sayıları yeniden yazılacak (resimde sıra yanlış) |
| Z19 | Temiz odanın numune işi (Batch65, LAB 073-075): azotlu eldivenli kabin, vakumlu cam kurutucu, analitik terazi. Numune yan kilitten girer, eldivenle tutulur; basınç kadranı gerçek farkı gösterir; terazi kapakları kapanınca ibre durulur | sahip 15:06 | RESİM GELDİ, bekliyor: temiz oda binasının sırası gelince |
