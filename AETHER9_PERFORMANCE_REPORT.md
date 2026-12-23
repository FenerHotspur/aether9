# Performance report - 23 December 2026

**Machine:** Acer Nitro 5, Ryzen 5 2500U, 16 GB RAM, Radeon RX 560X 4 GB, Windows.
**Method:** packaged Development build, 1920 x 1080 full screen, `a9.Bench 30`, one run per scene. 80 % internal resolution and TAA, confirmed in the log as set by the device profile.

| Scene | v8 (60 %) | v10 (80 %) | v11 (80 %) | **v14 (80 %)** |
|---|---|---|---|---|
| Menu: average / 1 % low FPS | 51.7 / 47.3 | 51.3 / 47.3 | 51.6 / 48.3 | 60.0 / 59.9 (capped) |
| Orbit | 54.4 / 50.9 | 55.6 / 51.8 | 55.8 / 52.4 | 56.0 / 52.3 |
| Descent | 51.6 / 48.2 | 52.4 / 48.7 | 51.9 / 48.6 | 52.0 / 48.6 |
| GPU ms, menu / orbit / descent | 17.2 / 16.4 / 17.3 | 17.2 / 15.7 / 16.9 | 17.5 / 16.0 / 17.2 | 1.5 / 15.9 / 17.2 |
| Game VRAM, MB | 317-381 | 228-237 | 253-262 | 257-267 |
| Process RAM, MB | - | 1,019-1,032 | 1,039-1,057 | 995-1,044 |

## Demo_v20, 23 December 2026
| Scene | Average / 1 % low FPS | GPU ms | Game VRAM, MB |
|---|---|---|---|
| Main menu (capped at 60) | 60.0 / 59.9 | 1.6 | 287 |
| Lunar orbit | 59.7 / 49.1 | 14.4 | 283 |
| Descent | 57.4 / 44.1 | 15.2 | 298 |
| Surface near the lander | 45.7 / 42.2 | 19.6 | 316 |
| Moonbase with crew | 70.4 / 64.1 | 12.0 | 312 |
| Observation lounge | 71.8 / 65.8 | 11.7 | 392 |
| Meridian Station | 80.6 / 74.4 | 10.3 | 419 |

**Below target: the surface near the lander, 45.7 FPS on average.** v18 gave 42.8 / 33.6 there. Everything else averages 47 FPS or more, and every scene stays under 450 MB. One run per scene.

## Demo_v19, 23 December 2026
| Scene | Average / 1 % low FPS | GPU ms | Game VRAM, MB |
|---|---|---|---|
| Main menu (capped at 60) | 60.0 / 59.9 | 1.6 | 287 |
| Lunar orbit | 60.1 / 50.0 | 14.4 | 262 |
| Descent | 57.5 / 45.9 | 15.2 | 309 |
| Earth entry, high | 90.8 / 82.6 | 9.0 | 356 |
| Main parachutes | 92.5 / 83.5 | 8.8 | 350 |
| Sea and recovery | 91.0 / 82.3 | 9.2 | 350 |
| Entry from the cockpit | 49.8 / 47.3 | 17.7 | 351 |
| Canyon walk | 66.0 / 61.3 | 12.5 | 327 |
| Surface near the lander | 45.9 / 42.7 | 19.5 | 337 |
| Landing dust | 59.8 / 54.9 | 14.2 | 327 |
| Prologue | 122.8 / 75.0 | 5.2 | 386 |
| Video panel | 60.5 / 42.6 | 14.3 | 289 |
| Launch pad | 75.1 / 66.1 | 11.4 | 361 |
| Launch | 64.3 / 50.0 | 13.4 | 383 |
| Earth orbit | 52.6 / 49.8 | 16.9 | 342 |
| Moon walk | 71.6 / 64.1 | 11.7 | 311 |

The archive scene is left out: a new menu line moved the test script to another page.

## v18, 17 scenes, 22 December 2026
| Scene | Average / 1 % low FPS | GPU ms | Game VRAM, MB |
|---|---|---|---|
| Main menu (capped at 60) | 59.6 / 59.1 | 1.6 | 305 |
| Lunar orbit | 58.3 / 46.7 | 14.8 | 277 |
| Descent | 56.0 / 41.7 | 15.6 | 332 |
| Earth entry, high | 90.9 / 82.5 | 9.0 | 350 |
| Main parachutes | 93.6 / 82.6 | 8.8 | 349 |
| Sea and recovery | 91.2 / 83.0 | 9.2 | 352 |
| Entry from the cockpit | 48.8 / 40.3 | 18.2 | 361 |
| Canyon walk | 65.5 / 61.7 | 12.5 | 321 |
| Surface near the lander | 42.8 / 33.6 | 19.6 | 331 |
| Landing dust | 62.0 / 57.0 | 13.8 | 305 |
| Prologue | 121.8 / 73.8 | 5.2 | 387 |
| Video panel | 59.3 / 41.4 | 14.6 | 283 |
| Launch pad | 76.3 / 66.3 | 11.3 | 341 |
| Launch | 64.2 / 48.1 | 13.6 | 341 |
| Earth orbit | 50.9 / 47.4 | 17.4 | 340 |
| Moon walk | 78.5 / 69.6 | 10.6 | 305 |
| Historical archive (capped at 60) | 60.0 / 59.9 | 1.6 | 288 |

**Below target: the surface near the lander, 42.8 FPS average and 33.6 at 1 % low.** v17 gave 45.3 / 41.6 in the same scene, so v18 is slower there. All other scenes average 47 FPS or more. Highest game VRAM is 387 MB. One run per scene.

## v8 to v14 against the targets
| Target | Result |
|---|---|
| 47-60 FPS | Average met in all three scenes; 1 % lows 48-52 |
| Under 450 MB game VRAM | Met, measured as non-streaming textures and targets + streaming pool. The card itself reports about 3.1 GB for all graphics on the PC |
| No major stutter | The one-frame drop at the start of a menu run lines up with the switch to full screen in the log, not with game work |
| Xbox Series S | **Not measured.** Needs a dev kit |

## Cost of the lighting fix
Three sun-shadow cascades instead of one: about +0.3 ms GPU and +25 MB. Accepted, because without it sunlight leaks through the hull.

## The menu is capped at 60 FPS
The new menu draws images instead of the cockpit. In v12, without a cap, it ran at 266 FPS with 0.91 ms of GPU time. From v13 it is limited to 60 to keep the laptop cool.

## One slow run, explained as far as possible
The first v13 run gave 24.4 FPS in orbit (GPU 38 ms). It started seconds after a long cook. Repeated later on mains power, back to back:

| Build | Run 1 | Run 2 |
|---|---|---|
| v12 | 54.1 / 50.8 | 54.0 / 51.0 |
| v13 | 55.8 / 52.5 | 53.9 / 50.3 |

So the code is not slower. The likely cause is the graphics chip slowing itself after the long load, but temperature was not recorded. Measurements now wait two minutes after packaging.

## Size
Packaged folder about 0.97 GB including 378 MB of debug symbols; game data 260 MB.

## Not done
60 % against 80 % in the same build, long sessions, other GPUs, 1440p, loading time by stopwatch.
