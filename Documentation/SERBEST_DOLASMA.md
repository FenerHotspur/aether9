# Serbest dolaşma (sahibin isteği, 27 Aralık 2026 01:27 ve 01:30)
"Ben görevi kendim seçmek istiyorum, Red Dead Redemption gibi. Tamamen özgür dolaşmak istiyorum şehirde." / "Görevi ben kendim seçeceğim, cool bir beyaz harita... oradan görevi seçelim."
## Bulunan hata
Varsayılan "Basit" düzeyde (a9.Kolay 2) E tuşu "devam" sayılıyordu: hangarda bir şeye dokunan oyuncunun yürüyüşü bitiyor, kokpite oturtuluyordu. Bütün sınamalar a9.Kolay 1 ile yapıldığı için görülmedi. **Kural: oynanış sınaması varsayılan düzeyde (a9.Kolay 2) ve gerçek tuş girdisiyle (a9.Pad) yapılır.**
## Kurallar
- Yeni oyun çiftlik evinde, sabah başlar; beyaz harita açılır. Motosiklet yanındadır.
- Görev kendiliğinden başlamaz. Haritadan (M, yön tuşu aşağı) ya da rampa kapısında E ile seçilir.
- Yön oku yalnız oyuncu isteyince görünür (G, yön tuşu yukarı).
- Güvertede E üsse geri döndürür. Yeryüzünden kokpite sıçrama yoktur (sahibin kararı, 01:45): kapsüle yürüyerek girilir.
## Harita
Resim sahibin maketi (Gemini, istem sohbette), Content/Data/Media/harita.img; yuvalar ve üç dilde yazılar harita.txt. Bayrak görev, yuvarlak raptiye yer.
## Durum
Yazıldı; oyunda sınama sürüyor.
## Görünmez duvarlar (sahibin sorusu 01:51: "motoruma, bisikletime, yalın ayak her yere gidebilecek miyim")
Bugünkü sınırlar (koddan): kasaba 430 x 68 m; ev avlusu |y| 43 m, yolu 7,6 m; orman yolu |W| 6,6 m; demiryolu |W| 6,8 m; bölgeler arasında kararma. Hedef: orman ve tarla açık arazi, durduran şey ağaç gövdesi, su, çit. Sıra: orman, tarla, demiryolu, kasaba arkası, sonra bölge geçişlerinin kararmasız olması.
## Tek parça Dünya (sahibin kararı, 27 Aralık 01:52: "Full Open World yap oyunu Ay ve Mars gibi")
Hedef: bütün bölgeler (üs, orman, ev, kasaba, demiryolu, FUTURE CITY) aynı arazide; kararma ve görünmez duvar yok. Adımlar: 1) orman 28 m açık, gövdeler çarpar (yazıldı, oyunda denenmedi); 2) tarla ve kasaba arkası; 3) bölgeler arasında yürünür kır, oyuncunun çevresinde dizilen zemin ve ağaç; 4) araçla kararmasız geçiş.
Eski kayıt: SILO-4'te E de kokpite atıyordu (sahip 01:52); sebep aynı, her yürüyüş yerinde kalktı, gerçek tuşla sınanacak.
Adım 2 (27 Aralık, oyunda 02:13'te denendi: minibüsle üsten kasabaya kararmadan girildi, kasabadan ev yoluna yürünerek geçildi): kasaba üssün kuzey kapısına, ev yolu kasabanın ucuna bitişti (TownC 47,25/354,5; HomeC 47,25/2318,5). Aralarında kararma yok; kasaba kapıya 75 m kala kurulur. Güneş yeni yerine bir dakikada kayar.
Oyunda denendi (02:03): harita açılır, yön tuşuyla gezilir, seçim gider; SILO-4'te gerçek E tuşu yürüyüşü bitirmez; lagün ve silo varış yeri doğru; ormanın 24 m içinde yürünür (%1 düşük 86,6, 1280x720 editör).
Açık: tarlaların ve kasaba arkasının görünmez duvarları, orman ve demiryoluna kararmasız geçiş, FUTURE CITY.

## Açık dünya denetimi, ilk görev (28 Aralık 2026, 21:13'teki kuraldan sonra)
Kural: görev oyuncuyu hiçbir yerde tutmaz; iş, bırakıldığı yerde bekler.

| Bulunan | Düzeltme | Durum |
|---|---|---|
| Sabah yalnız bisiklete binilirse ilerliyordu; yürüyerek ya da başka araçla gelen oyuncuyu rıhtım tanımıyordu | Rıhtıma nasıl gelindiği önemsiz | kodda, denenmedi |
| Oyuncu uzaklaşınca telsiz her kırk saniyede bir söyleniyordu | 90 m'den uzaktaki oyuncuya kimse söylenmez | kodda, denenmedi |
| Uzakta bırakılan aracın altındaki arazi bellekten çıkınca araç düşebilirdi | Duran araç yerinde bekler, zemin geri gelince bırakılır | kodda, denenmedi |
| Haritadan aynı göreve basmak işi baştan başlatıyordu | İğne işin beklediği yere taşınır, basınca kalemle işaretlenir | kodda, denenmedi |
| Beyaz haritada bir yeri seçmek oraya ışınlıyordu | Yalnız kalem halkası; yol oyuncunundur | geçti (hr1, ad1) |
| El değişiminde (telsiz, telefon) oyuncu yeni kişinin yerine geçer | Oyunun kararı (ELDEN ELE), yalnız iş bitince ve oyuncu işin başındayken olur | kalır |

Sınama: `A9S_ad1` (işi zincirin ortasında bırak, 1,7 km uzaklaş, geri dön, araçların yerini ölç).
