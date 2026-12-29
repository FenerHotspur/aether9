# Denetim: kök sebepler (sahip 28 Aralık 03:06)
Her satır bir belirtiyi değil sebebini yazar. Durum: **geçti** (oyunda görüldü), **düzeltildi** (denenmedi), **açık**.

| Sebep | Belirti | Yapılan | Durum |
|---|---|---|---|
| Kodun adıyla yüklediği Florida klasörleri pakete yazılmamıştı (Ses, Hava, Araclar, Kamyonet, AgirKurtarma); editörde görünmez | paketlenmiş oyunda sessiz ve eksik parçalı araçlar olurdu | `Config/DefaultGame.ini`; her paketten önce koşan sınav `Tools/a9_pisirme_denet.py`; eski şehir haritası v45'e girdi | düzeltildi |
| Aynı sınav: Ay kodunun andığı 7 yol da listede yok | belki haritanın bağıyla geliyor, bilinmiyor | korunan alan: yalnız okunur; v45 günlüğünde bakılacak | açık |
| Aracın altında göğün ışığı kısılmıyordu; lambaların gölgesi yoktu | araçlar havada duruyor gibi | `A9Car::Under`, iki lambaya gölge | düzeltildi |
| Yüzeyin ne olduğu modelin adından tahmin ediliyordu; arazide hep çim | toprak sokakta çim sesi | göze görünen aşınma haritası sese de veriliyor (`A9_ES_Zemin.bin`) | düzeltildi |
| Her ses kendi başına, mekânı bilmeden çalıyordu | kuru, cılız, "8 bit" ses | tek dinleme sistemi `A9Ears` | düzeltildi |
| Değişmemiş malzeme derlenmeden kaydediliyordu | binaların gölgesi simsiyah | `MatF.bit()` | geçti (es5) |
| Yardımcı çarpışma kutuları kendi ağırlığını ekliyordu | çekici 925 kg fazla ağır | 1 kg | düzeltildi |
| HLOD kurucusu motorun yalnız editörde bulunan sınıfıdır; oyun kipinde yüklenmez | açılışta üç uyarı | değişiklik gerekmez; paketteki günlükte aranacak | v45'te bakılacak |
| Karakter ilk karede uzun süre ilerliyor (8 adım sınırı) | açılışta bir uyarı | | açık |
| Pozlama gece de gündüz değerine (14,2) kilitliydi | gece sokak kapkara, kabinden yol görünmüyor | gözün alışması tek yerde: `AA9Sky::Eye` | düzeltildi |
| Test yerleştirmesi 15 m yukarıdan ışın atıyordu, elektrik teline konuyordu | römork devriliyordu | 3,5 m | düzeltildi |
| Vinç ve motor tepenin 9 m altına yerleştirilmişti (zemin sıfır varsayıldı) | vinç haritadan düşüyordu | gerçek arazi yüksekliği okunuyor | düzeltildi |
- **28.12 04:37 Şehirden meşe yoluna geçerken çöktü.** Sebep: önceden yüklenen haritaya "oyun dünyası" türü verilmişti; motor onu eski, silinmemiş dünya sandı. Düzeltme: harita uykuda (Inactive) yüklenir. Durum: **geçti** (my3, iki geçiş).
- **28.12 04:07 Vinç uçtu.** Sebep: PCG vincin durduğu yere meşe dikmişti. Düzeltme: yükleme sahası bitkiye kapalı. Durum: vn1 koşusunda sınanıyor.
- **28.12 04:04 Dorse kalktı.** Sebep: kilit çenesi hızlı girişte pimi tutmuyordu. Durum: ds1 koşusunda sınanıyor.
- **28.12 Ses turu garajın çatısında çekilmişti** ve görüntü kaydı oyunu 5 kareye düşürüyordu. İkisi de düzeltildi ve ölçüldü (04:21).
- **28.12 07:10 Bembeyaz otlar.** Sebep: var olan modelin üstüne yeniden alınan fbx, köşe rengini atıyor. Düzeltme: modeller yeni adla gelir (`SM_FL_Yulaf0-3`). **geçti** (es8).
- **28.12 07:10 Rampanın betonu dama desenli.** Sebep: malzemede "örneklenmiş model" izni yoktu; editör anında açıyor ama kaydetmiyordu. Düzeltme: izin baştan verilir. **geçti** (rp1).
- **28.12 07:10 Kaktüse benzeyen püsküller.** Sebep: eski haritanın 'Ot' kartı. Düzeltme: kendi kır otumuz.
- **28.12 06:15 Düşünce kendi kendine kayan karakter.** Sebep: sınama sürücüsü çubuğu basılı bırakıyordu (oyuncunun kumandası değil). Düzeltme: iner inmez bırakır.
- **28.12 07:34 Menü:** Play Game'de iki dal (Continue, Choose a Mission); Dünya'dayken arkada Dünya. **geçti** (mn1, oyunun kendi görüntüsü).
- **28.12 08:05 Haritalar arası geçiş 3,4 ve 7,3 sn takılıyor.** Günlük: sürenin çoğu paketlenmemiş oyuna özgü iki iş (dünya ızgarasının yeniden hesaplanması, zemin malzemesinin derlenmesi). Durum: gerçek süre v45 paketinde ölçülecek.
- **28.12 13:00 Yolda radyo duyulmuyor.** Sebep: ilk ses kademesi 10 üzerinden 4 idi, motorun altında kaldı; ayar düğmesi istasyondaydı. Düzeltme: kademeler 6, 8, 10. Durum: rd2 koşusunda sınanacak.

