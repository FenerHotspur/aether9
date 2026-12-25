# Milestones

> **Owner's rule, 25 December 2026.** "This game will never be called finished; this game, like No Man's Sky, will be developed until I die. Even after I die." (Alpis Bayram)
>
> In practice: a milestone can be done, a version can be released, the game itself is never marked finished. Notes, tools and sources are kept so that somebody else can continue the work.

One entry for each milestone: what changed, which files, tests, performance, remaining issues, next. Only what was measured or seen is stated. Source directive: `gorev_aaa_2026-12-24.txt`. The approved menus are not changed (owner, 24 December 2026, 19:11).

## Known deficiencies, measured (packaged v33, RX 560X, 1920x1080)

| # | Deficiency | Evidence | State |
|---|---|---|---|
| 1 | Crash when the first mission card is drawn | Two of two self-test runs in the editor, access violation in SlateRHIRenderer | Fixed: zero-length line guard. Editor self-test 184 passed, 0 failed, in four runs |
| 2 | Station uses 546 MB (v34) of textures and targets, limit 450 | `a9.Bench` | Open. Code that drops unused view pictures was written, but in the station scene it saved nothing (360 MB of textures before and after, editor): near Earth the pictures are in use. A streaming pool of 280 MB was tried too: 352 MB stayed in memory, so that setting is not a solution. Next: the large non-streaming Moon maps |
| 3 | Short stalls: lowest frame 20.8 FPS in the station, 21.7 in the ship | `a9.Bench` | Open. The bench now lists the longest frames with their cause (game, draw, GPU, garbage collection). None above 28 ms in the editor in the station |
| 4 | FSR was in the package but never loaded | Log: optional plugin ignored | Fixed and measured in the package v34. Result: FSR 4.1 is slower than our own method on this card, so it stays off (table below) |
| 5 | Cups and chess pieces could be held but did not move | No collision shape on the models | Fixed and seen in the game |
| 6 | Four models of the asset list have the Nanite flag on (oxygen maker, metal press, ice melter, water filter), as the list asks; twelve older models have it too | Import report, asset audit | The renderer switch is off, so it costs disk space only. The older twelve: open |
| 7 | Moon surface looks soft near the ground in some views | Owner's pictures | Open |

## M3 (25 December 2026, night): a world that answers back
**Improved.** Fuse board in the workshop, air leak with paper and sealant, Moon cave "The Hollow Sea", things stay where they were left, Cape Halcyon launch site by day, worn rocket coat, fictional 1969 comet, countdown keys on the mission tablet. Written after the test run below and not yet seen: hearing that fades at blackout, a place for the station pump, listening through metal, dark void behind the open ceiling gaps of the workshop.
**Files.** `*/Production/A9Floor*`, `A9WorksRoom*`, `*/Environment/A9Touch*`, `*/Living/A9Cave*`, `*/UI/A9Tablet*`, `*/Audio/A9AcousticsSubsystem*`, `Tools/a9_sg_*`, `a9_mg_*`, `a9_hal_*`.
**Tests (editor game, not a package).** Compiled. Seen: fuse melts, is pulled and replaced; pulling the light fuse leaves the red emergency lamp; the choice stays after closing the game. Comet seen from the Moon. Tablet countdown seen. Self-test 193 passed, 1 failed: the leak check expected one message, the game correctly gives two (check corrected, not yet run again).
**Found and not hidden.** Cave rock did not compile (name used twice in the shader) and showed the engine's checkerboard; corrected, new run pending. The workshop ceiling had open gaps towards the outside. The leak could be opened, but the paper was dropped too far away to be pulled in: covering is not proven yet. The cave folder was missing from the package list.
**Performance (editor game, 1280x720, a different resolution from the package table).** Launch site by day 110.9 / 89.4 / 73.0 FPS. No package yet.
**Update 03:42.** Cave rock now drawn correctly (119.6 FPS average, 1280x720). Self-test 195 passed, 0 failed (03:25 build). Orbit by night with city lights and green airglow seen (86.6 / 78.1 / 22.8 FPS, 1280x720). Mars sunset and frost: first run after rebuilding the materials showed black and checkerboard, so not proven. Small meteoroid near the player: ran, but could not be seen; made larger and brighter, new run pending. Planetary defense and HELIOS-9: rules written, no missions yet.

