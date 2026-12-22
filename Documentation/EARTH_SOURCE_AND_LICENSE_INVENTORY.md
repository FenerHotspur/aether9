# Earth: sources and licences

| File in project | Source file | Address | Credit |
|---|---|---|---|
| `T_A9_Dunya_Yuzey` 8192 x 4096 | `world.topo.bathy.200407.3x21600x10800.jpg` | https://science.nasa.gov/earth/earth-observatory/blue-marble-next-generation/base-topography-bathymetry | NASA Earth Observatory; Blue Marble: Next Generation, Reto Stockli, NASA/GSFC |
| `T_A9_Dunya_Maske` G (clouds) | `cloud_combined_2048.jpg`, enlarged to 8192 | https://science.nasa.gov/earth/earth-observatory/the-blue-marble-true-color-global-imagery-at-1km-resolution/ | NASA Goddard Space Flight Center, Reto Stockli and Robert Simmon, MODIS teams |
| `T_A9_Dunya_Maske` R (city lights) | `BlackMarble_2016_3km_gray.jpg` | https://science.nasa.gov/earth/earth-observatory/earth-at-night/maps | NASA Earth Observatory |
| `T_A9_Dunya_Maske` B (ocean) | Derived from the surface image | - | as above |

Terms: https://www.nasa.gov/nasa-brand-center/images-and-media/ . NASA is credited in the game's Credits page. No NASA logo is used and no endorsement is implied.

Changes made: the sea-floor relief is softened because it is not visible from space, city lights are cut to large centres to fit an alternate 1969, and the cloud picture is enlarged four times (it holds no detail finer than about 20 km).
Script: `Tools/a9_dunya_uret.py`. Source files stay on the laptop (`Kaynak_Varliklar/Dunya/NASA`, not in git).
