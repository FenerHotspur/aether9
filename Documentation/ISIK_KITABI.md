# Işık ve görüntü kitabının projeye uyarlanması (sahip, 28 Aralık 2026 13:45)
Kaynak: `El_Kitaplari/AETHER9_Lighting_Rendering_Bible.pdf` (19 sayfa, hepsi okundu; dosya GitHub'a gitmez). "Harfi harfine öğren ve projeye nasıl adapte edeceğimizin yolunu bul."

**Kitabın ana sözü bizim yolumuzla aynıdır:** ışık önceden hesaplanır (Alyx), gök her şeyi besler (RDR2), her sayı gerçek ışık ölçüsünden gelir, 4 GB kartta Lumen, Nanite ve VSM yoktur.
**Bizim farkımız:** Florida'nın göğü ve ışığı motorun Sky Atmosphere + SunPosition + Lightmass üçlüsü değil, kendi sistemimizdir (`A9SunSim.h`, dört kanallı ışık haritası). Güneşin yerindeki hata 0,013 derece; dört kanal sayesinde tek pişirme günün her saatinde geçerlidir. Bu yüzden motorun üçlüsüne DÖNÜLMEZ; kitabın ölçüleri bizim sisteme girer.

## Madde madde
| Kitap | Bizde bugün | Yapılacak | Sıra |
|---|---|---|---|
| 2.1 Alyx: ışık haritası bikübik süzülür | iki doğrusal süzme: geniş duvarda basamak ve leke görülüyordu | `ic_mal2` ışık haritasını bikübik okur | **1, yazıldı** |
| 2.1 Pişmiş temel; tek gürültüsüz sonuç | güneşin seken payı seyrek örneklenmişti (siren odası, bakkal lekeliydi) | sekme, güneşin değdiği yerlere konan ışıklarla hesaplanır (`a9_oda_pisir.py sekme`) | **1, pişiyor** |
| 6.A Kuru beton: pürüz 0,75-0,90, yansıtma 0,20-0,30 (eski); asfalt 0,85-0,97 ve 0,04-0,18 | beton 0,86 pürüz; renk yer yer 0,43: eski beton için fazla açık | `Tools/a9_malzeme_denet.py`: bütün yüzeyleri bu tabloyla karşılaştırır, dışarıda kalan düzeltilir | 2 |
| 5.1, Şekil 1: güneş 100.000 lx, gök 20.000 lx, gün batımı 400 lx, dolunay 0,15 lx | güneş ve gök kendi ölçeğinde; oranlar kitapla karşılaştırılmadı | oranlar ölçülür: açık öğlende güneş/gök yaklaşık 5/1, gün batımında 1/250 | 2 |
| 5.3, Şekil 3: göz önce hızlı (koni), sonra yavaş (çubuk) alışır | `AA9Sky::Eye` tek hızlı eğri | iki evreli eğri, oyun süresine sıkıştırılmış; aydınlığa saniyeler | 2 |
| 4: temas gölgesi 0,03-0,05 | güneşte kapalı | kahraman araçlarda ve elde denenir, süresi ölçülür | 2 |
| 6.A, 10.3: ıslaklık 0-1; ıslak asfalt 0,06-0,08, nemli pürüz 0,35, su birikintisi 0,03 | yağmur yok | `MPC_FL_Hava`'ya "Islak"; yol, beton, araç aynı sayıyı okur; birikinti gerçek çukurda | 3 (ilk görevden sonra) |
| 8: tek olay kaynağı; ses = uzaklık / 343 | sesin gecikmesi var (`A9Ears`); şimşek yok | fırtına: ışık önce, gök gürültüsü uzaklığa göre sonra | 3 |
| 10.2 Gün batımı: güneş 2-8 derece, ozon 25 km, ışık huzmesi | ozon var; huzme yok | ince huzme, yalnız güneş alçakken | 3 |
| 10.3 Lamba renkleri: sodyum 2.200 K, cıva 5.500 K, IES | sokak lambaları tek renk | dönem lambaları ayrılır; ışık dağılımı modelden | 3 |
| 9: 4 GB payı: doku 1.550, pencereler 500, ışık haritaları 400, geometri 300, boşluk 400 MB | havuz 1.800 MB; eski şehir 3.117 MB ölçüldü | v45 ölçümü bu altı kaleme ayrılır; havuz ondan sonra karara bağlanır | paketle |
| 9: 47 FPS için 21,28 ms; geçiş geçiş pay | toplam ölçülüyor | `ProfileGPU` dökümü pay tablosuna yazılır | paketle |
| 2.1 Uyarlanır çözünürlük: ekran kartı yüzde 70-90 arası | %80 sabit; kademeli düşüş yalnız konsol profillerinde açık | PC'de de denenir | paketle |
| 9.1 Forward + TAA denemesi | deferred | motorun bütün gölgelendiricileri yeniden derlenir, kendi malzemelerimiz deferred'a göre: yalnız bir KOPYADA denenir | sonra |
| 4 Yansıma yakalama, kutu düzeltmeli | iç mekânlarda var (`ic_mal2`, `yansi`) | yeni her odada sürer | sürüyor |
| 6.B-6.D, 10.5, 10.6, 10.7, 10.9: Ay, kapsül, vizör, Ay'dan Dünya | korunan dünya; DSKY ve ibreler onaylı | **dokunulmaz**, sahibin açık onayı gerekir | bekler |
| 9.2 Üç kademe (orta ve güçlü kartlar) | tek profil | temel profil bittikten sonra | sonra |

## Kitapta düzeltilen ya da denenmeden alınmayacak yerler
- 10.5'teki `pow(saturate(dot(V, -L)), 8)`: L malzemede ışığa doğru bakan yönse (yaygın kullanım) işaret terstir; parlaklık güneşin karşısında değil güneş yönünde çıkar. Doğrusu `dot(V, L)`: göz ile güneş aynı yandayken 1 olur.
- 10.1'deki saat dilimi -5 kış saatidir. Temmuz 1969'da Florida yaz saatindeydi (-4); bizim sistem bunu zaten hesaplar.
- 5.3: dolunayın 40 katı, kitabın kendi 0,15 lx değeriyle 6 lx eder; kitap 2-4 lx yazıyor. Kaynağına bakılmadan sayı alınmaz.
- Şekil 1'de alacakaranlık ve Dünya ışığı aynı 3 lx için farklı EV yazar (0,4 ve 0,3): yuvarlama, sonuca etkisi yok.
- Kitap UE 5.4/5.5 içindir, biz 5.8.4'teyiz: `r.TonemapperFilm`, `r.LightFunctionAtlas`, MegaLights satırları 5.8'de denenmeden kullanılmaz.
- "CONFIRMED" etiketleri kitabın kendi değerlendirmesidir; kaynaklar tek tek açılıp doğrulanmadı.
