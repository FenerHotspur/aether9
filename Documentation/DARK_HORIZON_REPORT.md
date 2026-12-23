# Operation Dark Horizon

Fictional mission, alternate history, 1969. South Pole-Aitken basin on the far side of the Moon. The buried object is a slab of melted rock from a real type of event, a giant impact. There are no aliens and no secret bases.

## When it opens
The mission is closed at the start of the game. `A9Horizon::Requirements` reads ten conditions from the real save: base, living quarters and air, power, orbital station, refuelling in orbit, cargo deliveries, communications, the tested relay satellite, the tested science set and the crew's readiness. Each condition shows its present value. The mission list cannot start the flight while one of them is missing.

## The flight
1. Orbit, loss of the Earth signal, radar and landing.
2. Relay antenna by hand: turn and tilt until the signal is good.
3. Power, first seismometer, shelter, storage.
4. Two more seismometers by rover. Three distances give the source.
5. The buried slab, a sample, a 2.4 m drill core.
6. Three radio telescopes.
7. Packing: the lander lifts only 45 kg, so the player chooses what goes home.
8. Ascent, docking, Earth comes back over the horizon, score.

## Complete test flights
Scenario `Saved/A9S_dh2.txt`, 23 December 2026, RX 560X. The test pilot used the same controls as a player.

| Point | Editor | Packaged Demo_v19 | Packaged Demo_v20 |
| --- | --- | --- | --- |
| Mission completed | Yes | **No**, the rover was caught between boulders | Yes |
| Equipment working | 7 of 7 | 4 of 7 | 7 of 7 |
| Collected / packed | 10 of 10 / 45 kg | 3 of 10 / 0 kg | 10 of 10 / 45 kg |
| Rover stopped by the ground | 10 times | 115 times | 2 times |
| Rover distance | 1235 m | not recorded | 1136 m |
| Docking | 0.18 m/s | - | 0.18 m/s, 262 kg of fuel left |
| Mission score / chapter score | 94 / 79 | - | 92 / 79 |

Faults that these tests found, now corrected:
- 66 of 793 boulders floated up to 33 cm above the ground. All now sit in it (`Tools/a9_dh_kaya_oturt.py`).
- The rover took even slopes for walls. It now compares the ground under the wheel with the ground 70 cm ahead. This also stopped players.
- The test pilot stood beside the rover and entered it instead of doing the work. It now also steers around rocks.

## Limits
- No person has flown the mission from start to end yet.
- The ground follows the real height map of the basin only in its large forms. Small craters and rocks are computed.
- Voices are computer voices.
