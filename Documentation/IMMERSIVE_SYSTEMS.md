# Immersive systems: a world that answers back

Directives: `gorev_etkilesim_2026-12-25.txt` (two messages of the owner, 25 December 2026). State words as in the touch rules: **Seen** in the running game, **Written** code only, **Planned** not started.

## What we take from the best games (ways of thinking, no content)
- Zelda, Breath of the Wild (GDC 2017): few rules, but objects change each other. The number of solutions multiplies, it is not written by hand.
- Half-Life: Alyx: every object has weight, sound and a place. The hand is the interface.
- Our difference: the rules are real physics. No rule may exist only for a puzzle.

## The five rules every object shares
| Rule | Real law | What the player can do with it |
|---|---|---|
| Current | A fuse heats with the square of the load | Move a fuse from the garden to the press: the press runs, the plants stand in the dark |
| Air | A leak follows hole area and pressure | See ice crystals drift at the hole, feel the wind move paper, block it with what is at hand |
| Heat | Loss by contact and radiation | Lie on a mat, not on the ground. A warm machine warms a room |
| Light | Straight lines, shadows, mirrors | Read a hidden scratch in low light. Throw light into a cave with foil |
| Sound | No sound in vacuum, but through metal | Put the helmet on a hull and hear the pump inside |

## Honest limits
- Fire does not burn on the Moon or Mars: no free oxygen. Camp fires belong to Earth. On the Moon: battery, lamp, chemical heat, an oxygen candle.
- The Moon has no weather. A "lunar storm" here is a solar particle storm or debris from an impact.

## Mechanics
| # | Mechanic | Why it is remembered | State |
|---|---|---|---|
| 1 | Things keep their place: moved objects stay where the player left them, also in the next session | Your cup stands where you put it a year ago | Written |
| 2 | Fuse board: four circuits, real fuses, four sockets. Overload melts the wire. Any fuse fits any socket | The first own solution: what do you give up? | Written |
| 3 | Listening through metal: helmet against a hull or pipe | Finding a fault by ear in a silent world | Written |
| 4 | Leak hunt with paper: a sheet of notes leans to the hole, flies to it and closes it for a while. A cup, a cartridge or a radio closes it too, each as well as its shape allows | Your own plan saves the room | Written |
| 5 | Cannibalise: take a working part from a wreck or an old lander | The 1969 stage gives its battery to 2029 | Planned |
| 6 | Mirror light: gold foil sends sunlight into a shadowed crater | Panels run in the dark | Planned |
| 7 | The long night: capsule lands off course in a snow forest. Parachute cloth, wood, flares, cave, fire, wet clothes | Voskhod 2, March 1965 | Planned |
| 8 | Storm shelter: water bags and soil bags between you and the particles; dose falls by real mass per area | Built with what is there | Planned |
| 9 | Paint: cover bare metal before it overheats in sunlight; white cools, black warms | A brush changes a temperature | Planned |
| 10 | Planning table: map, photo, note and cup; the note you pin becomes the next goal | The plan is an object, not a menu | Planned |

Order: 1, 2, then 4 and 3, then 7, then the rest. One mechanic is finished and measured before the next is started.

## Fuse board (mechanic 2)
**Cause.** Load above the rating heats the fuse: heat per hour grows with (load / rating)^2. Below 1.25 times the rating it never melts. **Sign.** A hum that rises, a warm window, then a click and one circuit dark. **Solutions.** Stop a machine; use a spare; take a fuse from another circuit; run the machine later. No solution costs the game.
**Chosen, not measured.** Ratings, the 1.25 limit (typical for general fuses) and the melting time. The board is simplified: real bases use breakers.

## Leak (mechanic 4)
**Cause.** A meteor shower can put one 60 mm hole in the wall of the production floor. **Sign.** Hiss from the wall, falling pressure, paper that leans and flutters. **Solutions.** Any flat object; then sealant (seal rubber or a spare part). Sealant does not hold while the air still streams. If nobody comes, the crew closes it from outside after four hours. Below 16 kPa the player leaves and the door shuts; nobody dies.
**Model.** Choked flow, 0.8 x area x 0.685 x sqrt(RT); room 365 m3, 34.5 kPa oxygen. In the room the air runs in real seconds: the door closes about 11 minutes after the hit. Pull on paper from the flow into a half sphere: about 0.2 m/s2 at 40 cm, stronger than lunar gravity inside 25 cm.
**Chosen, not measured.** How well each object covers the hole and how long it holds.
The patch stays on the wall for the rest of the campaign.

# Moon and Mars survival (directive of 02:03)

**Audit.** Already in the game: suit air, cooling, dust and visor damage, falls, seven kinds of surface events, rover with charge and faults, base with power, air, water, food, faults and expansion to ten buildings, solar storms with dose, soil resources, laboratory, autonomous machines, Mars site. **Missing:** a place to survive outside the base, improvised building, recovery of a dead vehicle by hand, caves, resources found by the player's own eyes.

**What we take from survival games.** The Long Dark: the enemy is the land and your own judgement. Subnautica: air is the leash, every base makes it longer. **What we do not copy:** hunger bars that fall in minutes, trees that become houses, loot boxes.

**Our own idea: the leash is a line of small camps.** Air, heat, light and shielding are four real quantities. A camp is any place where the four are good enough. The player makes camps out of what is there, and each camp stays in the campaign.

| # | System | Decision | Consequence | State |
|---|---|---|---|---|
| S1 | The cave: a lava tube with a skylight near the base | Go deeper or turn back with this much air | Shadowed pits on the Moon stay near 17 C and shield from particles: the best shelter in a solar storm | Planned, next |
| S2 | Rope and winch: anchor, load, friction | Which rock holds you? | A bad anchor slips, slowly and visibly | Planned |
| S3 | Emergency shelter from gold foil, rover seat, soil bags | Air tank to breathe or to inflate? | Dose falls with real mass per area | Planned |
| S4 | Dead rover: pull a battery from the 1969 stage, bridge a cable, push it into sunlight | Which machine gives its heart? | The donor stays dead | Planned |
| S5 | Read the ground: colour, glint and shadow show ice, glass and metal | Dig here or walk on? | A wrong hole costs air | Planned |
| S6 | Settlement: a camp that lasts becomes a post, a post becomes a room | Where does the next door go? | The map is the diary | Planned |
| S7 | Mars: dust, brine, low sun, the same four quantities with other numbers | | | Planned |

## Listening through metal (mechanic 3)
**Physics.** There is no sound in vacuum, but vibration travels through solids. A helmet pressed on a wall lets the ear hear what is behind it. Apollo crews had no such procedure that we know of; it is a plain consequence of physics, not a historical fact.
**Cause.** Real wear in the simulation (`WearOf`). Pumps are heard only when the room has power. A worn door seal hisses, a worn drive or dish bearing knocks once a turn. Dust on the panels makes no sound, so listening does not help there.
**Player.** Stand still against an outside wall and look at it: the head leans in, a dull touch, then the room. The sound grows towards the service panel. Wear is heard from 15 percent; the panel offers service only from 40 percent. A building you have heard can be serviced early, for the same quarter of a part, before its efficiency falls and before the seal fails.
**Chosen, not measured.** The 15 percent limit, the curve of loss with distance, the tones. All four sounds are synthesised (`Tools/a9_dl_ses.py`) with nothing above 2.6 kHz.
**Test.** `a9.Us dinle <building> <wear>`; self-test `A9Ear`.
