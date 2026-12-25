# HELIOS-9 (owner's mission, 25 December 2026)

An uncrewed probe goes as near to the Sun as a real one has: 9.86 solar radii from the centre. Set in 2029, fictional probe, own design and marks. State: playable in the editor game (25 December, 06:28): orders, silence and report were run by script. Not yet played by a person

## Checked numbers
| | In the brief | Result |
|---|---|---|
| Speed, sunlight, shield face | 192 km/s, 475 times, 1,370 C | Calculated 191 km/s, 476 times, 1,345 C. Agrees |
| Size of the Sun in the sky | 20 times | About 22 times: 11.6 degrees across |
| Shield tolerance | 1 degree | 1.8 degrees for a part 0.8 m off axis and 3 m behind a 1.2 m radius shield (assumed layout). APL gives one to two degrees. Keep 1 degree as the alarm |
| Limb sensors | 4 | 7 flown on Parker (Redwire); 4 was the 2013 review design. Use 7 |
| Reaction | Milliseconds | Not needed. With nobody steering, sunlight pressure turns our probe by 1 degree in about two minutes (own estimate). Wheels do this calmly; what runs out is the room in the wheels |
| Melts in seconds | | Unknown for our probe. In the game a part heats by its own mass and area; it does not vanish at once |
| Look | Orange loops | Orange loops are how ultraviolet cameras show the Sun. To the eye it is blinding white. The orange picture is shown on the instrument screen; the window view is white, as in the owner's second picture |

## Player decisions
1. **Venus**: how close to pass. Closer bends the path more, too close costs fuel to correct.
2. **Wheels**: they fill up as they fight sunlight pressure. Empty them early (fuel, a small nudge, instruments off) or gamble until after the nearest point.
3. **What to record**: the memory is limited. Magnetic field, particles, pictures: not all fit.
4. **Panels**: pulled in is safe and cold; further out gives power and heat.
5. **Rules before silence**: the probe is alone behind the Sun. The player writes its orders beforehand: what to do if one sensor sees light, if two do, if a wheel fails. Then waits. This is the heart of the mission: trusting a machine you prepared.
6. **Downlink**: 555 kbit/s at best. Which data comes first?

## What is in the game
The probe desk in the observation room of the ship ITV-01. The player sets six orders, sends them, and then hears nothing for 40 base hours. Sleeping or working passes the time. The report then tells hour by hour what the probe did, computed second by second from the player's own orders. A grain of dust blinds one sensor three hours after the nearest point: an order that trusts a single sensor pays for it.
Results of the rules (run outside the engine, 25 December): good orders 51 gigabits; panels fully out 23; stop on one sensor 30; full wheels and "carry on" lose the probe after about an hour of light. A sister probe arrives 10 days later.
**Not built:** Venus passes, choosing what to send home first, any view of the Sun. The owner's pictures are not used yet.

## Failure
Always with a sign first: sensor lit, temperature rising, wheel nearly full. The report shows the player's own order that led to it.
