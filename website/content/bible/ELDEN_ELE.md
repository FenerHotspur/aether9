# ELDEN ELE: görevin öbür insanları (sahibin fikri, 26 Aralık 2026 18:43)
> "her görevde görevin diğer elemanlarını da biz oynayalım, örneğin mekik okyanusa indi paraşütle, kamera birden helikoptere dönsün kokpitten astronotları alalım."

Durum: **tasarım**; hiçbir parçası oyunda çalışmıyor. İlk uygulanacak dilim: denizden kurtarma (Huey uçuşu yapılıyor).

## Kural
1. Geçiş, sorumluluğun telsizde el değiştirdiği anda olur. Kapsülden konuştuğun ses, artık senin kulaklığına gelir: "Recovery, we're down." Kesme aynı cümlenin ortasındadır; ses dışarıdan içeriye döner, ekran kararmaz, yazı çıkmaz.
2. **Bir önceki kişinin yaptığı, sonrakinin işini kurar.** Rastgele zorluk yok; değerler `HandOff` kaydıyla taşınır.
3. Her kişinin tek bir işi ve kendi elleri vardır. Yeni öğretici ekran yok; işi yapan araç ne yapılacağını gösterir.
4. Oyuncu istemeden bir hatayı birine ödetmez: herkes hayatta kalır; sonuç zaman, zorluk ve sözlerdir.
5. En çok bir görevde üç ya da dört geçiş. Her sahne 2–6 dakika.
6. Yarıda bırakılırsa kayıt son el değiştirme noktasından sürer. Menü değişmez.

## İlk dilim: denizden kurtarma (belgeli olaylara dayanır)
| Kişi | İş | Öncekinden gelen | Sonrakine giden |
|---|---|---|---|
| Kapsül pilotu | paraşütler, çarpma, paraşüt iplerini bırakmak | dönüş açısı | iniş yeri ve hedeften sapma; ipler bırakılmazsa kapsül ters döner |
| Huey pilotu | kapsülü bulmak, rüzgâra karşı yaklaşmak, dalgıçları indirmek, asılı kalmak | sapma, yakıt, ışık, dalga | asılı kalma sakinliği = ağın salınımı |
| Dalgıç | yakalık, sal, deniz demiri, kapağa üç vuruş | dalga ve rotor rüzgârı (alçak uçuş suyu savurur) | yakalık gerginliği = salın sallanması |
| Vinççi | ağı indirmek, insanları tek tek almak | salınım, sal | ekip kabinde |

Belgelenmiş (Apollo 12, nasa.gov "Three More Like Before"): kapsül suda ters döndü ve şişme balonlar onu beş dakikadan kısa sürede doğrulttu; ilk üç dalgıç doğrulmadan beş dakika sonra atladı; yakalık, sallar ve deniz demiri yaklaşık on dakika sürdü; ekip ağla tek tek alındı.
Sapma: gerçek kurtarma helikopteri Sea King'di; Cape Halcyon Huey kullanır (kurgusal program). Mekik bu dönemde yoktur ve paraşütle suya inmez.

## Öbür görevlere fikirler (Dünya bitince)
- Fırlatma: rampa teknisyeni son vidayı sıkar -> ateşleme odasında tuşa basan -> koltuktaki sen. Sıktığın vida titreşimde ses verir ya da vermez.
- 1202 alarmı: kapsüldeki soru -> yer odasında cevabı arayan genç mühendis -> yine kapsül. Aradaki saniyeler gerçek saniyelerdir.
- Yer istasyonu: çanağı elle çeviren kişi -> Ay'dan gelen ses sen iyi çevirdikçe temizlenir.
- Dönüş: Thomas'ın yola çıkarken selamladığı kişi, kurtarmada kullandığın dalgıç çıkar.

## Teknik
Var olan sistemler bağlanır, yenisi kurulmaz: SkySplash olayı (A9ExpeditionSky), Huey uçuşu (A9HeliSim), sualtı ve vinç. İki yer birden yüklenmez (4 GB): kesme anında önceki yer boşalır; 1,5 saniyelik ses köprüsü yüklemeyi örter.
