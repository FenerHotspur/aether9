# Thomas Marlow: the player's own voice (1957-1969)

Owner's wish, 2026-12-25: the main character makes the game. He is an astronaut but not too clever: goofy, funny, talks to himself. Study comedians such as Nathan Fielder and Andy Kaufman for technique. World-class script, flawless voice.

## Who he is
- Flies the 1957-1969 missions. Daughter Nora (her letters are in `A9Letters.cpp`). "Uncle Pete" is the voice on the radio.
- His hands are always right. Only his head wanders. He never endangers the ship for a joke, and the game never makes the player fail for one.
- To people he says "It went well." Alone, he does not stop.
- He treats small etiquette as the emergency, and emergencies as small etiquette.
- He does not know that he is funny. No winks, no puns, no pop culture, nothing after 1969.

## Technique taken from the study (technique only; no jokes, persona, voice or wording of a real person)
- Total sincerity about something tiny. The silence after the line is part of the line.
- Commit to the wrong frame and stay in it.
- The feeling comes in sideways: Nora, the car, the front door.

## Rules
- Each moment is told once per career. At least 40 s of silence between two moments.
- Never over the radio, a film, a cinematic, a menu or a ship conversation. If there is no room within 20 s the line is dropped for good.
- Only blocks marked `!` may come in a tense phase, and they are at most a few words.
- When something truly matters, he is quiet.
- Not in the 2029 mission (that is Ida's time).
- `a9.Tom 0` turns him off.

## Files
Script `Content/Data/Talk/tom.txt` (English, Danish, Turkish). Voices `Tools/a9_tom_ses.py` -> `Content/Data/Voice/tom.bin`. Code `A9TomVoice`, moments `A9ExpeditionTom.cpp`.

## Voice: honest status
- Synthetic. Pocket TTS (Kyutai; weights CC-BY-4.0, attribution required) led by a reference mixed from Kokoro voices (Apache-2.0). It is nobody's real voice, and no comedian was imitated.
- Checked by speech recognition and pitch measurement only. Nobody has judged the comic timing by ear yet; that needs the owner. A human actor would still do better.
- English only. Danish and Turkish are subtitles, not localized audio. The translations have not had a professional review.

## Written but not yet connected to the game
bell, bikefall, card, crater, dropped, freightlift, hold, oldthing, oprerr, packer, suit, threwat, wetfloor, wiped.

# Hayat hikâyesi (sahibin isteği, 26 Aralık 2026 22:59: "ana karakterimizin hikâyesini de yaz")
Kaynak: Nora'nın mektupları, dosyalar ve bar hesabı. [oyunda] zaten yazılmış olandır, [yeni] bu gece kurulmuştur ve onlarla çelişmez.
- **Doğum** [yeni]: 4 Kasım 1924, Port Halcyon dışında Marlow çiftliği [oyunda: zarfta "MARLOW FARM"]. Tek çocuk. Tarlada konuşacak kimse yoktu, kendi kendine konuşmayı orada öğrendi. Hayvanlar iyi dinleyiciydi; alışkanlık kaldı.
- **1943-45** [yeni]: kargo uçağı pilotu. Asker değil, konserve ve posta taşıdı. Bir kasa yumurtayı kırmadan indirdiği gün adı çıktı. İşi hep bu oldu: bir şeyi yavaşça yere koymak. Arabada neden yapamadığını kendisi de bilmez.
- **1948** [yeni]: karısı **Ellen** ile bir otoparkta tanıştı. Arabasını onunkinin önüne park etmişti; Ellen üç saat bekledi, o özür dilemeyi ancak dördüncü cümlede başardı. **Nora** 1951 ilkbaharında doğdu [yaşı mektuplardan].
- **1955** [yeni]: üsse iki komşu birlikte girdi: Thomas ve **Jack Reed**. Jack hep birinci sandalyeye, Thomas ikinciye oturdu. Barda iki bardak süt isterlerdi; bira içtiklerini sansınlar diye karton bardakta.
- **Ekim 1957** [oyunda]: Thomas uçtu. Jack'in oğlu Tommy, Nora'ya "baban dükkânda çalışıyor" dedi ve bahsi kaybedip yeşil bilyesini verdi.
- **Mart 1958** [yeni, SIR]: sıra Jack'indi. Yönetmen "HOLD" kelimesini bir kez geç söyledi [oyunda: tahtadaki tek kelime, M.]. Kimse Thomas'a kızmadı; en zoru da buydu.
- **O günden beri**: ikinci sandalyeye oturur, birincisi boş durur [oyunda]. Her gece iki süt ister, birini içer [oyunda]. "İyi geçti" der, çünkü o sabah Jack'in karısına söylemek zorunda kalmadığı tek cümle buydu.
- **1962, 1966** [oyunda]: iki kötü gün. Ellen paltosuyla radyonun yanında; kırk dakika sessizlik ve bir tabak borcu.
- **1967** [yeni, sahibin kararı 23:02]: Ellen ile sessizce boşandı. O günden beri 14-B'de kalır. Ellen 1969'da yine paltosuyla radyonun başındadır.
- **1968** [oyunda]: Ay'ın arkasında 47 dakika. Söyleyecek hiçbir şeyi çıkmadı.
- **Temmuz 1969** [oyunda]: 44 yaşında indi. İlk sözü "Merhaba" oldu. İniş takımına çekiçle Nora'nın adını ve bir cümle kazıdı, eve dönünce hiç söylemedi. Aynı akşam Tommy Reed Marlow'ların salonunda ağladı; sebebini yalnız Thomas ile Ellen bilir.
- **Sonrası** [oyunda]: yaşlandı, bulaşık yıkadı, yarım saat geç cevap verdi: "Yeşildi."

## Kural
Jack Reed oyunda HİÇ anlatılmaz. Boş sandalye, ikinci süt, HOLD ve ağlayan Tommy durur; birleştiren oyuncu bulur, birleştirmeyen hiçbir şey kaçırmaz.
## Connie ile bağı (yeni)
Mektuplarını Connie'nin masasına bırakır, zarfı boştur. Connie bilir, yine de pulunu yapıştırır. Devamı: `CONNIE_VE_ALP.md` (Connie ve Thomas).
