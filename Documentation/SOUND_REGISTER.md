# Sound register

Made by `python3 Tools/a9_ses_kaydi.py` on 24 December 2026. One line for each of the 327 files is in `SOUND_REGISTER.csv`: length, sample rate, peak, average loudness, script, and whether the game names it directly.

**Origin.** Every file in this table is made for Aether9: calculated in Python, or spoken by the local voice Kokoro (Apache-2.0). No sound library, no recording of another company and no online service is used. Exceptions: the radio programmes that play public-domain compositions, synthesised here (`Kaynak_Varliklar/08_Ses/Radyo`), see the credits.
**Checks.** 0 of 327 files are clipped. Loudness is an average of the loud parts in dB below full scale, not a certified LUFS measurement.

| Folder | Files | Seconds | Loudness, dB | Made by |
|---|---|---|---|---|
| 08_Ses/Dokunma | 25 | 10 | -35 to -19 | a9_dk_ses.py |
| 08_Ses/Expedition | 15 | 64 | -30 to -14 | a9_ex_ses.py, a9_mt_ses.py |
| 08_Ses/Immersion | 7 | 13 | -33 to -15 | a9_im_ses.py |
| 08_Ses/Imza | 24 | 332 | -37 to -24 | a9_dk_ses.py, imza.py |
| 08_Ses/Makine | 12 | 59 | -28 to -16 | a9_ss_ses.py |
| 08_Ses/Oda | 7 | 2 | -28 to -21 | a9_ln_ses.py |
| 08_Ses/Operasyon | 9 | 14 | -29 to -15 | a9_oc_ses.py |
| 08_Ses/Prolog | 14 | 158 | -21 to -15 | a9_prolog_ses.py |
| 08_Ses/Radyo | 14 | 1968 | -24 to -18 | ?, beste.py, klasik.py |
| 08_Ses | 22 | 44 | -20 to -3 | a9_adim17_tam_dongu.py, a9_mt_ses.py |
| 08_Ses/Telsiz | 110 | 388 | -20 to -15 | ? |
| 08_Ses/Teyp | 6 | 47 | -29 to -18 | a9_teyp_uret.py |
| EarthReturn/Ses | 9 | 46 | -22 to -14 | a9_drone_ses.py, a9_prolog_mesh.py |
| EarthReturn/Telsiz | 20 | 63 | -18 to -16 | ? |
| Filmler/Ses | 28 | 320 | -35 to -20 | a9_ares_film.py, a9_drone_ses.py |
| Immersion/Oyuncak | 1 | 2 | -22 to -22 | ? |
| Mars/Ses | 2 | 6 | -14 to -10 | a9_drone_ses.py |
| Station/Ses | 2 | 17 | -27 to -19 | a9_ex_ses.py |

`?` means that the script was not found automatically: radio calls were spoken with the voice tool directly from the text tables.

## Where sound is physically possible
- **Moon and open space.** No air, so nothing is heard from outside. What is heard comes through the suit, the seat or the hull: motors through the frame, breath, pumps, fans, radio.
- **Mars.** Thin CO2 carries low sounds a few metres; high tones fade first. Wind is quiet and low.
- **Inside a cabin or a base room.** Air at a third to one atmosphere: normal sound, placed at the machine that makes it.
- **Touch.** Each material has its own hit: steel plate, plastic, porcelain, stone, foil, paper. Heavy things are lower and louder.

## Open
- Nobody has mixed the whole game by ear on headphones and on speakers.
- The station and the rover still use flat sound without a place.
- Sonniss GDC, Freesound and NASA audio were allowed by the owner. First one added on 26 December 2026: crane idle and start (`SW_DV_M2_0_B`, `_0_Y`, `_Mars`) from freesound.org 487161, craigsmith, "Old Large Truck Start Idle Out", CC0, HQ mp3 preview. A six-cylinder engine at about 585 rpm. Higher engine speeds are still computed. Not heard in the game yet.
