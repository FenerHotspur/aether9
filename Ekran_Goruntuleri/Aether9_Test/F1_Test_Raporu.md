# AETHER9 - PHASE 1: Etkilesim dogrulamasi (paket exe)

Surum: Aether9_Windows_Demo_v4 (test paketi). v3 ve Aether9_Windows_Test korunur.
Baslatma: Tools\A9_Demo_Test_Sira.bat (hikaye kapali; bakis test yardimi ile tuslara cevrilir, TIKLAMA gercek sol tik).

## Sonuc (paket exe, gercek Tab + gercek sol tik)
| Adim | Odak (izleme) | Basilan | Sonuc |
|---|---|---|---|
| Tab | panel modu kilitli | - | odak izleme calisiyor |
| VERB | DSKY_VERB | DSKY_VERB | ok |
| 1, 6 | DSKY_1, DSKY_6 | ayni | ekranda VERB 16 |
| NOUN | DSKY_NOUN | ayni | ok |
| 6, 8 | DSKY_6, DSKY_8 | ayni | ok |
| ENTR | DSKY_ENTR | ayni | ekranda VERB 16 NOUN 68, R1-R3 +00000 |
| Bus A (1) | MainBusA | ayni | DSKY ekrani karardi (guc kesildi) |
| Bus A (2) | MainBusA | ayni | DSKY yeniden acildi (isinma, 00) |

Kanit: F1_paket_DSKY_VERB16.jpg, F1_paket_DSKY_V16N68.jpg, F1_paket_BusA_kapali.jpg, F1_paket_BusA_acik.jpg, F1_paket_etkilesim_gunlugu.txt

## Duzeltilen hata
- Kucuk DSKY tuslarinda komsu tus odagi caliyordu (2.5 cm kure taramasi; DSKY_1 hedeflenince DSKY_0 seciliyordu).
  Duzeltme (AstronautPawn::UpdateFocusTrace): once tam nisan cizgisi, degmezse kure taramasi (nisan yardimi). Paket testte 9/9 dogru tus.

## Eklenen test yardimi (oyunu degistirmez; yalnizca komut satiriyla)
- -A9BakisOdak, -A9BakisYaw=, -A9BakisPitch=, -A9BakisSira=ID+ID+...
- [A9] Odak / Etkilesim gunluk satirlari (Saved/Logs/Aether9.log)

## Kalan / gozlenen sorunlar
1. Uzaktan gonderilen yapay fare hareketi oyunda cok kucuk donus yapiyor; gercek fare ile manuel his testi SefBlood'da yapilmali (hassasiyet dusuk olabilir).
2. Paket oyunda Esc alti konsol tusu (~) bu klavyede konsolu acmiyor.
3. Hikaye kapaliyken kabin zemininden ay yuzeyi goruluyor (zemin eksik/gizli).
4. DSKY sol EL alaninda bozuk/egik sari cizgiler (yazi z-fighting), yazilar kucuk - PHASE 2.
5. Tus basilinca tus asagi iner ve odak bir an arkadaki parcaya kayar (zararsiz).
6. Hikaye acikken insis kumanda edilmezse arac devriliyor - PHASE 4.
