# Florida'nın tek göğü (sahibin görevi, 27 Aralık 2026 17:52)
Görev metni: `gorev_gunes_2026-12-27.txt`. Ay ve Mars haritalarının ışığı bu sistemin DIŞINDADIR ve değişmez.
**Kural (18:09): "Önceki haritada gün anında öğlene, akşama dönüyordu, onu görmek istemiyorum."** Saat hiç atlamaz. Bir gün iki saattir (12 kat). Tek istisna: oyuncu uyur, gözü kapalıdır. `a9.Hava saat` yalnız test komutudur.

| Ne | Nasıl | Kaynak | Kesinlik |
|---|---|---|---|
| Güneş'in yeri | `A9SunSim.h`, 28,6° K 80,6° B, gerçek tarih, kırılma | Meeus; PyEphem ile 1.472 anda karşılaştırıldı | en büyük fark 0,013° |
| Ay'ın yeri ve evresi | aynı | aynı; 1.485 an | en büyük 0,364°; evre 0,003 |
| Yaz saati | nisanın son pazarı - ekimin son pazarı | Uniform Time Act, 1967-1973 | gerçek kural; öteki yıllar için YAKLAŞIK |
| Gök rengi | Rayleigh + Mie + ozon, tek saçılma; çoklu saçılma yaklaşık ve renklendirilmiş | Bruneton 2008, Hillaire 2020 katsayıları | BASİTLEŞTİRME |
| Göğün ve dolgunun gücü | SkyGain 1,12, FillGain 2,3, Ay 8 kat | görüntü kararı | ölçü DEĞİL |
| Gözün alışması | ışığın 0,58. kuvveti, karanlıkta 0,22 | görüntü kararı | ölçü DEĞİL |
| Bulut | 1000-2600 m, yazın günlük gidişi (sabah açık, ikindi yığılma) | Florida deniz meltemi iklimi | biçim gürültüden; belirli bir günün göğü değil |
| Yıldızlar | 108 parlak yıldız gerçek yerinde | PyEphem listesi | sönükler ve Samanyolu dolgu: UYDURMA yerler, gerçek dağılım |
| Sıcaklık | aylık en düşük/en yüksek, gün eğrisi | NOAA normallerine yakın, yuvarlanmış | YAKLAŞIK, kaynak dosyası bağlanacak |
| Rüzgâr | gündüz denizden 100°, gece karadan 230° | meltem düzeni | YAKLAŞIK |

Tek kaynak `A9SkyState.h`: gök, güneş ışığı, bulut gölgesi, toprak, yol, deniz, evin dışı ve içi, ses aynı `FState`'i okur (`MPC_FL_Hava`). Ortada başka güneş yoktur; haritada iki yönlü ışık bulunursa kayda hata yazılır.
Evlerin içi: ışık haritası R gök, G doğu güneşinin sekmesi, B batı güneşinin sekmesi, A lambalar; doğrudan güneşi oyundaki gerçek ışık camdan sokar.
Testler: `Tools/testler/gunes_sina.cpp/.py`, `Tools/testler/gok_oniz.py` (önizleme, oyun resmi değildir).
Henüz yok: yağmur ve fırtına, bitkilerin rüzgârı saatten alması (bitkiler 9. aşama), sokak lambaları (5. aşama), gökkuşağı.
Araçlar (sahibin sorusu, 18:14: "araçlarda da olacak mı, MAY kokpitinde, truck'ta"): evet. Bugün: aynı güneş camdan girer, malzemeler gündüz-gece değerini aynı gökten alır. 7. aşamada araç araç: kabinin pişmiş ışığı (R gök, G/B aracın kendi ekseninde soldan ve sağdan güneş, A gösterge ve tavan lambası), aracın yönüne göre ağırlıklanır. MAY'ın görünüşü ve sesi değişmez; onayı sahibindedir.
Sahibin sözü, 27 Aralık 2026 18:38: "Half-Life Alyx seviyesi grafik, mekanik ve ses iyileştirmeler için bazı şeyler esnetilebilir." Uygulama (ona yazıldı): kare hızı payı (en az 60 FPS), bellek hedefi (4 GB içinde) ve süre esner; gerçek arazi, dönem doğruluğu, Ay/Mars koruması, satın alma onayı ve test dürüstlüğü esnemez.

## Yaz sağanağı (29 Aralık 2026, Ada; sahip 04:45 "yeni şehri mükemmel hale getir")
Haziran-eylül, çift günler, ikindi (15.1-16.6 arası başlar, 33-51 dakika sürer); 16 Temmuz açıktır. Bulut 54 dakikada toplanır, ışık onda bire iner, yağar, yer ıslanır, güneşte yaklaşık 35 dakikada kurur. Kod: `A9SkyState.h StormAt`, `AA9Sky::Weather`; yüzey: `a9_fl_gokhlsl.py YUZ` (bl2.w ıslaklık, yz.w yağış, ga.w çatı altındaki kuru yarıçap).
KABUL: gün aşırı düzen kıyı Florida'sının olağan yazıdır; 1969'un o günlerinin ölçülmüş hava kaydı DEĞİLDİR ve öyle sunulmaz. Eksik: gök gürültüsü ve şimşek, kendi yağmur sesi (şimdilik eski üssün çelik güverte yağmuru), silecekler. Yalnız malzemesi yeniden kurulan yüzeyler ıslanır.

## Şimşek (29 Aralık 2026 05:28, oyunda DENENMEDİ)
Sağanak bulutu toplanınca 16-48 saniyede bir, 2,5-9 km uzakta. Bulut ve yer bir an aydınlanır (iki darbe, 0,16 sn arayla), gürültü uzaklık / 343 m/s sonra gelir. Ses gerçek kayıttır (ABD Ulusal Parklar Servisi). Yakına düşmez: eldeki kayıtlar uzak göktür. KABUL: darbe süresi ve parlaklığı, ölçülmüş değer değildir. Sınama: `a9.Hava simsek 2500`.
