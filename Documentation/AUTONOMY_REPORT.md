# Autonomy: what is built, what is compatible, what is missing
24 December 2026. Directive: `gorev_otonomi_2026-12-24.txt`.

## Built
| Part | Where | What it does |
|---|---|---|
| Tasks | `Autonomy/A9Auto` | Every half hour of base time the base lists what it needs from its own state, ranks it by the player's goal and gives it to somebody who can do it. 17 kinds of work, from repair to core samples |
| People | `A9BaseLife`, `A9BaseCrew` | Three people, shifts, sleep, meals. A person walks to the building where the task is |
| Machines on the Moon | `A9BaseSite` | Printer, digger, carrier; the drone looks over the base once a day |
| Mars site | `Autonomy/A9MarsSite`, `Drone/A9MarsWorks` | Excavator, hauler, plant, drone, service rover. Charge, wear, breakdown, repair, spare parts from Earth (210 days), dust storms |
| Mission control | base board, B | On, off, emergency stop, goal, four limits, who does what and why, do first, cancel for a day, stop one worker, daily report |

The work ends through the same functions as the player's own work (`A9Base::Repair`, `Order`, `Unpack`, `A9Geo::Measure`, `A9Lab::Start` ...). There is no second economy and no second save file: the record is part of the base record.

## Scenarios of the directive
Run by `A9Auto::Scenarios` in the self-test. The player gives no command; the numbers come from the saved record.

| | Scenario | Result, container build of the same source |
|---|---|---|
| A | Mars mining | 40 days: 230 t dug, 4,604 kg of water |
| B | Lunar base alone | 60 days: 341 jobs, air, food and water never run out |
| C | Broken hauler | asks for service, is repaired, goes back to work |
| D | Research | the geologist ends 128 jobs in 60 days |
| E | Storms | Mars: 378 hours of storm, no vehicle works outside, work starts again. Moon: 29 hours of solar storm, nobody outside |
| F | Transport | 136 loads from the pit to the plant |
| G | Growing base | ten buildings after 32 days and 7 cargo flights |

In-game result, 24 December 17:05, Unreal editor run of the game on the RX 560X laptop (not the packaged demo): 174 checks passed, 0 failed. Scenarios A to G all pass there: A 230 t and 4,604 kg of water, B 342 jobs with food for 40 days left, C one breakdown repaired, D 81 jobs, E 378 hours of storm with nobody outside, F 136 loads, G ten buildings in 32 days with 7 flights. Seen in pictures of the same run: the lunar excavator, the Mars excavator at its heap, the hauler and the mission control board. The numbers of B and D differ from the container build (341 and 128 jobs) because the game run carries its own record.

## Two faults the tests found
- The game stopped with an error when the robots began to work before their models existed (carrier task in the same frame).
- An empty base could never start: the robots were locked in their own crate, and money was spent on small crates before the power station.

## Compatibility
- Old saves: the record starts empty; autonomous work is on with the goal "Keep the base running", which places no buildings.
- Unreal 5.8, Development build. No plugin, no online service, no cost.
- Mass, StateTree and Smart Objects are not used. Three people, four Moon machines and five Mars machines do not need them, and the rules must also run while the base is not loaded.

## Not built
- Conversations about the work, team meetings, conflicts between plans of different people.
- Single tools and parts with their own place and wear. Parts are a number.
- Tasks for the crew of ITV-01 and of the station; they have their own daily plan.
- More than one site on Mars, and people on Mars.
- The hauler on Mars drives a straight line. Vehicles do not avoid each other.
