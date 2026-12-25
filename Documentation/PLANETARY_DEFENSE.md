# Planetary defense (owner's campaign, 25 December 2026)

Source: `gorev_gezegen_savunma_2026-12-25.txt`. Set in 2029, fictional. Physics is real, or says so when it is not. State: rules written and not compiled yet; no scene, no mission in the game yet.

## Checked numbers, and what changes
| Mission | In the brief | Calculated | Decision |
|---|---|---|---|
| 1 Blind Spot | 180 m, albedo 0.05, closer than 25 degrees to the Sun | Mass about 4.3e9 kg at 1,400 kg/m3 | As written. Track error falls only when the target can be seen; mass only from a close pass |
| 2 Kinetic push | A few mm/s, 14 months later | One DART-size craft gives 3.1 mm/s. After 14 months that is about 340 km, not one Earth radius (6,378 km). Missing the Earth in that time needs about 69 mm/s | The 68 % is the chance to pass through a **keyhole**, a strip about 120 km wide that would bring the rock back to hit years later. A few mm/s is enough to miss that. This keeps the brief and is how it would really work |
| 3 Ice giant | Gravity tractor beside a comet at 42 km/s | 42 km/s is right for a long-period comet near the Earth's orbit, but no craft can match that speed to stay beside it. A 1,000 kg tractor pulls with about 0.005 N; the jets push with thousands of N | A fly-by at high speed (as Giotto did in 1986): dust hits the shield, the jets are measured, the forecast becomes sharp. Staying beside a comet is possible only with a slow short-period one (as Rosetta did). Deflecting an active comet is **not built as real** |
| 4 Last line | 35 m piece, flash first, shock later | About 19 km high and 2,000 kt at 17 km/s and 30 degrees; the shock needs one to several minutes | As written. The task is time: siren, windows, towers, sea lane |

## Rules
Mass, push with beta, drift along the track (three times push times time), keyhole share, what can be observed, break-up in the air (Collins, Melosh and Marcus 2005), sound delay, pressure on the ground. `Source/Aether9/*/Defense/A9Defense.*`. Checked against DART (2022) and Chelyabinsk (2013).

## Player decisions
1. Look longer and lose days, or fly closer and risk the craft. A wrong mass makes mission 2 fail for a reason the player can find in the report.
2. Where to hit: centre gives push, edge gives spin. Break it and it becomes a swarm.
3. How close to pass the comet: better numbers, more dust.
4. Who gets the warning first, and when to call people away from the windows.

## Not built
The impact that ends a continent (`REF_Threat_ImpactPlume_Orbital`) is only a picture of what is at stake, for example in the simulator. The game does not destroy the Earth.

## Order
Rules, then mission 4 (uses Cape Halcyon, which exists), then 1, 2, 3.
