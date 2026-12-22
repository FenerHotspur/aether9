# Visual upgrade report

State of packaged Demo_v17, 22 December 2026.

| Upgrade | State | Evidence |
|---|---|---|
| Helmet from inside, true oval opening, curved visor | In the game | Runs `im2`, `kask`, `kam2` |
| Visor reflections taken from the real scene | In the game | Run `im2`; costs 1 % low frame rate, see below |
| Lettered panels and etched window scale | In the game | Run `im2` |
| Moon in five detail levels from NASA colour, LOLA and LROC data | In the game | `LUNAR_ENVIRONMENT_IMPLEMENTATION_REPORT.md` |
| Earth with clouds, air and night side | In the game | `EARTH_IMPLEMENTATION_REPORT.md` |
| Landing beacons | In the game | Runs `hedef`, `direktor` |
| Radial landing dust | In the game | Run `toz1` |
| Zarya-1 cabin, 1957 | In the game with a fault | Dial faces were blank in v17: their discs faced away. Corrected in the source; see v18 results in the expedition report |

## Performance
Target computer: Ryzen 5 2500U, 16 GB RAM, Radeon RX 560X 4 GB. Packaged Development build, 30 s per scene (12 s for close scenes).

| Scene, 1920x1080 | v16 average / 1 % low | v17 average / 1 % low | v17 GPU | v17 VRAM | v17 RAM |
|---|---|---|---|---|---|
| Menu (60 FPS cap) | 60.0 / 59.8 | 60.0 / 59.1 | 1.6 ms | 288 MB | 1028 MB |
| Lunar orbit | 61.0 / 50.5 | 60.6 / 45.6 | 14.3 ms | 277 MB | 1064 MB |
| Descent | 58.0 / 44.5 | 55.6 / 39.5 | 15.5 ms | 295 MB | 1078 MB |
| Low over the ground, window camera | not measured | 45.3 / 41.6 | 19.5 ms | 323 MB | 1097 MB |
| Outside camera over the canyon | not measured | 65.0 / 57.8 | 12.5 ms | 321 MB | 1119 MB |
| Landing dust, landing camera | not measured | 63.5 / 56.2 | 13.0 ms | 321 MB | 1115 MB |
| Re-entry, cabin | 50.5 / 47.9 | 48.5 / 36.1 | 18.2 ms | 347 MB | 1071 MB |
| Re-entry, peak heating outside | 91.0 / 81.8 | 89.8 / 76.2 | 9.0 ms | 351 MB | 1090 MB |
| Main parachutes | 92.9 / 82.9 | 90.6 / 77.8 | 8.9 ms | 351 MB | 1101 MB |
| Sea | 90.3 / 81.1 | 88.8 / 76.1 | 9.2 ms | 353 MB | 1078 MB |
| Opening film, live shot | not measured | 109.9 / 71.1 | 5.6 ms | 363 MB | 1172 MB |
| Film playback | not measured | 57.7 / 38.8 | 14.9 ms | 248 MB | 1088 MB |

VRAM stays under the 450 MB limit everywhere. The window camera low over the ground (45.3 FPS) is below the 47 FPS target.

## Not verified
- No real controller has been used. Controller input was injected by software.
- No person has flown this build during the tests. Flights were made by the built-in test pilot.
- Sound was checked by level and timing, not by ear.
- 3840x2160 was not measured. The target computer runs at 1920x1080.
