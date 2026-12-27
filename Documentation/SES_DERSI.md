# Ses dersi (sahipten, 28 Aralık 2026 02:30)
"Kusura bakma Ada ama ses konusunda iyi değilsin, sana bir ders hazırladım, oku ve öğren iyice." Kaynak: "Aether9 Audio Engineering Blueprint" (Gemini ile hazırlanmış belge). Tamamı okundu. Belge bir yapay zekâ derlemesidir: sayıları kullanmadan önce birinci kaynaktan doğrulanır.

## Neden gerekti
Kamyonetin kapısı geğirme gibi duyuluyordu (02:15). Gıcırtı 46-70 Hz vuruşla üç dar banda (640, 1240, 2600 Hz) bindirilmişti; insan gırtlağı da böyle ses çıkarır. Ölçülmeden ve dinlenmeden konmuştu.

## Kurallar (bundan sonra her seste)
1. **Dört katman:** baş (keskin vuruş), gövde (orta), alt (alçak), kuyruk (oda). Tek katmanlı ses cılızdır.
2. **En az üç çekim** ve küçük perde oynaması; aynı ses iki kez üst üste çalmaz.
3. **Önce gerçek kayıt**, sentez en son. Motor ve elektrik uğultusu gibi fiziği bilinen sesler sentezlenebilir.
4. **Her ses sınavdan geçer:** `python3 Tools/a9_ses_olc.py <klasör>` (tek kanal, 48 kHz, tepe en çok -1 dB, sessiz baş, gırtlak sınaması). Eski dört kötü sesi yakalıyor. Sınav kulağın yerini tutmaz.
5. Uzaysal ses tek kanaldır. Çarpma sesi 80 ms'den sık çalmaz. Aynı anda en çok 32-48 ses.
6. **Bir ortak yankı**, kısa (en çok 1,5 sn). Uzun evrişimli yankı bu işlemciye ağırdır.
7. Dönen ortam sesi dünyaya sabittir, başla dönmez. İçerisi ile dışarısı tek bir sayıyla (kapı açıklığı) geçişir.
8. Arıza kulakla anlaşılır: gerilim düşerse uğultu kalınlaşır, soğutma bozulursa pompa zorlanır.
9. Ay'da hava yoktur: yalnız dokunulan şeyden gelen boğuk titreşim duyulur.
10. Toplam yükseklik hedefi -24 LUFS, tepe -1 dBTP; oyunun içinden kaydedilip ölçülür.

## Uygulanmayan ya da bekleyen
- **Karar (sahip 02:37: "Sen karar ver"):** gerçek kayıt olarak yalnız küçük, tek tek CC0 dosyalar alınır; adı, boyutu ve lisansı indirmeden önce sahibe yazılır ve `Kayit_CC0/KAYNAK.md`'ye girer. Dev paket ve üyelik yok. Genel ses ayarlarına dokunulmaz; ses sayısı Florida kodunda sınırlanır.
- Steam Audio, Sonniss: kullanılmıyor. BBC arşivi kullanılmaz (ticari oyuna uygun değil).
- REAPER ve öteki programlar: satın alma yok; sesler betikle hazırlanıyor.
- Ses kanalı sayısı ve önbellek ayarı bütün oyunu, Ay ve Mars'ı da etkiler: korunan alan, onaysız değişmez.
- Belgedeki alarm frekansları (750/2000 Hz, 3 kHz): kokpit onaylıdır, dokunulmaz; ileride kaynaktan doğrulanıp sorulur.
- Belgenin işlemcisi (3550H) bizim dizüstü (2500U) değildir; bütçeleri ölçmeden kullanma.
