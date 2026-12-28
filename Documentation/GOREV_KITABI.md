# Görev kitabının projeye uyarlanması (sahip, 28 Aralık 2026 13:52)
Kaynak: `El_Kitaplari/AETHER9_Mission_Design_Gameplay_Bible.pdf` (14 sayfa, hepsi okundu; GitHub'a gitmez). "İşimize yarayan her şeyi al ... bu missions işleri çok kritik oyun için."

**Ana söz:** görev, dünyanın kendi mantığından doğar; önce belirti görülür, adı sonra konur; oyuncunun yaptığı kalıcıdır.

## Her görevin sınavı (bundan sonra zorunlu)
1. **Sebep:** bu iş oyuncu olmasa da yapılacak mıydı? Yapılmayacaksa görev değildir.
2. **Çağrı dünyanın içinden gelir:** ses, duman, telsiz, bir insanın sözü. İşaret, ok ve ünlem yok.
3. **Önce belirti, sonra teşhis** (Witcher 3): arıza söylenmez, gösterilir.
4. **Amaç ile yol ayrıdır:** işi gören her mantıklı çözüm geçerlidir. Kod sonucu dünyadan okur (zincir gergin mi, dorse çizgide mi), hangi düğmeye basıldığını değil.
5. **"Kaybettin" ekranı yok** (Cyberpunk 2077): kötü seçim, başka bir devama götürür.
6. **Yükün ağırlığı oynanışın kendisidir** (Death Stranding): fren, viraj, denge.
7. **Kalıcı iz:** görev bitince dünyada en az üç şey değişmiş kalır.
8. **Elden ele** (GTA V'in kişi geçişi; bizde `ELDEN_ELE.md`): sorumluluk telsizle geçer.
9. **Yazılmış derinlik, üretilmiş kalabalıktan iyidir** (RDR2): doldurma iş yok.
10. **Tekrar eden kolay yol fark edilir** (MGSV): denetimi atlayanın karşısına sonucu çıkar.

## Ağır Kurtarma bu sınavdan nasıl geçiyor
| Madde | Bugün (kod yazıldı, oyunda DENENMEDİ) | Eksik, yapılacak |
|---|---|---|
| Sebep | Montaj binası motoru bekliyor | Saha ve teslim yerinde bekleyen insanlar |
| Çağrı | Vinççinin sabahı, telsiz | |
| Belirti | Gevşek hortum kelepçesi, yükselen su göstergesi, sonra buhar | Rıhtımda çekicinin altında damlayan su izi |
| Serbest yol | Kelepçeyi sıkan daha uzağa gider; **erken durup motoru kurtarmak artık ayrı bir sonuçtur** | Kendi suyunu bulup ekleme |
| Başarısızlık yok | Motor sıkışırsa ikinci çekici gelir | Yük düşerse vinçle geri alma |
| Ağırlık | Gerçek kütle, zincir sarsıntıyla gevşer | |
| Kalıcı iz | Sonuç kaydı: yükün gördüğü en sert değiş, zincir, motor kurtuldu mu | 1) sıkışan çekici Motor Pool'da kaputu açık bekler, 2) montaj binasındaki motorun ezik koruyucusu, 3) Gus, Ruth ve Eddie bunu hatırlar |
| Elden ele | Vinççi → Eddie → Walt | Helikopter ve montaj bölümü |

## Alınan mekanikler (sahip, 13:57: "kocaman rapordan 3 mekanik mi aldın")
Sıra: görev önce baştan sona çalışır, sonra 1-8 birer birer eklenir ve her biri oyunda sınanır. Durum: hepsi YAPILACAK, 0 dışında.

| No | Mekanik | Kitaptaki yeri | Bizde ne olur |
|---|---|---|---|
| 0 | Zamanında duran motoru kurtarır | CP2077 | kod yazıldı, denenmedi |
| 1 | Kısa yolun bedeli | MGSV, KCD | gevşek zincir virajda yükü kaydırır; Ruth sonra denetler |
| 2 | İki yol | Blueprint A | uzun asfalt ya da kısa, yumuşak servis yolu |
| 3 | Araç defteri | bölüm 9 | yakıt, su, lastik, çizik kayıtta kalır |
| 4 | İnsanların hafızası | bölüm 9, KCD | Gus, Ruth, Eddie ve Walt'un sonraki sözleri |
| 5 | Alet lazım | KCD | kelepçe için tornavida kabinde |
| 6 | Kendi çözümün | BOTW | bidonla su eklemek, soğumasını beklemek |
| 7 | Yolu dünya gösterir | Tsushima, BOTW üçgen kuralı | duman, ışık, teker izi, telsiz tarifi |
| 8 | Bölüm başı kayıt | bölüm 10 | her el değişiminde sessiz kayıt |
| 9-13 | fırtına bekletmesi, vardiya, oyuncusuz süren iş, geciken parça, yol olayları | bölüm 3-5, 9 | dünya geneli, 10. aşama |

## Kitabın öteki görevleri
A (rampaya vana taşıma, uzun iyi yol ya da kısa yumuşak yol): Dünya üssünün ikinci görevi için uygun; yağmur sistemi gelince. B, C, D (uzay ve Ay): korunan dünya, sahibin açık onayını bekler.

## Şimdilik alınmayanlar, sebebiyle
- **GAS, Mass Entity, StateTree, Smart Objects:** 330 kişilik kalabalık içindir. Bizde tek bitmiş insan yok (önce Connie). Kendi küçük durum makinemiz bugün yeter; kalabalık 10. aşamada ölçülerek seçilir. Kitabın 15/65/250 kişi ve 3 ms payı "AETHER9 DESIGN" etiketlidir: öneridir, ölçü değil.
- **Vardiyalar (07:00, 15:00, 23:00):** 10. aşamaya yazıldı; saatler kitabın önerisidir, NASA kaydı değil.
- **İşaret okları ve göreve özel yazılar:** sahibin kuralı "ekranda yazı görmek istemiyorum". Yardım ayarı olarak sonra sorulur.
- **CAPCOM gecikmesi 2,56 sn:** Ay'a dönülünce; bugün Dünya'dayız.
- Kitap UE 5.4/5.5 içindir; biz 5.8.4'teyiz.
