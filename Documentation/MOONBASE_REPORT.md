# Moon base and cargo
How the base works in the game, what is real and what is invented. Source: `Source/Aether9/.../Moonbase/`. Test results are at the end.

## What the player does
1. Lands on the Moon and opens the base board near the lander.
2. Orders a cargo flight. Mass, volume and price are checked before launch.
3. Chooses where the cargo lands. The ground there is tested for slope, rocks and distance to buildings. The marker reads SAFE TO LAND or NOT SAFE.
4. Watches the flight: loading, launch, transfer, lunar orbit, descent.
5. The lander flies down and touches the ground in view. Its crates are then carried off by the robot.
6. Checks each crate in. An unchecked crate is not in stock.
7. Marks out a building. The digger collects soil, the printer lays the wall layer by layer, the robot brings the equipment, and the player connects the cable and runs the pressure test.

Nothing appears by itself. A building needs soil, printing time, its own imported equipment and power.

## Buildings
| Code | Use | Pressurised | Floor plan radius, m |
|---|---|---|---|
| HAB-01 | Beds, galley, air | Yes | 6.2 |
| SCI-02 | Turns samples into funding | Yes | 5.8 |
| POWER-03 | Solar arrays and batteries | No | 4.8 |
| ISRU-04 | Oxygen from soil, faster sieving | No | 5.4 |
| GARAGE-05 | Robots work faster and fail less | No | 6.8 |
| COMMS-06 | More exact cargo landings | No | 5.2 |
| MED-07 | Treatment room | Yes | 6.4 |
| GREEN-08 | Food, water, oxygen | Yes | 8.6 |
| STORAGE-09 | Room for 300 t of sieved soil | No | 6.8 |
| LANDING-10 | Hard pad for the heavy lander | No | 14.8 |

## Five stages
Initial landing site, survival infrastructure, industrial development, permanent settlement, advanced outpost. The board shows the goals of the current stage. Each finished stage adds 40 million to the budget.

## Cargo landers
| Lander | Cargo, kg | Volume, m3 | Price, million | Lands on |
|---|---|---|---|---|
| Courier | 500 | 3 | 40 | Open ground |
| Hauler | 4,000 | 30 | 115 | Open ground |
| Percheron | 12,000 | 80 | 230 | LANDING-10 only |

These landers are fictional. A delivery is closed when every crate is checked in. The payment depends on the condition of the worst crate, with a bonus for a landing within 5 m or 15 m of the chosen place. A hard landing damages the cargo.

Crates loaded at the Meridian station travel with the next cargo flight as spare parts. They are not created at the base.

## What is real
| Topic | Real state | In the game |
|---|---|---|
| Printing with lunar soil | ICON and NASA work on melting soil simulant with a laser (project MMPACT, system Olympus). An August 2025 briefing describes a prototype tool head in a simulant test bed on Earth. No building has been printed on the Moon | A full-size robot prints whole shells |
| Solar sintering | ESA and DLR made a 20 x 10 x 3 cm brick from simulant at 1,000 °C in about five hours, in normal air. It was about as strong as gypsum | Not used; shown as background |
| Digging robots | NASA's IPEx is a 30 kg class robot with bucket drums, planned to move 10,000 kg in one lunar day. Before it, missions moved only tens of kilograms | One larger robot with a bucket drum digs 4.6 t per hour |
| Oxygen from soil | Shown in laboratories, never used on the Moon | A working plant |
| Pressurised rooms | A printed wall is not airtight by itself | Each room has an imported pressure liner inside the printed shell |

**The printing speed of 4 t per hour is invented.** It exists so that a base can be built in a game. No source supports it.

Sources:
- NASA MMPACT overview, 2022: https://ntrs.nasa.gov/api/citations/20220012533/downloads/ISRU%20Tech%20Review%202022%20Edmunson%20v2.pdf
- ICON Olympus briefing, 11 August 2025: https://www.nationalacademies.org/cdn/materials/a055a7b0-91ab-4f92-ab17-177825d2c0f6
- ESA, bricks from moondust: https://www.esa.int/articles/printing-bricks-from-moondust-using-the-sun-s-heat
- NASA IPEx: https://www.nasa.gov/ipex/ and https://ntrs.nasa.gov/citations/20240008162

## Saving
The base is part of the lunar memory record. There is one save system: two slots written in turn, each with a checksum.

## Models
Everything was made for this project by `Tools/a9_us_mesh.py`. The three robots, the printing arm, the nozzle and the digging drum were rebuilt on 23 December 2026:

| Model | Triangles before | Triangles now |
|---|---|---|
| Printer | 344 | 13,772 |
| Digger | 292 | 13,208 |
| Carrier | 356 | 14,628 |
| Digging drum | not recorded | 1,848 |

They now have suspension arms, dampers, wheel motors, hoses, bolts, cooling fins, cameras and lamps. Distance models keep the cost low when they are far away.

## Limits
- The Sun does not move, so there is no lunar night and the solar arrays always work.
- Three crew members walk outside and do small jobs. They do not yet take work off the player.
- Time can be sped up at the board. Without that, one building takes many hours.
- Robots follow simple paths and do not avoid each other in every case.

## Test results
Packaged Demo_v19 on the RX 560X, 23 December 2026, scenario `Saved/A9S_us1.txt`. The base pilot pressed the same keys as a player. Time was sped up at the board.

| Point | Result |
| --- | --- |
| Buildings from the first site to work | 10 of 10 working, no open fault |
| Settlement stage | 4, the last one (counted from 0) |
| Base time | 652 hours, about 25 minutes of play |
| Power | 59 kW made, 45 kW used, battery 400 kWh |
| Pressure in the lived-in rooms | 34.5 kPa |
| Budget left | 1256 M |

No person has built a base from start to end yet.
