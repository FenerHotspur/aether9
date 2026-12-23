# YENI TEK HEDEF (2026-12-15, Alpis Bayram karari) — 4 haftalik plan ASKIDA
Hedef: "iyi hissettiren, oynanabilir bir Ay inisi". Gun takvimi yok; her oturum bir adim, sirayla.
- [~] A0 KOLAY MOD (2026-12-15): a9.Kolay=1 varsayilan -> cubuk serbestken arac duz tutulur + yercekimi yarim; derleme BASARILI. KALAN: Alpis Bayram oynayip his; sonra Houston rehber sesi + siradaki kontrolu yakip sondurme.
- [~] A1 (2026-12-15: otomatik test GECTI — PadSync PIE testi 59 adim, 0 hata, kod ayni; KALAN: Alpis Bayram gercek kumanda ile 5 dk his testi): Inis kontrol hissi — kumanda ile gaz (TTCA) + RCS tepkisi PIE'de akici; cakisan tus yok.
- [x] A2 (2026-12-22, oz-test + paketli ucus): Inise gereken 3 gosterge dogru — radar irtifa, dikey hiz, yakit (C++ omurgasi var, yalniz dogrula/bagla).
- [x] A3 (2026-12-22, dort sonuc paketli oyunda dogrulandi): Inis sonucu — yumusak temas = basari, sert temas / yakit biterse = basarisiz (diegetic: CONTACT LIGHT, alarm, DSKY).
- [x] A4 (2026-12-22, Demo_v14): Paketli kokpit parlakligi duzelt + tek paket (Demo_v10) + olcum (Alpis Bayram onayiyla).
Gerisi (tam fizik, gorev hazirligi, ses, Ay titremesi...) SONRA. Asagidaki eski plan referans olarak duruyor.

# Aether9 — 4 Haftalik Plan (gercek uzay simulasyonu)
Baslangic: Pzt 2026-12-07. Gun basina TEK hedef; ileri gune gecme; hafta sonu calisma yok; paketleme yalniz Alpis Bayram onayi ile.
Her gun: DURUM.md son satiri -> bugunun maddesi -> zaten bittiyse [x] isaretle ve gec.

