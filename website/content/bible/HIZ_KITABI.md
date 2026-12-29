# Hız kitabı (sahibin 21 sayfalık araştırması, 28 Aralık 2026 23:12)


**450 MB:** kitap haklı. CLAUDE.md'deki "~450 MB" yalnız oyunun kendi doku ve çizim belleğinin 5 Aralık ölçüsüdür (küçük kokpit), kartın toplamı değildir. Açık dünyada geçerli sınır kartın toplamı için **3.400 MB**; hedef 3.200 altı. Son ölçü: eski şehir 3.117 MB.

| Kural | Bizde | İş |
|---|---|---|
| Lumen, Nanite, sanal gölge, ışın izleme kapalı; 3 kademeli gölge | var | |
| Doku havuzu 1.000-1.800 MB, karta göre sınırlı | 1.800, sınırlı | v45'te 1.000 / 1.400 / 1.800 karşılaştırılır |
| Mesafe alanı üretimi kapalı | `r.GenerateMeshDistanceFields=True`, oysa kullanan ayar kapalı | denenecek: kapatınca bellek ve derleme süresi; Ay ve Mars'ı da etkilediği için sahibin onayı gerekir |
| Oyun içinde eşzamanlı yükleme olmaz | Florida kodunda 106 `LoadObject` satırı | en önemli takılma adayı: hangileri oyun sırasında çalışıyor, ölçülüp önden yüklenecek |
| Gölgelendirici önbelleği; ilk açılış ayrı ölçülür | `r.ShaderPipelineCache.Enabled=1` | v45: `-clearPSODriverCache` ile ve onsuz iki tur |
| DX11, DX12'den 200-500 MB az tutabilir | ölçülmedi | v45'te ikisi |
| Uzaktaki şehir tek çizimde (HLOD) | yok | haritanın üst sınırı kesinleşince |
| Dört halka: 0-60 m tam, 60-200 m seyrek, 200-800 m yalnız veri, ötesi görüntü | insanlar ve hayvanlar henüz hep tam ya da hiç | YASAYAN_INSANLAR.md ile birlikte; küçük nüfus için Mass Entity gerekmez, aynı fikir bizim kodla |
| Oynatım bütçesi `a.Budget.Enabled` | kapalı | insanlar gelince |
| Halat: görünüş için hafif, yük için gerçek kısıt | vinç kendi sarkacını hesaplar | var |
| %99 kare süresi 21,28 ms altında; 2.200 çizim altında | ölçüm betiği %1 düşüğü veriyor | çizim sayısı ve süre bütçesi `a9.Bench`'e eklenecek |
| Tanı aracı yalnız okur, kendisi düzeltmez | var (sahibin 24 Aralık kuralı) | |

**Alınmayanlar:** FSR 3.1 (bizde FSR eklentisi seçenek olarak var, varsayılan motorun kendi ölçekleyicisi; değiştirmek görüntü onayı ister). Alyx eldivenleri (1969'da yeri yok; `AA9Loose` var). Bulutları kubbe dokusuna çevirmek (gökyüzü onaylı).

## Görüntü teknolojisi raporu (sahip, 29 Aralık 2026 03:41; 18 sayfa, hepsi okundu)
- **Doğruladığı:** Nanite, Lumen, sanal gölge haritası kapalı; klasik LOD + HLOD; katmanlı gölge.
- **Denenecek (sırayla, her biri ölçülerek):** 1) yakında kabartmalı yüzey (POM, 8-32 adım, uzakta söner; önce tek beton duvar; sınır: 1080p'de en çok 1,5 ms); 2) yeni haritanın güneşinde ince temas gölgesi (eski haritada var: A9ExpeditionScene.cpp); 3) kum ve çamurda lastik ve ayak izi, yükseklik haritasıyla, yalnız Dünya'da.
- **Kullanılmayacak:** SSDM (kaynağı doğrulanmamış; ekran kenarında ve harekette bozulur), her yüzeye ağır POM, serbest derinlik yazımı (PDO erken elemeyi kapatır; gerekirse yalnız küçük yüzeyde), VHM, mesh shader.
- **Onay bekleyen:** Ay ve Mars için önerdikleri (LOLA/HiRISE arazisi, Ay tozunda iz).


## UE5 Master Knowledge Database (sahip, 29 Aralık 2026 04:40, 48 sayfa, tamamı okundu)
Kitabın büyük bölümü video listesidir; videolar izlenmedi, bağlantılar denenmedi. Kazanç yüzdeleri kaynağın tahminidir, bizim ölçümümüz değildir.
- **Zaten bizde:** Lumen, Nanite ve VSM kapalı, CSM 3 kademe, pişmiş ışık, Custom Primitive Data, kabartma (POM), gerçek iz dokusu, kuaterniyon uçuş, C++ alt sistemler, StateTree yerine kendi kural tabanlı yaşam düzenimiz.
- **Denenecek, tek tek ve ölçerek:** (1) `r.GenerateMeshDistanceFields=True` duruyor ama uzaklık alanı gölgesi ve AO kapalı: bellek boşa gidiyor olabilir, kapatıp ölç. (2) Doku havuzu 1800 MB; kitap 1000-1200 öneriyor, 1200 ile bulanıklık ve bellek ölç. (3) PSO ön hazırlığı ile ilk karşılaşma takılması, iki geçişli takılma testiyle birlikte. (4) AgX renk eğrisi, eski şehirde önce/sonra. (5) Sıradan videodan beden hareketi (UE 5.8 işaretsiz yakalama): iPhone uygulaması gerekmez; eklenti indirmesi sahibin iznini ister, RX 560X'te çalışıp çalışmadığı bilinmiyor.
- **Bizde kullanılmaz:** GPU Lightmass donanım ışın izleme ister, RX 560X'te yok; onun işini kendi pişiricimiz (`a9_oda_pisir.py`) görür. CommonUI/MVVM menüye dokunur (yasak). Ağ, Iris, Mass, Perforce: tek kişilik oyunda gereksiz. GAS: çalışan sistemlerin yerine konmaz. Chaos Vehicles: kendi araç fiziğimiz ölçülmüş durumda. Ay maddeleri (DEM, 1/6 g, gezgin araç) sahibin açık onayını bekler.

## Kasaba ölçümü, 29 Aralık 2026 (dc3, dc4, dc5; editör, (57; 89), 1920x1080, %80, GPU ms)
| Durum | GPU | FPS ort | %1 düşük |
|---|---|---|---|
| önce (dc4'ün sonu) | 19,05 | 45,6 | 35,4 |
| köşe gölgesi hesap gölgelendiricisinde + zeminin gürültüsü dokuda | 16,67 | 51,5 | 43,8 |
| + yönlü süzme 8 yerine 4 | 15,82 | 54,7 | 46,0 |
Ayrı ayrı: köşe gölgesi 1,6; zemin yaklaşık 0,8; süzme 0,85 ms. Kırda (-200; -650) 19,83 ms, 44,2 FPS: ot ve ağaç; henüz bakılmadı. Kapatınca kazanılan (dc3): arazi 3,8, örneklenmiş modeller 3,0, gölge 1,1, yansıma 0,5 ms. Ot mesafesini 0,6'ya indirmek 0,2 ms kazandırdı: değmez.

