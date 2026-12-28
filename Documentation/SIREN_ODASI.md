# Siren odası (sahip, 2026-12-28 06:03: "Evet siren odası olsun bir tane")

Yeri: YENİ Dünya üssü, aşama 6 (üs + SILO-4 + montaj binası). Kesin nokta üssün planında ölçülür. Dört resim istemi 06:05'te verildi (siren, kontrol dolabı, oda, eşyalar).
Mekanik (tek tuş): kapağı kaldır, düğmeye bas; siren döner, sesi çarkın hızıyla tizleşir (perde = kanat sayısı x devir / 60), 20-30 saniyede tam sese çıkar, bırakınca yavaşça iner. Uzakta geç ve boğuk duyulur (343 m/s). Radyoda tatbikat anonsu. Yanlışlıkla çalınırsa kasaba tepki verir, haber okunur.
Kurallar: gerçek sivil savunma amblemi ve gerçek EBS/EAS uyarı tonu yok; tatbikat olduğu bellidir; gerçek olay gibi sunulmaz.
## Yapı (28 Aralık 07:45)
- Yer: (820, -783), yaw 165; üreticiler `Tools/a9_so_oda.py` (iç), `a9_so_dis.py` (dış), `a9_so_ses.py`, `a9_so_kagit.py`; Unreal `a9_so_kur.py`; oyun `AA9SirenRoom` (AA9House'un alt sınıfı).
- Tek tuşla iş gören 29 parça: dolap kapağı, düğme kapağı, düğme, bıçak şalter (hattı keser), süre seçici (15 / 38 / 90 sn), iki gösterge (devir ve akım gerçek sirenin çarkını okur), üç lamba, saat (oyunun saati), kırmızı telefon (öteki uçta biri var), telsiz, fener, masa lambası, tavan lambası, yedi çekmece, sandalye, elle çevrilen siren, camlı kutu ve çekiç.
- Okunan: camın arkasındaki mektup (cam kırılınca alınır), nöbet defteri. Nöbetçi Ruth Hale kurgudur.
- Eksik: sokaktaki insanların tepkisi henüz yapılmadı.
Durum: oyunda sınanmadı.
