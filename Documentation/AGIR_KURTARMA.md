# AĞIR KURTARMA: oyunun açılış görevi (tasarım, 28 Aralık 2026). Durum: 1-3. sahneler oyunda çalıştı, 4. sahne deneniyor
Metin `gorev_agir_kurtarma_2026-12-28.txt`; yükler ve kaynaklar `Kaynak_Varliklar/Florida/AgirKurtarma/sahip/NOT.md`. Kural `ELDEN_ELE.md`: sorumluluk telsizle geçince bakış açısı da geçer.

| Sahne | Oyuncu kim | Yaptığı iş | Sonrakine ne kalır |
|---|---|---|---|
| 1 Yükleme | vinççi | F-1 motorunu alçak dorseye indirir, sallantıyı söndürür | yükün dorsedeki yeri (ağırlık merkezi) |
| 2 Bağlama ve yol | 1. şoför | zincirleri gerer, düz vitesle sürer | zincir gerginliği, motorun ısısı |
| 3 Arıza | 1. şoför | ısı yükselir; yavaşlarsa daha uzağa gider, zorlarsa erken kalır; kenara çeker, takoz koyar, telsiz açar | aracın durduğu yer ve eğim |
| 4 Kurtarma | 2. şoför | arızalı çekiciyi ayırır, dorseyi kendi çekicisine alır | teslim saati |
| 4b Rüzgâr | meteorolog | balon bırakır, açıölçerle izler, yüksekteki rüzgârı hesaplar, uçuş penceresini verir | helikopterin karşılaştığı rüzgâr |
| 5 Ses | yerdeki herkes | helikopter önce duyulur, sonra görünür; kamera ona geçer | |
| 6 Koni | yük sorumlusu | arkaya bakan koltuktan koniyi beşiğe indirir | sallantı ve hizalama |
| 7 Atölye | teknisyen | köprü vinç, muayene, iki teslim fişi | defterde yazan gerçek sonuç |
| 8 Montaj | mühendis | parçayı kaldırır, hizalar, cıvatalar, boruları ve kabloları bağlar | bağlantının sıkılığı |
| 9 Laboratuvar | bilim insanı | contayı inceler, helyumla kaçak arar, elektrik denetimi yapar | parça rokete takılı kalır |

## Kurallar
- Arızanın sebebi vardır: su kaçıran hortum. Önceden belirtisi vardır (yerde damla, koku yerine buhar, ibrede yavaş yükselme). Isı, gerçek ısı dengesiyle hesaplanır; zaman sayacı değildir. Oyuncu dikkat ederse arıza daha hafif olur ama kurtarma yine gerekir.
- Görev ancak gerçekten yapılan işle ilerler: zincir gergin mi, yük beşikte mi, takoz kondu mu ölçülür.
- Kolay: yardım; Normal: karar; Zor: ayrıntılı işlem. Fizik üçünde de aynıdır.
- Kayıt her sahnenin içinde: yük, ısı, zincir, araçların yeri.
- Araçlar Motor Pool 08 emeğiyle: her parça ayrı ve çalışır. Ay ve Mars'a dokunulmaz.

