# 27 iş: canlı liste (sahip, 28 Aralık 2026 16:23, "DURMA O ZAMAN NONSTOP FULL OTONOM ÇALIŞ")
Metin: `gorev_27_is_2026-12-28.txt`. Sıra aynen korunur. Durumlar: NOT STARTED, IN PROGRESS, IMPLEMENTED (kodda), TESTED (oyunda görüldü), APPROVED BY OWNER (yalnız sahibi yazar).
Kalkmayan sınırlar: Ay ve Mars'a dokunulmaz, satın alma ve izinsiz indirme yok, menüler, MAY için "tamam" sahibindir, 4 x 4 km yok.

| # | İş | Durum | Not |
|---|---|---|---|
| 1 | Kamyonun mekanik sesleri | TESTED | 20 çeşit ses; ak4 ve ak1 (28 Aralık 16:35, 16:49); kulak onayı sahibin |
| 2 | Dorsenin pimi | TESTED | gy1 (28 Aralık): iki çekici de gerçekten geri yanaştı, pim kilitlendi |
| 3 | Görevin iki müziği | TESTED | ak1: yol, sıcak, son tema sırayla girdi |
| 4 | Ruth'un yol tarifi, Eddie ve Walt | TESTED | ak1; garaj ve telefon sahnesi eklendi, o kısım denenmedi |
| 5 | Geyik | TESTED | ak4 (18:08): anne ve yavru yolda göründü, durup kamyona baktı, sonra kaçtı; kamyon durdu |
| 6 | Görev yazıları (EN, DA, TR) | IMPLEMENTED | A9Moment "Started" stili; denenmedi |
| 7 | Doğa sesleri, su izi, son tema | IMPLEMENTED | denenmedi |
| 8 | Birinci yarı baştan sona | TESTED | ak1, 28 Aralık 16:49: vinçten teslime ilk kez tamamlandı (editör -game; paketli değil) |
| 9 | Servis yolu, karanlık kabin, bariyer bekçisi | NOT STARTED |  |
| 10 | Vinç helikopteri | TESTED | he2 (28 Aralık 19:48, editör -game): koni yuvaya 0,13 m sapmayla oturdu, arka koltuktan koni ve halat görünüyor (sahip 19:19 ve 19:39). Kumanda: kc2. Paketli değil |
| 11 | Meteorologun balonu | TESTED | he1 (18:00): doldu, bırakıldı, mercekten izlendi, 4/4 okuma; sınama oyuncusu açıölçeri kendi çevirir, gamepad ile kc1 denenecek |
| 12 | BAY 3 atölyesi | IN PROGRESS | 29 Aralık: ışığa karşıtlık verildi; ölçü aletinin yüzü yeniden pişiyor. ba1: muayene baştan sona çalıştı; GÖRÜNTÜ YETERSİZ (düz ışık, boş duvar, karanlık motor), Earl'den sonra baştan ele alınacak |
| 13 | Montaj salonu ve laboratuvar | NOT STARTED |  |
| 14 | Görevin tamamı pakette, oyunun açılışı | NOT STARTED | `a9.AcilisGorevi` 0 |
| 15 | Connie ve Eddie | IN PROGRESS | sahibin onayını bekleyecek |
| 16 | Evi Alia ve ilk sahnesi | IN PROGRESS | sahip 16:27: "Evi Alia da Connie gibi kusursuz görünmeli", aynı sınav; ses seçildi (C); İngilizce metinde "Alia's house" çeviri hatasıdır |
| 17 | Öteki kişiler, Ömeriye | NOT STARTED | 15 onaylanmadan seri üretim yok (28 Aralık 14:56) |
| 18 | Işık ve yüzey denetimi | IN PROGRESS | GORSEL_DENETIM.md |
| 19 | 18 hayvan levhası | IN PROGRESS | pelikan, martı oyunda; geyik kodda |
| 20 | Kasaba: benzinci ve sonrakiler | IN PROGRESS | benzinci taslak |
| 21 | Üs ve SILO-4 yeni haritada | NOT STARTED |  |
| 22 | Öteki araçlar ve malzemeler | NOT STARTED |  |
| 23 | Demiryolu ve havaalanı | NOT STARTED |  |
| 24 | Sirende kasabalı, haberler | NOT STARTED |  |
| 25 | v45 ve ölçüm | IN PROGRESS | 29 Aralık 00:01: paketlendi ve açıldı; kasaba 56 kare, bir 1,1 sn donma. DX11, iki geçiş ve baştan sona görev ölçülmedi |
| 26 | Site ve günlük | NOT STARTED |  |
| 27 | Yayın öncesi hukuk listesi | NOT STARTED | dış izin gerekenler yazılacak |

