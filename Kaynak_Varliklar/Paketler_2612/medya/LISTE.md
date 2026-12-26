# Medya ve oda eşyaları: ad, yer, işlev

Resimler sahibinden 26 Aralık 2026'da geldi (asıl dosyalar `asil/`, git dışında). Dosya adlarını biz verdik.
**Durum:** 17 (makaralı teyp), 19 (arşiv rafı, etiketleri okunur), 20 (ofis odası), 34 (garaj ve kamyonet) oyundadır. 15, 18, 27 ve 32 arşiv ofisinde duran eşyadır, çalışmaz. Kalanı henüz MODEL DEĞİL, yalnız örnek resimdir. "İşlev" sütunu hedeftir; oyunda sınanmadan bitti sayılmaz.
Genel kural: resimdeki bozuk yazılar kopyalanmaz, doğru yazıyla yeniden çizilir. Gerçek marka ve NASA amblemi konmaz.

| No | Ad | Yer | Oyundaki işlev | Resimden farkı |
|---|---|---|---|---|
| 15 | Yeşil camlı masa lambası, yaylı lamba | Kütüphane; ofis, atölye | Zinciri/düğmesi ile açılır, kapanır | - |
| 16 | Altı görev arması | Görev kontrol | Yakından incelenir | Apollo, Gemini, Vanguard gerçek program adlarıdır: Cape Halcyon adları konur |
| 17 | Makaralı teyp | Haberleşme odası | Çal/durdur; makara döner, VU ibresi sesi gösterir | Panel yazıları düzeltilir |
| 18 | Siyah kadranlı telefon | Ofis | Kaldırılır, aranır | Rakam sırası düzeltilir (1-9, 0) |
| 19 | Çelik arşiv rafı, klasör ve kutular | Arşiv | Seçili klasörler okunur | Etiketler okunur yazılır |
| 20 | Ofis odası | Yönetim binası | Yeni oda için örnek | Gazete bizim gazetemiz olur |
| 21 | Duvar saati, masa mikrofonu | Ofis, koridor; haberleşme | Saat dünyanın saatini gösterir; mikrofon anons içindir | - |
| 22 | Osiloskop | Atölye, laboratuvar | Açılır; kazanç ve zaman düğmesi çizgiyi gerçekten değiştirir | Çift ve anlamsız düğme yazıları düzeltilir |
| 23 | Daktilo | Haberleşme, ofis | Kâğıttaki döküm okunur, tuş sesi | Tuş yazıları düzeltilir |
| 24 | Kulaklık ve mikrofon | Görev kontrol | Takılınca çevrim sesi duyulur | - |
| 25 | Askılık: ceket, çanta, baret | Koridor, atölye | Baret alınır | - |
| 26 | Kupa, kül tablası, kalemler, yazı altlığı, kumpas | Masalar | Tutulur, atılır; cam, seramik, tahta ayrı ses verir | - |
| 27 | Dört çekmeceli dosya dolabı | Ofis, arşiv | Çekmece açılır, dosya okunur | - |
| 28 | Gazetelik | Kütüphane, yemekhane | Gazete alınıp okunur | Kendi gazete ve dergilerimiz konur |
| 29 | Tamir çantası, ölçü aleti, havya, lambalar | Atölye | Ölçü aleti gerçek değer gösterir | Kadran yazıları düzeltilir |
| 30 | Su sebili | Koridorlar | Basınca su akar, içilir | Marka plakası bizim olur |
| 31 | Kahve kazanı, tepsiler, kupalar | Yemekhane | Musluktan kahve dolar, seviye camı düşer | - |
| 32 | Mantar pano | Koridor, ofis | Notlar okunur | Yazılar baştan yazılır, hikâyeye bağlanır |
| 33 | Telsiz kulesi ayağı, kablolar, beton kulübe | Anten sahası | Kulübeye girilir (hedef) | Bozkır yerine Florida |
| 34 | Garaj ve gri-yeşil kamyonet | Motor havuzu | Kamyonet sürülür, garaj radyosu çalışır (hedef) | Gerçek marka biçimi değil, kendi tasarımımız |
| 35, 36 | Üs gece ve gündüz | Dış alan | Işık ve ıslak asfalt örneği; kule uçlarında kırmızı lamba | Bozkır yerine Florida |
| 37 | Ana lobi | Yönetim binası | Oda örneği | Plaka yazısı baştan yazılır; LED yok |
| 38 | Mürettebat barı | Yatakhane yakını | Oda örneği; radyo ve televizyon çalışır (hedef) | Gerçek içki markası ve dijital kahve makinesi yok |

## Sahibin prompt seti (26 Aralık 2026, 07:26), ortak stil eki
Photorealistic Unreal Engine 5 render, authentic 1957-1969 international spaceflight facility aesthetic, muted olive-gray painted concrete and brushed steel, worn walnut wood, subtle scuffs, dust and patina, realistic PBR textures, grounded everyday atmosphere, no museum display cases, no futuristic neon, sharp focus

Kod isteğinin karşılığı: tarih = `A9Media::Today`, radyo ve televizyon = `UA9MediaSet`, gazete = `UA9PaperWidget`. İkinci bir sistem kurulmaz.
