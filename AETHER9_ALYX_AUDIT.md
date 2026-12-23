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
| 1 | **Overload of bus B.** The pump bearing fails, the motor draws up to three times its current, the thermal breaker opens by itself. It opens again if the load stays. Two ways out: pump off, or engine arm off | IMPLEMENTED |
| 1a | Houston sees the current first and speaks without being asked. Help depends on the difficulty, physics does not | IMPLEMENTED |
| 1b | The pump turns slower and unevenly before the breaker opens | IMPLEMENTED |
| 2 | Same pattern: cooling loop, thruster valve, cabin leak, sensors that disagree. They replace faults drawn by chance | PLANNED |
| 3 | Work by hand: valve, fuse, panel cover, on the existing switch class | PLANNED |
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