## Eklenenler ve önceki isteklerin yeri (sahip, 28 Aralık 16:37: "herşeyi ben mi hatırlamalıyım sana? Bunları da sıraya eklersin artık")
Her iş bitince bu tablo okunur; hiçbir istek yalnız sohbette kalmaz.

| Nereye | İstek | Durum |
|---|---|---|
| 9 | **Farlar:** ağır çekici ve kamyonette iki gerçek ışık demeti, düğmesi var; gece oyunda görülüp denenecek (uzun/kısa far, stop, sinyal, dorsenin lambaları) | TESTED (ağır çekici, fa1 18:05: yol aydınlanıyor; kamyonet ve dorse lambaları denenmedi) |
| 22 | **Öteki araçların farları:** sedan, steyşın, polis, minibüs, otobüs, motosiklet: far, stop, sinyal; karanlıkta kasabalı yakar | NOT STARTED |
| 8 | **Walt'ın garajı:** ikinci kamyon garajdan çıkar; ofiste telefon çalar, ahizeyi kaldıran işi kabul eder (sahip, 28 Aralık 16:45-16:46) | TESTED (ga1 17:58: telefon, kabul, kepenk, yola çıkış); kusur: ofis duvarında kara yamalar, düzeltmesi pişiyor |
| 9 | Kapıda bariyeri kaldıran bekçi: önce kusursuz erkek (15) | NOT STARTED |
| 15-17 | **NPC, kapsamlı sistem:** göz-baş-gövde sırası, nefes, ağırlık değiştirme, araçtan kaçma ve farı izleme, yanından geçerken kısa söz, 8 olaylık bellek (YASAYAN_DUNYA 1-4, 6); kendi günü olan kişi: ev, iş, yemek, uyku, 80 m'de beden (8); hava ve sirene tepki (9, 24); saç paketleri; 28 levhanın kişileri; kimse ikiz değil | IN PROGRESS |
| 19 | Öteki kuş ve hayvan sesleri, gerçek martı çığlığı (CC0) | NOT STARTED |
| 18 | Göz uyumu, temas gölgesi, renk denetimi (ISIK_KITABI 2) | IN PROGRESS |
| 24 | Dört siren videosu gelince ses birleştirme; haber 3-6 | sahibini bekliyor |
| 25 | DX11/DX12, iki geçişli takılma sınaması, ayna maliyeti, .pdb arşivi | NOT STARTED |
| 22 | Minibüs giydirme (03:40), arabaların ortak malzemesi | NOT STARTED |
| 15 | **Dört kusursuz insan:** Connie, Eddie, Evi Alia ve siyahi gospel sanatçısı (sahip 16:40: "Connie ve Evi seviyesinde"); dördü aynı sınavdan geçer | IN PROGRESS |
| 17 | **Ötekiler bu dördünden türer** (sahip 16:40): beden, malzeme ve hareket ortak; yüz oranları, ten, saç, göz, yaş, boy, duruş, yürüyüş, ses ve giysi herkesin kendi karakterinden gelir; kimse ikiz değildir | NOT STARTED |
| 8 | **Her işin yeri ve saati** görev yazısında, oyunun kendi saatiyle; yazı kaybolur (sahip, 17:51) | IMPLEMENTED |
| 8 | **Vinççinin sabahı, 5-6 dk:** ahşap evi, küçük çiftliği, bisiklet yolu, liman, kilit, işbaşı, vince tırmanış (sahip, 18:45 ve 18:48) | IN PROGRESS: ev, çiftlik, bostan, tavuklar, kulübe ve kod yazıldı; oyunda daha görülmedi |
| 8 | **Gamepad ve kontrol denetimi** (sahip, 17:51): `KUMANDA_KONTROL.md` | IN PROGRESS |
| 13 | **Teslimden sonra kendi evinde uyanış**, telefon, üsse yolculuk, montaj salonu ve laboratuvar (sahip, 17:48) | NOT STARTED |
