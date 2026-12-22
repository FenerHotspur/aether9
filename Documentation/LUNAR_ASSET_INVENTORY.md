# Lunar asset inventory

| Asset | Origin | Size | Licence / credit | State |
|---|---|---|---|---|
| `T_A9_Ay_Albedo` | LROC colour, exposure matched, colour contrast reduced by 40 % | 8192 x 4096 | NASA Scientific Visualization Studio, LROC (ASU) | Implemented |
| `T_A9_Ay_Normal` | LOLA height, slopes exaggerated 2.2 times for readability | 4096 x 2048 | NASA, LOLA science team | Implemented |
| `T_A9_Ay_Detay` | Made in the project | 512 x 512 | Project | Kept |
| `T_A9_Bolge_Normal` | Height model plus fine relief, world-space normal, 3 m per pixel | 4096 x 4096 | NASA/GSFC/Arizona State University | Implemented |
| `T_A9_Bolge_Renk` | R: hollows, G: computed Sun shadow, B: ground brightness | 4096 x 4096 | as above | Implemented |
| `SM_A9_Ay_M_00..33` | 16 tiles, 640 x 640 m, 2 m grid | 16k to 23k triangles each, 3 LODs | Generated from the height model | Implemented |
| `SM_A9_Ay_H2_0..3` | Ring to 2 km, 8 m grid inside, 32 m outside | 57k / 57k / 20k / 20k, 3 LODs | as above | Implemented |
| `SM_A9_Ay_H3_0..3` | Ring to 6.1 km, 64 m grid | 27k / 27k / 9k / 9k | as above | Implemented |
| 749 rocks, 6 angular shapes | Generated, part of the tiles, collision included | 80 triangles each | Project | Implemented |
| `M_A9_Regolit3` | New ground material; dust layer unchanged from `M_A9_Regolit2` | - | Project | Implemented |
| `T_A9_Regolit_*` | Poly Haven ground texture | 2048 x 2048 | CC0 | Kept |

**What is real and what is not.** Relief larger than about 5 m is measured data. Small craters, stones and roughness below that are generated, because no public data shows them. The data strip is about 13 km wide; beyond its edge the terrain is a mirror image, only visible near the horizon. The pad (10 m radius, blended to 34 m) is levelled so the landing tests stay comparable.

**Rollback.** The old generator (`Tools/meshgen/ay_arazi.py`), the old GLB files and the old uassets are in git history. `M_A9_Regolit2` still exists: set it as parent of `MI_A9_Regolit`.
NASA source files (about 440 MB) are kept on the laptop only, in `Kaynak_Varliklar/09_Yorunge/NASA`, and are listed in `.gitignore`.
