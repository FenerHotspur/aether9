# Dokunma motoru (sahip, 28 Aralık 2026 22:20)

Kural: "Every physical event the player should feel must have a meaningful, hardware-appropriate response." Animasyon ya da olay oldu diye titreşim yoktur; her değer araçtan okunur.

Akış: aracın fiziği → `FTelemetry` (gerçek birimler) → `FMixer` (profil, öncelik, soğuma, kısma) → `FOut` (ağır ve hafif motor, iki tetik) → kumanda.

| Parça | Yer |
|---|---|
| Hesap, motordan bağımsız | `Public/Haptics/A9HapticCore.h` |
| Unreal bağı, Blueprint arayüzü, kayıt | `Haptics/A9Haptics` (`Feed Machine`, `Strike`, `Report`) |
| On profil | `Content/Data/Haptics/profiller.json` (oyun açıkken `a9.Titresim profil` yeniden okur) |
| Kumandaya yazma | `A9Gamepad::Mix`, `A9SonyPad` (DualSense raporu 0x02, tetik blokları) |
| Sınav, oyunsuz | `Tools/a9_titresim_test.cpp` |
| Oyunda ölçme | `a9.Titresim durum`, `a9.Titresim izle <sn>` → `Saved/Ses/Titresim.csv`; senaryo `tk1` |

## Kurallar
1. Değişmeyen motor titreşimi yaklaşık üç saniyede söner, devir ya da yük değişince geri gelir.
2. Bir vuruş gelince arkadaki sürekli titreşim kısılır; sürekli olanların toplamının profilde tavanı vardır (`Most`).
3. Teker havadayken ve boşlukta yol titreşimi yoktur.
4. Kumandaya saniyede en çok 60 kez ve yalnız değer değişince yazılır; yazılamayan komut yeniden denenir (takılı kalan titreşimin sebebi buydu).
5. Sağ ve sol gövde motoru yön anlatmaz: biri ağır, biri hafiftir.

## Durum
| Makine | Bağlı mı | Oyunda ölçüldü mü |
|---|---|---|
| Ağır çekici ve dorsenin pimi | kodda | hayır |
| Arabalar, kamyonet, minibüs | aynı temelden geliyor | hayır |
| Bisiklet, motosiklet | kodda, kendi benzetimlerinden (sarsıntı, darbe, kayma, fren, devir) | hayır |
| Vinç (halat gerginliği, devirme payı, pompa) ve vinçli helikopter (pal geçişi 18,5 Hz, ip yükü) | kodda | hayır |
| Uzay, uçak, Ay aracı, Mars | yalnız profil var, araç bağlı değil | hayır |
| DualSense tetik direnci (USB) | kodda | hayır |
| DualSense gelişmiş titreşim (ses kanalı) | yapılmadı | |
| Xbox tetik motorları (GameInput) | yapılmadı; denenecek kumanda yok | |
| Bluetooth ile titreşim | yapılmadı (rapor ayrı denetim kodu ister) | |

Ay ve Mars araçları korunan alandadır: bağlanmaları sahibin ayrı onayını bekler.
Kaynaklar: sahibin 21 sayfalık araştırması (`El_Kitaplari`, yalnız yerelde); tetik blokları Microsoft GameInput deposundaki DualSense yardımcısının yayımladığı düzenle aynıdır (kod alınmadı).
