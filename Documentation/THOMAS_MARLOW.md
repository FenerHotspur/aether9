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
corridor, packer, wetfloor, suit, card, van, padlift, seated, hold, oprerr, alarm, landed, landedhard, wiped, oldthing, crater, docking, splash, bell, bikefall, freightlift, dropped, threwat.
