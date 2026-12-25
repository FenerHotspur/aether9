# Planetary defense (owner's campaign, 25 December 2026)

Source: `gorev_gezegen_savunma_2026-12-25.txt`. Set in 2029, fictional. Physics is real, or says so when it is not. State (25 December, 04:45): rules compiled and self-tested. Mission 4 has a first version inside the launch walk: light, 99 s of waiting, shock; crouching or shelter decides whether you fall. The pad has an alarm handle and a siren (below). Shutters, towers and sea lane are not built. Missions 1, 2 and 3 are played from the probe desk in ITV-01 (below). The first version happens in the launch year of the career, without a warning, as at Chelyabinsk in 2013.

## Checked numbers, and what changes
| Mission | In the brief | Calculated | Decision |
|---|---|---|---|
| 1 Blind Spot | 180 m, albedo 0.05, closer than 25 degrees to the Sun | Mass about 4.3e9 kg at 1,400 kg/m3 | As written. Track error falls only when the target can be seen; mass only from a close pass |
| 2 Kinetic push | A few mm/s, 14 months later | One DART-size craft gives 3.1 mm/s. After 14 months that is about 340 km, not one Earth radius (6,378 km). Missing the Earth in that time needs about 69 mm/s | The 68 % is the chance to pass through a **keyhole**, a strip about 120 km wide that would bring the rock back to hit years later. A few mm/s is enough to miss that. This keeps the brief and is how it would really work |
| 3 Ice giant | Gravity tractor beside a comet at 42 km/s | 42 km/s is right for a long-period comet near the Earth's orbit, but no craft can match that speed to stay beside it. A 1,000 kg tractor pulls with about 0.005 N; the jets push with thousands of N | A fly-by at high speed (as Giotto did in 1986): dust hits the shield, the jets are measured, the forecast becomes sharp. Staying beside a comet is possible only with a slow short-period one (as Rosetta did). Deflecting an active comet is **not built as real** |
| 4 Last line | 35 m piece, flash first, shock later | About 19 km high and 2,000 kt at 17 km/s and 30 degrees; the shock needs one to several minutes | As written. The task is time: siren, windows, towers, sea lane |

## Update 03:45: three craft from the owner
Impactor (570 kg, 6.6 km/s), scout orbiter (1,100 kg) and comet lander (100 kg). All three get our own shape and marks; the pictures sit very close to real craft, so they are references for material and wear, not blueprints.
- The lander changes mission 3: the target becomes a **slow, short-period comet**, reached after years of cruise, as Rosetta did. Staying beside it and landing are then real. The fast C/2029 comet stays in the sky as a sight.
- **Landing is a slow fall.** On a body like 67P escape speed is about 1 m/s. In 2014 Philae's harpoons did not fire and it bounced for almost two hours. In the game: arrive too fast or fail to anchor and the lander rises again; the player has a long, silent wait and must choose what to do with battery and instruments until it comes down somewhere else, perhaps in shadow.
- **The laser beam is not visible from the side in vacuum.** Only the spot on the ground is drawn, and the beam itself only where jet dust crosses it. That makes the beam a sign: when it becomes visible, dust is near.
- Dust on the lander's cells takes real power away.
- The solar wing mesh in the pack is a single flat box and the dish is plain: used for size only, detailed models are to be built.

## A9-NEO-442: what is in the game (missions 1 and 2)
One file at the probe desk in ITV-01, 426 days long. The player looks, sends a scout, weighs the rock, launches up to three craft and decides, blow by blow, which of them may strike.
- **Looking raises the chance before it lowers it.** With a poor orbit the chance is under 1 %. With a good one it is about two in three. That is how real cases behave.
- **From the ground the rock cannot be seen** until it stands 25 degrees from the Sun (about day 118). The heat camera sees it from another side.
- **A fast fly-by cannot weigh a rock this small** (its pull changes the path by less than a millionth of a metre per second). So the scout stops beside it. At 1 km the rock pulls harder than sunlight pushes; at 10 km it does not. This corrects "mass only from a close pass" in the table above.
- **Too much push is also a mistake.** A second gap lies 470 km further on. With an ordinary loose rock one blow clears the first gap, two blows land in the second, three clear both.
- **The middle of the light is not the middle of the rock.** Without the scout's map the craft aims at the bright side and 12 % of the push goes into spin.
- If it goes through a gap the Earth is not hit. The file opens again seven years later, and what was learned stays.

**Chosen, not measured:** three rocks (180 m loose, 170 m hard, 200 m light), their recoil factors (3.6, 1.7, 4.6; DART measured about 3.6), place and width of the gaps, 12 % for the wrong aim, travel times. **Simplified:** the desk has its own calendar, one order moves it on by days; drift is three times push times time; one orbit direction only.

### The last pictures (written 25 December, 09:00; run in the engine: see MILESTONES)
Before a blow is counted, the player sees what the craft sent: one picture a second from 151 km to 2 km, at the true angular size for a camera of 0.5 degrees (DART: 0.29). The last picture arrives half finished. The player cannot steer. The light needs four minutes, so all of it has already happened; a hand on the stick would be fake physics. What the pictures give is knowledge: a heap of stones or one hard piece, and with that a narrower forecast for the next craft. Two rock models of 167,000 triangles, sunlight and shadow computed beforehand.

## The alarm on the pad (mission 4)
A handle on the deck. After the flash 99 seconds are left. Pulled with 20 seconds or more in hand, nobody is behind a window when the shock comes. Later than that, nine people are cut by glass; not at all, thirty one. In Chelyabinsk in 2013 about 1,500 people were hurt, most of them by glass. **Chosen:** 20 seconds, nine and thirty one. Pulled without a reason, the handle goes back up and Control asks for quiet.

## Comet lander: what is in the game (mission 3)
Playable in the editor game (25 December, 07:05): fall, bounce, rest, instruments and sending were run by script. Not yet played by a person.
Opened from the probe desk in ITV-01. Comet Nivis: a round body of 1 km radius and 530 kg/m3 (assumed), gravity 0.00015 m/s2, escape speed 0.54 m/s. Released at 1,500 m the lander falls for about 66 minutes and touches at about 0.5 m/s. Dust takes 82 % of that speed, crust half. The harpoon (E, last 7 m) holds only in hard ground. After a hard bounce it comes down about 82 minutes later. On the ground four instruments and the transmission need more energy than the battery holds, unless the lander stands in the Sun. Drilling without a hold lifts the lander.
**Chosen, not measured:** share of speed lost in each ground, energy per instrument, push of the drill. **Simplified:** a lander about to leave the area is held back; the comet does not turn; the dust jets do not push.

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
