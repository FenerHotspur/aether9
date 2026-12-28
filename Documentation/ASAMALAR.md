# Aether9 — resmî 12 aşamalı üretim sırası (sahibin mesajı, 27 Aralık 2026 14:24)
"Follow this exact sequence. Do not invent, skip, reorder or combine stages."

| # | Aşama (sahibin sözleriyle) | Durum |
|---|---|---|
| 1 | Project Audit, Backup & Asset Inventory — Audit the existing project, preserve working systems, back up the old map and catalogue every existing UE Store/Fab asset. | **BİTTİ** 27.12.2026 (aşağıda) |
| 2 | Real Florida Terrain & Geography — Build the playable 2 × 2 km landscape with authentic Florida terrain, soil, elevation, water and collision. | Kuruldu; paketli v44'te görüldü (27.12 19:25). Deniz ve tam tarama paketli sınaması v45'te |
| 3 | Roads & Transportation Infrastructure — Complete connected roads, intersections, sidewalks, bridges, paths and parking areas. | asfalt, çizgi, dokuyu yumuşatan kenar kuruldu; kaldırım ve köprü yalnız kaynak gösterdiği yerde. Paketli sürüş v45'te |
| 4 | First Building: Player's Home — Finish the entire house, interior, exterior, furniture, lighting, doors, collision and functionality. Obtain my approval. | ev, bahçe, ışık, kapı v44 paketinde çalıştı; son düzeltmeler (yatak örtüsü, minderler, temel kenarı) sınanıyor |
| 5 | Town & Urban Planning — Build the town systematically, one completely finished building at a time. Include residential, commercial and public areas. | hazırlık: `KASABA_YERLESIM.md`; 1. bina Countdown Diner modellendi, oyunda görülmedi |
| 6 | NASA Earth Base — Build historically authentic NASA facilities, launch complex, control buildings, hangars, service roads and fuel infrastructure. | bekliyor |
| 7 | Vehicles & Ground Transportation — Implement and test cars, trucks, MAY fuel tankers, motorcycles and bicycles. | bekliyor (araç kodu yazıldı, denenmedi) |
| 8 | Railway & Airport — Complete functional railway tracks, stations, trains, airport infrastructure, aircraft and ground operations. | bekliyor |
| 9 | Natural Environment & Landscaping — Add geographically appropriate Florida vegetation, forests, wetlands, fields, beaches and water. No random asset scattering. | bekliyor |
| 10 | Living World & Economy — Implement pedestrians, NPCs, traffic, businesses, services, trains, aircraft operations and the MAY fuel economy. | bekliyor |
| 11 | Visual Quality, Audio & Optimization — Complete historical atmosphere, lighting, weather, signage, sound, radio, LODs, HLODs and RX 560X optimization. | bekliyor |
| 12 | Packaged Build, Gameplay Testing & My Approval — Test walking, swimming, driving, motorcycles, bicycles, buildings, collision, streaming and performance in the packaged game. | bekliyor |

**STRICT EXECUTION RULES (aynen):** Continue the work already in progress. Do not discard or unnecessarily rewrite completed work. · Stage 1 must be completed as a formal audit and backup, even if some tasks have already started. · The 2 × 2 km prototype is the first playable milestone. · Finish one building completely before starting another. · Every designed area must be physically explorable using appropriate transportation. · Preserve all working assets and systems. · Use existing UE Store/Fab assets first. Research alternatives, but never download or purchase without approval. · No random trees, decorative clutter or artificial invisible walls. · Test every major milestone in a packaged build. · Never expand to 4 × 4 km until I personally play and approve the 2 × 2 km prototype. · Report actual results. Never describe untested code as working.
"Quality and genuine playability always take priority over speed."

