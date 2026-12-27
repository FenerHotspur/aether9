# MAY yakıt şirketi (sahibin isteği, 27 Aralık 2026 12:41)

Üç aynı garaj, üç tanker, bir hesap. Beyin `A9MaySim.h` (motordan bağımsız, sınaması `Tools/a9_may_sirket_test.cpp`), dünyadaki yüzü `A9ExpeditionCompany.cpp`, hortum `A9ExpeditionBowser.cpp`.
Helikopter pistinin yanındaki **MAY ve garajı şirketin değildir**: kendiliğinden hareket etmez, hiçbir işte kullanılmaz, oyuncunundur.

## Nasıl işler
| Parça | Kural |
|---|---|
| Müşteri | 9 depo. Her birinin yakıtı gerçekten azalır; depo %62'nin altına inince ve bir tanker yükü sığınca sipariş verir. |
| Anlaşma | Üç garaj fiyat verir (alış + yol + işçilik + kâr); çok işi olan pahalı verir. Ucuz olan alır. Devlet işinde kâr tavanlıdır. |
| Yakıt | Demiryolu rampasından toptan alınır; rampaya 8 saatte bir 10.000 galonluk sarnıç vagonu gelir. |
| Kamyon | Yolu gerçekten gider: sağ şerit, bölge hızı, kavşak, cebe geri giriş. Uzakta yalnız yeri hesaplanır. 260 km'de bir bakım. |
| Para | Her garajın kendi kasası: satış, yakıt, ücret (günde 9 saat, iki kişi), kira, bakım. |
| Fırlatma | 60 saatte bir. Rampada 21.000 L RP-1 yoksa fırlatma 12 saat bekler; kimse zarar görmez. |
| Oyuncu | Duran tankere biner, sürer, dolabın önünde E ile hortumu bağlar. İnip 45 m uzaklaşınca şoför devralır. Üç dakika yanında durup bir şey yapmazsan da devralır. |
| Bağlı şeyler | Üssün benzin pompası bu depodan verir, biterse pompa boştur. Demiryolunun mazotu biterse tren kalkmaz. |

## Sayıların kaynağı
| Sayı | Kaynak | Durum |
|---|---|---|
| Rafinerinin benzin fiyatı 1969 ortalaması 12,18 sent/galon | Minerals Yearbook 1969 (search.library.wisc.edu) | gerçek |
| Pompada 35 sent/galon, saatlik ortalama kazanç 3,22 dolar | EIA ve BLS, usgasgauge.com/gas-prices/history/1969 üzerinden | gerçek |
| Mazot 11, JP-4 10,5, RP-1 19 sent/galon; rampa payı; kira; bakım bedeli | kaynak bulunmadı | TAHMİN |
| Depo boyları ve günlük tüketim | - | kurgu, ölçüsü inandırıcı |

## Bilinen sadeleştirmeler
- Defter 12 kat hızlı akar (şirketin günü 2 saat); kamyon gerçek zamanda yürür. Oyun kapalıyken şirket durur.
- Gerçek bir Saturn V'e bundan çok daha fazla RP-1 gerekirdi; burada MAY yalnız tamamlama payını taşır.
- Kamyon başına tek cins yakıt. Tekerlekler dönmez (öteki araçlarda da böyle).
- Havaalanı henüz yok: "Cape airfield" helikopter pistinin deposudur. Kasaba istasyonuna yol yok; tren mazotunu üssün yükleme sahasında alır.
- Garaj başına görünen bir şoför var; yüzleri üssün kadrosundandır. Sahacı deftere yazılır, görünmez.
