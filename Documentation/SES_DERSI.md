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

## İkinci ders (sahip, 28 Aralık 02:38): "Aether9 Master Audio Curriculum & AAA Benchmark Research"
Tamamı okundu; içindeki 75 bağlantı tek tek okunmadı, gerektikçe bakılır. Uygulanacak düşünceler:
11. **Sarsıntı sesi hızlanmanın değişiminden doğar** (Flight Simulator): pano, zincir, yük ve cam tıkırtısı gövdenin sarsıntısıyla çalar, rastgele çalmaz. İlk yer: ağır çekici.
12. **Her ses çıktığı yerin tam üstündedir** (The Last of Us II): pervane, pompa, eviren ayrı ayrı noktalar.
13. **Temiz kayıt saklanır, dönemin bozulması sonradan eklenir** (Alien: Isolation).
14. **Konuşma sırasında yalnız orta bant kısılır** (300-3000 Hz; Cyberpunk); motorun alt sesi kalır.
15. **Nefes geç düzelir** (Dead Space Remake): çaba düşünce 15-20 saniyede iner.
16. **Havadan gelen ses ile gövdeden gelen ses ayrı yollardır** (Star Citizen): basınç düşünce birincisi söner, ikincisi kalır.
17. **Dinleme odası**: bütün seslerin yan yana denendiği boş bir harita (yapılacak).
Yeniden giriş, plazma sessizliği, S-band kaybı, F-1 ateşleme sırası ve alarm sayıları: Ay ve kapsül işine dönülünce NASA kaynağından doğrulanır ve sahibe sorulur (korunan dünya).

## Derslerin oyundaki karşılığı (28 Aralık 03:00; sahip 02:58: "free sesler mi buldun sadece? ... Half-Life Alyx seviyesi araştırma yaptım ben")
Durum: **var** = oyunda ve duyuldu/ölçüldü; **yazıldı** = kod hazır, oyunda daha denenmedi; **yok** = yapılacak. Kod: `Florida/A9Ears.{h,cpp}` (yalnız Florida haritaları).

| Dersten | Karşılığı | Durum |
|---|---|---|
| Alyx: "ne kadar dışarıdayım" tek sayısı | 14 ışın kulağın çevresini tarar, 0-1 açıklık verir; rüzgâr, böcek, kuş ona göre boğulur | yazıldı |
| Alyx: pişmiş oda yankısı | aynı ışınlardan oda ölçüsü ve yutma, Eyring formülüyle yankı süresi (en çok 1,5 sn); her sokak, garaj, sundurma kendi yankısını alır | yazıldı |
| Alyx/Cyberpunk: yansıma | kapı, korna, kapak, çan en çok üç gerçek duvardan, yolun uzunluğu kadar gecikerek (343 m/sn) ve tizi azalarak döner | yazıldı |
| Sesin hızı | uzaktaki ses geç gelir | yazıldı |
| Flight Simulator: sarsıntıdan zangırtı | ağır çekicide var; kamyonet ve ötekiler | yazıldı / yok |
| Kabin ile dışarısı | motorun tizi sacın ardında kalır, cam ve kapı açılınca açılır; yakın duvar egzozu geri yollar | yazıldı |
| Canlı çevre | yüksek sesten sonra böcek ve kuş susar, yavaşça geri gelir | yazıldı |
| Dört katman (baş, gövde, alt, kuyruk) | kuyruk yankıdan gelir; ayrı alt katman | yok |
| Katı cisim çarpması: hız ve malzeme | dokunulan eşyalar (A9Touch) var; Florida eşyaları | yok |
| The Last of Us II: zemine göre ayak sesi | beş zemin; toprak sokak ve çimen ayrımı eski şehirde eksik | kısmen |
| Star Citizen: havadan ve gövdeden iki yol | Ay ve kapsül işi: sahibin onayıyla | yok |
| Dead Space: geç düzelen nefes | oyuncu nefesi | yok |
| Konuşmada yalnız orta bandın kısılması | telsiz görevlerinde | yok |
| Arıza kulakla anlaşılır | çekicide hava zili ve fan var; motor ısısı, kayış, ıslık | kısmen |
| Toplam yükseklik -24 LUFS | `a9.Kulak kayit` / `bitir`: oyunun karışımı dosyaya alınır, ölçülür | yazıldı |
| Dinleme odası haritası | | yok |
