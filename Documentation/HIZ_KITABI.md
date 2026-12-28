# Hız kitabı (sahibin 21 sayfalık araştırması, 28 Aralık 2026 23:12)

Tamamı okundu; PDF yalnız yerelde (`El_Kitaplari`). Her yeni harita, oda, araç ve paketten önce okunur. Kitaptaki rakamların çoğu tahmindir ("not physically benchmarked"); bizim ölçümümüz varsa ölçüm geçer.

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
