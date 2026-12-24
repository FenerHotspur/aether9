# Dinamik olaylar ve düşme sahnesi: mevcut durum raporu (Aşama 0)
25 Aralık 2026. Kod yazılmadan önce kaynaktan okunarak çıkarıldı. "Yok" = projede bulunmadı.

## 1. Motor ve yapı
- UE 5.8, tek modül `Aether9`, yaklaşık 87 bin satır C++. Oynanış C++'tadır; Blueprint mantığı yoktur.
- Eklentiler: PythonScriptPlugin, EditorScriptingUtilities, EnhancedInput, WmfMedia, FSR. GameplayTags, MetaSounds ve Control Rig modüle bağlı değildir.

## 2. Ay yüzeyi karakteri
- `AA9SurfaceAstronaut` (ACharacter). Yerçekimi 1,62 m/s². Yürüyüş 170, koşu 330 cm/s, zıplama 150 cm/s.
- Oyuncunun gövdesi çizilmez, yalnız eller vardır (sahibin kararı). Ragdoll ve AnimBP yok; istenen "yalnız eller" kuralı yüzünden düşme kamera, eller ve gerçek kapsül fiziğiyle anlatılmalıdır.
- `UA9RideShake` kamera değiştiricisi: sarsıntı, bulanıklık, bilinç kaybı. Ölçeği var (`a9.Sarsinti` 0-100).

## 3. Animasyon
- Eller: `UA9HandSubsystem`, kemik kemik hesap. Mürettebat: `AA9CrewMember`, `AA9CrewBody`; ters kinematik ve kayıtlı hareket verisi.

## 4. Ses
- SoundWave ve kodla kurulan attenuation. Oda yankısı `A9AcousticsSubsystem`. MetaSounds yok. Kask içi nefes ve kalp: `A9SoundscapeSubsystem`.

## 5. Hayatta kalma
- Var: elbise oksijeni, soğutma suyu, elbise aküsü, acil oksijen akışı (tüketim 2,5 kat), yürüyerek dönüş sınırı uyarısı, merdivende hortum, üste dolum, doktorun yedek havası.
- Oksijen bitince görev biter (`IsOutOfOxygen`, kontrol noktasına dönüş).
- Yok: elbise basıncı, vizör bütünlüğü, sızıntı, yama.

## 6. Dünya
| İstenen kategori | Bugün |
|---|---|
| Meteor | `UA9MeteorSubsystem`: yalnız görüntü ve titreme; bilerek en az 1,8 km uzağa düşer |
| Güneş fırtınası | `A9Health::StormAt` ve `AA9BaseSite`: gerçek doz, sığınma uyarısı. Telsize etkisi yok |
| İletişim | `UA9RadioSubsystem::Link`, uzak yüzde röle. Fırtınada kesinti yok |
| Elektrik, yaşam destek | Üs arızaları `EA9Fault` (sızıntı, toz, kayma, aşınma), gemide yangın `A9ItvFire`, uçuşta bara arızası |
| Keşif, sinyal | `UA9LivingMoonSubsystem` alıcı ve bulgular, Dark Horizon |
| Araç arızası | Gezicinin aküsü ve anılan elle onarım; yolda arıza yok |
| Yüzey koşulu | Ay günü ve gecesi, toz, ayak izi. Tehlikeli zemin yok |
| Mürettebat | Meslek ve huy, atılan eşyaya tepki, 150 saniyede yangını kendi söndürme |

## 7. Eksikler, riskler, çakışmalar
- **Eksik / Önerilen:** olay yöneticisi, ortak bağlam paketi, gerilim bütçesi, vizör bütünlüğü ve sızıntı modeli, düşme döngüsü.
- **Çakışma:** arıza ve fırtına zaten benzetimden doğuyor. Yönetici ikinci bir arıza üretmemeli; benzetimin olaylarını sıraya koymalı ve yalnız boş olan türleri başlatmalı.
- **Gerçekçilik kuralı:** rastgele arıza benzetimin yerini tutamaz. Her olayın sebebi, işareti ve çözümü olacak.
- **Ay fiziği:** toz fırtınası, rüzgâr ve dışarıda ses yok. Meteor yağmuru görsel şölen değildir; küçük tanelerdir ve uyarısı ufuktaki parlamalar ile yerin titremesidir.
- **Vizör:** Apollo'nun polikarbonat kabuğu kolay çatlamaz. Kademeler, dış vizörün çizilip çatlaması ve boyun halkası contasının zorlanması olarak kurulur; bir düşme tek başına camı parçalayamaz. "CriticalBreach" ancak hasarla devam edilip yeniden sert düşülürse olur ve yine dönüş payı bırakır.
- **Ekranda yazı yok kuralı:** göstergeler kolda ve tablette olmalı; HUD'a sayı eklenmez.
- **Kayıt:** ikinci bir kayıt sistemi açılmaz; geçmiş `FA9LunarMemoryRecord` içine yeni alan olarak girer (eski kayıtlar varsayılanla açılır).
- **GameplayTags / DataAsset:** proje veriyi C++ tablosunda ve metin dosyasında tutuyor. Yeni DataAsset düzeni ikinci bir yöntem olur. Öneri: olay tanımları mevcut düzende, salt okunur tabloda; etiketler `FName`. Kazancı görülürse sonradan taşınır.
- **Tick:** karar saniyede dört kez zamanlayıcıyla verilir; yalnız süren olay kare kare çalışır.
