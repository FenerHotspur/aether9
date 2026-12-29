# Araç kitabı (sahibin 21 sayfalık araştırması, 28 Aralık 2026 22:20)

Tamamı okundu. PDF yalnız yerelde (`El_Kitaplari`). Dokunma bölümü: `DOKUNMA_MOTORU.md`.

| Bölüm | Bizde | Durum |
|---|---|---|
| 2.2 yay ve amortisör, taban takozu | dört tekerde yay, sönüm, dipte sertleşme | vardı |
| 2.3 birleşik kayma | motosiklette tam eğri (tepe ve kayma); arabalarda yalnız sınır, tepe sonrası düşüş yok | sırada: arabaya yumuşak eğri |
| 2.5 kampana fren, ABS yok, ısınınca zayıflama | `AA9Car::Shoe`: 60 mil/saatten duruş araba 54 m, boş çekici 82 m (FMVSS 121 sınırı 94,5 m); 260 C üstünde tutuş azalır | kodda, masada hesaplandı, oyunda denenmedi |
| 7.3 havalı fren gecikmesi 0,28 sn | çekicide | kodda, denenmedi |
| 7.4 dorse freni çekiciden geç tutar, makaslama | dorse 0,42 sn gecikmeli | kodda; makaslama sınaması sırada |
| 7.4 pim vuruşu | `AA9Lowboy::Join` | kodda |
| 7.2 bisiklet: Whipple dengesi, ters gidon | `A9BikeSim.h` | vardı; gidonun ölü ortası kalktı, geçti (bs1) |
| 7.5 vinç: sarkaç, devirme payı | `AA9Crane` | vardı; ele giden yanı kodda |
| 7.6 helikopter: geçiş titremesi, çökme halkası | `A9SkySim.h` | vardı |
| 7.7 uçak | oyunda uçulan uçak yok | gerekmez |
| 7.8-7.10 uzay, Ay aracı, Mars | korunan alan | sahibin ayrı onayı gerekir |
| 5.3 ekran kartı ayarları | Lumen, Nanite, sanal gölge kapalı | vardı |
| 8 kumanda düzeni | R2 gaz, L2 fren; vinçte R2 yukarı | vardı (`KUMANDA_KONTROL.md`) |
| 10 sınamalar: 47 ve 60 karede aynı duruş mesafesi (%1,5) | senaryo yazılacak | sırada |

Alınmayan: Unreal'in hazır araç bileşeni (araçların kendi fiziği çalışıyor ve sınandı); çarpmayı sağ ve sol gövde motoruyla anlatmak (motorlar ağır ve hafif diye ayrılır, yön anlatmaz); `bTickPhysicsAsync` ayarlarının değiştirilmesi (fizik zaten sabit 120 adımda).
MAY'in freni ve sürüşü değiştirilmedi.

## Geçen araçlar (29 Aralık 2026 05:25, oyunda GÖRÜLDÜ: ge2)
Far, stop ve ön sinyalin camı parlar (`M_FL_Lamba`), dönüşe 45 m kala sinyal verilir (dakikada 85), arkada sinyal kırmızıdır (1960'ların Amerikan arabası). Geçen kamyonet Motor Pool 08'in parçalarından kurulur, kapısında numara yoktur, tekeri döner. Park eden arabalar bekler: eldeki sedan ve steyşın modelleri standardın altında, iyi model yapılmadan konmaz.

## Motosiklet (29 Aralık 2026 07:53, oyunda GÖRÜLDÜ: mt4)
Çiftlikten limana 0 çarpmayla gitti. Takılmanın sebebi binince yüksekliğin sıfırlanmasıydı.
