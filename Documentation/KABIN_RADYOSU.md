# Kabin radyosu (sahip, 2026-12-28 05:10: "her anlamda arabanın içinde çaldığına ikna et beni"; 05:11: "yap bunu")

Kod: `A9CabSpeaker.h` (saf C++, oyunsuz denenir: `Tools/a9_kabin_radyo.cpp`, örnek `Tools/a9_kabin_ornek.py`), `A9CabEffect`, `UA9MediaSet::PutInCab/Cab/Slide`, `AA9MotorPool08::Tune/RadioTick`.

| Ne | Nasıl | Kaynak ya da varsayım |
|---|---|---|
| Hoparlör | göstergede tek oval kâğıt koni: 290 Hz altı ve 4,6 kHz üstü yok, 330 Hz ve 2,1 kHz tümseği | dönem araç hoparlörlerinin bilinen davranışı; sayılar kulak ayarı, ölçülmüş bir radyo değil |
| Kabin | ön cam, tavan, kapılar, arka cam yansımaları 2,1-6,6 ms, kısa sönüm | 1,5 x 1,2 x 1,1 m kabin, ses 343 m/s |
| Buji paraziti | altı silindir dört zamanlı: saniyede devir / 60 x 3 kıvılcım, yayın zayıfladıkça duyulur | motor bilgisi |
| Dinamo ıslığı | kasnak 2,2, 14 dilim: varsayım | varsayım |
| Marş | akü çöker, ses 0,75 sn boğulur, kadran lambası kısılır | varsayım süre |
| Yayın gücü | Meşe Yolu'nun ortasında 0,4; gece artar (D katmanı söner, gök dalgası) | AM yayılması; sayılar varsayım |
| Dışarıdan | kapalı kabinde 620 Hz üstü kesilir, cam ya da kapı açılınca 5,2 kHz | varsayım |
| Tuşlar | ses düğmesi: kısık, orta, yüksek, kapalı. Ayar düğmesi: ibre sıradaki istasyona kayar | tek tuş kuralı |

Durum: kod yazıldı, burada derlenen hoparlör örneği dinletildi. Oyunda henüz derlenmedi, denenmedi.
