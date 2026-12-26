# Dokunuş kuralları (sahibin kararı, 24 Aralık 2026: "harfi harfine")

Bir oda beşini de geçmeden bitmiş sayılmaz. **Görüldü** = çalışan oyunda görüldü. **Yazıldı** = kod ya da model var, oyunda daha görülmedi. **Yok** = başlanmadı.

| Oda | 1 Dokunma | 2 Malzeme sesi | 3 Pişmiş ışık | 4 Hikâye | 5 Uyarlanır çözünürlük |
|---|---|---|---|---|---|
| Üs seyir odası | Görüldü (telsiz: tutma, bırakma, devrilme; fincan: çarpışması eksikti, düzeltildi) | Görüldü (kayıtta 11 vuruş, 3 sallanma) | Görüldü | Görüldü | Yazıldı |
| Üretim katı (atölye, su, sera) | Görüldü (fincan, kartuş, telsiz, dozimetre) | Görüldü (sallanma); vuruş Yazıldı | Görüldü | Kısmen Görüldü | Yazıldı |
| ITV-01 köprü | Yazıldı (defter, fotoğraf, tornavida) | Yazıldı | Görüldü | Görüldü | Yazıldı |
| ITV-01 yemek odası | Görüldü (poşet tutulup taşındı) | Yazıldı (folyo, kâğıt, sac) | Görüldü | Görüldü | Yazıldı |
| ARES (MDV-04) | Yok (defter, kalem) | Yok | Görüldü | Görüldü | Yazıldı |
| Üs: ateşleme odası | Kısmen Görüldü (yoklama, telefon değil) | Yok | Görüldü (26 Aralık) | Görüldü | Yazıldı |
| Üs: yemekhane | Kısmen Görüldü (radyo, televizyon, gazete, kahvaltı) | Yok | Görüldü (26 Aralık) | Görüldü | Yazıldı |
| Üs: yatakhane | Kısmen Görüldü (telefon, radyo, televizyon, gazete) | Yok | Görüldü (26 Aralık) | Görüldü | Yazıldı |
| Üs: motor havuzu garajı | Kısmen Görüldü (araç, radyo); eşyalar tutulmuyor | Kısmen (araç) | Görüldü (26 Aralık) | Görüldü | Yazıldı |
| Ay modülü kokpiti | Kısmen Görüldü | Yok | Görüldü | Görüldü | Yazıldı |
| Meridian istasyonu | Yok | Yok | Görüldü | Görüldü | Yazıldı |

Sıra: seyir odası, üretim katı, ITV-01 köprü, ARES, Ay modülü, istasyon.

Uyarlanır çözünürlük bugün varsayılan olarak kapalıdır; ölçüm iyi çıkarsa açılır. Menüye satır eklenmez (menüler onaylı).

## Mürettebata atılan eşya (sahibin isteği, 25 Aralık 2026)
Yalnız ITV-01 (köprü ve yemek odası). Editör oyununda görüldü, pakette daha denenmedi.
- Gören ve yavaş gelen (170 cm/s altı) yumuşak eşyayı yakalar, geri yollar. Beşincide 40 sn el koyar. Hızlı gelen ya da görülmeyen çarpar, kişi irkilir.
- Termos, kronometre, tornavida: yakalamaz, yana çekilir ve uyarır. Ağırlıksızlıkta kütle kalır.
- Karar zar değildir (`AA9ItvOrbit::Judge`). Sözler `Content/Data/Talk/ship_4.txt`. Sınama: `a9.Us itv at <eşya> <kişi> <cm/s>`.
- Yok: Ay üssü, seyir odası ve istasyon.
