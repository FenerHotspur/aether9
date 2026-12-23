# Vehicle overhaul: inventory and results

Counts come from the Unreal import reports `Saved/A9_AV_Kur.json`, `A9_US_Kur.json` and `A9_EX_Kur.json`. All replacement models were made for this project in Blender with scripts, so there is no licence to clear. The old models stay in the project: `a9.AracEski 1` shows them again.

## Launch vehicle and Earth side

| Vehicle | Before, triangles | Now | Script |
|---|---|---|---|
| First stage | 32,254 | 36,790 | `Tools/a9_av_mesh.py` |
| Second stage | 2,544 | 33,734 | same |
| Third stage | 1,184 | 10,464 | same |
| Adapter | 312 | 1,816 | same |
| Ship on the pad | 992 | 3,694 | same |
| Escape tower | 632 | 3,716 | same |
| Capsule details | none | 2,740 | same |
| Crew minibus | 972 | 2,674 | same |
| Recovery helicopter | see the Earth Return report | 5,722 + 1,412 rotor | same |
| Recovery ship | see the Earth Return report | 3,233 | same |

## Moon

| Vehicle | Before, triangles | Now | Script |
|---|---|---|---|
| Lander, descent stage | 50,939 | unchanged | kept: already detailed |
| Lander, ascent stage | 34,370 | unchanged | kept |
| Rover body and wheel | 2,872 + 1,760 per wheel | unchanged, headlights added | `Tools/a9_yasayan_ay_mesh.py` |
| Printer robot | 344 | 13,772, plus 3,500 arm and 1,728 nozzle | `Tools/a9_us_mesh.py` |
| Digger robot | 292 | 13,208, plus 1,848 per drum | same |
| Carrier robot | 356 | 14,628 | same |
| Cargo landers | 1,220 to 1,652 | unchanged | next in line for detail |

## What changed on the surface of the models

- Real panel seams, rivet rows, stringers, cable tunnels, engine bells with cooling ribs, and vents. They are geometry, not painted lines.
- Fictional markings only: AETHER 9 and MERIDIAN. No agency logos and no flags.
- Robots have suspension arms, dampers, wheel motors, hoses, cooling fins, cameras and lamps.
- Models above 3,000 triangles have three distance levels: full, 35 % and 10 %.

## Materials

| Material | Used for | Look |
|---|---|---|
| White paint | Rocket, robots | Slightly worn, not pure white |
| Brushed aluminium | Frames, tanks | Matt to satin |
| Foil | Lander, electronics boxes | Gold and silver, creased |
| Dark rubber and cable | Hoses, seals | Matt |

Large 8K textures are never loaded for vehicles. Markings are drawn by geometry or small textures.

## Checked in the game

- 23 December 2026, editor game mode: launch from pad to orbit with the new rocket. Stages separate and the lettering reads AETHER 9.
- The cockpit shell, the flight model and the lander's dimensions were not touched.

## Known limits

- The cargo landers are still simple up close.
- The player's own ship has no visible crew cabin of its own; the lander cockpit is used in all flight phases.
- No downloaded vehicle packs are used. Candidates and their licences are listed in `ASSET_DATABASE.md`.
