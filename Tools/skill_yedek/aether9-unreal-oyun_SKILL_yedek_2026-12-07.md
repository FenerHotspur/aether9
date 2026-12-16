---
name: "aether9-unreal-oyun"
description: "SefBlood'un Unreal Engine 5.8 oyunu Alternatif Uzay Tarihi (Aether-9 / Zarya-1) üzerinde çalışırken: kilitli kararlar, sanat yönü, kontroller, 4 GB VRAM profili, asset hattı ve çalışma kuralları."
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
- Ana panel dönem tarzı koyu mat siyah/antrasit (gün ışığında parlamaz, yeşil CRT ve uyarı lambaları net kontrast verir).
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
- r.Streaming.PoolSize=1800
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
- Görsel/geometri değişikliğinden sonra kokpit ekran görüntüsü al ve paketlenmiş build'de a9.Bench / Olcum.bat çalıştır; ondan önce "bitti" deme.
- Açık onay olmadan public/release işlemi yapma.
- Otonom döngülerde ara soru sorma; tek bir final rapor ver: değişiklikler, metrik tablosu (üçgen / FPS / %1 low / GPU ms / VRAM / RAM), ekran görüntüsü yolları, sonraki adım.
- Raporlar kısa ve Türkçe; kod ve ajan talimatları İngilizce olabilir.

## 11. Öğrenme

- SefBlood yeni bir karar verdiğinde ya da bir derleme hatası çözüldüğünde, bu skill'e eklenmesini öner (karar → ilgili bölüm; hata + çözüm → yeni "Bilinen tuzaklar" bölümü).
- Bir karar değişirse eskisini sil, yenisini yaz; ikisini yan yana bırakma.