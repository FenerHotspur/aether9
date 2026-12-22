# Lunar environment: design

Five detail levels, one Moon.

| Level | Seen from | Geometry | Texture | Light |
|---|---|---|---|---|
| L0 orbit | Orbit, prologue | Sphere `SM_A9_Ay_Kure` | NASA colour 8K, LOLA normal 4K | Computed in the material from the mission Sun |
| L1 regional | 2500 m down to about 300 m | H2 and H3 rings, real relief to 6.1 km | 4096 region textures, 3 m per pixel | Mission Sun; long shadows are precomputed in the region texture |
| L2 landing site | Below 300 m | 16 tiles, 2 m grid, craters from 1.8 m radius | 2K ground texture at two scales, broken up at a third | Mission Sun, live shadows to 300 m |
| L3 close detail | Below about 14 m | Rocks 0.14 to 3.4 m with collision | Extra layer, 0.6 m tile | Live shadows |
| L4 cinematic | Film shots | Same assets | Same | Same: no separate film version |

**Choice of place.** The plain beside Hadley Rille: flat enough to land, with a canyon 300 m deep about 1 km away and hills behind it. The game never calls it Apollo 15; the player sees a real landscape under a fictional flight. Forward (+X) in the game is south in the data.

**One surface for eye and physics.** The visible mesh is the collision mesh. Landing calculations, altitude and slope read the ground the player sees. Actor names, tile layout and the map file did not change.

**Shadows on a 4 GB card.** Live shadow maps cover 300 m. Beyond that the Sun does not move, so shadow is computed once by marching the real height data toward the Sun (12 degrees high) and stored in a texture. The two blend between 210 and 290 m.

**Normals.** From 45 m outward the ground takes its normal from the region texture. Distant craters keep their light even where the mesh is coarse. Rocks are excluded.

**Ground colour.** Neutral grey, base reflectance 0.16. It brightens up to 38 % when the Sun is behind the viewer.

**Dust.** Unchanged system: flat radial sheets driven by thrust and height, no billowing.

**LOD.** Three levels per tile. Tile edges have short skirts so no gap opens when neighbours differ.

**Markers.** Beacons and LZ-ALPHA find the flattest ground near their nominal position at run time, so they follow the new terrain.

Not planned: a full-Moon streaming terrain, Nanite, runtime virtual texture. They do not fit the target computer.
