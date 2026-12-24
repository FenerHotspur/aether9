# Aether9: test results, demo v27 (24 December 2026)

Machine: Acer Nitro 5, Ryzen 5 2500U, Radeon RX 560X 4 GB, 1920 x 1080, 80 % internal resolution, packaged Development build. Raw files: `Documentation/Olcum/`.

| Scene | v25 mean / 1 % low | v27 mean / 1 % low | GPU v25 -> v27, ms | Textures v25 -> v27, MB |
|---|---|---|---|---|
| Main menu | 60.0 / 59.9 | 60.0 / 59.9 | 1.4 -> 1.5 | 305 -> 342 |
| Orbit | 64.5 / 47.8 | 66.7 / 49.0 | 13.0 -> 12.9 | 277 -> 318 |
| **Descent from 900 m** | 59.6 / 42.9 | **48.4 / 42.0** | **14.2 -> 18.6** | 316 -> 322 |
| Lunar surface | 58.8 / 48.9 | 58.4 / 54.5 | 14.1 -> 15.1 | 310 -> 351 |
| Moon base with crew | 72.7 / 58.7 | 64.8 / 59.9 | 11.0 -> 13.1 | 306 -> 328 |
| Observation lounge | 74.7 / 60.6 | 70.9 / 64.3 | 10.6 -> 11.8 | 386 -> 425 |
| Meridian station | 85.2 / 70.8 | 83.0 / 74.0 | 9.2 -> 9.7 | 413 -> **531** |
| Mars ship inside, crew at work | 87.1 / 67.8 | 88.9 / 79.1 | 9.1 -> 9.1 | 396 -> 429 |
| Archive | 55.4 / 47.1 | 52.5 / 48.8 | 15.4 -> 16.8 | 390 -> 423 |

Limits: mean 47 FPS, 1 % low 40, textures 450 MB.
- Every scene is above the frame limits.
- **Two regressions:** the descent lost 11 FPS; the station uses 81 MB more than the texture limit.
@ALCALMA@

Self-test: 164 passed, 0 failed, in the packaged game. The check of the crew schedule is one of them.

Scripted plays tonight (editor game): fuse repair, visor wipe, fan fire with extinguisher, crew day, crew in the passage with the player in the way, meals, sleep, fire drill, door camera, Rover 2.
Not tested: a physical gamepad, another computer, sound by ear, a full mission by hand.
