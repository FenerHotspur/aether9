# Lunar environment: performance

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

- The slowest lunar scene is the window camera low over the ground: 45.3 FPS, 19.5 ms GPU. Below target.
- Descent lost 2.4 FPS on average and 5 FPS in the 1 % low against v16.
- Nanite, Lumen and virtual shadow maps are off.
