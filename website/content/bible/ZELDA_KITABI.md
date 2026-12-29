# Breath of the Wild ve Tears of the Kingdom'dan öğrenilenler (sahip, 30 Aralık 2026 00:38)
Alınan düşünme biçimidir. O oyunların kodu, modeli, sesi, adı, sihirli gücü ve görüntüsü alınmaz.

**Ana söz:** her olay için ayrı senaryo yazılmaz; az sayıda kural her yerde aynı işler ve oyuncu çözümü kendisi bulur.

## Kural çizelgesi: etken x malzeme
Zelda'da ateş, su, elektrik ve rüzgâr malzemenin hâlini değiştirir; malzeme malzemeyi doğrudan değiştirmez. Bizim etkenlerimiz gerçektir ve hepsi zaten ölçülür. Boş kutu doldurulmadan önce kaynağa bakılır; sihir girmez.
| Etken | Metal | Kâğıt | Yiyecek | İnsan ve araç | Hassas yük |
|---|---|---|---|---|---|
| Güneş, sıcak | kap havanın sıcaklığına uyar (var), doğrudan güneş sayılmaz | - | dondurma erir (var) | motor suyu, fren kampanası (var) | sıcakta kabın basıncı artar (var) |
| Yağmur | - | açıkta kalan kâğıt ıslanır (YOK) | satış durur (var) | fren mesafesi uzar (YOKTU; 30 Aralık 00:45'te yazıldı, iş 173 ile ölçülecek) | kapağı açık kaba su girer (YOK) |
| Rüzgâr | helikopterin yükü sallanır (var); rıhtım vincinin yükünü rüzgâr itmez (YOK) | bırakılan kâğıt uçar (YOK) | - | uzun dorse yan rüzgârda itilir (denetlenecek) | rüzgârda vinç işi bekler (kural var, işareti yok) |
| Durgun elektrik | tel takılınca boşalır (var) | - | - | dokunan eli çarpar (var) | kuru gazda birikir (var); nemli günde az birikir (yazıldı, iş 173) |
| Ağırlık | tartı, vinç, transpalet, forklift aynı kiloyu okur (var) | - | - | yük arkadaysa ön tekerler hafifler (var) | gevşek vida sarsıntıda öter (var) |

## Görev tasarımı
| Onlardan | Bizde | Durum |
|---|---|---|
| Sonuç denetlenir, yöntem değil | Kap kamyonda, mühürlü, kuru ve topraklıysa iş tamamdır; forkliftle mi, vinçle mi, transpaletle mi gittiği sorulmaz | manifesto kanıtı makinelerden okuyor (var). Her görev bu soruyla sınanır: "İkinci bir yolu var mı?" |
| Görev listede değil dünyada durur: duman, ışık, yolcu | `GOREV_KESFI.md` ile aynı | kural |
| Kişiden önce iş tasarlanır (tabelayı tutan adam: küçük, hızlı fizik işi) | Yol kenarında bir iki dakikalık işler: patlak tekerlekli bisikletli, düşen tabela, çamura batmış el arabası. Oyuncunun taşıyabildiği eşyayla çözülür | TASARIM |
| Uzun yan hikâyede yer gözle değişir | Yapılan iş iz bırakır: dolan raf, boyanan kapı, yanan yeni lamba | kısmen (tahta, fiş, defter) |
| Bütün fiiller güvenli, küçük bir yerde öğretilir | Gazete turu ve Earl'ün çiftliği: tut, bırak, fırlat, kapı aç, sür, park et, kilitle, tart | denetlenecek: vinçten önce hangi fiil hiç kullanılmıyor? |
| Gerekenden iki kat çok fırsat, eksiksiz toplama baskısını kaldırır | Ay hazırlığının her şartı en az iki ayrı işle kazanılır | `AY_HAZIRLIK.md` ile bakılacak |

## Haritanın biçimi
- **Üç boy üçgen:** büyük siluet yol gösterir, orta olan arkasını saklar, küçük olan adımı ayarlar. Florida düzdür ve arazi uydurulmaz: bizde bu işi bina, vinç, su kulesi, ağaç sırası ve raf görür.
- **Dikdörtgen:** bir yeri tümüyle saklar, köşe dönülünce açar. Kompleksin binaları buna uygundur.
- **Yarışan çekimler:** yol üstünde aynı anda en az iki farklı şey görünür. Sınav: Earl'ün evinden limana giderken her 150 metrede bir kare; karede tek hedef varsa yer zayıftır.
- **Ayrılmış renk:** bir renk yalnız bir anlama gelir. Bizde sarı "makine, dikkat", kırmızı "dur, acil"; süs için kullanılmaz.

## Ses
Bütün sesler aynı uzaklık kuralına uyar (iki kat uzakta 6 dB az, tiz erken biter). Yankı odanın hacminden ve duvarların emmesinden hesaplanır (Eyring). Bizde oda ölçüleri pişirme verisinde hazırdır: her odanın yankı süresi elle verilmek yerine buradan hesaplanabilir. Durum: DENENECEK, `SES_DERSI.md` ortak kısa yankı kuralıyla çelişmeden.

## Alınmayanlar
- Tırmanma, süzülme, eşya yapıştırma, zamanı geri sarma: oyunumuz gerçek dünyadır.
- Silah kırılması, kalp ve dayanıklılık çemberi, ganimet: seviye ve ganimet yok (kural).
- Üst üste üç harita katmanı; bütün kapıların motorlu katı cisim olması (bizimkiler engele dayanınca zaten durur: iş 171).
- Gameplay Ability System, StateTree, Mass Entity: çalışan düzen değişmez.
- "Işığı hiç pişirme" (22. ilke): bizde pişmiş ışık sahibin kuralıdır.

## Yapılacaklar, sırayla
1. Nemli havada durgun elektrik az birikir (gökyüzünün havasından).
2. Kapağı açık kap yağmurda ıslanır; kâğıt rüzgârda uçar.
3. Earl'ün evinden limana 150 metrede bir kare: yarışan çekim sınavı.
4. Odaların yankı süresi hacimden.
5. İlk yol kenarı işi.
