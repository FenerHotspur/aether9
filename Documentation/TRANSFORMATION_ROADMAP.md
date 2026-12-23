# Transformation: audit and roadmap
23 December 2026, after the owner's transformation directive. Based on Demo_v20 (packaged tests), its logs, the self-test and the source. Blueprints were not opened one by one. No person has played a full campaign yet, and no real controller has been used.

## Working correctly
Checked in the packaged Demo_v20 by automatic play.

- Landing: orbit to touchdown, three difficulty levels, real failure reasons.
- Expedition: launch, coast, lunar orbit, surface, ascent, docking, way home, re-entry, parachutes, sea recovery.
- Moonbase: ten buildings that need cargo, robots, power and time. Nothing appears at once.
- OPS-01: one computer, one board, eight planning missions, an assisted and a manual mode.
- Meridian Station, Operation Dark Horizon, crew, letters, lounge, cameras, historical archive.
- Save system: five campaigns, three copies, checked writes, failed-write and damaged-file tests.
- 129 self-tests, no script errors in the packaged logs, one harmless settings notice.

## Needs improvement
| Finding | Evidence |
|---|---|
| Surface near the lander is below the frame target | 45.7 FPS average, target 47 |
| Descent and orbit have slow single frames | 1 % low 44.1 and 49.1 |
| Base buildings and station use flat fill light, OPS-01 and the lounge use baked light | Material and light guide, rule 3 |
| Stage 2 equipment in OPS-01 cannot be operated | Register PR-5 |
| Oxygen energy in the Mars plan is too low | 25 kWh per kg in the game, about 52 for the published molten regolith test |

## Partly built
- Geology and samples (industry phase B): in the editor, not packaged yet.
- World radio: original and public-domain music plays. Real stations are listed but locked, because no written permission exists.
- Project Ares Gate: ten conditions and a program board. No Mars flight.
- Living Moon: footprints, tracks, dust and meteoroids work. Landing traces of 1969 are not tested.

## Missing
- Ore choice, separation, named metal processes, printed parts, day and night power (industry C to F).
- OPS-01 stages 3 and 4. Rescue mission. Solar eclipse. Control rebinding. Shipping build.
- Command module interior: launch and cruise are still seen from the lander cockpit.
- Playable missions of 1957 to 1968. They exist in the archive only and are marked as such.

## High-priority bugs
None known that stops the game or loses progress. The next most serious is the frame rate near the lander.

## Performance risks
- The cockpit plus terrain plus three sun-shadow steps on one screen.
- Every new industrial building adds draws near the base. The base now runs at 70 FPS, so there is room, but it must be measured per phase.
- 48,500 lines of C++ in one module. 26 classes tick. Most stop when they are far away; this has not been checked for all of them.

## Not repeated
The directive asks again for systems that already exist: save system, operations center, radio, moonbase, Earth return, archive. They are extended, not rewritten.

Area 51 and UFO content stays postponed. No Lumen, no Nanite, nothing paid.

## Roadmap
Each batch is one commit, tested by itself, and can be undone by itself.

| Batch | Priority | Content | Done when |
|---|---|---|---|
| T1 | P2 | Close industry phase B: survey, field tools, laboratory | Editor run, save and load, self-test |
| T2 | P0 | Frame rate near the lander: measure by pass, remove the largest waste | 47 FPS or more, packaged, no visible loss |
| T3 | P1 | Baked light and wear in the base buildings and the station | Same light rule as OPS-01, frame rate kept |
| T4 | P2 | OPS-01: working controls on the radar console and the radio rack | Each control changes something real |
| T5 | P3 | Industry C: ore choice, separation, storage per mineral, dust and wear | Mass balance test |
| T6 | P3 | Industry D: metal and oxygen processes, first casting, corrected Mars energy | Energy and mass balance test |
| T7 | P3 | Industry E and F: printed parts, day and night, power priorities | Base survives a night by the player's decision |
| T8 | P4 | Base machine sounds by material, airlock sounds, rebinding of controls | Heard and used by the owner |
| T9 | P5 | OPS-01 stage 3, rescue mission, industry G and H | Playable, packaged |
| T10 | P5 | Shipping build | Starts and passes the menu test without a console |

## Needs the owner
- Ten minutes of play in the latest demo, with sound on. Handling and volume cannot be judged by a script.
- A real controller.
- Written permissions before any real radio station is switched on.
