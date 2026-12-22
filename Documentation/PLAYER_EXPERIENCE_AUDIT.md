# Player experience audit

Read from the source and from logged test flights on 22 December 2026, not from the website. "Playable" means a flight was completed in the running game by the scripted test pilot or by injected controller input. **No person outside the project has tested it yet.**

## What can the player do?
| Part of the journey | State | Player input that matters |
|---|---|---|
| Mission briefing | Playable (new) | Choose mission and flight model |
| Preparation: cold cockpit power-up | Playable (new) | Eight real switches and the computer's PRO key |
| Launch from Earth, trans-lunar coast | **Does not exist** | - |
| Lunar orbit and braking | Playable | Throttle, attitude |
| Powered descent, 1202 alarm | Playable | Throttle, attitude, computer RSET |
| Final approach and touchdown | Playable | Sink rate, drift, steering to beacons |
| Surface work | **Does not exist** | - |
| Ascent, rendezvous, trans-Earth coast | **Does not exist** (the full mission says the crew is on its way home and continues at 20,000 km) | - |
| Separation, re-entry | Playable | Separation, shield attitude, roll (Standard and Advanced) |
| Parachutes, splashdown | Playable | Manual drogue and mains (Standard and Advanced) |
| Recovery | Shown, no player task | - |
| Mission evaluation | Playable (new) | Grade, qualifications, next mission |

## Found and fixed in this pass
| Problem | Effect on the player | Fix |
|---|---|---|
| **Roll was reversed.** Stick right rolled the craft left | Anyone steering sideways flew away from the target. Found when the test pilot steered to the beacons and drifted 870 m the wrong way | Sign corrected in `SpacecraftFlightComponent` |
| Guided mode let a held stick tip the craft over (102 degrees of tilt logged) | A beginner following "HOLD D" could crash | Guided stick now commands a tilt of at most 20 degrees |
| A retry started where the last flight had drifted to | After a bad flight the next one could begin over a kilometre away | Every attempt starts over the same site |
| No reason to fly a second time | One landing, one result line | Grades, challenges, qualifications, evaluation |
| Landing and re-entry were unrelated modes | No journey | "Moon and Home" joins them |
| Test flights could write into the player's own records | Wrong history | Test flights use a separate save |

## Where it is still thin
1. The middle of the journey (launch, coast, ascent) is missing.
2. Guided re-entry is mostly watching. The player only separates and may change the view.
3. The 1202 scene plays on every descent; it can be skipped or switched off, but it does not vary.
4. One landing site.
5. No rebinding, no text size option, no colour-blind check.
6. Radio lines are synthetic speech and have not been judged by a listener.
