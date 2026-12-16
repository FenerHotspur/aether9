---
name: "aether9-unreal-oyun"
description: "SefBlood'un Unreal Engine 5.8 oyunu Alternatif Uzay Tarihi (Aether-9 / Zarya-1) üzerinde çalışırken: kilitli kararlar, sanat yönü, kontroller, 4 GB VRAM profili, asset hattı, çalışma kuralları, editör/PIE/paket yöntemi ve bilinen tuzaklar."
---

# Aether9 — Alternatif Uzay Tarihi (Unreal Engine 5.8)

SefBlood bu oyuna döndüğünde, bir "Part" istediğinde, derleme logu ya da sahne ekran görüntüsü gönderdiğinde bu skill'i kullan. Buradaki kararlar KİLİTLİDİR: yeniden sorma, yeniden tartışma. Yeni bir karar gerekiyorsa önerili seçeneklerle sor, kararı o versin.

## 1. Proje özeti

- Oyun: "Alternatif Uzay Tarihi", 1957–2030 arası birinci şahıs kokpit + uzay yürüyüşü/iniş simülasyonu.
- Hedef: ID@Xbox (Xbox Series X|S) ve PC, gamepad öncelikli.
- Motor: Unreal Engine 5.8.
- İlk hedef tüm oyun değil, kusursuz 10 dakikalık vertical slice.
- Claude'un rolü: kıdemli UE5 sistem mimarı ve teknik sanat yönetmeni.
- Antoloji yapısı: 1957 Zarya-1 (yörünge kapsülü), 1969 Aether-9 (Ay inişi), 1988 Horizont Station, 2029 Odyssey-1 (Mars). Kalıcı "miras" tarihi: 1969'da indirilen modül 2029 bölümünde aynı noktada bulunur.

## 2. Kod ve mimari kuralları

- Tüm kod modern UE5 C++ (.h ve .cpp); ardından adım adım Blueprint bağlama talimatı.
- Enhanced Input System, Xbox Gamepad-first.
- Modüler ve Large World Coordinates (LWC) uyumlu.
- İş numaralı "Part"lar halinde teslim edilir.
- Mevcut omurga (Part 1–6, 47 kaynak dosya, 7 kurulum rehberi, paket Aether9_v6_final.zip):
  - Part 1: klasör yapısı, Enhanced Input, IInteractableInterface + BaseCockpitSwitch, AAstronautPawn
  - Part 2: ASpacecraftActor, USpacecraftFlightComponent (6-DOF, 1.62 m/s² Ay yerçekimi), UShipSystemsComponent (yakıt/O2/güç/gövde ısısı), telemetri delegate'leri
  - Part 3: kokpit envanteri (8-Ball, analog göstergeler, 12 karoluk uyarı matrisi, DSKY)
  - Part 4: atmosfer (ışık, 35mm grain, lens flare, vakum RCS Niagara)
  - Part 5: zaman çizelgesi ve MetaSounds
  - Part 6: Xbox Series X|S optimizasyonu (60 FPS) ve ID@Xbox başvuru hazırlığı (shipping build, pitch deck, 2 dk oynanış videosu)

## 3. Kilitli kontrol kararları

- Sticky throttle: RT basılı tutunca ana motor gazı yavaşça artar (0.0–1.0), LT azaltır, bırakınca değer kalır.
- Yaw: X (sol) / B (sağ). Sol çubuk: pitch ve roll.
- Hibrit mod: varsayılan Uçuş Modu. LB basılı = geçici Kokpit Etkileşim Modu (yaw/gaz kilitli, sağ çubuk serbest bakış, RT = Etkileşim). Y = panel modunu kilitle/aç.
- D-pad: gövde kamerası değiştirme.

## 4. Sıfır yapay UI kuralı (diegetic)

