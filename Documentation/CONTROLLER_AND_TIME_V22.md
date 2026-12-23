# Controller, space clock and career in Demo v22
23 December 2026, packaged build `Aether9_Windows_Demo_v22`, RX 560X.

## Controller
| Part | State | Proof |
|---|---|---|
| One input layer for all sticks and triggers (round dead zone, outer edge, curve, swap, invert, smoothing) | works | dead zone 12 %: 0.1 gives 0, 0.2 gives 0.03, 1 gives 1 (kd1, kd2) |
| Settings page, saved | works | kd1 pictures |
| Prompts change to controller buttons, PlayStation names on PlayStation | works, checked in pictures | kd1 |
| Pause when the controller is unplugged | works with an injected signal | kd1 |
| Flight presets: by flight model, assisted, realistic, precision | works | kd2: turn rates differ as set |
| World radio with View held | works | kd1 |
| Vibration for engine, touchdown, docking, alarm, thrusters | code runs | **not felt by a person** |
| DualShock 4 and DualSense over USB, read directly | code only | **never tried with a real controller** |

All input in these tests was injected by the test tool. Nobody has tested v22 with a physical controller. Rebinding single buttons does not exist yet.

## Space clock
One time line: the base clock. Earth UTC, lunar local solar time, Mars sol, solar longitude and Mars year come from it. The computer's own clock is never used.
- Mars time follows the published Mars24 algorithm (Allison and McEwen). Checked against its worked examples.
- Checked: leap years, Mars years, Moon phases, Sun heights at Apollo sites, conjunction of 2021, 30 years of small steps (0.14 s drift).
- **Bug found and fixed:** the base clock was a 32-bit number and stopped after 341 days of play. It is 64-bit now. Old saves load.
- Terminal page TIME in OPS-01: clocks, coming events, lunar day, Mars year, Mars flights.

Not done: the view outside and the solar power do not follow the lunar day yet. No crew sleep. No time controls beyond resting.

## Career
20 certificates, 6 medals, 30 patches, written papers, flight suit, patch workshop. Reviewed in twelve pictures (kr1). Missing: robotic arm certificate, Mars Pioneer medal, patches on the 3D suit.

## Tests in the packaged game
Self-test 145 of 145. Scenarios first start, second start, kr1, kd1, kd2, zm1, mk3, oc1, ge2, wk1, wk2 ended with code 0 and no error lines in the logs read (second start, kd2, wk1, wk2). Save in wk1 and load in wk2 gave the same numbers.

| Scene | FPS average / lowest 1 % | GPU ms | Video memory MB |
|---|---|---|---|
| Main menu (capped at 60) | 60.0 / 59.8 | 1.6 | 303 |
| Lunar orbit | 67.3 / 55.7 | 12.5 | 276 |
| Descent | 63.3 / 49.8 | 13.7 | 323 |
| Surface near the lander | 61.2 / 56.9 | 14.0 | 346 |
| Historical archive (capped at 60) | 59.1 / 55.9 | 14.7 | 389 |
| Moonbase with crew | 75.9 / 70.0 | 10.9 | 305 |
| Observation lounge | 78.0 / 70.9 | 10.6 | 401 |
| Meridian Station | 88.3 / 80.2 | 9.2 | 428 |

Compared with v21, lunar orbit is 4 % slower and descent 2 %. The rest is the same within the noise of the measurement.
