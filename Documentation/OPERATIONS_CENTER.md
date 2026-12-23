# OPS-01, the first lunar mission control

Request: `AETHER9 — EVOLVING LUNAR MISSION CONTROL & DEEP SPACE NAVIGATION SYSTEM`, 23 December 2026.

## What was there before (audit)
| System | Where | Used here |
| --- | --- | --- |
| Moonbase rules, cargo flights, budget | `Moonbase/A9BaseSim` | Yes. The record of the room lives inside `FA9BaseRecord` |
| Save system with copies and checksums | `Save/A9SaveStore`, `Living/A9LunarMemory` | Yes. There is no second save system |
| Room that the player enters | `Moonbase/A9Lounge` | Same method: baked light, own camera, one prompt line |
| Landing navigation | `Navigation/A9NavigationSubsystem` | No. It guides a landing and stays as it is |
| Flight physics | `Spacecraft/SpacecraftFlightComponent` | Not touched |

## Parts
| File | Job |
| --- | --- |
| `Operations/A9OrbitMath` | Planets, two-body paths, Lambert solution, rocket equation, calculator. No engine code |
| `Operations/A9NavProblem` | The eight problems: input to result and grade. No engine code |
| `Operations/A9Operations` | Texts, unlock rules, rewards, room stage, logbook |
| `Operations/A9OpsTerminal` | Pages of the computer and what they draw |
| `Operations/A9OpsBoard` | The cork board, drawn from the real save |
| `Operations/A9OpsRoom` | The room: walk, computer, board, stage |
| `Tools/a9_oc_*.py` | Model, light, textures, sounds, import |

## Which numbers are real
- Planet positions: JPL approximate elements for 1800 to 2050.
- Mars trips: a Lambert solution between the real positions of Earth and Mars. The game does not use straight lines.
- Moon trips: a two-body path. Lunar gravity counts only at arrival. The Moon moves on a round orbit.
- Rocket equation with standard gravity 9.80665 m/s2.

Game rules, not science: tracking error in mission 005, oxygen rate and lift cost in mission 008, prices, and the fall in mission 003 (straight down, constant braking).

## Tests without the engine
`Tools/a9_oc_hesap_test.cpp` compares the math with known values:

| Check | Result | Reference |
| --- | --- | --- |
| Earth to Sun, 4 January 2025 | 0.9833 AU | 0.9833 AU |
| Mars to Earth, 6 October 2020 | 62.07 million km | 62.07 million km |
| Lambert example (Curtis 5.2), v1x | -5.9925 km/s | -5.9925 km/s |
| Departure energy of a July 2020 Mars trip | 14.4 km2/s2 | about 14.5 |
| Moon trip in 3.05 days | 3.16 km/s out, 0.91 km/s to stop | Apollo: about 3.15 and 0.9 |

`Tools/a9_oc_gorev_test.cpp` tries every setting of every mission. All eight can be solved with the best grade, and all eight refuse bad plans.

## Two modes
- **Explorer**: the computer calculates. The player turns two or three knobs, looks at the map and decides. A bad plan is refused with a reason.
- **Flight Dynamics**: the results stay hidden. The player works out three numbers per mission. The formula is on the screen, and the input line is also a calculator. After a wrong answer the computer says "too large" or "too small", then by how much, then the value.

Both modes open the same missions and pay the same reward. Flight Dynamics pays 20 M extra the first time.

## What a plan changes in the game
- Mission 001 sets the route of all later cargo flights to the base. A fast route costs more, a slow one costs less.
- Every solved mission pays once into the budget of the base.
- Three solved missions, POWER-03 and COMMS-06 bring the second set of equipment into the room.
- Mission 006 uses the modules that the base still needs, with the real mass, volume and price of the landers.

## Stages
| Stage | State |
| --- | --- |
| 1. One computer, one board | Built |
| 2. Radar console, plotting desk, radio rack | Built. The new equipment is scenery with moving displays. It has no controls yet |
| 3. Lunar mission control | Not built |
| 4. Deep space operations center | Not built |

The computer and the board of stage 1 stay where they are.

## In-game test
Editor run on the RX 560X, 23 December 2026, 1280x720. Scenario `Saved/A9S_oc1.txt`. A test script pressed the keys.

| Step | Result |
| --- | --- |
| Go in, walk to the computer, press E | Works |
| Mission 001 in Explorer mode: open, plan, file | Filed. 40 M paid once, cargo route changed from 74 to 73 hours |
| Mission 007 in Flight Dynamics mode: type a formula | Accepted: 258.87 days |
| Wrong answer (500) | Refused: "500 is too small. Check the formula" |
| Board after the first plan | Shows the plan, the tick, the calendar and the next mission |
| Stage 2 equipment | Appears. The desk and the board stay in place |
| Speed in the room | 110 FPS on average, 85.8 in the slowest 1 % |
| Graphics memory, textures and targets | 190 + 180 MB |
| Drawing the screen | 3.9 ms on the game thread, 12 times a second, only while the player sits at it |

Packaged: in Demo_v19 the screen and the board were blank, because the code looked for them by an import name that a packaged game does not have. Demo_v20 passed the same scenario with everything visible. The self-test now checks it.

Not tested: a real controller, and a person who plays all eight missions from start to end.
