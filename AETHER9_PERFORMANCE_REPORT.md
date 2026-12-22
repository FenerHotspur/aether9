# Performance report - 22 December 2026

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

## Against the targets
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
