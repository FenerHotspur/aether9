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

## Complete test flight
Editor, 23 December 2026, scenario `Saved/A9S_dh2.txt`. The test pilot used the same controls as a player. It started in orbit and finished in the main menu.

| Point | Result |
| --- | --- |
| Equipment | 7 of 7 working |
| Source of the shaking | Found 6 m from the true place, stated error 9 m |
| Samples and records | 10 of 10 collected, 45 kg packed |
| Data by radio | 24.1 MB, relay between 100 and 89 % |
| Rover | 1235 m |
| Docking | 0.18 m/s, 0.00 m off, 262 kg of fuel left |
| Mission score | 94 of 100, chapter score 79 |
| Time | About 15 minutes for the pilot. A person will need longer |

Faults that this test found, now corrected:
- The rover took an even slope of about 20 degrees for a wall. This also stopped players.
- The test pilot stood beside the rover and entered it instead of doing the work.

## Limits
- No person has flown the mission from start to end yet.
- The ground follows the real height map of the basin only in its large forms. Small craters and rocks are computed.
- Voices are computer voices.
