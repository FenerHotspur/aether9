# Euro Truck Simulator 2 ve American Truck Simulator'dan öğrenilenler (sahip, 30 Aralık 2026 00:40)

## Zaten bizde olan
| Onlarda | Bizde |
|---|---|
| Tork eğrisi noktalardan okunur, arası doğrusal | `AA9Car`: 10 noktalı eğri; çekicide 10 ileri vites, basamağı 1,30 |
| Hava basıncı, düşünce fren kendi tutar | kompresör 100-120 psi arasında çalışır, 60'ta zil, 40'ta yaylı fren (`A9HeavyTruck.cpp`). Onlarda bu ayrı bir ayardır, bizde her zaman gerçektir |
| Yük ağırlık merkezini taşır | `AA9Lowboy::Weigh`: motorun gerçek kilosu ve yeri |
| Pim bağlantısı, ayak, hortum | `Join`: pim vuruşu, geç tutan dorse freni |
| Yol olayları (geyik) belli yerde olur | geyik geçişi; sert duruş zinciri gevşetir |
| Kabin sesi dışarıdan ayrıdır | `A9CabEffect` |

## Alınanlar
| Onlardan | Bizde ne olur | Durum |
|---|---|---|
| Yola çıkmadan yürüyerek bakış (rapor: iki oyunda da yok, en büyük eksik) | Kelepçe, su, hortum, zincir, ayak, lamba: hepsi ayrı parça ve elle bakılır. Bakılmayan sonradan yolda sorun olur; liste ekranda değil, torpidodaki kâğıttadır | parçalar var, kâğıt YAPILACAK |
| Kantar istasyonu: dingil ağırlıkları | Üssün girişinde kantar: her dingilin yükü fişe yazılır. Motor dorsede yanlış yere konduysa fiş gösterir; fiş BAY 3'te kanıt olur | TASARIM; ağırlık verisi hazır |
| Yük bağlama: dönemeçte gevşerse yük kayar (rapor: onlarda yok) | zincir gerginliği var; gevşek zincirle yükün gerçekten kayması denetlenecek | YAPILACAK |
| Ustaca yanaşmanın karşılığı puan değil iştir | BAY 3'e düz yanaşan, vincin arabasını az yürütür; eğri yanaşan uzun uğraşır | BAY 3 sınaması ile ölçülecek |
| Motor freni ve vites düşürerek yavaşlama | uzun inişte kampana ısınmaz. Florida düz: yalnız köprü ve rampa yolunda işe yarar | motorun geri torku denetlenecek |
| Kalkışta debriyajla birlikte devir yükselir | ağır yükle kalkışın hissi ve sesi | ak ve tam3 kayıtlarından dinlenecek |
| Yol olayı ancak uygun yerde çıkar: genişlik, dönemeç, önünde en az 35 m boş yol | geyik ve geçen araç için aynı sınır yazılı kural olur | KURAL oldu |
| Görünmeyen sürücüler yalnız hesapla yaşar | uzaktaki kişi ve aracı veriyle ilerler; yakına gelince beden bulur | `YASAYAN_INSANLAR.md` ile aynı |
| Uykusuzluk | ceza ve kararma yok; Earl esner, radyoda Gus fark eder | düşük öncelik |
| Haritada olmayan gizli yollar | haritaya oyuncu kendi raptiyesini takar | var |

## Alınmayanlar
- Kredi, garaj satın alma, şoför tutma, puan ve beceri ağacı: seviye ve para döngüsü yok (kural).
- Dijital ayna, şerit yardımı, uyarlamalı hız sabitleme, ABS: 1969'da yoktu.
- Hazır araç bileşeni (Chaos Wheeled Vehicle), Mass Entity trafiği: kendi fiziğimiz çalışıyor ve sınandı.
- Kıtayı küçültme (1:19): haritamız gerçek ölçüdür. Yolun kısa olması olayla ve görüntüyle karşılanır.
- 120 Hz direksiyon kuvveti: sahibin kumandası gamepad; `DOKUNMA_MOTORU.md` geçerli.
- Çok oyunculu ve sunucu: kapsam dışı.