## Hafta 1 — Kokpit ve gostergeler
- [x] Pzt 12-07: denetim + koruma + oncelik listesi (asagida)
- [x] Sal 12-08 (12-07'de yapildi): canli salterler. PIE testi (Tools/a9_h1_salter.py): ayri aktor olan 9 salterin 9'u canli ve dogru sisteme bagli (Bus A -> aviyonik+arka isik 0; Bus B -> RCS yetkisi 0 + O2 pompasi; RCS Quad 1-4 -> yetki 0.75; Engine Arm, Radar, O2 -> guc cekisi); 19 DSKY tusu canli. Ayri aktor olan dekor/islevsiz salter YOK: kalan salterler kokpit meshine gomulu (canlandirmak geometri degisikligi ister -> yapilmadi). ShipSystems'te karsiligi olup salteri olmayan tek islev: InstrumentBacklight (karar bekliyor).
- [ ] Car 12-09: Xbox kumanda <-> fiziksel kontrol senkronu, cakisan eslemeler, DSKY islevleri
- [ ] Per 12-10: gostergeler: radar irtifa, dikey/yatay hiz, tutum, yakit, motor, RCS, elektrik
- [ ] Cum 12-11: gosterge-veri baglantisi, uyarilar, okunurluk, eksik fizik verisi listesi, DURUM.md
## Hafta 2 — Ucus fizigi
- [ ] Pzt 12-14: mevcut ucus modeli incelemesi, kisitlar/cakismalar, minimal plan
- [ ] Sal 12-15: oteleme (momentum, atalet, ivme, itki, hiz korunumu)
- [ ] Car 12-16: donme (pitch/yaw/roll, acisal momentum, sonum, RCS)
- [ ] Per 12-17: Ay yercekimi, alcalma, itki tepkisi, yakit tuketimi, motor kapaninca momentum korunur
- [ ] Cum 12-18: fizik <-> gosterge senkronu ve dogrulama, kumanda ile ucus testi
## Hafta 3 — Gorev yonetimi ve inis
- [ ] Pzt 12-21: gorev hazirligi (elektrik, navigasyon, motor hazirlik, baslama kosullari)
- [ ] Sal 12-22: ucus yonetimi (alcalma baslatma, irtifa/hiz/tutum/yakit izleme)
- [ ] Car 12-23: anlamli uyarilar (yakit, guc, batis hizi, tutum, motor, guvensiz inis); rastgele ariza yok
- [ ] Per 12-24: inis mekanigi (yuzey algilama, yatay/dikey hiz, yonelim, temas kararliligi)
- [ ] Cum 12-25: inis basari/basarisizlik kosullari, tam inis testi, DURUM.md
## Hafta 4 — Atmosfer, optimizasyon, son dogrulama
- [ ] Pzt 12-28: ses (motor, RCS, mekanik, alarm, elektrik; mevcut varliklar)
- [ ] Sal 12-29: gorsel (gosterge isigi, titresim, motor geri bildirimi, inis tozu); pencereden Ay titreme/bulaniklik
- [ ] Car 12-30: performans (RX 560X + Series S, 47-60 FPS, <450 MB); gercek olcum
- [ ] Per 12-31: tam oynanis testi, kritik hatalar
- [ ] Cum 01-01: kararlilik, gerileme, demolarin saglamligi, tamam/eksik/test edilmemis listesi, DURUM.md
(Tatil gunlerini Alpis Bayram kaydirabilir.)

## Pzt 12-07 denetim sonucu (dal birlestirme yapildi: dev/aether9-ana, yedek etiketler yedek/2026-12-07/*) (salt okuma; oyun dosyasi degismedi)
Mevcut omurga (C++): 6-DOF ucus + Ay yercekimi 162 cm/s2 + atalet/CG/gimbal/calkanti (SpacecraftFlightComponent); cift bara, 4 RCS grubu, yakit/Isp/kutle, batarya, O2, isi (ShipSystemsComponent); radar irtifa (ariza modlu), dikey/yatay hiz, suruklenme, pitch/roll (SpacecraftTelemetryComponent); 14 uyari + MASTER ALARM (CautionWarning; SINK_RATE, ENG_THRUST, BUS_A/B_FAIL dahil); 16 kaynakli analog gosterge (CockpitGauge); DSKY, FDAI, PadSync, hikaye dongusu, menu.
Sonuc: Hafta 1-2 cogunlukla YENI SISTEM degil, demo kokpitinde BAGLAMA + DOGRULAMA isi.
Oncelik listesi:
1. DAL BIRLESTIRME (Sal oncesi karar): is 3 dala dagilmis — feat/aether9-cockpit (LM/APOLLO malzeme), feat/aether9-padsync, fix/aether9-moon-stable (su an HEAD, Demo_v8/v9 buradan). Tek calisma dalinda toplanmadan Sal isi riskli.
2. Demo kokpitindeki canli kontroller: 6 Ara envanteri 9 canli salter (Bus A/B, Descent Arm, RCS 1-4, Landing Radar, O2) + 8 gosterge + 2 FDAI + 2 uyari paneli; geri kalani dekor. Hangi gostergenin hangi veriyi gosterdigi Sal/Per ilk adimda PIE ile listelenmeli.
3. Gercek Xbox kumandasi ile elle test hic yapilmadi (yalniz a9.Pad).
4. Demo_v9 (%80) paketli olcum yok; paketli kokpit cok acik/beyaz (v7-v9).
5. Koruma: Git_Durum_K2.bat icinde commit komutu kalmisti (LM batch'i) -> salt okunur durum bat'ina cevrildi; eski hali Tools/yedek/hafta1_pzt/.
