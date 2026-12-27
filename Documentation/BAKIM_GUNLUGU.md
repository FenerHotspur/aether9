# Bakım günlüğü
Sahibin yönergesi (27 Aralık 2026 04:37, "FULL AUTONOMOUS MAINTENANCE"): denetle, hatayı bul, düzelt, ölç, oyunda doğrula, küçük adımlarla ilerle; 47-60 FPS (RX 560X 4 GB); "Never replace working systems unnecessarily."; "Never claim something is fixed without testing it."; yıkıcı ya da geri dönülmez iş için yedek al ve onay iste.
Durumlar: DÜZELDİ (oyunda görüldü) / KODLANDI (denenmedi) / AÇIK.

| saat | konu | durum | kanıt |
|---|---|---|---|
| 04:34 | Future City: palmiyeler; Date Palm paketi çizgi film gibi durdu, çıkarıldı | DÜZELDİ | ge_palmiye, ort. 103,8 FPS |
| 04:44 | Helikopterin çatı haritası (A9_Engel.bin) yürüme haritasının altında ezilmişti (27 Aralık 03:14'ten beri); eski dosya geçmişten geri alındı, yürüme haritası A9_Kati.bin oldu | KODLANDI | log: "catilar bilinmiyor" |
| 04:45 | SILO-4 içine yağmur ve kar yağıyordu | DÜZELDİ | ge_siloyagmur: dışarıda kar, içeride kuru (yağmur ve kar modunda tünel ve kuyu) |
| 04:44 | Future City bahçesi: tropik bitki, hindistan cevizi, ahşap direk, yangın musluğu, basamak taşı | DÜZELDİ | ge_bahce, ort. 74,2 / %1 düşük 61,3 FPS |
| 05:08 | Yakıt kiti (küre tank, buzlu boru ve vana, tanker): `Paketler_2612/yakit_kiti`; rampa yakıt sahası ve helikopter pisti | AÇIK | sırada: açılıştan sonra |
| 05:52 | Future City: 1969 giyimli sekiz kişi | DÜZELDİ | ge_halk, ort. 79,6 / %1 düşük 64,7 FPS |
| 07:21 | MAY'ın garajı: iç ışık, kapı arkaları | DÜZELDİ | ge_garaj |
| 07:24 | Garajda döşemeden çimen; boya panjuru atlıyor; tabanca mavi | DÜZELDİ | ge_boya, iş 26 |
| 07:35 | MAY helikoptere yakıt verir | DÜZELDİ | ge_yakitver, gerçek tuş, 560 -> 640 kg |
| 08:43 | Açılış sabahı baştan yola kadar tek seferde yüründü (gerçek tuşlar) | DÜZELDİ | ge_bastan, iş 24 |
| 09:00 | Mutfak: gazete masada, elmalar yuvarlak, kupa tabağın içinden çıktı, ışık yeniden pişti | DÜZELDİ | ge_bastan BS_03b |
| 09:35 | MAY garajında 17 cm havada duruyordu; oyuncu da döşemenin 12 cm üstünde yürüyordu | DÜZELDİ | ge_garaj, iş 33 |
| 09:57 | Garajda kamyonun, odalarda ayakta duranların temas gölgesi yoktu ya da görünmeyecek kadar soluktu | DÜZELDİ | ge_golge2, iş 33 |
| 10:33 | v42 paketi | DÜZELDİ | 20 ölçüm (RX 560X, 1920x1080): ort. 53,6-78,4 FPS, %1 düşük en az 43,9; doku+RT+havuz 276-675 MB (hedef 450 MB, kasaba ve odalarda aşılıyor) |
| 11:19 | v42 paketli senaryolar: iniş, yakıt, Future City, açılış, garaj, Ay günü, Soyuz 1, Mars | DÜZELDİ | ge_p_*; eksik varlık yok |
| 11:25 | v42 öz test: 231 geçti, 1 kaldı. Sessiz film klipleri 19-21 bilgisayarda eksikti, kondu | DÜZELDİ | A9_OzTest_v42_paket2.txt |
| 11:25 | Araç testi traktör ve İsmænd'i yanlış alanla ölçüyordu (test düzeltildi, denenmedi); çekicinin önündeki engel | AÇIK | sırada |
| 12:42 | MAY: binerken açılan kapı, kalkan kaput kapakları, altında altı silindirli dizel; kaput açıkken motor çabuk soğur | DÜZELDİ | ge_maykapi, gerçek tuş, 1280x720 ort. 119 FPS |
| 12:42 | Hangardaki çekici: önündeki bariyere 1,6 m vardı, dönemiyordu; park yeri geri alındı | DÜZELDİ | öz test 232 geçti, 0 kaldı |
