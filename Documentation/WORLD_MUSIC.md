# World music for Earth missions

Owner's directive, 25 December 2026. Three signature themes, eight situations, one adaptive system. The rule above all others: **the soundtrack must know when to stay silent.**

## 1. Audit of the project (25 December 2026)

| What exists | Where | State | Decision |
|---|---|---|---|
| Radio: 8 original pieces, 4 public-domain classics, one 1969 programme | `08_Ses/Radyo`, `A9RadioCatalog.cpp` | works | untouched; world music is silent while the radio is on |
| Danger layers: calm, curious, tension 1 and 2 | `KAT_*`, `UA9PresentationSubsystem` | works | untouched; they wait while a world theme sounds |
| Short signatures (19) | `IMZ_*`, `a9.An` | works | untouched |
| Prologue music | `Prolog/SW_A9_PR_Muzik` | works | untouched |
| Ambience of base, lake, forest, silo | wind, birds, water, tyres, chain | works | always louder than the music |
| Music for riding, landscapes, facilities on Earth | none | **missing** | this document |
| Music level | option "Mission Music Level" | works | also used here, no menu change |

There is no MetaSounds music graph in the project. The existing layers are plain looping waves started in the same frame; the new system uses the same proven method.

## 2. The themes

All three grow from one cell of four notes, **A D E F#**: a leap of a fourth, then two steps. Heard alone it is a question. All three are in D.

| | Name | Speed | Length | Colours | Meaning |
|---|---|---|---|---|---|
| **A. Freedom** | *New Page* | 104 | 48 bars, 1:51, seamless loop | fingerpicked steel strings, electric guitar melody, warm bass, soft analogue pad, light drums, strings and horn when the view opens | the road |
| **B. Wonder** | *First Light* | 72 | 24 bars, 1:20 | opening analogue sky, piano, flute, then violins, harp, glockenspiel, one restrained brass summit | the view |
| **C. Humanity** | *All of Us* | 72 | 24 bars, 1:20 | far horn, piano steps, teleprinter-like electronics, one cello, layered drums, full horns and strings | people and their work |

Wonder and Humanity share speed, key and every chord, so a major discovery can play both at once. The system then gives way in the strings and drums, so that only one melody leads.

What the music avoids: sidechain pumping, trailer hits, gated 1980s drums, stock loops, quotations of any film score or song.

## 3. The eight situations and the roadmap

| Situation | Music | State |
|---|---|---|
| Road trip and cycling | Freedom, layers follow speed | composed, connected |
| Beautiful day exploration (on foot) | silence and birds; later single guitar phrases from Freedom | planned |
| Aerial landscape | Wonder, sky and strings only | theme composed, not connected |
| Major discoveries | Wonder + Humanity together | composed, connected to the first full light in Silo-4 |
| Ocean or lagoon comes into view | Wonder, once per session | composed, connected |
| Mission transitions | 8-bar bridges between themes | planned |
| Historical Earth exploration | *The Year We Looked Up*: a jazz waltz from the same four notes; vibraphone, brushes, double bass, tape flutter | composed, waits for the museum |
| Golden hour and sunset | Wonder at half density, solo cello | planned |
| Mission preparation and departure | Humanity, growing from the suit-up room to the pad | theme composed, not connected |
| Mars and later settlements | Humanity again, thinner, slower, one instrument lost and one gained | planned |

Location identities will reuse the cell with one own colour each: base = teleprinter rhythm, forest = steel strings, lagoon = flute, Silo-4 = low horn, museum = vibraphone.

## 4. How it works

`UA9WorldMusic` (`Source/Aether9/*/Audio/A9WorldMusic`) knows nothing about the game. The mission tells it a few facts every frame (`FSense`: speed, riding, outside, openness of the view, someone speaking, blocked). `A9ExpeditionMusic.cpp` is the only place that reads the base and the forest. No camera or control is ever touched.

- **Start:** five seconds of real riding. Rhythm and strings first; bass, guitar and wide layer enter with speed, always on a two-bar line.
- **Admiring the view:** after 1.2 s without movement the guitar and drums leave; after 12 s nothing is left but the place itself.
- **Long rides:** after about a turn and a half the music ends by itself and up to 130 s belong to birds, wind and tyres.
- **Discovery:** plays once from beginning to end, never loops, never repeats in a session.
- **Speech:** the music drops to 30 % and comes back slowly. **Radio, sitting on the jetty, crane work:** no world music.
- **Commands:** `a9.DunyaMuzik 0|1`, `a9.Tema durum|hayret|insanlik|ikisi|sus`.

The music is not placed in the world: it is the player's inner voice, so it is plain stereo. Everything with a physical source stays spatial and stays louder.

## 5. Cost

13 stereo stems, 18 MB as Vorbis in the repository. At most 8 play at the same time. **Needs measurement:** memory and processor time in a packaged build.

## 6. Sources and missing material

- **Made here:** all notes; steel strings, electric guitar, bass, analogue synthesizers, drums, tape echo and rooms are calculated in `Tools/muzik/calgi.py`. Orchestra: VSCO 2 Community Edition samples, CC0 (Versilian Studios).
- **Known weakness:** the calculated electric guitar and drums are not recordings of a player. Free replacements that would help: a clean electric guitar and a dry 1970s drum kit under CC0 (for example the Versilian and Karoryfer free libraries; licence of each set must be read before use). They have not been downloaded.
- A real guitarist playing the Freedom melody would help more than any library. The notes are in `Tools/muzik/ozgurluk.py`.

## 7. Rebuild

```
python3 Tools/muzik/ozgurluk.py          # Freedom, stems and a listening mix
python3 Tools/muzik/hayret_insanlik.py   # Wonder and Humanity
python3 Tools/muzik/altmislar.py         # 1960s waltz
python3 Tools/muzik/kokler.py            # stems -> Kaynak_Varliklar/08_Ses/Dunya_Muzigi
```
Import into Unreal: step "Dunya muzigi" in `Tools/a9_tn_kur.py`.

## 8. Tests

| Test | Result |
|---|---|
| Decision core outside the engine (800 s ride, stop, speech, radio, discovery) | passed, 25 December 2026; music in 491 of 800 s |
| Tuning of every instrument against its written pitch | melodic instruments within 16 cents |
| Loudness of the listening mixes | -13.8, -14.5 and -15.4 LUFS |
| Compiled and played in the game | **not yet** |
| Judged by ear | **owner's ear needed**; the composer cannot hear |
