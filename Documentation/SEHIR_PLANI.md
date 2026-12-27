# Kasaba planı: PORT HALCYON (sahibin isteği, 26 Aralık 2026 12:23)

Tam istek: `Documentation/gorev_sehir_2026-12-26.txt`. Resimler: `Kaynak_Varliklar/Paketler_2612/sehir/` (asılları yalnız bu bilgisayarda). Kasaba, adı ve haritası **kurgudur**; gerçek yer, dükkân ya da marka adı kullanılmaz.

## Gerçek kaynaktan alınanlar
| Gerçek bilgi | Kaynak | Oyunda karşılığı |
|---|---|---|
| Cocoa Beach 1950'de 246, 1960'ta 3.475, 1970'te 9.952 kişi | Wikipedia (Cocoa Beach) | kasaba yeni ve acele büyümüş: eski ahşap bakkalın yanında yeni beton motel |
| Uzay adlı işyerleri ve renkli neonlar, uçuşlardan sonra geçit törenleri | UCF, Cocoa Beach Centennial | dükkân adları, sönük geçit süsü, neon |
| Titusville'in tarihî merkezi tek bir caddenin çevresinde, çoğu 1920'lerden | NPS, National Register kaydı | eski taş iki katlı dükkânlar caddenin bir ucunda |
| 15 Temmuz 1969'da Titusville sokakları dev bir otoparka dönmüştü | Houston Chronicle, 16.07.2019 | fırlatmadan önceki akşam cadde araba ve kampçı dolu |
| Apollo 11 kalkışında camlar kırılacak sandıran sarsıntı | National Geographic | kalkış kasabadan duyulur, camlar titrer (ses uzaklığa göre geç gelir) |
| KSC'nin güneyindeki iki şeritli yol iş çıkışında tıkanırdı | NASA SP-4204, bölüm 14-4 | vardiya bitince üs yönünden araba dizisi |

## Yer
Üssün kuzey kavşağı -> **ana cadde (280 m)** -> mısır yolu -> Thomas'ın evi. Kasaba evden görünmez; ev yalnız kalır. Ev gibi ayrı bölgedir: girince kurulur, çıkınca kaldırılır. Üssün belleğine eklenmez.

## Semtler ve sıra
Bir parti oyunda sınanmadan sonrakine geçilmez.
1. **Ana cadde ve yol kenarı şeridi** (istek 1 ve 4): motel, lokanta, tamirhane, benzinci, bakkal, nalbur; telefon kulübesi, posta kutusu, içecek dolabı, yangın musluğu, trafik ışığı, lambalar. ŞİMDİ
2. Bunlardan girilebilir olanlar: lokanta, bakkal. Telefon çalışır (evi arar).
3. Hayat: vardiya trafiği, dükkâncılar, garson, pompacı, bir aile, bir çiftçi; saatleri olan işler.
4. Fırlatma akşamı: otopark dolu, radyo, balkonda bekleyenler; kalkış uzaktan görünür.
5. Konutlar, okul, kilise, klinik. 6. Kıyı ve iskele. 7. Mühendislik ve depo semti. 8. Park ve sinema.
9. Yıllara göre değişim: 1957 (bakkal ve benzinci), 1963, 1969, 1975 (boş dükkânlar). Aynı binalar, değişen yüzler.
Üs ve güvenlik kapısı (istek 10) ile kırdaki ev (istek 9) zaten var.

## Teknik sınır
RX 560X 4 GB, 47-60 FPS, Lumen ve Nanite yok. Ana cadde: en çok 60 bin üçgen, tek 2048 bina dokusu, tek 1024 sokak eşyası dokusu, araçlar üstekilerin aynısı (kopya çizim). Ölçülmemiş hiçbir sayı "tuttu" diye yazılmaz.

## Dönem notu
Resimdeki polis arabası 1972, servis aracı 1970'ler tarifli. Oyun 1969'da: biçimleri 1966-69'a çekilir, marka yoktur.

## Durum (26 Aralık 2026, 16:46)
| Parça | Durum |
|---|---|
| Ana cadde, dükkânlar, sokak eşyası, tabelalar | oyunda görüldü |
| Trafik, park etmiş arabalar, insanlar | oyunda görüldü |
| Gardenia Lane (8 ev) | oyunda görüldü, gündüz ve akşam; çimeni düzeltiliyor |
| Halcyon Park ve kafe köşesi (Kafe, Tuğla, Sinema) | kuruldu, geçerli kare henüz yok |
| Devriye arabası | derlendi, görülmedi |
| Oyuncunun çevresinde canlı çimen | derlendi, görülmedi |
| Kilise (çanı üç kişi için üç kez çalar), ilkokul ve bahçesi, sağlık ocağı, itfaiye | model ve kod yazıldı, derlenmedi |
| Girilebilir lokanta ve bakkal, telefon, sokak müzisyenleri, kıyı ve iskele, mühendislik ve depo semti, yıllara göre değişim | YAPILMADI |

# Büyük plan (sahibin isteği, 27 Aralık 2026 13:17)
Tam istek: `gorev_sehir_plani_2026-12-27.txt`. Kaynaklı belge: https://claude.ai/artifact/JwTKGAKNb7fPMUh9dPjxy3 . Harita: `Referans/port_halcyon_arazi.png` (`Tools/a9_sehir_harita.py`). Yer: tünel ekseninin Y'si, metre.
| Y | Semt | Eklenecek |
|---|---|---|
| 130-190 | üssün kapısı | bekçi kulübesi, bariyer, ziyaretçi otoparkı |
| 192-345 | Gardenia Lane | arka bahçe, çamaşır ipi, çim hendek |
| 349-475 | çarşı | iki arka sokak (kasaba ekseni y = +-30, 3,6 m), çöp, mal kapısı, direkler |
| 411 doğuya | kıyı | Pine Street (kasaba x 57), iskele, mangrov |
| 461-602 | kamu | karakol (itfaiyenin yanı) |
| 640-860 | yol kenarı şeridi | süpermarket, hamburgerci, çamaşırhane, galeri, motel |
| 930-1160 | hafif sanayi | depolar, kereste, trafo, su kulesi |
| 1190-1330 | karavan parkı | 24 yer |
| 1375-1490 | FUTURE CITY | ikinci ev tipi; satılık levhaları (1969'da 2.500 satılık boş ev) |
| 1560-2000 | narenciye | bahçe, paketleme evi |
Sıra: 1 arka sokaklar ve ağaçlar (çınar -> meşe, sabal); 2 kapı ve karakol; 3 kıyı; 4 şerit; 5 sanayi, karavan; 6 narenciye, FC; 7 batı demiryolu. Mısır yolu sahibi sevdiği için kalır.
World Partition ve Data Layers kullanılmaz: dünya kodla kurulur ve çalışır.
