# Asset audit, 24 December 2026

Run in the editor with the owner's read-only script (`Tools/aether9_asset_audit.py`, wrapped by `Tools/a9_denetim_kur.py` so that memory is freed). Nothing was changed. Raw result: `Saved/A9_Denetim.json`.

| Counted | Number |
|---|---|
| Textures / meshes / materials | 438 / 741 / 381 |
| Textures of 4K or more | 17 |
| Large textures that never stream | 31 |
| Meshes over 60,000 triangles | 7 |
| Meshes with more than 6 materials | 68 |
| Meshes with fewer than 3 detail levels | 600 |
| Meshes with Nanite switched on | 12 |
| Normal maps stored as colour | 0 |

## What it means here

- **Nanite, 12 meshes.** Eleven come from the CubicFrontier set and one is a cup in the menu. The project does not use Nanite, so the setting only stores data nobody reads. Worth switching off after a check that nothing else uses the set.
- **8K pictures.** The four horizon panoramas and the lunar map are 16 MB each in memory. Only one panorama is needed at a time.
- **Few detail levels.** Most of the 600 are interior parts, seen from a metre away. The count alone is no fault. Outdoor pieces of the base and the Mars site should be looked at first.
- **Many materials.** Each material is one more draw call. The station interiors have 13 to 18. They are also the only place above our memory target (525 MB measured in v32), so the station is first in line.
- **The new Mars cabin** is on the list with 98,558 triangles. It uses one material and is only drawn from the inside.

## The master report

Read completely: `AAA_Asset_Optimization_Master_System.html`. Its author did not have the project files, so its budgets are proposals.

- It says 450 MB cannot be the total graphics memory of a UE5 game. That is right. Our 450 MB is what `a9.Bench` counts as textures and render targets, not everything the driver holds. We keep the number, and now name it that way.
- Already in place: no Lumen, Nanite or virtual shadow maps; baked light in closed rooms; device profile for the RX 560X; benchmark before any claim.
- Not adopted: the upscaler recommendations until our own measurement of TAA, TSR and FSR is done. World Partition would mean a new level structure, and our scenes are small.
- Its claims about other studios' games were not checked against the sources.
