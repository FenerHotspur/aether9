# İnsan kitabı (sahibin isteği, 2026-12-29 02:00: "bu NPC görüntüsünü çözmemiz lazım")
## Bulunan
- Bilgisayarda kurulu: UE 5.8 MetaHumanCharacter (yüzler, deri üreticisi, 25 kısa saç, kaş, sakal) ve MetaHumanCrowd (deneysel). İndirme gerekmez.
- Ayrı proje `D:\Oyunlarim\Aether9_MetaHuman`: portreden yüz, bulutta iskelet ve doku, Optimized kurulum, FBX çıktısı. 10 kişi bu yoldan çıktı. Bulut adımı sahibin Epic oturumunu kullanır.
- Epic'in seviyeleri: Optimized High, Medium, Low. Saçta tel değil kart kullanılır (kart en erken LOD 3). Kaynak: dev.epicgames.com, metahuman/assembly ve controlling-metahuman-levels-of-detail.
- Topluluk ölçümü (doğrulanmadı): 50 kişinin yalnız kart saçı 800 MB. Bizde aynı anda en çok birkaç yakın insan olur.
## Fab
| Paket | Ne işe yarar | Durum |
|---|---|---|
| Daily Life Mocap, Free Sample | 12 gündelik hareket | ücretsiz, inmedi |
| Free Animation Pack (Kalungis) | 116 hareket: çalışan insanlar | ücretsiz, inmedi; dönem işleri ayıklanacak |
| MetaHuman Crowds Sample | kalabalık örneği | ücretsiz, sonraki aşama |
| Work Jumpsuit Outfit for MetaHuman | gri tulum | fiyatı okunmadı, alınmadı |
| Infinite Characters V2 | fotoğraftan yüz | karar sahibin, gerek kalmayabilir |
## Yol
1. Sahibin resminden yüz noktaları (MediaPipe), dört görüntüden üç boyutlu fark alanı: `Tools/insan/ed_1.py`, `ed_2.py`.
2. Fark alanı MetaHuman'ın 79 yüz noktasına aktarılır, iskelet ve deri Epic'te üretilir (`mh_7_eddie.py`).
3. Oyunda: yakında tam yüz, uzakta küçük model; ayrı deri, göz, saç malzemesi.
## Sınav (her insan için, oyunun içinden 1,5 m'den çekilen karede)
Yüz benziyor mu; deri plastik mi; gözler canlı mı; saç kask gibi mi; giysi dönemine uyuyor mu; dururken nefes alıyor mu; bana bakıyor mu.