## Montaj: mühendis ve bilim insanı (sahip, 28 Aralık 02:12: "Atölyede birleştirme görevi, laboratuvar")
Yer: Montaj ve Kontrol Binası (Assembly & Checkout, kurgusal ad) ve yanında küçük test laboratuvarı. **Yer: YENİ harita** (sahibin sorusu 28 Aralık 02:16; Ada'nın kararı): aşama 6'da, garajla rampanın arasında, büyük kapı rampaya bakar; kesin nokta üssün planı çizilirken araziden ölçülür. Görevin tamamı yeni haritada geçer; eski şehir araçların deneme yeridir. Gerçekte böyle bir bina rampadan kilometrelerce uzakta olur; yakınlık kurgusal üssün kabulüdür. Resimler: `Kaynak_Varliklar/Florida/AgirKurtarma/montaj_sahip/`. Getirilen parça burada elle birleştirilir ve rokete takılı kalır.
- Mühendis: köprü vinçle kaldırır ve hizalar; pimler; cıvatalar çapraz sırayla, tork anahtarıyla (tık); yakıt, oksijen boruları ve kablo fişleri (yanlış fiş girmez).
- Bilim insanı: contayı büyüteçle inceler (çizik varsa ret); helyumla kaçak arar (ses kaçağa yaklaştıkça hızlanır); elektrik denetimi, sonuç kâğıt kaydedicide.
- Kaçak rastgele değildir: gevşek bırakılan cıvatadan, çizik contadan ya da yolda sert sarsılan parçadan gelir. Oyuncu o yere geri döner.
- Bitiş: iki imza. Kolay yardım eder, Normal karar bırakır, Zor tork ve sıra ister. Fizik aynıdır.
- Ek (küçük): askı halatında T = W / (n sin a); meteorologun balonu uçuş penceresini verir ve aynı rüzgâr yükü iter.
- Yapımdan önce kaynak aranacak: F-1 bağlantı noktaları ve değişim işlemi, dönemin kaçak denetimi. Bulunmayan bilgi KABUL diye yazılır.

## Yapım sırası (her adım oyunda denenmeden sonrakine geçilmez)
1 çekici  2 alçak dorse ve beşinci teker fiziği  3 F-1 motoru ve taşıma arabası  4 gezer vinç ve askıda yük fiziği  5 yol ve arıza  6 ikinci çekici ve aktarma  7 vinç helikopteri, koni ve kamera  8 BAY 3 atölyesi  9 montaj salonu ve laboratuvar  10 baştan sona, kayıtlı, paketli deneme

## Denemeler (28 Aralık 2026, laptopta, paketlenmemiş oyun)
| Saat | Ne | Sonuç |
|---|---|---|
| 15:12 | Vinç (iş 97) | KALDI: dorse eksenden 13 m uzaktaydı, bom yere yattı, yük çekiciye takıldı |
| 15:22 | Vinç (iş 98) | GEÇTİ: yük 1 cm sapmayla dorsede, en sert değiş 0,32 m/s, devirme oranı 0,71 |
| 15:22-15:28 | Zincir, 1,8 km yol, buhar, telsiz, ikinci şoför | GEÇTİ (sınama oyuncusu sürdü) |
| 15:28 | Çekme zinciri (mafsal) | KALDI: ikinci çekici fırladı ve yan yattı. Mafsal kaldırıldı, yerine yalnız çeken kuvvet |
| 15:37 | Çekme zinciri (kuvvet, iş 99) | zincir sağlam (22 kN), ama açılan pim kendi kendine yeniden kilitlendi; düzeltildi, denenecek |
`a9.Agir adim 2..9` görevi doğrudan o bölümden başlatır. 4b-9. sahneler henüz yapılmadı.

### Kalan cilalar (görev bir kez baştan sona geçince)
- Kapıdan teslim betonuna giden servis yolunun toprağı (bugün tır çimden geçiyor).
- Kabin içi gündüz fazla karanlık. İkinci çekicinin eli ve direksiyonu tam sınanmadı.
- Su izi (`Drip`, `SM_AK_Damla`) yazıldı, oyunda denenmedi.
- Rampa kapısının kolu: bekçi gelince o kaldıracak (levha 21).

## Walt'ın garajı (sahip, 28 Aralık 2026 16:45 ve 16:46)
"İkinci kamyon garajdan başlasa daha mantıklı değil mi?" ve "Garajda ofisinde otururken telefon gelsin ve işi kabul etsin. Geçişi iyi yap." Sıra: buhar tıslaması -> aynı tıslama ocaktaki kahvede -> Eddie'nin cümlesinin sonu masa telsizinden -> telefon çalar -> ahize (E / X) = iş kabul -> yürü -> kepenk açılır -> kamyonla çık. Yer: batı yolu, rıhtımla geçit yolu arası (yolun 490. metresi, zemin 2,7 m düz); arızaya 720 m, aynı yön. Bina: sahibin Tamirhane resimleri.

## Teslimden sonra: kendi evinde uyanış (sahibin sorusu 28 Aralık 17:48: "Bütün teslimatlar bitince, ana karakterin evinde uyanıp laboratuvarına mı gidiyorduk?")
Önceden yazılı değildi; Ada bu sırayı benimsedi ve sahibine yazdı. Sahibi başka türlü derse değişir. Durum: TASARIM.
1. Evi fişi damgalar, deftere sayıyı yazar, ekran kararır.
2. Ertesi sabah oyuncu kendi evinde uyanır: ilk kez kendisidir, o ana kadar hep başkalarıydı.
3. Telefon çalar, üsse çağrılır. Motosikletle ya da kamyonetle kendi gider (ışınlanma yok).
4. Montaj salonunda aynı motor durur. Takar; laboratuvarda contaya, kaçağa ve elektriğe bakar. Evi'nin defterinde dünkü sayı yazılıdır.
5. Parça rokete takılı kalır; serbest dolaşma başlar.
Yer Ay roketinin montaj salonu ve laboratuvarıdır; 1969'da uzay mekiği yoktur.

## Sahibin değerlendirme raporu (28 Aralık 18:39, 10 sayfa) ve Ada'nın kararı
Durum: hepsi NOT STARTED; görev baştan sona çalışınca sırayla yapılır.
1. Motor YEDEKTİR: rampadaki rokete takılmaz, montaj salonunda bir sonraki kademeye bağlanır (gerçekte de kalkıştan iki gün önce motor takılmazdı).
2. İlk 30 saniye: kabinde kurgusal geri sayım havası; yükte el yazısı uyarı etiketi.
3. Dört zincirden biri paslı: daha çok çekiş, başka ses.
4. Geyikten önce kuşlar havalanır.
5. Sert frende yükün oynaması aynada görülür.
6. Walt'ın masası: gazete, aile fotoğrafı, yarım tamir; sahne en çok 90 sn.
7. Koni inerken pervane kumu kaldırır, halka yarı kapanır.
8. Kaydedicinin kâğıdında her darbe ayrı iz: vinç, yol, fren (gerçek ölçümler dizisi).
9. Ertesi sabah: Eddie'nin işareti, Evi'nin sayısı; ikinci göreve kanca (Evi'nin "Hayır"ı, EVI_ALIA 2. perde).
10. 5-10 yeni oyuncuyla ipucusuz deneme (sahip bulur).
Alınmayan: gerçek Apollo 11 yayını; "Impact-O-Graph" adı (kaynak bugünkü ürün sayfası, 1969 modeli doğrulanmadı); gerçek roket numarası. Oyundaki kütleler zaten doğruydu: motor 8.400 kg, araba 2.500 kg.

## 28 Aralık 18:49: vinççinin sabahı için resimler
Sahip "Eksikleri promtla Asset vereyim sana" dedi. On istem gönderildi: evin dışı, yatak odası, mutfak, kulübe ve kümes, tulumba ve aletler, tavuklar, bostan, posta kutusu ve yol kenarı, limandaki işbaşı kulübesi, hayalî aile fotoğrafı. Resimler beklenmez; gelince yüzeye giydirilir.

## Açılış: gazeteci çocuk (sahip, 29 Aralık 2026 01:46)
"Gazeteci çocuğu oyunun ilk sahnesi yapsak pahalıya patlar mı bize. Bisiklette başlasın, oyun, gazete dağıtalım, sonra motor ile limana gidelim Ed.. ile?" ("Ed.." Earl diye anlaşıldı.)
- En çok 3 dakika. Şafak, çocuğun göz yüksekliği (yaklaşık 1,35 m ayakta), bisiklet, çantada katlı gazeteler.
- Tek tuş: gazete kavisle fırlar (AA9Loose fiziği, hız bisikletin hızına eklenir). Isıtılan şey hız değil isabet: sundurma, kutu ya da çimen. Nereye düştüyse orada kalır; sahibi gün içinde ona göre konuşur (Earl, lokanta, Walt).
- Yol: sonraki oynanacak insanların kapıları. Kaçırmak ceza değildir; çocuk bırakıp gidebilir, iş bekler (AÇIK DÜNYA).
- Geçiş: son gazete Earl'ün kapısına çarpar, aynı ses Earl'ün yatağında duyulur; bakış geçer. Karartma yok.
- Earl limana bisiklet yerine motosikletiyle iner. Yazılmış bisiklet sabahı silinmez, `-A9` anahtarıyla durur.
- Çocuğun bedeni ve elleri görünmez (kişiler onay bekliyor). Adı ve yüzü yok, sesi ileride.
