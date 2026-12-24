# Aether9: polish plan

Directive: `Documentation/gorev_polish_2026-12-24.txt` (24 December 2026). Engine: Unreal Engine 5.8 only; states updated 08:45; the owner withdrew the Unity and Godot parts at 06:15.
State words: **works** = seen in a running game; **built** = code and assets exist, not seen yet; **open** = not started.

## 1. By effect on the player

| # | Subject | State | What is wrong or missing | Next step |
|---|---|---|---|---|
| 1 | Fuse repair with ohmmeter | works (editor game, 24 Dec) | prompt text and gamepad not checked by hand | play test with a gamepad |
| 2 | Visor dust | works | - | - |
| 3 | Warning lamps at the base | works | - | - |
| 4 | Gauges in HAB-01 | works | - | - |
| 5 | Air leak at a door seal | works | - | torque wrench for the seal |
| 6 | Smoke, arcs, sparks | works | - | seen in the ship fan fault |
| 7 | Fire and extinguisher | works | - | last step, new fan, not seen in a test |
| 8 | Crew quarters of ITV-01 | works | - | - |
| 9 | Ship deck rear wall | works | - | - |
| 10 | Inflatable HAB-01 | works | - | - |
| 11 | Rover from the owner's picture | open | game rover has other seats and fenders | move seats, fenders, basket |
| 12 | Broken rover | works | - | reading its log not tried |
| 13 | EVA suit | partly | flags and agency marks must become the AETHER-9 patch | patch is on the suit; suit shape open |
| 14 | Station: dish, cupola, docking ring, radiator, solar cells | partly built | cells re-surfaced only | one part at a time |
| 15 | Console and crew chair on the ship deck | open | needs a new light bake (about 11 minutes) | with 14 |
| 16 | Fuel manifold, pipes, hose | open | - | Meridian fuel room, ISRU |
| 17 | Three-stage rocket and pad | open | - | Earth launch chapter |
| 18 | Mars crawler, Mars sky, red dust | open | - | Mars chapter |
| 19 | Emergency checklist | open | text on the pages is broken | pages with the game's real steps |

## 2. Textures and memory
- Picture packs are sources only. The game loads atlases of 1024 x 1024 (BC7, mipmaps). 74 source pictures, see `Documentation/ASSET_INVENTORY.md`.
- Alpha edges are filled with the nearest colour before packing (no white halo). Each sheet cell is cut by its measured box.
- To measure: texture memory before and after, with `a9.Bench` in a package.

## 3. Performance
- Last packaged reference (v25): orbit 64.5 / 47.8, descent 59.6 / 42.9, surface 58.8 / 48.9, ship 87.1 / 67.8 FPS (mean / 1 % low).
- New soil, hills, posts, dome and lamps are **not measured in a package yet**. Limits: 47 FPS mean, 450 MB for the game's own memory.
- Landing 1 % low is the weakest value.

## 4. Not changed on purpose
- Earth's look (locked by the owner), station sway, the "o +" flight sign, cockpit panel layout, flight physics.
- Physics is not altered for "feel". Easy mode gives help instead.
- No agency marks or national flags.
