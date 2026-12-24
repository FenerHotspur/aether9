# Aether9: polish report, 24 December 2026

Engine: Unreal Engine 5.8.4. Branch `feat/lunar-night`, not pushed, not merged. "Seen" means seen in a running game on the owner's laptop (Radeon RX 560X).

## What changed for the player
| Subject | State |
|---|---|
| **Living crew in the Mars ship.** Three people with bodies, 32 kinds of work, shifts, meals, sleep, fire drill. They fly between places and use both hands. | seen |
| Fan fault in the ship: smoke, arcs, round flame, power cut, extinguisher, spare fan | seen; the last step (new fan) not seen in a test |
| Fuse repair with a working ohmmeter | seen; not tried with a gamepad |
| Dust on the visor and wiping | seen |
| Fault lamps, ice jet from a leaking door | seen |
| HAB-01: gauges with needles, three CRTs on live values, door camera, signs, wall panels, floor | seen |
| Ceiling radar in HAB-01 | built, its picture not seen |
| Inflatable shelter by the lander | seen; stores beside it built |
| Rover 2, a broken rover with a radio signal, a story and a voice line | seen; reading the log not tried |
| Loose food and personal items in the ship | seen |
| Soil banks and hills at the base | seen |
| **Crew indoors at the base.** Three people live in HAB-01: 16 kinds of work, shifts, sleep, meals, console watch, suit locker. They leave and return through the airlock. Feet do not slide. | seen |
| Suit locker by the airlock. The helmet on top shows who is at home. | seen |
| Rover in the shape of the owner's picture: rock basket, webbed seats, dented fenders, metal wheels | seen |
| Emergency cards with the game's real steps: fire, air loss, solar storm, blown fuse | seen; the fuse card not seen close |
| Player eats and drinks in the ship; tape recorder with crew voices | seen; sound not heard by a person |
| Bodies for nine people, folds in the clothes, no lumps | seen |

## Measured
@OLCUM@

Editor game, 1280 x 720, for comparison only: ship with three crew at work 121.0 mean / 93.3 one percent low (before the crew system: 113.4 / 74.0). Base from outside 100.7 / 87.9, with one slow frame (12 FPS) whose cause is not known.

Self-test in the editor game: 164 passed, 0 failed.
Crew movement test: smallest distance between two people 99 cm, 0 entries into walls or furniture in 4,499 moving frames.

## Errors found and fixed
- Two people met inside the round passage. Now one person has the turn.
- A person flew into the player's face. Now people stop, wait nine seconds and choose other work. The player is held 44 cm away.
- Broken rover: second set of materials after joining meshes (grey wheels). Slots are merged.
- Door camera picture was pure white. The monitor now sets its own exposure from the mean light.
- Paint in sunlight was pure white. It is darker, streaked and dusty now.
- Skin was too dark and too red under the ship's lamps.
- Demo v28: one engine texture was missing in the package. The game now carries its own.
- Demo v28: a stop of half a second when base soil was built. The mesh data is complete now.
- The suit locker was plain white inside.

## Not verified here
- Nothing was tried with a physical gamepad. No test on another computer. No ultrawide monitor.
- Xbox Series S: no development kit, no measurement.
- Danish and Turkish were not read by a native reviewer.

## Left for a person
- Play the ship for 20 minutes and say which crew habit feels wrong.
- Decide on the systems schematic: it shows three chemical engines, ITV-01 has electric engines.