- Ekrana 2D UMG widget/yazı çizilmez. HUD yok.
- Odaklanan şalterin kendi etiket materyali hafifçe parlar (emissive) + çok kısa, keskin haptik darbe.
- Sadece Panel Modunda kask vizörüne kazınmış gibi çok soluk ince bir nokta (post-process/shader).
- DSKY ekranı: world-space widget + Render Target, fiziksel ekran mesh'ine gömülü; CRT fosfor/scanline shader'ı üzerinden geçer.
- Dikey hız göstergesi: tek ibre, doğrusal olmayan kademeli ölçek (0…-5 m/s geniş ve hassas, -5…-30 m/s dar); son metrelerde DSKY NOUN 60 (0.1 m/s) ile birlikte.
- Zaman atlamasında "1957" yazısı yok: yıl sadece vakum tüpü ısınma sesi, uydu bip sinyali, dışarıdaki yağmur/rüzgâr ve kapsül içindeki damgalı metal plaka ile anlatılır.
- Altyazı yalnızca ayarlardan açılırsa ya da telsiz konsolunda yazı olarak.

## 5. Sanat yönü

Tüm shader, kamera, ses ve kokpit önerileri şu üç filmin estetiğine sadık kalır:

- 2001: A Space Odyssey — simetrik hipnotik kadraj, steril beyaz-gri modüller, mutlak sessizlik + ağır nefes, soğuk YZ estetiği.
- Alien (1979) — kaset fütürizmi: ağır dokunsal mekanik şalterler, kalın CRT'ler, endüstriyel yıpranma, kablolar, klostrofobi.
- Interstellar — sert gerçekçi güneş/gölge kontrastı, gövdeye monte IMAX belgesel kamera, titreşen metal gövde rezonansı, ölçek hissi.

Ortak görsel şablon: gövde kamerası + birinci şahıs kask kamerası, 35mm film grain, hafif anamorfik bozulma, gerçekçi lens flare, vizör/cam kiri ve çizikleri; yıpranmış yaşanmış materyaller (altın/gümüş MLI folyo, çizik mat metal, açık kablolar, şablon etiketler); doygunluğu düşük 1970'ler paleti, kehribar/kırmızı uyarı vurguları.

