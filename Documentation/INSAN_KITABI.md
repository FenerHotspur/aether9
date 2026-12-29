# İnsan kitabı (sahibin isteği, 2026-12-29 02:00: "bu NPC görüntüsünü çözmemiz lazım")
## Bulunan
- Bilgisayarda kurulu: UE 5.8 MetaHumanCharacter (yüzler, deri üreticisi, 25 kısa saç, kaş, sakal) ve MetaHumanCrowd (deneysel). İndirme gerekmez.
- Ayrı proje `D:\Oyunlarim\Aether9_MetaHuman`: portreden yüz, bulutta iskelet ve doku, Optimized kurulum, FBX çıktısı. 10 kişi bu yoldan çıktı. Bulut adımı sahibin Epic oturumunu kullanır.
- Epic'in seviyeleri: Optimized High, Medium, Low. Saçta tel değil kart kullanılır (kart en erken LOD 3). Kaynak: dev.epicgames.com, metahuman/assembly ve controlling-metahuman-levels-of-detail.
- Topluluk ölçümü (doğrulanmadı): 50 kişinin yalnız kart saçı 800 MB. Bizde aynı anda en çok birkaç yakın insan olur.
## Fab
| Paket | Ne işe yarar | Durum |
|---|---|---|
| Daily Life Mocap, Free Sample | 12 gündelik hareket | ücretsiz, inmedi |
| Free Animation Pack (Kalungis) | 116 hareket: çalışan insanlar | ücretsiz, inmedi; dönem işleri ayıklanacak |
| MetaHuman Crowds Sample | kalabalık örneği | ücretsiz, sonraki aşama |
| Work Jumpsuit Outfit for MetaHuman | gri tulum | fiyatı okunmadı, alınmadı |
| Infinite Characters V2 | fotoğraftan yüz | karar sahibin, gerek kalmayabilir |
## Yol
1. Sahibin resminden yüz noktaları (MediaPipe), dört görüntüden üç boyutlu fark alanı: `Tools/insan/ed_1.py`, `ed_2.py`.
2. Fark alanı MetaHuman'ın 79 yüz noktasına aktarılır, iskelet ve deri Epic'te üretilir (`mh_7_eddie.py`).
3. Oyunda: yakında tam yüz, uzakta küçük model; ayrı deri, göz, saç malzemesi.
## Sınav (her insan için, oyunun içinden 1,5 m'den çekilen karede)
Yüz benziyor mu; deri plastik mi; gözler canlı mı; saç kask gibi mi; giysi dönemine uyuyor mu; dururken nefes alıyor mu; bana bakıyor mu.

## Sahibin karakter ve hareket raporu (29 Aralık 2026 02:20, 15 sayfa, tamamı okundu)
Kaynak: `Documentation/El_Kitaplari/Aether9_AAA_Character_Animation_Report.pdf` (yalnız laptopta, depoya girmez). Ana cümlesi: inandırıcılık kaba çizim gücünden değil; bakıştan, zamanlamadan ve yere basmadan gelir.
| Rapor ne diyor | Bizde |
|---|---|
| MetaHuman yalnız 1-2 yakın kahraman; en ayrıntılı LOD kapalı, kart saç, 1K-2K doku | KULLANILIYOR: Eddie Optimized Medium, kart saç |
| Yakında Subsurface Profile derisi, uzakta Preintegrated; opaklığı 0 olan yer pahalı geçişe girmez | KULLANILIYOR: önce Preintegrated ölçülür, kart izin verirse yakında Subsurface |
| Göz: titrek küçük bakış (0,1-0,5 derece, 0,3-1,2 sn), 2-6 sn'de göz kırpma, sol-sağ farklı kaş | bakış ve göz kırpma vardı; küçük titreme `A9People`'a eklendi; kaş farkı AÇIK |
| Ayak kayması: adım uzunluğu hıza uyar, ayak yere kilitlenir | beden sınıfında var (iki kemikli çözüm, yürüyüş eğrisi); Florida'da yürüme AÇIK |
| 5-8 hazır parmak kavrayışı | bir kavrama değeri var; düğme, vana, kapı, alet, yazı altlığı kavrayışı AÇIK |
| Kumaş: kıvrım haritası, benzetim yalnız yakında ve ceket gibi parçalarda | tulum hazır kıvrımlı dokuyla; dirsek ve dizde kıvrım haritası AÇIK |
| Uzaktaki kişi 2-4 karede bir hesaplanır | `A9People`: 170 m'den sonra kapalı; ara basamak AÇIK |
| Yürüyüş için Game Animation Sample | sahibin kütüphanesinde; büyük indirme, yürüme sırası gelince |
| Tel saç, sinir ağlı deformasyon, en ayrıntılı MetaHuman kalabalığı | KULLANILMAZ (rapor da D veriyor) |
| Çok oyunculu, GAS | KULLANILMAZ: oyun tek kişilik |
Dönem kuralları: işçi kıyafeti 1960'ların genel iş giysisi; modern kapüşonlu, dar eşofman, yanları kazınmış saç yok. Kontrol merkezi: kısa kollu beyaz gömlek, ince koyu kravat, kalın çerçeveli gözlük. Raporun doğrulanmamış dedikleri (rampa tamircisi başlığı, liman ceketi kalıbı) bizde de "genel dönem giysisi" diye yazılır.
Kabul ölçüleri: yerde ayak hatası en çok 1 cm; duran ayak kayması en çok 2 cm/sn; oturuşta en çok 1,5 cm; el hedefi kaçırmaz; tek karelik T duruşu görülmez.
Raporun oyun bilgileri (başka oyunların sayıları) ayrıca doğrulanmadı; bizde karar dayanağı yalnız kendi ölçümümüzdür.

