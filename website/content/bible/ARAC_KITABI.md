# Araç kitabı (sahibin 21 sayfalık araştırması, 28 Aralık 2026 22:20)


| Bölüm | Bizde | Durum |
|---|---|---|
| 2.2 yay ve amortisör, taban takozu | dört tekerde yay, sönüm, dipte sertleşme | vardı |
| 7.3 havalı fren gecikmesi 0,28 sn | çekicide | kodda, denenmedi |
| 7.4 pim vuruşu | `AA9Lowboy::Join` | kodda |
| 7.2 bisiklet: Whipple dengesi, ters gidon | `A9BikeSim.h` | vardı; gidonun ölü ortası kalktı, geçti (bs1) |
| 7.5 vinç: sarkaç, devirme payı | `AA9Crane` | vardı; ele giden yanı kodda |
| 7.6 helikopter: geçiş titremesi, çökme halkası | `A9SkySim.h` | vardı |
| 7.7 uçak | oyunda uçulan uçak yok | gerekmez |
| 5.3 ekran kartı ayarları | Lumen, Nanite, sanal gölge kapalı | vardı |
| 8 kumanda düzeni | R2 gaz, L2 fren; vinçte R2 yukarı | vardı (`KUMANDA_KONTROL.md`) |

Alınmayan: Unreal'in hazır araç bileşeni (araçların kendi fiziği çalışıyor ve sınandı); çarpmayı sağ ve sol gövde motoruyla anlatmak (motorlar ağır ve hafif diye ayrılır, yön anlatmaz); `bTickPhysicsAsync` ayarlarının değiştirilmesi (fizik zaten sabit 120 adımda).


Çiftlikten limana 0 çarpmayla gitti. Takılmanın sebebi binince yüksekliğin sıfırlanmasıydı.