## Tam yetki (sahibin mesajı, 27 Aralık 2026 15:43)
"Take full autonomous ownership of building and integrating the NEW Aether9 Earth Base." Tam metin: `Documentation/gorev_tam_otonom_2026-12-27.txt`.
Nasıl uygulanıyor:
- Olağan yapım kararları (yerleşim, varlık seçimi, teknik çözüm, sıradaki bina) sorulmaz; yapılır, sınanır, raporlanır.
- Bir binadan ötekine geçmek için onay beklenmez, ama bina bitmeden (iç mekân, kapı, ışık, çarpışma, paketli sınama) ötekine geçilmez.
- 12 aşamanın sırası değişmez; mesajdaki 10 adım bu sıranın içine oturur.
- Kaldırılmayanlar: 4 × 4 km için onun oynayıp onaylaması; satın alma ve indirme onayı; Ay ve Mars haritalarına dokunulmaması; MAY'in "bitti" sayılması için onun sözü.
- "Batch 1–40": **bu numaralı paketler VARDIR** (sohbette gönderilen Batch 02–40; önceki "yok" notu yanlıştı, 27.12 16:57 düzeltildi). Tam liste `Documentation/SAHIBIN_PAKETLERI.csv`; projede `Paketler_2412/2512/2612` içinde konusuna göre adlandırılmış kopyaları durur.

## 1. aşama denetim listesi (kapandı, 27 Aralık 2026 16:51)
- [x] Eski harita derleniyor, 27.12 oyunda denendi, donduruldu
- [x] Yedek: `D:\Oyunlarim\Aether9_Yedek_2026-12-27`, 11.978 dosya, 10,87 GB, hepsi hash ile karşılaştırıldı, 0 sorun (.git kopyalandı, hash ile bakılmadı; iç disktedir, dış diskte ikinci kopya yok)
- [x] Varlık envanteri: 13.099 varlık (XLSX)
- [x] Görsel galeri: 6.657 resim (geri kalanın gömülü küçük resmi yok)
- [x] Taşıma listesi: `TASIMA_LISTESI.csv`; paketlerimiz: `PAKET_LISTESI.csv` (79)
- [x] Eksikler ve teknik sorunlar: `EKSIK_LISTESI.csv` (11 kalem; satın alma istenmedi)
- [x] Sistem denetimi: 49 kod bölümü derleniyor. O gün oyunda denenen yalnız Expedition (eski üs) ve Florida; ötekiler bugün denenmedi, "çalışıyor" diye yazılmadı
- [x] Pişmiş ışık yeni haritada çalışıyor (ev, garaj, bar denendi)

## Onay ve gece çalışması (sahibin mesajları, 27 Aralık 2026 15:51, 15:56, 15:59)
- 15:51: "Tamam, çalışma düzenini onaylıyorum." Her bina tamamen biter, ışığı pişer, etkileşimi ve performansı sınanır; sınama bitmeden başka binaya geçilmez. Bütün paketler denetlenir. "Sonraki aşamaya ancak test edilmiş sonuçlarla geçelim."
- 15:56: tam metin `gorev_en_iyi_acik_dunya_2026-12-27.txt`. Yeni vurgular: yalnız elle etkileşim düzeni korunur; üç MAY garajı; geç gelen doku, siyah yükleme ekranı ve gölgelendirici takılmaları araştırılıp düzeltilir.
- 15:59: gece boyu kendi başıma çalışılır, soru sorulmaz, ilerleme mesajıyla vakit harcanmaz; riskli ya da izin isteyen iş yapılmaz, yazılır. Durmadan önce ayrıntılı sabah raporu: bitenler, konan varlıklar, çalışan sistemler, sınamalar ve gerçek sonuçları, hatalar, kalanlar, yedek ve Git, tam başlangıç noktası.

## Gece yetkisi (sahip, 2026-12-28 06:10)
"Ben uyurken aralıksız, ciddi ve profesyonel şekilde çalışmaya devam et." Soru yok, rutin onay yok; boşta kalınmaz. Rastgele içerik yok, çalışan sistem bozulmaz, kritik değişiklikten önce yedek ve git kaydı, sınanmayan iş bitti sayılmaz. Riskli ya da geri alınamaz işte durulur ve raporlanır (satın alma, indirme, Ay/Mars, main dalı, yayın bu yetkiye girmez).
