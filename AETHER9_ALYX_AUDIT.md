# Project Alyx: what Aether9 takes from it

One living document instead of seven. The owner asked on 23 December 2026 to take what fits. States: PLANNED, IN PROGRESS, IMPLEMENTED (code is there), TESTED (ran in the game), VERIFIED (ran in the packaged game).

The lesson taken from Half-Life: Alyx is not its pictures. Every control does something, every machine belongs to a system, every fault is a real problem. No asset, texture or design of that game is used.

## Already there before this program (audit)
| Part | Now | Missing |
|---|---|---|
| Switches | one class for levers, buttons and dials, with guard cover, hand sound, vibration and gamepad | pulling and placing parts, valves, panel covers |
| Electricity | two buses, battery, load of each device | load had no limit, breakers opened by command |
| Sound | seven machines that follow the real state | pump did not sound worn |
| Crew | base crew with jobs and repairs, Houston answers from real values | nobody spoke first when something broke |
| Faults | base: cause and sign since 23 December. Lander: drawn by chance | causes in the lander |

## Work
| # | Piece | State |
|---|---|---|
| 1 | **Overload of bus B.** The pump bearing fails, the motor draws up to three times its current, the thermal breaker opens by itself. It opens again if the load stays. Two ways out: pump off, or engine arm off | TESTED in the editor build: tripped by itself at 1,110 W |
| 1a | Houston sees the current first and speaks without being asked. Help depends on the difficulty, physics does not | TESTED: the early warning came at 271 W |
| 1b | The pump turns slower and unevenly before the breaker opens | IMPLEMENTED |
| 2 | Same pattern: cooling loop, thruster valve, cabin leak, sensors that disagree. They replace faults drawn by chance | PLANNED |
| 3 | **Hands.** Two gloves, no body. They follow the real part of the existing switches | VERIFIED: seen in the packaged demo v24 on keys, switches and the Moon |
| 3a | Valve, fuse, panel cover, cable, document, two-handed work | PLANNED |
| 4 | Crew notices, examines, reports, confirms | PLANNED |
| 5 | Sound for each fault | PLANNED |
| 6 | Three levels of help | IN PROGRESS |

## Left out, and why
- Fog: there is no air in space or on the Moon.
- A new round of material and light work: `Documentation/MATERIAL_AND_LIGHT_GUIDE.md` already sets the rules.
- VR and new puzzle screens: the fault is the puzzle.
- Lumen and Nanite: not on this graphics card.

## Numbers of piece 1
Bus B carries 750 W with everything on (base 150, pump 180, engine arm 260, four thruster groups 160). The breaker is rated 900 W, a design value. Heat of the breaker goes with the square of the load and has a time constant of 20 s. A worn pump takes 540 W: 1,110 W in all, so the breaker opens after about ten seconds at full overload. A motor that turns heavily does draw more current; the factor three is an estimate.

## Hands
**Audit.** The player had no visible hands. `ABaseCockpitSwitch` already had travel, detents, limits, covers, sounds, vibration, mouse and gamepad. So the hands add no new interaction system. `A9HandSubsystem` reads the focused switch, its moving part and its value, and brings the hand there.

| Part | How |
|---|---|
| Models | `Tools/a9_hd_mesh.py`, own work: inner pressure glove for the cabin, outer glove with blue fingertips for the Moon. 9,000 triangles each, short wrist with a locking ring, no arm |
| Joints | 16 bones, worked out one by one in code. No canned animation |
| Button | index finger straight, tip on the cap, follows the travel |
| Lever | held between thumb and index finger, which stand along its swing |
| Dial | thumb against two fingers, turns with the dial, lets go after 55 degrees and takes hold again |
| Cover | fingertip under the edge until it is open |
| On the Moon | hands hold a load from both sides and reach forward when something is used |
| When | only while something is used; about a second later the hand is gone (owner's decision) |
| Which hand | the one on the side of the part |

**Limits.** The hand comes to the switch the player looks at in panel mode. Keyboard shortcuts in flight move the switch without the hand. Fingers do not bend around each shape one by one; the grip fits the kind of control. The suit was worn during the landing, so there is no bare hand.
