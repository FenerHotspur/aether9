# Mars arrival, stage A: research, assets, architecture
23 December 2026. Nothing in this file is playable yet. It is the base for the prototype.

## What the project already has
| Need | Existing system | Reuse |
|---|---|---|
| Entry flight with drag, heat, g load | `A9ReentrySimulation` (Earth return) | Same structure, new atmosphere and vehicle |
| Lander physics, legs, contact, engine, fuel | `SpacecraftFlightComponent`, `A9LandingGear` | Yes, with Mars gravity (3.71 m/s2) and drag |
| Real terrain from height data, streamed in rings | Lunar terrain, `A9FarTerrain` | Same method, new data |
| Stages, saving between stages | Expedition save | New chapter in the same save |
| Radio delay, captions, films | Radio and story systems | Add a real light delay |
| Conditions before Mars | Ares Gate board, certificates of the career file | Yes. Mars must be earned |

Missing: Mars ground, sky, aeroshell, supersonic engine braking, dust that hangs in air, surface work for Mars, mission page in the cockpit.

## Landing region: Jezero crater
| Region | For | Against |
|---|---|---|
| **Jezero, 18.4 N 77.5 E** | Old lake and river delta, crater rim on the horizon, the best height data of any place on Mars | Hazards: rocks, dunes, delta edge |
| Gale | Mount Sharp on the horizon | Narrow floor |
| Elysium Planitia | Safe and flat | Little to see |
| Utopia Planitia | Ice below the ground | Flat, little detail data |

Jezero is chosen. It has a clear horizon, a reason to go there, and height data down to one metre.

## Data and assets
| Item | Source | Format, size | Resolution | Licence |
|---|---|---|---|---|
| Jezero height model, whole crater (CTX) | planetarymaps.usgs.gov/mosaic/mars2020_trn/CTX/ScienceInvestigationMaps_JPL/M20_JezeroCrater_CTXDEM_20m.tif, USGS / JPL | GeoTIFF 32 bit, 87 MB, 4456 x 5067 | 20 m | Public domain, please cite authors |
| Jezero height model, landing area (HiRISE) | planetarymaps.usgs.gov/mosaic/mars2020_trn/HiRISE/JEZ_hirise_soc_006_DTM_MOLAtopography_DeltaGeoid_1m_Eqc_latTs0_lon0_blend40.tif, USGS | GeoTIFF 32 bit, 1.8 GB, 21400 x 21488 | 1 m | No access limits, please cite authors. The newer 2025 mosaic is CC0 |
| Jezero picture mosaic (HiRISE) | USGS, JEZ_hirise_soc_006_orthoMosaic_25cm | GeoTIFF, 3.2 GB | 0.25 m, grey | No access limits. HiRISE pictures are in the public domain, credit line asked for |
| Mars from space, colour | planetarymaps.usgs.gov/mosaic/Mars_Viking_ClrMosaic_global_925m.tif, USGS | GeoTIFF, 764 MB | 925 m | Public domain, no use limits |
| Ground and rock surfaces | Poly Haven: rocks_ground_02, sand_rocks_small_01 (1 M triangles, needs a reduced version), rock_face_03 and others | JPG / PNG, used at 2K | - | CC0 |
| Sounds of Mars | NASA, SuperCam microphone | - | - | NASA media rules. For reference first. The game sounds will be made for it |

Citations required by courtesy: Fergason et al. 2020 (LPSC), McEwen et al. 2007, Calef / USGS. Credit line: NASA/JPL/University of Arizona.

Not chosen: rover and lander models of real missions. The story is an alternate 1969, and a real rover would break it. Fab and Sketchfab stay as a reserve. Each file there needs its own licence check.

## How to land people on Mars
A parachute works for one tonne. It does not work for a crewed lander: recent NASA studies for 20 t of payload use a very wide shield and engines that start while the craft is still supersonic. The wide shield can be inflated (HIAD) or unfolded (ADEPT).

This also fits 1969. NASA paid for a study of a crewed "Mars Excursion Module" in 1964 (Philco, contract NAS9-1608), and inflatable decelerators were studied from the 1960s on.

**Aether9 architecture (fiction, built on those studies):**
1. Mars orbit, engine burn to leave orbit.
2. An inflated ring 16 m wide around a blunt heat shield. Entry at about 3.5 km/s.
3. The craft steers by rolling, as in the Earth return.
4. Four engines start at supersonic speed, through openings in the shield. The ring and the shield are dropped.
5. Legs down, powered descent, hover for a few seconds, touchdown.

No parachute. The player will be told why.

## Numbers for the simulation
| Quantity | Value | Note |
|---|---|---|
| Gravity | 3.71 m/s2 | |
| Air near the ground | about 0.02 kg/m3, 600 to 800 Pa, mostly CO2 | Changes with season |
| Speed of sound | about 240 m/s below 240 Hz, about 250 m/s above | Measured by Perseverance |
| High sounds | Fade fast in CO2 | External sounds in the game must be low and close |
| Sun | About 0.35 degrees wide, 43 % of the light at Earth | From the distance, 1.52 AU |
| Sky | Dust gives a butterscotch sky, blue near a low Sun | Blue light passes fine dust better, straight ahead |
| Radio delay | 3 to 22 minutes one way | "Mission control hears it later" must be true in the game |

## Plan
| Stage | Content | Done when |
|---|---|---|
| B | Terrain from the Jezero data, sky, simple craft, playable descent from 5 km | Landed by hand and by the test pilot, frame rate kept |
| C | Entry simulation, ring, engine start, legs, fuel, failure cases | Self-test, complete run from orbit |
| D | Craft model, rocks, dust, light, cameras | Pictures approved, below 450 MB |
| E | Cockpit page, radio with delay, sounds | Read and heard in the game |
| F, G | Optimisation, all old missions tested again, first day on Mars | Packaged build |

Mars opens only after the Ares Gate conditions and the Mars certificates. A test command opens it for development.
