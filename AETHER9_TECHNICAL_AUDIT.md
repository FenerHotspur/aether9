# AETHER9 technical audit
22 December 2026. How it was done: source and config read in full where changed, searched elsewhere; assets and maps checked through the self-test and packaged runs. Blueprints were not opened one by one.

## Shape of the project
- Unreal Engine 5.8, one C++ module, about 40 classes; game rules live in C++, Blueprints hold assets and placement.
- Map `A9_Demo_Kokpit` is the game. `L_Test` is an untouched test map that is still packaged.
- No `TODO` or `FIXME` markers were found in `Source` or `Tools`.
- One working branch, `dev/aether9-ana`. The laptop repository has no remote; the GitHub copy is updated separately.

## Findings
| Area | Finding | State |
|---|---|---|
| Lighting | One shadow cascade let the sun through the hull | Fixed, guarded by a test |
| Menu | Drew the full 3D cockpit behind the menu: 17.5 ms GPU | Fixed: world rendering is off while the menu is open, now 0.9 ms |
| Menu | Keyboard and pad focus was lost if the window was not active at launch | Fixed |
| Settings | Engine quality presets switched shadows off and halved the resolution | Replaced by three presets of our own |
| Settings | Resolution had no effect in borderless mode | Choosing one now switches to full screen |
| Compiler | One uninitialised-variable warning in the dust component | Fixed |
| Orbit | Scripted height and speed curve in the short landing mission | Expedition has its own simulated orbits since v18 |
| Save | Results and settings only | Fixed in v19: one save layer, five campaigns |
| Materials | Slots found by their import name. That name does not exist in a packaged game: the OPS-01 screen and board stayed blank in v19 | Fixed for v20: found by the material's own name, guarded by a self-test |
| Repository | Many old log files in the root | Open, harmless; moving them needs a check of the batch files |
| Cook | "FText initialised from FString" notices for DSKY key labels | Harmless; goes away when the map is resaved |

More detail: `Documentation/Simulation_Architecture.md`, `Documentation/Quality_Gap_Analysis.md`, `Development/Technical_Debt.md`.
