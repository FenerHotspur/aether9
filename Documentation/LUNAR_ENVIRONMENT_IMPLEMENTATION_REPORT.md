# Lunar environment: implementation

| Item | Status |
|---|---|
| Orbit Moon with NASA colour 8K and LOLA normals 4K | Implemented, tested, verified |
| Regional terrain with real relief beside Hadley Rille | Implemented, tested, verified |
| Landing site, 16 tiles with collision and craters | Implemented, tested, verified |
| Rocks with collision and close detail layer | Implemented, tested, verified |
| Landing dust as low radial sheets | Implemented, tested, verified |
| Precomputed long shadows joined to live shadows | Implemented, tested, verified |
| Footprints and surface work | Implemented after v17, see the expedition report |
| Streaming terrain for the whole Moon | Planned: no. It does not fit 4 GB |

Sources and licences: `LUNAR_ASSET_INVENTORY.md`. Design: `LUNAR_ENVIRONMENT_DESIGN.md`. The visible mesh is also the collision mesh, so instruments read the ground that the player sees.