- **28 Aralık 14:56 (sahip gördü): zemin parlıyor ve patlıyor.** Sebep: siren odasının ve bakkalın dış kabuğundaki beton döşeme odanın zeminiyle aynı yükseklikteydi (z = 0); ekran kartı her karede birini seçiyordu. İlk tahmin (arazinin yükseklik dokusu bellekten düşüyor) ölçümle çürüdü. Düzeltme: beton 3 cm aşağı indi (`Tools/blender/a9_doseme_indir.py`), ot kutusu eklendi, boyanın kabartısı ve parlaklığı düşürüldü. Durum: **düzeltildi**, siren odası (15:08) ve bakkal (15:16) oyunda görüldü, kareler sahibe gönderildi. Ev ölçüldü: kabuk ile oda arasında yalnız 0,08 m² ortak yüz var.
- **28.12 22:46 Kamyon yolda bir şeye çarpıp duruyordu** (tk1, 5,9 m/s). Sebep: bu akşam konan komşu posta kutusu şeridin içindeydi (y -927,2; aracın kenarı -926,9). Düzeltme: -925,9. Durum: 118. işte sınanacak.
- **28.12 22:10 Titreşim takılı kalıyordu.** Sebep: sürekli titreşim yalnız büyüyebiliyordu, yeni vuruş eskisini kesiyordu, dur komutu yazılamazsa kayboluyordu. Düzeltme: tek dokunma motoru. Çıktı oyunda ölçüldü (tk1); elde nasıl durduğu sahibin kararı.
- **28.12 22:11 Bisiklet ve motosiklette gidonun ortası ölüydü.** Sebep: iki ölü bölge üst üste (çubuğun yaklaşık %30'u). Düzeltme: ikincisi kalktı. Bisiklet **geçti** (bs1: 950 m, 3 dk 24 sn, 13 vuruş). Motosikletin dengesi masada geçti (800 sürüşte 0 düşme), oyunda henüz değil.
- **28.12 22:28 Yeni .cpp eklenince eski dosyalar derlenmiyor.** Sebep: birleşik derlemede komşunun başlığına yaslanan dosyalar. Düzeltme: üç başlık; `Tools/a9_basliklar.py` derlemeden önce arar.

## 29 Aralık 2026 sabahı (iş 133-134)
- **05:00-06:46 Deniz kapkara.** Sebep: ıslaklık eklenirken denizin gölgelendiricisinde iki ad (`c`, `nw`) tanımsız kaldı; motor sessizce yedek malzemeye geçti. Düzeltme: adlar tanımlandı; `a9_hlsl_dene.py` artık zemini ve denizi de derler; iş dosyası her sınamadan sonra bozuk malzemeyi adıyla yazar (`MALZEME HATASI`). Durum: dz1 koşusunda sınanıyor.
- **06:02 ve 06:36 Motosiklet Earl'ün bahçesinde takıldı, sonra 115 m/sn'ye çıktı.** Sebep: tekerin altında zemin bulunamayınca aracın kendi yüksekliği zemin sayılıyordu; burnu eğilen araç kendi kendini itti. Düzeltme: önce yukarıdan bakılır, yoksa son bilinen zemin kullanılır; kayıp yer günlüğe yazılır. Durum: mt3 koşusunda sınanıyor.
- **06:32 İş başlarken 2,8 sn donma.** Sebep: vinç, çekici ve dorse aynı karede diskten geliyordu. Düzeltme: gazeteci bölümü sürerken arkadan yüklenir. Durum: gz5'te ölçülüyor.
- **06:34 Gazetenin hedefi evlerden 15 m uzaktaydı**, sundurmaya hiç düşmüyordu. Düzeltme: noktalar evlerin kendi ölçüsünden. Durum: gz5.
- **06:08 İki derleme hatası** 6 dakikalık derlemeyi boşa çalıştırdı (fazla `}`, özel üye). Düzeltme: `a9_basliklar.py` parantezleri sayar.
**Geçen (oyundan kare var):** yem kovası, tavuklar, posta kutusu (cv8); dondurmayı tutan el (is5); Eddie'nin konuşurken oynayan ağzı (ed6); gece far, stop, sinyal (ge2); şimşek (yg2); kumda ayak izi, soluk (iz2); SILO-4 varilleri ve su birikintisi (sl7).

## 29 Aralık 2026, 07:30-08:00 (iş 135 ve 136)
- **Motosiklet: kapandı.** Asıl sebep binme anıydı: yükseklik sıfırlanıyor, araç zeminin altından başlıyordu. Oyunda (mt4) çiftlikten limana vardı: 0 çarpma, yoldan en çok 2,36 m sapma, sonra vinç adımı açıldı.
- **İş başlarken 2,8 sn donma: kapandı** (gz5). **Gazete sundurmaya düşüyor: kapandı** (gz5, 3/3 ve Earl'ün kapısı).
- **Bostan sulanıyor ama toprak kuru kalıyordu** (cva). Sebep: ışın yukarıdan inip domates yaprağına çarpıyordu. Düzeltme: yaprağın altından bakılır, ıslaklık sıra boyunca yürür. Oyunda henüz GÖRÜLMEDİ (cvb).
- **Garaj gözündeki eşyalar kutu gibiydi** (od1). Dolap, tezgâh, mengene, V8, variller, kompresör, raf resimlerinden yeniden yapıldı. Yalnız önizlemede görüldü; ışığı pişecek, oyunda bakılacak (hg2).
- **07:57 Denetimsiz itme (benim hatam).** Özel dosya denetimi hata verdi, aynı satırdaki `git push` yine de çalıştı. Giden 37 dosyaya sonradan bakıldı: özel ya da gizli bir şey yoktu. Düzeltme: `Tools/a9_it.sh`, denetim çalışamazsa itmez.
**Geçen (oyundan kare var):** görevin sonu, vinç helikopterinden kayıt defterine (sn1); yeni tulumba, kova ve posta kutusu (cva); dondurma (is6); yağmur ve deniz (yg3, dz1).

## 29 Aralık 2026, 08:00-09:10 (iş 137)
- **İlk görev baştan sona tek koşuda bitti** (tam2): gazeteci, Earl, motosiklet, vinç, yol, arıza, Walt, teslim, vinç helikopteri, atölye, ertesi sabah. Otomatik oyuncuyla, editör yapısında. Paketlenmiş oyunda henüz denenmedi.
- **İki sabit posta direği 8 tonluk çekiciyi durduruyordu** (Earl'ün yol ağzı: 12 dakika takıldı; Walt'ın önü: 1,5 dakika). Belirti "şoför takıldı" idi, sebep kırılmaz direk. Düzeltme: posta kutuları kendi direğiyle devrilir, sahibi ertesi gün doğrultur. Oyunda kutu devrildi GÖRÜLDÜ (pkd); direğin de devrilmesi iş 138'de.
- **Eddie yol kenarında belirirken 0,7 sn donma.** Modeli önceden yüklenmiyordu. Düzeltildi, ölçülecek.
- **Kumda ayak izi, gece ağaç rengi: kapandı** (iz3).
- **29.12 14:22 Sekiz Florida klasörü pakete girmiyordu** (Bisiklet, Defter, Gazete, Insan, Ismaend, Izler, Posta, RadyoAlici): kod bunları adıyla yükler, editörde bulunur, pakette bulunmaz. v46'da dondurma, gazete, posta kutusu ve radyo modelleri eksik kalmış olmalı. Düzeltme: `Config/DefaultGame.ini`; kapı: `Tools/a9_standart.py` kural 9 artık paketi durdurur. v47'de sınanacak.
- **29.12 14:46 Çubuğun ilk %43'ü ölüydü** (yeni harita, yürüyüş, araba, bisiklet, motosiklet): ölü bölge hem kumanda kodunda hem haritanın kendi tuşlarında kesiliyordu. Ölçüm: bakış 0,43 değerinde donuyordu (gz6). Düzeltildi: ikinci kesinti kalktı. Sonuç: gazeteci ilk gazeteyi gerçek çubukla sundurmaya attı. Ay'ın kodu değişmedi.
- **29.12 14:55 Üç komşunun posta kutusu bahçe yolunun ortasındaydı**; kapı direğinin yanına alındı.
- **29.12 14:50 Üç komşu ev kümesin tahtasıyla kaplıydı** ve yanmış görünüyordu: her birine kendi solmuş boyası, panelli kapı ve tokmak verildi. Oyunda görülecek (km1).
