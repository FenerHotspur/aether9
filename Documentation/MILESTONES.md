# Milestones

One entry for each milestone: what changed, which files, tests, performance, remaining issues, next. Only what was measured or seen is stated. Source directive: `gorev_aaa_2026-12-24.txt`. The approved menus are not changed (owner, 24 December 2026, 19:11).

## Known deficiencies, measured (packaged v33, RX 560X, 1920x1080)

| # | Deficiency | Evidence | State |
|---|---|---|---|
| 1 | Crash when the first mission card is drawn | Two of two self-test runs in the editor, access violation in SlateRHIRenderer | Fixed: zero-length line guard. Editor self-test 184 passed, 0 failed, in four runs |
| 2 | Station uses 530 MB of textures and targets, limit 450 | `a9.Bench` | Open. Code that drops unused view pictures was written, but in the station scene it saved nothing (360 MB of textures before and after, editor): near Earth the pictures are in use. A streaming pool of 280 MB was tried too: 352 MB stayed in memory, so that setting is not a solution. Next: the large non-streaming Moon maps |
| 3 | Short stalls: lowest frame 20.8 FPS in the station, 21.7 in the ship | `a9.Bench` | Open. The bench now lists the longest frames with their cause (game, draw, GPU, garbage collection). None above 28 ms in the editor in the station |
| 4 | FSR was in the package but never loaded | Log: optional plugin ignored | Fixed in the project file, seen in the editor log, package test pending |
| 5 | Cups and chess pieces could be held but did not move | No collision shape on the models | Fixed and seen in the game |
| 6 | Four models of the asset list have the Nanite flag on (oxygen maker, metal press, ice melter, water filter), as the list asks; twelve older models have it too | Import report, asset audit | The renderer switch is off, so it costs disk space only. The older twelve: open |
| 7 | Moon surface looks soft near the ground in some views | Owner's pictures | Open |

## M1 (24 December 2026, evening): rooms with a purpose
**Improved.** Walkable workshop, water and garden floor with machines that use real stock, power and wear. ARES cockpit and ITV-01 bridge modelled from the owner's pictures, with live values. Things that can be held, thrown and shaken. Eighteen kinds of mission moment, each with its own form and sound. Rules and model of the Mars ascent vehicle.
**Files.** `Source/Aether9/*/Production`, `*/Presentation`, `*/Environment/A9Touch*`, `*/Itv/A9ItvDesk.cpp`, `*/Mars/A9MarsAscent*`, `Tools/a9_wr_*`, `a9_pk_*`, `a9_mc_*`, `a9_iv_*`, `a9_bt_*`.
**Tests.** Compiled in Unreal. Seen in the running editor game: workshop, ARES cockpit, bridge, cup, radio, cards. Self-test of the new build in the editor: 184 passed, 0 failed.
**Performance.** Not measured yet for the new rooms in a package.
**Next.** 1, then package v34 with measurements, then 2 and 3.
