# Yaşayan dünya kitabının projeye uyarlanması (sahip, 28 Aralık 2026 14:09)
Kaynak: `El_Kitaplari/Aether9_Living_World_Bible.pdf` (26 sayfa, hepsi okundu; GitHub'a gitmez). "Baştan sona oku, öğren, adapte et oyuna."

**Ana söz:** kişinin kimliği ve günü hafif bir kayıttır, herkes için sürer; bedeni yalnız oyuncunun yakınında vardır. İnandırıcılık sayıdan değil, küçük hareketten ve tepkiden gelir.

## Alınanlar
| No | Ne | Bizde ne var | Ne yapılacak | Ne zaman |
|---|---|---|---|---|
| 1 | Göz önce döner, baş 0,12 sn sonra, gövde 40 dereceden sonra | `A9CrewBody`: göz kırpma, bakış, baş sallama var | sıra ve gecikme eklenir | Connie |
| 2 | Nefes 0,20-0,28 Hz, herkeste ayrı; göz 2-6 saniyede bir kırpılır | kırpma var | nefes ve ağırlık değiştirme | Connie |
| 3 | Yaklaşan aracı duyan işçi kenara çekilir, farları gözüyle izler | yok | rıhtım ve teslim yerindeki kişiler | ilk görev |
| 4 | Yanından geçerken 7-10 kelimelik söz | telsiz sözleri var | rıhtımda kısa konuşmalar | ilk görev |
| 5 | Kuşlar korna, siren ve kalkışta havalanır (Reynolds 1987: ayrılma, hizalanma, toplanma) | `A9Ears`: tehlikede böcek ve kuş sesi susar, sonra geri gelir | gövdeleri de görünür: rıhtımda pelikan ve martı | ilk görev, sonra 9. aşama |
| 6 | Kişinin kısa belleği (en çok 8 olay), kalıcı bellekte yalnız önemli işaret | `UA9FloridaSave::Parts` | `Gorev/Agir/*` kaydı bunun ilk örneği; Gus, Ruth, Eddie, Walt okur | ilk görev |
| 7 | Beş adımlı dokunuş: yaklaş, uzan, değ, hal değişir, bırak | el sistemi var | kapı, kol ve düğmede sıra denetlenir | sürüyor |
| 8 | Oyuncu görmese de süren gün: 5 saniyede bir hesap; 80 m'de beden, 95 m'de geri | yok | 10. aşamanın temeli | 10 |
| 9 | Hava programı bozar: yıldırımda sığınma, yağmurda vincin durması | yağmur yok | yağmurla birlikte | 9-10 |
| 10 | Her bölgede türün bir taşıma sınırı; sayı kendiliğinden toparlanır | yok | hayvanlar | 9 |
| 11 | Timsah güneşin açısına göre güneşlenir; kurbağa alacakaranlıkta öter; rakun çöp ve narenciye yanında | kurbağa ve böcek sesi saate bağlı | hayvanlar | 9 |
| 12 | Sınavlar: 24 saat hızlı ileri, takılan kişi 0; 10 saniyede 0,5 m gidemeyen işaretlenir; GPU 21,3 ms, bellek 3.600 MB üstünde paket geçmez | `a9.Denet`, `a9.Bench` | bizim bellek tavanımız daha sıkı kalır: 3.200-3.500 MB | paketle |

## Bizim kuralımızla değişenler
- **Kalabalık sayıları (12 yakın, 40 orta, 200 + 600 uzak):** kitabın önerisidir, ölçü değil. Bizim kasabamız küçüktür; önce 1 kusursuz insan (Connie), sonra 4 görev insanı, sonra ölçerek çoğalır.
- **Mass Entity, StateTree, Smart Objects, ZoneGraph:** 10. aşamaya kadar alınmaz; bir kısmı deneyseldir. Bugünkü kişiler kendi C++ kodumuzla yaşar.
- **"PhysicsControl" ile kapı itme:** kapılarımız E ile açılır ve gerçek kütleyle çarpışır; el ile itme Connie'den sonra denenir.
- **Ay bölümü (11) ve robotlar (12):** korunan dünya, sahibin açık onayını bekler.
- **Doku havuzu 1.200 MB:** bizde 1.800; paketli ölçümden sonra karar.

## Kitapta düzeltilenler
- **Kahverengi pelikan 1967'de değil, 13 Ekim 1970'te** ABD listesine girdi (35 FR 16047; Federal Register 4 Şubat 1985). Kel kartal ilk listede, 1967'dedir. Oyunun başladığı Temmuz 1969'da pelikan henüz listede değildir.
- **Yeşil, Beyaz ve Siyah takımlar Kennedy'de değil Houston'daydı** (NASA, "50 Years Ago"); Apollo 11'de dördüncü, bordo takım da vardı. Cape'teki kalkış kontrolü roket kuleyi geçince görevi Houston'a verir. Bizim üssümüzde bu takım adları kullanılmaz.
- Kapaktaki dağlar yanlış: Florida düzdür (kural: "Honest terrain").
- GTA VI bilgileri yayıncı röportajlarına dayanır; bağlantılar burada tek tek açılıp doğrulanmadı.
