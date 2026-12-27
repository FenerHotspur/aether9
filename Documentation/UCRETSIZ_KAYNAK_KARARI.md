# Sahibin üç raporu: ne alındı, ne zaman, ne alınmadı (27 Aralık 2026 19:24)
Raporlar: "UE5 Built-In Ecosystem Audit" (66 kayıt), "Free Asset Master Catalogue" (134 kayıt), "Free Asset Research Report" (11 sayfa). Sahibin isteği: "raporlardan işine yarayanları projeye ekle".
Kural: indirme gerektirmeyen motor araçları doğrudan kullanılır. İndirilecek her şey için ad, kaynak ve boy önce sahibe yazılır. Kullanılmayan eklenti açılmaz: açılış süresi ve bellek yer.

## Şimdi eklendi
| Araç | Nerede | Ne işe yarıyor |
|---|---|---|
| GeoReferencing (motorda, yalnız düzenleyicide) | `a9_fl_kur.py` `cografya()` | haritanın her kuruluşunda evin ve lokantanın enlem/boylamını motorun kendisi hesaplar; bizim koordinatımızla karşılaştırılır. Bu denetim güneşin 28,6 derece enlemle hesaplandığını gösterdi; doğrusu 28,3957 (düzeltildi) |

## Zaten kullanılanlar
Enhanced Input, Python düzenleyici betikleri, World Partition, Niagara, gerçek güneş hesabı (SunSky yerine kendi, PyEphem ile sınanmış hesabımız), USGS 3DEP arazi, City Sample, Downtown West ve Rural Australia (diskte).

## Aşamasında kullanılacaklar (indirme yok)
| Aşama | Araç | İş |
|---|---|---|
| 6 | Niagara Fluids, Flipbook Baker | fırlatma dumanı bir kez hesaplanır, hafif resim dizisi olarak oynar |
| 6 | HABS/HAER ölçülü çizimleri, NASA 3D (kamu malı; logo ve arma kullanılmaz) | kule ve montaj binasının ölçüsü, sürünen taşıyıcı |
| 7 | Chaos Vehicles | bizim araç fiziğiyle yan yana ölçülür; daha iyiyse alınır, MAY'e dokunulmaz |
| 10 | StateTree, Smart Objects, Mass Entity, ZoneGraph | insanların günlük işleri, oturacak yerin ayrılması, trafik |
| 10 | Pose Search, Animation Locomotion Library | ayak kaymadan yürüme, dönme, durma |
| 11 | Audio Modulation, Soundscape | kalkışta telsizin geri çekilmesi, bataklık ve kıyı seslerinin saate göre değişmesi |
| 11 | Unreal Insights | bellek ve kare süresi denetimi |

## Sahibin eliyle (Fab hesabı gerekir, ücretsiz)
| Paket | Aşama | Neden |
|---|---|---|
| Game Animation Sample (500+ hareket) | 10 | Connie ve öteki insanların yürüyüşü |
| Epic Niagara Examples Pack | 6 | roket alevi, duman, kıvılcım başlangıcı |
| Megascans: beton, sıva, pas, kum lekeleri (yalnız seçilenler, 2K) | 5, 6 | yakın yüzeyler |

## Alınmadı, nedeni
- **MetaHuman**: rapor en az 8 GB ekran belleği yazıyor; bizim kart 4 GB. Connie için ya hafif kademesi ya da MPFB2 (CC0) denenecek; ikisi yan yana gösterilir.
- **Forward Shading**: bütün malzemeleri, Ay ve Mars'ınkileri de yeniden derler. Koruma kuralına aykırı.
- **Water eklentisi, Volumetric Cloud, Cesium, PCG**: denizimiz, bulutumuz ve ölçülmüş arazimiz çalışıyor; bitki rastgele dağıtılmaz.
- **Lyra, ALS, Mountea, FlowGraph, DlgSystem, SPUD**: çalışan sistemlerimizin yerine geçer; "Do not replace functioning features".
- **Ticari kullanımı yasak olanlar**: BBC Sound Effects, Bandai Namco, SFU, NC işaretli Sketchfab modelleri, Smithsonian A7-L taraması.

## Raporda güncel olmayan
UE 5.9 için "Preview 1" yazıyor; 5.9 10 Aralık 2026'da çıktı. Proje 5.8.4'te kalıyor.

## Fab kütüphanesi (27 Aralık 2026 19:55)
Sahip kendi hesabıyla girdi; sayfada 194 ürün yazıyor, 186'sının adı okundu, eksik 8'in çoğu Epic uygulamasının yerel listesinden biliniyor (beş Edith Finch paketi). İşe yarayan 61 paket aşamasıyla `FAB_KUTUPHANE.csv`'dedir. Ayrım ada göredir: resmine ve lisansına bakılmadan hiçbiri "uygun" sayılmaz.
Kalanı alınmaz: ortaçağ ve fantezi, soğuk iklim ağaçları, bilimkurgu, silahlar, çizgi biçimli olanlar. "FREE 4x4km Coastal Landscape" da alınmaz: arazimiz ölçülmüş gerçek yerdir.