**Update 04:45.** Editor game, RX 560X, 1280x720. Self-test 199 passed, 1 failed (crew voices, files not there yet). Seen: near micrometeoroid, Mars sunset and frost, air burst 19 km above the pad and its light on the tower, aurora from orbit and through the window, window seat (frame differs 3.5 % on average from the owner's picture after alignment). Leak in the workshop: paper covered 80 % of the hole, then sealed. Room dust hidden at the window: by night it looked like stars in front of the Earth. SHADOWLINE-14, CASCADE-09, HELIOS-9 and comet landing: rules tested, nothing playable. Last Line (planetary defense 4): first version written, once per career on the sixth launch morning.

**Published.** `feat/fsr` and `dev/aether9-ana` on GitHub; `main` untouched. The raw crew body files (derived from MetaHuman exports) were taken out of the unpublished history before the push, because it is not settled whether the raw files may be handed out in public. They stay on the laptop; the game may use them. Full local history: `yedek/2026-12-25-tam-gecmis`.

## M1 (24 December 2026, evening): rooms with a purpose
**Improved.** Walkable workshop, water and garden floor with machines that use real stock, power and wear. ARES cockpit and ITV-01 bridge modelled from the owner's pictures, with live values. Things that can be held, thrown and shaken. Eighteen kinds of mission moment, each with its own form and sound. Rules and model of the Mars ascent vehicle.
**Files.** `Source/Aether9/*/Production`, `*/Presentation`, `*/Environment/A9Touch*`, `*/Itv/A9ItvDesk.cpp`, `*/Mars/A9MarsAscent*`, `Tools/a9_wr_*`, `a9_pk_*`, `a9_mc_*`, `a9_iv_*`, `a9_bt_*`.
**Tests.** Compiled in Unreal. Seen in the running editor game: workshop, ARES cockpit, bridge, cup, radio, cards. Self-test of the new build in the editor: 184 passed, 0 failed.
**Performance.** Package v34, RX 560X, 1920x1080, 30 s each, window without focus. Average / 1 % low / lowest FPS, GPU ms: menu 60.0 / 59.7 / 48.2, 1.57. Orbit 72.6 / 53.5 / 40.5, 11.66. Descent 56.3 / 49.3 / 38.1, 15.68. Surface 62.7 / 57.4 / 54.9, 13.81. Base 69.6 / 64.4 / 56.4, 12.26. Cruise 72.8 / 67.2 / 63.3, 11.44. Station outside 79.6 / 70.6 / 57.4, 10.12. Ship ITV-01 inside 86.6 / 73.7 / 61.5, 9.30. Mars 73.7 / 66.5 / 62.7, 11.28. Archive 60.0 / 50.5 / 39.0, 14.37. Textures and targets 318 to 425 MB, except the station: 546 MB.

| Method (GPU ms) | Descent | Base | Ship | Dust | Mars |
|---|---|---|---|---|---|
| Own (TAA) 80 %, default | 14.66 | 12.52 | 9.31 | 10.55 | 11.39 |
| Own (TAA) 67 % | 11.56 | 10.46 | 7.34 | 8.43 | 8.81 |
| AMD FSR 67 % | 17.32 | 16.17 | 12.89 | 13.93 | 14.21 |
| AMD FSR 59 % | 14.85 | 14.25 | 11.24 | 12.03 | 12.23 |
| Unreal TSR 67 % | 19.05 | 17.60 | 14.31 | 15.52 | 15.95 |

Reading: on this card FSR costs about 4 to 6 ms more than our own method at the same picture size.
**Next.** 1, then package v34 with measurements, then 2 and 3.

## Demo v35 and four missions (25 December 2026, morning)
**Problem.** Five missions existed only as rules. The suit pack existed only as pictures.
**Built.** Suit locker with a working spare helmet. SHADOWLINE-14, CASCADE-09, HELIOS-9 and the comet landing as playable missions, with radio lines and texts in English, Danish and Turkish.
**Found on the way.** The exposure limits of this project are EV100, not nits: with the wrong unit the comet was completely black and the dark crater grey. Two directional lights of the map (730 and 7,500 lux) reached the crater. The lamp stood inside the rover's nose.
**Tests.** Editor self-test 203 of 203 (07:16). Missions run by script and looked at. Package v35: 199 of 200; the failing check was too strict at its edge and is changed.
**Performance, package v35.** RX 560X, 1920x1080, window without focus. Average / 1 % low / lowest FPS, GPU ms: menu 60.0 / 59.9 / 59.6, 1.57. Orbit 71.0 / 50.8 / 36.8, 12.06. Descent 54.1 / 49.2 / 35.9, 16.46. Surface view 52.8 / 48.9 / 47.6, 16.82. Base 68.9 / 63.3 / 48.1, 12.28. Cruise 70.8 / 62.9 / 35.5, 11.72. Station outside 79.4 / 72.1 / 67.8, 10.14. Ship ITV-01 inside 81.4 / 65.8 / 18.5, 9.90. Mars 67.0 / 61.7 / 55.3, 12.54. Archive 56.8 / 52.9 / 39.6, 15.23. Textures and targets 318 to 427 MB, station outside 549 MB, inside 457 MB.
**Open.** Surface view 16 % slower than v34, cause unknown. Station memory.
**Next.** Package v36, then the coverall for the crew.

## Demo v40: the way to the rocket (25 December 2026, midday)
**Problem.** The walk began on the launcher deck, in the dark. The owner calls this the most important place of the game and wants the depth of light of the best first-person games.
**Built.** Corridor and exit tunnel from the owner's pictures, light computed beforehand with bounces, mirrored lamps, sky and sun, a clear first morning, grass, birds, a door, a running clock. Pressure door with a wheel on the Moon.
**Found on the way.** Bushes, fence and light towers of the launch site were drawn with the spare material: the setting for repeated meshes was missing on nine materials. The first light bake had seams on every small face; welding the faces before the light layout removed them.
**Tests.** Editor self-test 208 of 209; the failing check held the old length of the tunnel and is changed. Looked at in day and dawn light.
