# Hareket, fizik ve çarpışma (sahibin kitabı, 28 Aralık 2026 21:29)
Kaynak: `Documentation/El_Kitaplari/OpenWorld_Engineering_Bible.pdf`, 17 sayfanın tamamı okundu. Yeni harita, yeni oda, yeni araç ya da yeni yürüyüş işi yapılmadan önce bu belgeye bakılır.
Kitap UE 5.3-5.5 için yazılmış; oyun 5.8.4'tür. Sayılar kendi ölçümümüzle karşılaştırıldı.

## Zaten böyle olanlar
| Kitap | Bizde |
|---|---|
| Lumen, Nanite, sanal gölge kapalı | kapalı |
| Basamak 35-42 cm, eğim 42-45°, tünek 8-12 cm | 42 cm, 47°, 10 cm |
| Fizik sabit adımla, kare hızından ayrı (60 Hz) | 120 Hz (`AsyncFixedTimeStepSize=0.008333`) |
| Tekerin altındaki zemin ışınla, süspansiyon ve lastik sınırı ayrı | `AA9Car` kendi modeli |
| İniş yeri süpürülür; kapı kapalıysa öbür kapı, arka, ön | `AA9Car::Leave` |
| Savrulan küçük cisimde CCD, tek gövde | `AA9Loose` |
| Yeri değişen eşya kayda yazılır | `UA9FloridaSave` |
| Kaya ve dik yüzeyde yan normalin yataylaştırılması (kitaptaki C++ örneği) | motorun kendi `UCharacterMovementComponent::SlideAlongSurface` işlevi bunu yapar; kopyası yazılmadı |

## Bu kitaptan alınanlar
| Ne | Nerede | Durum |
|---|---|---|
| Görünmez duvar taraması: gövde çevrede yürütülür, çarptığı yerde 12 cm içinde görünen yüzey yoksa yazılır | `a9.Duvar [m]`, sınama `A9S_kf1` | geçti (kf1, 22:07): altı yerde 66 bin adım, 604 çarpma, 9 görünmeyen; dokuzu da tek adımlık, sekizi bina köşesinde. Bakılacak: BkEv 118,5 / 71,0 (4 kez) |
| Oda sınaması: her odaya yürünebiliyor mu | `Tools/a9_yuru_sina.py` | çalışıyor |
| Zemin ayağa etki eder: çakıl, ot, kum | `AA9Walker::Step` | kodda, denenmedi |
| Su derinliği eğrisi ve yüzme sınırında 19 cm pay | `AA9Walker::Swim` | kodda, denenmedi |
| Düz tabanlı zemin denetimi (basamak kenarında batma olmaz) | `AA9Walker` | kodda, denenmedi |
| Aynı yürüyüş 30, 47 ve 60 karede aynı yere varmalı (±%2) | `A9S_kf1` | geçersiz: sınama sırasında gerçek kumanda oyuncuyu sürüyordu; sınama penceresi artık onu dinlemez, yeniden koşulacak |
| Zemini bellekten çıkan araç düşmez | `AA9Car::Tick`, sınama `A9S_ad1` | kodda, denenmedi |
| İnince basılı tuş ve çubuk bırakılır | `AA9Walker::Settle` | geçti (bs1, 22:54): bisikletten indikten sonra 6 sn'de 1 cm |

## Sırası gelince
- Ayak kayması ölçümü (yere basan ayak 8 cm/sn'den az kayar), ayak IK, hareket eşleme: Connie ve Eddie yapılırken. Önce tek kadın, tek erkek.
- Kumda ayak ve lastik izi (2048 px, yaklaşık 8 MB): ilk görev bittikten sonra, grafik belleği ölçülerek.
- Haritanın kenarı: düz görünmez duvar olmaz; deniz, bataklık ve yol kendisi durdurur ya da döndürür. 3 km haritanın dört kenarı denetlenecek.
- Uzun dayanma sınaması (dört saat): paketli v45'ten sonra.

## Alınmayanlar ve nedeni
- Chaos Vehicles, Modular Vehicles, GAS, Mass: çalışan kendi sistemlerimizin yerine geçerdi.
- Kar ve buz: Florida'da yok.
- Ağ ayarları: oyun tek kişiliktir.
