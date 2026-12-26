# RECOVERY ONE (görev; "Elden Ele"nin ilki)
Kod: `A9ExpeditionRecovery.cpp`, `A9ExpeditionHeli.cpp`, `A9HeliSim.h`. Modeller: `Tools/a9_rc_kurtarma.py`, `a9_hy_ic.py`. Sesler: `Tools/a9_hy_ses.py`. Sınama: `a9.Sefer huey 11..15`, senaryo `urec`.

| Adım | Kim | Ne yapar | Ne zaman geçer | Sonrakine ne kalır |
|---|---|---|---|---|
| gidiş | pilot | iğneyi izler, turuncu dumanı bulur | kapsüle 170 m | yakıt |
| dalgıçlar | pilot | alçalır, sabit tutar | 3 sn: 8,5 m altı, 2,6 m/s altı, 5-42 m uzakta | |
| yakalık | dalgıçlar (oyuncu bekler, tırmanır) | yakalık ve sal | 19 sn | kapsül daha az yatar |
| üstüne gel | pilot | salın üstünde asılı kalır | 2,2 sn: 11 m içinde, 7-20 m yüksekte | halat boyu, ağın salınımı |
| vinç | vinççi | ağı indirir, üç kişiyi tek tek alır, pilota yön söyler | 3 kişi içeride | geçen süre = yakıt |
| gemiye | pilot | sallanan güverteye iner | 2 sn kızaklar güvertede | |

Kimse ölmez. Kötü asılı kalış ağı sallar, süre uzar; yakıt azalırsa kule uyarır.
Tarihî değil, kurgudur (Halcyon Nine). Yöntem Apollo 1969 denizden kurtarmasından: önce yüzücüler, yakalık, sal, ağla tek tek alma, gemiye dönüş.

Eksik: kapsülün paraşütle inişi, yüzücünün oynanması, insan gövdeleri, kayıt noktaları, kumandayla deneme.
