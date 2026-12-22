# Mission design

## Framework (already in the code)
`UMissionDataAsset` holds identity, environment, initial state, level, radio lines and a list of steps. A step waits for one of 16 triggers (time, altitude, speed, fuel, switch, program, warning, touchdown, PRO key, radio idle, named event) and then runs actions (radio line, alarm, RCS failure, lock switch, camera, warning, event, time jump, complete). `UMissionDirectorSubsystem` runs it. A new mission of an existing craft therefore needs no C++.

**Gap:** the playable landing still runs on `A9StoryLoopSubsystem`, which is code. Moving it to a mission asset is the first framework task (TD-03). It was not done now because the working landing must not be replaced without need.

## Campaign
| # | Mission | Player learns | Needs | State |
|---|---|---|---|---|
| 01 | Spaceflight Academy | Look, switches, DSKY, throttle, attitude on the pad | Mission asset, radio lines | Design below |
| 02 | Systems Check | Buses, pumps, alarms | Existing switches | Design below |
| 03 | **Lunar Descent** | The landing | - | **Playable** |
| 04 | Surface Operations | Walk, inspect, sample | On-foot pawn, suit, tools | Not started |
| 05 | Lunar Ascent | Staging, ascent burn | Ascent stage split, two-body orbit | Not started |
| 06 | Orbital Rendezvous | Relative motion | Second craft, radar target | Not started |
| 07 | Return to Earth | Burn planning, re-entry | Trajectory solver, heat | Milestone only |
| 08 | Zarya-1 (1957) | Analogue cockpit, story | New cockpit, second level | Story hook exists (about 9 s) |

### Mission 01 - steps
1. Look at the DSKY (hold RB / F). 2. Press RSET. 3. Set MAIN BUS A on, then B. 4. Enter V16 N60. 5. Arm the descent engine: guard first, then switch. 6. Move the throttle to 20 % and back. 7. Pitch 5 degrees and release: the craft holds. 8. PRO to finish.

### Mission 02 - steps
1. Read battery and oxygen. 2. Bus B trips: reset it OFF then ON. 3. Radar drift: read V16 N66, correct with V22 N66. 4. Alarm 1202: RSET. 5. "Go / no-go" with PRO.

### Mission states
`Mission Ready` = menu, NEW GAME -> `Descent Preparation` = step 1/4 in orbit -> `Powered Descent` 2/4 -> `Approach` 3/4 -> `Final` 4/4 -> `CONTACT LIGHT` -> result -> `Mission Complete` (landing record written) -> retry.
