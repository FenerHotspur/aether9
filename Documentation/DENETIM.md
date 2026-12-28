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
| Eski şehrin HLOD katman dosyasında kayıp ayar | açılışta üç uyarı; uzak binalar | | açık |
| Karakter ilk karede uzun süre ilerliyor (8 adım sınırı) | açılışta bir uyarı | | açık |
| Pozlama gece de gündüz değerine (14,2) kilitliydi | gece sokak kapkara, kabinden yol görünmüyor | gözün alışması tek yerde: `AA9Sky::Eye` | düzeltildi |
| Test yerleştirmesi 15 m yukarıdan ışın atıyordu, elektrik teline konuyordu | römork devriliyordu | 3,5 m | düzeltildi |
| Vinç ve motor tepenin 9 m altına yerleştirilmişti (zemin sıfır varsayıldı) | vinç haritadan düşüyordu | gerçek arazi yüksekliği okunuyor | düzeltildi |
