# AETHER9 deep research and technical strategy

Started 26 December 2026. Only what was really read is listed as a finding. "Not accessed" means exactly that.
Status words: **Seen** = seen in the running game. **Written** = code or asset exists, not yet seen. **Open** = not started.

## A. Valve, Half-Life: Alyx

| Source | Access |
|---|---|
| Developer commentary, youtube vVcO_NtlqhY; locomotion deep dive, youtube TX58AbJq-xo | **Not accessed**: video cannot be watched from this environment. Nothing below comes from them. |
| Robin Walker interview, roadtovr.com | Read (page text through a summariser) |
| Valve Developer Community: Source 2 Lighting, Cubemaps, Filmmaker theory; SteamVR Adding Lighting | Search extracts only, pages not read in full |

- **Problem:** a small team cannot polish everything; detail is wasted where nobody looks.
- **Solution they describe:** rooms are built one at a time and judged by what each adds over the earlier ones; rooms are playtested, then changed, moved or cut. Detail goes where players really look. Pick-ups are placed by hand and their discovery is counted.
- **Light:** indirect light is baked into the map, reflections come from box-corrected cubemaps, only few lights are dynamic.
- **For Aether9:** (1) a visual tour of every place from the player's eye, worst thing first; (2) baked light stays; (3) each baked room gets a cheap reflection of its own lamps, because baked light without reflection is what made surfaces look like a mobile game.
- **Implementation:** `Tools/a9_yansima.py` (formula reflection of ceiling lamps and room brightness; no probe, no extra texture), `Tools/a9_yz_kur.py` (white room: exact lamp positions).
- **Cost:** some tens of shader instructions per pixel in rooms, 0 MB. **Needs measurement** on the packaged build.
- **Result so far:** lounge and Mars ship Seen, effect subtle; strength raised for the ship, not seen yet. White room Written.
- **Limit:** the formula does not mirror furniture. A box-corrected cubemap per room (about 0.2 MB at 128 px, BC6H) is the next step if the formula is not enough.

## B. Creative Assembly, Alien: Isolation

| Source | Access |
|---|---|
| PlayStation Blog interview with Alistair Hope; gamedeveloper.com on his GDC 2015 talk; PC Gamer on the audio; pcgamesn on Sevastopol | Search extracts only |

- **Finding:** the team limited itself to reference material from before 1979, so every machine belongs to one time. Sound carries as much of the picture as the image does.
- **For Aether9:** our own cut-off is 1969 for the Apollo part, 2029 only for the Mars ship. Tension from space and sound, not from horror.
- **Open:** occlusion check per room (`A9Acoustics`), machine sounds that change with real state.

## C. Naughty Dog, The Last of Us

- **Source:** Jason Gregory, GDC 2014, "A Context-Aware Character Dialog System". Only the public description was read; the recording is **not accessed**.
- **Finding:** lines are chosen from what one character knows, what the group knows, the game state and the surroundings; sound designers control it without programmers.
- **For Aether9:** the talk files in `Content/Data/Talk` already work by conditions. **Open:** shared crew knowledge (who has been told what) and an audit for lines about things the speaker cannot know.

## D. Environmental storytelling

- **Source:** Harvey Smith and Matthias Worch, GDC 2010, "What Happened Here?". Public description read; slides not accessed.
- **Finding:** the player reads the story out of props, light and composition, and out of how the place reacts to them.
- **For Aether9:** every room answers "who was here five minutes ago?". First use: the white room (three helmets with coloured rings for three crewmen, portable air units with hoses, checklists, coveralls on hooks, telephone). Written.

## E. Epic, Unreal Engine 5

| Source | Access |
|---|---|
| Guidelines for optimizing rendering for real time | Read. Its numbers are for tablets and car displays, not for our card. |
| Performance profiling, Lumen guides, Chaos, MetaSounds, spatialization | **Not read yet** |

- Useful: translucent layers are among the dearest things; merge meshes; cull by distance; watch instruction counts.
- Lumen and Nanite stay off (owner's rule); no measurement was needed for that.

## F. AMD GPUOpen, Unreal performance guide

- **Read.** Its measurements are from an RX 7900 XTX; numbers must not be copied to the RX 560X.
- Transferable: measure outside the editor with repeatable runs; hunt overdraw; avoid triangles smaller than a pixel; FSR 1 is the lightest upscaler in memory.
- **For Aether9:** `a9.Bench` on packaged builds stays the only accepted number.

## Measured facts from our own project (stronger than any article)

| Date | Finding | Evidence |
|---|---|---|
| 25 Dec | The base had no ground shadows. Causes: sun fixed at 12 degrees for the Moon map; town, cars, trees and staff switched off as shadow casters. | Pictures `UT_*`, code `A9ExpeditionScene.cpp` |
| 25 Dec | Test pictures taken before shaders finished showed white boxes and black steel. The runner now waits. | `KL_*` against `KD_*` |
| 25 Dec | Galvanized pattern was about ten times too large. | Texture against real spangle size |
| 25 Dec | Right stick: four settings on two controller types correct, no creep. | `a9.BakisTest` |

## Order of work

1. Broken things: station entry vibration (not proven yet), full expedition run without skipping.
2. Touch: white room and Meridian (Written), Mars lander and lunar module (Open).
3. Light and surface: tower (Seen), white room, base town shadows and lawns (Written), then hangar, silo, cockpit.
4. Packaged build v41: measure, then release gate `Tools/a9_kapi.py`.
