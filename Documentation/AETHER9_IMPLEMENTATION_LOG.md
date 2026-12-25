# AETHER9 implementation log

Newest first. Older work: `MILESTONES.md`.

| Date | Change | Files | State |
|---|---|---|---|
| 26 Dec | Soyuz 1, alternate history: drop test, turning the ship by hand, stuck parachute, cutting the small one loose | `Historic/A9SoyuzChute`, `A9SoyuzCabin` | Implemented, not compiled |
| 26 Dec | Soyuz 11, alternate history: plan, empty-cabin trial, flight, memorial; starts from the archive | `Historic/`, `HistoricFlights.json` | Compiled. Trial and pages seen in the editor; flight and memorial not reached yet |
| 26 Dec | Staff: recorded conversations and looking around; two people meet and talk | `A9CrewBody`, `A9ExpeditionStaff`, `a9_hareket_uret.py` | Implemented, not compiled. No voices for these talks |
| 26 Dec | Cloth threads on staff clothing from the owner's pictures | `a9_kms_kur.py` | Implemented, not imported |
| 26 Dec | Crane idle and start from a real truck recording (CC0) | `a9_vinc_kayit.py` | Implemented, not heard in the game |
| 26 Dec | Echo per room: briefing, corridor, tunnel, hangar, white room | `A9AcousticsSubsystem` | Tested in the editor by read-out |
| 26 Dec | Hints only when needed, three difficulty levels | `A9PadGuide` | Compiled, self-test passed |
| 26 Dec | Direction arrow on foot in Easy mode, along the walkable route, with its own test | `A9ExpeditionRoute.cpp`, `A9PadGuide` | Implemented |
| 26 Dec | Compile error of 00:18: station hand used a component where a camera actor is needed | `A9OrbitalStation` | Implemented |
| 26 Dec | Objects to pick up in the white room (Earth gravity) and in Meridian (weightless) | `A9ExpeditionRoom.cpp`, `A9OrbitalStation.cpp` | Implemented |
| 25 Dec | Base town, trees, cars and staff cast shadows; base sun at 38 degrees, back to 12 before orbit | `A9ExpeditionScene.cpp`, `A9ExpeditionStaff.cpp` | Town part Compiled, staff part Implemented |
| 25 Dec | Lawns and asphalt from photographs near the eye | `a9_yz_kur.py`, `a9_tn_kur.py` | Implemented |
| 25 Dec | Tower steel: worn edges, round pipes, bolted plates, true-size zinc | `a9_kenar_uv.py`, `a9_yz_kur.py` | Tested, seen in pictures |
| 25 Dec | Lamp reflections in baked rooms | `a9_yansima.py` | Tested in lounge and Mars ship; too weak in the ship, raised |
| 25 Dec | Invisible gap between landing and arm closed; player walks to the capsule | `A9ExpeditionWalk.cpp` | Verified |
| 25 Dec | Right stick creep and invert settings | `Gamepad` | Verified by `a9.BakisTest`; not with a controller in the hand |
