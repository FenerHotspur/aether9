# AETHER9 master roadmap

26 December 2026. Status words: **Implemented** (code or asset exists), **Compiled**, **Tested** (exercised in the running game), **Verified** (expected result confirmed). Full wish list: `ACIK_ISLER.md`.

| Batch | Now | Next |
|---|---|---|
| 0 Safety, audit, baseline | Backup tags in Git, demos v17 to v40 untouched, dependency map below | Baseline of v41 on the packaged build |
| 1 Crashes and broken mechanics | Bridge to the capsule: Verified. Right stick creep: Verified. Rumble after docking: Implemented, not proven | Prove station entry; one full expedition without skipping |
| 2 Interaction and physics | White room and Meridian objects: Implemented | Mars lander, lunar module |
| 3 Missions, navigation, controller | Button guide from live mapping: Tested. Direction arrow on foot: Implemented | Space navigation plan (approved) |
| 4 Light and material | Tower steel: Verified in pictures. Base shadows, white room, lamp reflections: Implemented | Hangar, silo, cockpit |
| 5 Architecture and depth | Tunnel, hall, hangar, silo, town exist | Firing room, equipment room, assembly building |
| 6 Living world, characters | 12 staff on routines; walk style complained about on 25 December, fix not confirmed by owner | Staff react to the player and to mission state |
| 7 Environmental storytelling | White room dressed: Implemented | One line "what happened here" per room |
| 8 Audio, music, cinematics | Music pieces exist, owner's ear needed | Room and door graph for occlusion |
| 9 History and science | `REALISM_REGISTER.md` | White room and tower entries |
| 10 Progression | Career, stations, base growth exist | Reasons to come back to places |
| 11 Performance | The newest full packaged measurement is v40 (`OlcumSonuc_v40_*.txt`, RX 560X, 1080p): descent 56.3, archive 59.4, menu 59.7, surface 62.6, Moon base 67.2, Mars 68.0, cruise 70.9, orbit 72.6, station 81.0, interior 82.3 FPS. Work after v40 is not measured yet | Cost of new shadows and reflections; Low, Medium, High |
| 12 Regression and package | Release gate never run on v36 to v40 | v41: package, measure, gate |

## Dependency map

77,564 lines of C++ in 223 files. Read from the include lines.

- **Nothing depends on others here (safe to change alone):** Semiotic, Library, Odyssey, Language, Interaction.
- **Everybody uses these (a change needs the full self-test):** UI, Camera, Living, Player, Mission, Core, Gamepad.
- **Largest webs (change in small steps):** Expedition (25 other systems), Moonbase (24), Mission (23), Station, UI, Presentation.
- **Knots, two-way dependencies:** Mission and Spacecraft, Expedition and Station, Moonbase and Industry, UI and Mission. They work today; they are not untangled without a reason.