Kokpit görünümü:
- Kokpit iç yüzeyleri (LM MALZEME batch'i, commit 6f5865c): yaşlanmış Apollo LM görünümü. Gri paneller desatüre sıcak gri mat boya (aşınma, toz, leke), siyah panel yüzleri ve gösterge gövdeleri siyah kalır, kenar ve bağlantı metali koyu ve hafif oksitli, DSKY tuşları hafif cilalı, zemin koyu kömür rengi pürüzlü kauçuk. Ekranlar (CRT, DSKY EL, FDAI, lambalar, etiketler) kirsiz ve net okunur kalır.
- Materyal referansı bir görselse yalnızca var olan materyal örneklerinin parametreleri değişir: geometri, mesh, slot, ışık ve kamera değişmez, yeni kokpit kurulmaz.
- Korumalı şalterdeki kırmızı emniyet kapağı kalır: iki aşamalı etkileşim (kapağı aç, sonra şalteri çevir).
- Bus A kesilince CRT yatay çizgiye çöker.
- Ay atmosfer shader'ı yok; regolit opposition surge kullanılır.

Aether-9 kokpit envanteri:
- Üst panel: MAIN BUS A/B, DESCENT ENGINE ARM, RCS THRUSTER QUAD 1–4, CABIN O2 RECIRC, INSTRUMENT BACKLIGHT
- Orta: THROTTLE QUADRANT, ABORT / STAGE SEP, A-9 DSKY, TAPE DATA READER
- Analog göstergeler: FDAI 8-ball, dikey hız, radar irtifa tambur sayacı, yakıt A/B, gövde termal yükü
- Uyarı paneli: MASTER ALARM, PROG ALARM 1202, LOW FUEL, RCS PRESS LOW, GIMBAL LOCK, CONTACT LIGHT

## 6. Vertical slice akışı (10 dk)

- Açılış "In Medias Res".
- Bölüm A (00:00–04:00): 1969 Aether-9, 300 m'den iniş; 1202 alarmı, toz, DSKY NOUN 60, sticky throttle. İniş krizinin zirvesinde siyaha kesme.
- Bölüm B (04:00–10:00): 1957 Zarya-1 flashback. Önce fırlatma rampasında 35 saniyelik sinematik (sulu kar, rüzgâr), sonra yörünge kapsülüne sert kesme; vakum tüpü ısınması, tek tonlu "bip-bip", ilk ilkel şalterler, analog ibreler, yörünge telsizi.

1957 rampa sahnesi:
- Temel görünüm: gündüz kapalı hava, karlı raylar. İlk geniş plan gece karesinin simetrik kompozisyonu. Sis ve grain yoğunluğu sepya kareden.
- Modern projektör yok: sıcak akkor / cıva buharlı dönem lambaları.
- Hava: sulu kar (ıslak metal, çamur, eriyen kar/buz); ses olarak metale vuran belirgin yağmur.
- Yakın plan karakter/animasyon yok: ilk geniş planda siste 2–3 uzak durağan siluet. Kapsül çekimleri birinci şahıs.
- Tüm işaretler, amblemler, roket/kapsül tasarımı tamamen kurgusal (Krasnograd Ajansı / Zarya-1, Kiril esintili kurgusal etiketler, gerçek devlet kısaltması yok).
- Görsel referans: "For All Mankind" ve "Star City" fotogerçekçiliği; anlatı ritmi Tarkovski (Solaris/Stalker).

Zarya-1 kapsülü: sahne Dünya'nın gece tarafında karanlık açılır, ışık hüzmesi sadece gün doğumunda. Envanterde mekanik yer izi küresi (8-Ball sınıfından türetilmiş) ve kabartma metal plaka "ZARYA-1 / 1957".

## 7. Ses (MetaSounds)

- Dışarıda vakum sessizliği; sadece gövde rezonansı, kask içi nefes ve kalp atışı (düşük O2 veya tehlikeli iniş hızında hızlanır); kokpit sesleri low-pass ile boğuk.
- Görev kontrol telsizi: parazit ve squelch tonları. Kurgusal yer kontrol: Houston / "Krasnograd" eşdeğeri.
- Yörüngede yağmur/rüzgâr yalnızca yer istasyonunun telsiz mikrofonundan, parazitin arkasında duyulur.

## 8. Donanım ve performans profili (PC)

Geliştirme ve hedef PC: Acer Nitro 5 (Ryzen 5 2500U, 16 GB RAM, RX 560X 4 GB VRAM). Amaç bulanık düşük ayar değil, "Alien: Isolation" tarzı keskin sinematik görünüm.

- PC device profile'da Lumen, Nanite ve Virtual Shadow Maps KAPALI.
- Kokpit ve 1957 rampa sahnelerinde static/stationary ışıklar + baked lighting; Cascaded Shadow Maps.
- Windows device profile: r.ScreenPercentage=60 (K2; %67'den indirildi). Series S (Lockhart): r.Streaming.PoolSize=1000 + LimitPoolSizeToVRAM; Lumen, Nanite, VSM ve volumetric fog kapalı.
- Son paketli ölçüm (Demo_v6, RX 560X): menü 52.4 FPS (%1 low 48.3), yörünge 54.7, alçalma 51.9, yaklaşık 315 MB VRAM. Hedef: 47–60 FPS ve 450 MB altı VRAM.
- Convolution bloom kapalı (sadece hafif anamorfik güneş çizgisi sprite'ı).
- Build.cs hızlı derleme için ayarlı (Unity build, PCH).
- Xbox Series X|S hedefi: vertical slice için 60 FPS.

## 9. Asset hattı

Sıfırdan modelleme yok; ücretsiz hazır kaynaklar: Fab / Quixel Megascans, Poly Haven (CC0), NASA 3D Resources, Sketchfab Free/CC0.

4 GB VRAM entegrasyon kuralları:
- Nanite kapalı olduğu için LOD'lar üçgen sayısının ~%25–40'ına indirilir.
- Doku boyutları ikinin kuvveti, en fazla 512 / 1024 / 2048.
- Maske dokuları Masks (sRGB kapalı) sıkıştırma.
- Collision sadece etkileşimli şalterlerde.

## 10. Çalışma kuralları

- Gerçek sahne koordinatlarını cm olarak kullan; ölçü tahmin etme.
- Düzenlemeden önce mevcut dosyaları/sahneyi incele.
- Önemsiz olmayan değişiklikleri ayrı bir git branch'inde yap; çalışan sistemlerin üzerine sessizce yazma.
- Görsel/geometri değişikliğinden sonra kokpit ekran görüntüsü al (önce/sonra). Batch "yalnız PIE" diyorsa paketleme; demiyorsa paketli build'de a9.Bench / Olcum bat'ını çalıştır. Ölçmeden "bitti" deme.
- Her oturumda tek batch yap. Batch bitince DURUM.md'yi güncelle, commit et ve dur; sonraki batch'e kendiliğinden geçme.
- Asla dokunma: L_Test, Demo_v3, Demo_v4, Aether9_Windows_Test (paket klasörleri) ve kokpit geometrisi (SM_A9_LM_Cockpit.fbx).
- Arka plan dosya izleyici, otomatik kuyruk veya komut okuyan hook kurma; yalnızca doğrudan çalıştırma.
- Şifre yazma. İşaret ve amblemler kurgusal olur (NASA logosu yok).
- DURUM.md tam 5 satırdır; son satır bir sonraki batch'tir. Ölçümleri dürüst yaz (editör PIE ile paketli build'i karıştırma).
- Değişiklik betiği önce orijinal değerleri yedeklesin (Tools/<batch>_onceki.json) ve bir geri alma betiği olsun (Tools/<batch>_geri.py).
- Açık onay olmadan public/release işlemi yapma.
- Otonom döngülerde ara soru sorma; tek bir final rapor ver: değişiklikler, metrik tablosu (üçgen / FPS / %1 low / GPU ms / VRAM / RAM), ekran görüntüsü yolları, sonraki adım.
- Raporlar kısa ve Türkçe; kod ve ajan talimatları İngilizce olabilir.

## 11. Editör, PIE, paket ve git yöntemi

Proje: C:\Users\Fener\Documents\Projelerim\Oyunlarim\Aether9, branch feat/aether9-cockpit.

- **Editörü aç:** Explorer'da Adim2z_Editor_Ac.bat'a çift tıkla (L_Test açılır). Yükleme 2–3 dakika sürer; pencere Explorer'ın arkasında kalabilir. Explorer'ı küçült ve editörün konsol alanına tıkla.
- **Demo haritası:** /Game/_Project/Maps/A9_Demo_Kokpit. Betikler haritayı kendisi yükleyebilir; harita kirliyse (kaydedilmemiş değişiklik varsa) durur.
- **Betik çalıştır:** editör konsoluna `py C:/Users/Fener/Documents/Projelerim/Oyunlarim/Aether9/Tools/<betik>.py [arg]` yaz. Betik sonucu Saved/A9_<ad>.json'a yazar; dosyayı stage edip oku.
- **PIE betiği:** unreal.register_slate_post_tick_callback ile adım adım ilerler. Oyun dünyası alt sistemleri unreal.ObjectIterator(sınıf) ile bulunur ve oyun dünyası yol önekiyle süzülür.
- **Ekran görüntüsü:** `HighResShot 1600x900 filename=X` (UI'siz) veya `shot showui`. Çıktı Saved/Screenshots/WindowsEditor'a gider; stage edip PIL ile önce/sonra yan yana birleştir.
- **Test cvar'ları:**
  - a9.Menu 0/1/2 ve -A9Menu=0 (menü);
  - a9.Yorunge 0 ve -A9Yorunge=0 (yörünge başlangıcı);
  - a9.Hikaye 0/1 (hikâye döngüsü);
  - a9.Pad <Tuş> [değer] [sn] (kumanda enjeksiyonu);
  - a9.Bench 30 (ölçüm).
- **VRAM (editör):** `rhi.DumpMemory` logda Texture 2D / Render Target satırlarını verir. Bu sadece bir gösterge; gerçek sayı paketli ölçümden gelir.
- **C++ derle:** Derle.bat (editörü kapatır; log BuildLog.txt).
- **Paketle ve ölç:** Paketle_Demo_vN.bat ve Olcum_vN.bat; sonuçlar OlcumSonuc_vN_*.txt dosyalarında.
- **Git:** yalnızca açık yollu bat ile commit et (Git_Kaydet_*.bat → Saved\A9_GitCommit.txt). Bat'ı Explorer'da çift tıkla. Asla `git add -A`.
  - Commit'ten önce git status bat'ı çalıştır (→ Saved\A9_GitDurum.txt).
  - Bat içinde % işaretini %% yaz.
  - Commit mesajı Co-Authored-By ve Claude-Session satırlarıyla biter.
- **Materyal sistemi:** kokpit iç örnekleri M_A9_Boya'nın çocuklarıdır (PaintColor, BareMetal, DustTint, WearAmount, DustAmount, SmudgeAmount, BrushAmount, RoughBias, RustMix…). Kauçuk ve bakalit M_A9_Dis_PBR'nin çocuklarıdır (ColorA/B, RoughMin/Max). Cam M_A9_Cam'dır. Yollar: /Game/_Project/Cockpit/v3/Malzeme ve /Game/_Project/Art/Materials/Kokpit.

## 12. Bilinen tuzaklar ve çözümleri

- **Git'i editörün içinden (subprocess) çalıştırınca editör pencereleri kapanabiliyor** → git bat'larını Explorer'da çift tıkla.
- **Explorer "click" yetkisinde; yazı ve kısayol tuşları engelli** → yalnızca tıkla ya da kaydır. Yazmadan önce editörü öne getir.
- **computer_open_application("Unrealeditor") projesiz bir UE proje tarayıcısı açar** → editörü yalnızca Adim2z_Editor_Ac.bat ile aç, tarayıcıyı kapat.
- **Unreal Editor kapalıyken erişim izni çözülemez** → önce bat ile başlat, sonra resolve_access ve request_access iste.
- **Explorer listesi yeni dosyayı hemen göstermeyebilir (F5 engelli)** → var olan bir bat'ın içeriğini değiştirip onu çalıştır ya da biraz kaydırıp bekle.
- **Yüzen Content Browser tıklamaları engelliyor** → küçült (yaklaşık 921,97).
- **Editör arka plandayken PIE yaklaşık 8 FPS'e kısılıyor** → bu ölçüm geçersiz; ölçüm sırasında editör önde kalsın.
- **Acil durdurma ya da erişim kaybı** → computer_request_access'i yalnızca reason ile çağır, sonra uygulamaları yeniden çözüp izin iste.
- **Başka oturumlar aynı dosyaları eşzamanlı düzenliyor** → düzenlemeden ve commit'ten önce yeniden stage et; commit'te expectedMtimeMs kullan.
- **device_commit_files yalnızca /mnt/user-data/outputs/ altından yazar** → uploads yolundan yazmaz.
- **Log dosyası editör açıkken kilitli** → okumak için stage etmek yeterli, geri yazma.
- **Materyal parlaklığı:** kokpit ışığı loş. Albedo 0.2 lineer koyu görünür; açık gri boya için yaklaşık 0.4 gerekir. Işığa dokunmadan materyalle düzelt.
- **Küçük fırça dokusu (32 px) 24× döşenince desen belirgin oluyor** → gerekirse 512 px CC0 çizik/perçin dokusu ekle (VRAM'e yaklaşık +1 MB).
- **DSKY nişanında ENTR yerine 9'a kayma** → K2'de çözüldü: önce line trace, nişan çizgisine en yakın tuş, yavaşlatmalar çarpılmaz (minimum alınır), PrecisionTraceRadiusScale 0.4, sağ çubuk deadzone 0.12.
- **FPS 47 altına düştüğünde ilk kaldıraç** → r.ScreenPercentage (67 → 60). Kokpit ışığı ve gövde gölgesi sonraki seçenekler.

## 13. Öğrenme

- SefBlood yeni bir karar verdiğinde ya da bir derleme hatası çözüldüğünde, bu skill'e eklenmesini öner (karar → ilgili bölüm; hata + çözüm → yeni "Bilinen tuzaklar" bölümü).
- Bir karar değişirse eskisini sil, yenisini yaz; ikisini yan yana bırakma.