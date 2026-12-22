# Cinematic priority audit

22 December 2026. Read from the project's C++ source and from logged test flights. Measured results are in `CINEMATIC_IMPLEMENTATION_REPORT.md`; this file only explains what was chosen and why.

## Rules every sequence follows
- It is started by a real mission event in C++, never by a timer from the start of the level.
- The flight simulation keeps running behind it. A sequence only moves its own cameras and set pieces.
- It can be skipped (Enter, Space, or A) and switched off (Options > Flight > Cinematic Moments).
- It returns the exact view the player had.
- A failed landing never gets a success sequence.
- No pre-rendered video.

## Audited moments
| # | Moment | Trigger in the game | Before | Decision |
|---|---|---|---|---|
| 1 | 1202 alarm to Zarya-1, 1957 | Story phase `Flashback`, after the alarm is handled | Fade to black, sound and text only | **Implement**: 1957 cabin set, instruments warming up, sunrise |
| 2 | Orbit, braking, powered descent | Phases `Orbit`, `Deorbit`, `Descent` | No outside view of the player's own craft | **Implement**: three short shots |
| 3 | Final approach to touchdown | Landing verdict from the physics | One result line | **Implement**: soft and hard differ, failure has none |
| 4 | Cockpit power-up | Did not exist as gameplay | Systems were already on | **Implement the function first** (nine-step checklist, mission "Cold Cockpit"). No separate film: the player's own hands on the switches are the scene |
| 5 | After the landing | Follows the soft verdict | Nothing | **Implement** as the second half of the soft landing sequence |
| 6 | Service module separation, plasma, parachutes, splashdown | Earth Return states | Outside camera already follows the simulated state | Keep. A fixed sequence could contradict a flight that ends differently |
| 7 | Launch from Earth | Does not exist in the game | - | Not implemented. There is no mission to attach it to |
| 8 | Lunar ascent, trans-Earth burn | Does not exist in the game | - | Not implemented, same reason |
| 9 | Crew hoist by helicopter | Recovery state | Placeholder helicopter | Postponed until the final helicopter model exists |

## Tools considered
| Tool | Used | Why |
|---|---|---|
| Sequencer (Level Sequence) | Yes | Six sequences, bound at run time to cameras attached to the craft |
| Cine Camera | Yes | Focal length and focus per shot |
| C++ | Yes | Triggers, skip, view restore, failure rules |
| Niagara | Yes, existing effects | Engine, dust and plasma effects stay the live ones |
| MetaSounds | No new graphs | The existing sound layer switches to outside acoustics during a shot |
| Movie Render Queue | No | It produces video files; these scenes run in the game |
