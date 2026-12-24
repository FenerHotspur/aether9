# Aether9: polish plan

Directive: `Documentation/gorev_polish_2026-12-24.txt` (24 December 2026). Engine: Unreal Engine 5.8 only; the owner withdrew the Unity and Godot parts at 06:15.
State words: **works** = seen in a running game; **built** = code and assets exist, not seen yet; **open** = not started.

## 1. By effect on the player

| # | Subject | State | What is wrong or missing | Next step |
|---|---|---|---|---|
| 1 | Fuse repair with ohmmeter | works (editor game, 24 Dec) | prompt text and gamepad not checked by hand | play test with a gamepad |
| 2 | Visor dust | built | first try: dust too faint, glove a black shape, centre was covered | edge-weighted dust and new glove, scenario vz2 |
| 3 | Warning lamps at the base | built | lamps not seen lit | scenario vz2, az1 |
| 4 | Gauges in HAB-01 | built | needles on real values, not seen | scenario vz2 |
| 5 | Air leak at a door seal | built | ice jet not seen | scenario vz2 |
| 6 | Smoke, arcs, sparks | open | textures wait; no fault indoors uses them | fault in a pressurised room: smoke grows as a ball without gravity, rises slowly on the Moon |
| 7 | Fire and extinguisher | open | extinguisher hangs on the wall, does nothing | fire is a new fault type: needs cause, sign, solution in the simulation |
| 8 | Crew quarters of ITV-01 | built | light too hard in the first test | softened, test it2 |
| 9 | Ship deck rear wall | built | wall faced the wrong way, space was visible | rebuilt, test it2 |
| 10 | Inflatable HAB-01 | open | model ready | first shelter, before the printed house |
| 11 | Rover from the owner's picture | open | game rover has other seats and fenders | move seats, fenders, basket |
| 12 | Broken rover | open | - | a find on the far surface with a part to take |
| 13 | EVA suit | open | flags and agency marks must become the AETHER-9 patch | suit texture from the three views |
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