## Eddie, oyundaki hâlleri
| Saat (29 Aralık) | Ne | Sonuç |
|---|---|---|
| 02:57 | 1. hâl oyunda (iş 126, `ed1`) | GÖRÜLDÜ: gerçek güneş, gölge, gözenek, bakış çalışıyor. Kusurlar: ten turuncu, tulum düz, yaka yok, kirpik kalın, bez yok (içe alma hatası), saç takke gibi |
| 03:06 | 2. hâl hazırlandı (Blender ışıklı ön izleme) | saç teli `CardsAtlas_Attribute` ilk kanalından; devrik yaka; kemer üstü taşma, diz ve paça kıvrımı; kol tonu boyunla eşitlendi. Oyunda henüz görülmedi |

**Öğrenilen:** MetaHuman saç kartlarının tel deseni `*_CardsAtlas_Attribute.png` dosyasının kırmızı kanalıdır. `*_RootUVSeedCoverage.png` uzaktaki kabuk modele aittir; eski mürettebatın saçı yanlış desenle giydirilmişti (Ay üssü korumalı, orada değiştirilmedi).
**Öğrenilen:** kurulum sırasında editör yeniden çizerken `register_slate_post_tick_callback` kendi içinden çağrılır; bayrakla korunmalıdır. Pencere açan editör işleri `-unattended` ile başlatılır.

## MetaHuman ve hareket araştırması (sahip, 29 Aralık 2026 03:52; 19 sayfa, hepsi okundu)
PDF: `El_Kitaplari/Aether9_UE5_MetaHuman_AAA_Animation_Research.pdf`. İddialar rapora aittir; burada denenmeden "çalışıyor" denmez.
- **Yapılacak, sırayla:** 1) sesten yüz (MetaHuman Animator, Audio Driven): eklenti laptopta kurulu (`Engine/Plugins/MetaHuman/MetaHumanAnimator`, 29 Aralık 03:53'te görüldü), sonuç hazır eğri olarak bizim 88 kemiğe pişirilir; önce Eddie'nin tek cümlesi. 2) göz: küçük sıçramalar, yakında birleşme, kapağın bakışı izlemesi. 3) gülüş yanak ve gözle birlikte (AU12 + AU6), başlangıç sırası göz, yanak, ağız; iki yan biraz farklı. 4) M, B, P'de dudak kapanır; ağız sesten 1-2 kare önce gelir. 5) uzaktaki insanın güncellenmesi seyrekleşir (Animation Budget Allocator).
- **iPhone ile yüz kaydı (Live Link Face): İPTAL** (sahip, 29 Aralık 04:06: "Live link iptal"). Yüz yalnız sesten oynatılır.
- **Kullanılmaz:** tel saç (Strands), UE Cine ayarı (kişi başı 1-2 GB), NVIDIA Audio2Face (kart yetmez), LaFAN1, Bandai Namco, FreeMoCap (ticari kullanım yasak ya da kısıtlı), deneysel Mover.
- **Game Animation Sample:** sahip izin verdi ve indi (29 Aralık 03:56, `F:\Aether9_Hareket`). **İzin ister:** KawaiiPhysics (MIT; dış eklenti).
- Raporun "0,935 ölçekli iki aşamalı aktarma" düzeltmesi 5.7'nin özel MetaHuman'ı içindir; el kemikleri bozulursa ilk bakılacak yer.

## Eddie konuşuyor (29 Aralık 2026 05:35, oyunda GÖRÜLDÜ: ed6, ed7)
Yanına gelene kendisi selam verir, sonra E ile sorulur; görev konuşurken susar. Sekiz söz; seçim saate, yağmura, sıcaklığa ve oyuncunun görevde yaptığına bakar (dört numara kurtuldu mu, yandı mı). En uzun süredir söylenmeyen seçilir.
Ağız, sözün kendi sesinden çıkarılır (`Tools/a9_agiz.py`): saniyede 50 kare, açıklık = 250-3500 Hz gücü, genişlik = 1700-3200 / 300-800 Hz oranı. Bu gerçek ses-biçim (viseme) çözümü değildir: dudak kapanışları (m, b, p) yalnız gücün düşmesinden okunur. Sınama: `a9.Insan konus EdYandi`.
Pantolon düz iş kesimi, yaka ucu sivri oldu (05:22, Blender ön izlemesi; oyunda bakılacak).
07:20 (ed7): saç telleri ve kirpik yumuşadı. Açık kusur: yaka altının kenarı tırtıklı, favori kısmı yakından noktalı. Modeli artık önceden yükleniyor (0,7 sn donma).
