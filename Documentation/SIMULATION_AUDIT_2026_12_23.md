# Aether9 simulation audit and roadmap, 23 December 2026

Made after the owner's research document of 15:12. Method: the source was read, not the menus. "Verified" means an automatic run in the packaged game or the editor build. **No person has played a full campaign, and no real controller has been tested.** Nothing in the roadmap exists yet unless section 3 says so.

## 1. Main findings
1. **Flight is the strongest part.** Launch, coast, lunar orbit, ascent, docking and re-entry are calculated. The trip uses the gravity of Earth and Moon together, which is more than patched conics.
2. **The ship's systems are too thin.** There are two buses, a battery, oxygen, fuel and a hull temperature. The hull temperature changes nothing. Carbon dioxide does not exist in the simulation.
3. **Faults do not remember anything.** Lander faults only happen in the last minutes and are drawn by chance. The trip has the same three faults at about the same hours every time. Wear, heat and maintenance play no part.
4. **The Moon has no night.** The base makes up to 62 kW of solar power at every hour. A full base uses about 45 kW. One night of 354 hours would need about 15,900 kWh. The battery holds 400 kWh, about 9 hours.
5. **Four people at the base eat and breathe like one.** Oxygen use is 0.84 kg a day in total.
6. **The 210 Mars days are written text.** No code reads them yet.

So the next step is not more features. It is to connect and correct what is there.

## 2. Reference games
What a game does is from the linked source or, without a link, from general knowledge not checked today. "For Aether9" is our own judgement.

| Game | What it really does | Limit | For Aether9 |
|---|---|---|---|
| Kerbal Space Program | Patched conics, manoeuvre nodes, delta-v budgets; without electric charge a craft [cannot be controlled](https://wiki.kerbalspaceprogram.com/wiki/Basic_Rocket_Design) | No life support, no continuous many-body gravity | Let the player plan a burn and see the fuel it costs |
| Reentry | Guidance computer, propulsion and life support worked [through procedures](https://store.steampowered.com/sub/280178/), with an academy, manuals and checklists | Its Apollo manual says some systems are left out | A procedure ends with a reading that proves it worked |
| Space Engineers | Airtight rooms found by [flood fill](https://spaceengineerswiki.com/O2); a block stops working [below a damage line](https://spaceengineers.fandom.com/wiki/Damage_Mechanics); fixed order of who keeps power in a shortage | Simple gas, no illness | Load priority and a "working or not" limit. No block building |
| Stationeers | Every room holds gas and [heat energy](https://stationeers.gamepedia.com/Atmospherics); pressure follows from both; gases can turn liquid | Heavy, hard to learn | One small gas balance per room, not per tile |
| Elite Dangerous | Worn modules get a [rising chance of a short malfunction](https://www.scribd.com/doc/230681554/22/CRIME-LIST) | Online, far future | Wear raises the risk, and the player can see the wear |
| X4 | Stations and ships [produce and trade by themselves](https://store.steampowered.com/app/392160/X4:%20Foundations) | Very large, needs a strong CPU | Cargo, plant and shipyard go on while the player flies |
| No Man's Sky | Open [milestones in any order](https://nomanssky.com/expeditions-update), each with a useful reward | Little depth per place | Optional goals beside the main campaign |
| Children of a Dead Earth | Many-body orbits; heat, mass and power [from textbook equations](https://store.steampowered.com/app/476530?l=dutch) | War game, little feeling of place | Radiators and heat limit what a ship can do |
| Flight of Nova | Drag from the craft's shape and [friction heating](https://store.steampowered.com/app/1911100) in one flight model | Few ship systems | Re-entry and later Mars entry |
| Surviving Mars | Buildings wear; [dust from landings](https://survivingmars.gamepedia.com/Priority) speeds it up; solar panels stop in the dark | Seen from above, no person to be | Landing far from the arrays should pay off |
| Orbiter | Uneven gravity fields, [only the disturbances are integrated](https://uoxyc.github.io/moc.orbiter/orbit.html) at high time speed; now open source under MIT | Almost no goals | A method for long trips at high time speed |
| Juno: New Origins | Part design and programs written by the player | Not researched further | Nothing planned |
| ΔV: Rings of Saturn | Every subsystem wears and can be tuned; [sick mechanics do not repair](https://gog.com/forum/dv_rings_of_saturn/game_updates/page5) | Top-down view | Crew skill and health decide how fast a repair goes |
| Oxygen Not Included | Heat and gas move through a colony | Tile simulation | Same lesson as Stationeers |

### Real operations
- **Carbon dioxide.** Apollo was designed for 3.8 torr, allowed 7.6 torr for long exposure and [15 torr in an emergency](https://ntrs.nasa.gov/api/citations/19760005585/downloads/19760005585.pdf).
- **Water.** The space station now recovers [about 98 percent](https://www.nasa.gov/wp-content/uploads/2025/08/g-657270-59-hp-environmental-control-and-life-support-system-eclss.pdf). In the 1960s nobody could. In Aether9 it must be an invention of its alternate history and be named so.
- **Coupling.** NASA's own life support managers write that the [links between the parts](https://ntrs.nasa.gov/api/citations/20250003953/downloads/ICES-2025-125%20Final_Rev%20C.pdf) decide whether the whole works.
- **Delay.** Mars is [about 4 to 24 minutes away](https://ntrs.nasa.gov/api/citations/20240006867/downloads/Proof_Slides_Parisi_Megan_969.pdf) by radio, one way. With minutes of delay the ground can only advise.
- **Lunar night.** It lasts [14 and a half Earth days](https://www.nasa.gov/technology/power-propulsion/nasas-fission-surface-power-project-energizes-lunar-exploration/). A reactor is NASA's planned answer. [Lunar Reactor-1](https://www.nasa.gov/directorates/rtmd/nasa-seeks-partners-to-design-first-nuclear-reactor-for-the-moon/) is a 20 kW plan, not a working machine.

## 3. What Aether9 has
**A** complete and verified by automatic runs. **B** works but incomplete. **C** present but not connected. **D** missing. **E** works but technically wrong.

| System | Class | Evidence and gap |
|---|---|---|
| Landing flight | A | Mass, fuel, slosh, trim, centre of mass, verdict from contact speed. Gravity is constant, which is fine below 15 km |
| Descent from orbit to 900 m | B | Scripted profile, not free flight |
| Launch, coast, lunar orbit, ascent | A | Two-body gravity field, stepwise integration, prediction, correction burns. In one plane only |
| Re-entry, parachutes, splashdown | A | Own simulation |
| Docking | B | Position and speed are calculated; the craft does not turn |
| Navigation and planning | B | OPS-01 has eight planning problems. The player cannot plan a free route yet |
| Main engine and thrusters | B | No start sequence, no ignition fault |
| Electricity in the ship | B | Two buses, breakers, 22 kWh battery, real loads. No overload, no voltage, no fuel cells |
| Heat in the ship | C | A number on a gauge and a warning. Nothing gets worse because of it |
| Air in the ship | **E** | With the pump off, the air is gone in about 4 minutes. In a 6.7 m³ cabin two people have oxygen for about 43 hours, but carbon dioxide would rise about 5 torr an hour and reach the emergency limit in about 3. The game warns of the wrong danger |
| Cockpit switches, computer, gauges | A | Work by hand, mouse and simulated controller |
| Faults: lander | B | Eight kinds, three levels. Only in the last phases, by chance |
| Faults: trip | B | Bus B, antenna, drift. Same order each time |
| Faults: base | B | Leak, dust, moved dish, worn drive. By chance; the building's condition is not used |
| Walks outside | B | Oxygen is the only suit value. No carbon dioxide, battery or cooling |
| Rover | B | Driving, tracks and slopes work. No battery, so distance has no price |
| Base: building, cargo, repair | A | Ten buildings, own save, robots, cargo that lands |
| Base: power | **E** | No night. See finding 4 |
| Base: crew needs | **E** | One person's use for four people. See finding 5 |
| Base crew | B | Three people walk, talk and help with air. No shifts, no skills that matter |
| Geology and laboratory | A | Nine sites, three tests, clear labels for proven and invented |
| Processing plant | A | Four processes with energy and wear |
| Meridian Station | A | Docking, fuel transfer with mass kept, crates |
| Far side mission | A | Needs a chain of proven steps first |
| Shipyard for ITV-01 | B | Eight pieces, joined by hand or robot, seen in the game today. No interior, no departure |
| Mars Odyssey, 210 days | C | Path and texts exist. No code reads them |
| Mars entry, landing, base | D | Only research |
| Mission board and calendar | A | Clocks for Earth, Moon and Mars, coming events |
| Daily work plan | D | |
| Radio delay | B | Houston answers later by the real distance to the Moon. No Mars delay in use |
| Talking to Houston | B | Answers from real values in three languages. Speaking to it needs a recogniser that is not installed |
| Codex | B | 70 pages, 40 drawings; layout fixes of today are being tested |
| Languages | B | Career, missions, letters, captions and films are still English only |
| Saves | A | Five campaigns, three copies, damaged-file tests |
| Controller | B | Complete in simulated tests. Never tested by hand. Buttons cannot be changed |
| Sound | B | Seven machine sounds in the cockpit are placed in space. Base, station and suit are flat |
| User interface | A | Kept as it is |
| Frame rate, demo v22 | A | 59 to 88 FPS on average, 1 % low 50 to 80, 276 to 428 MB |

## 4. How the systems should act on each other
```
Sun and lunar day ──► base power ──► air, heat, laboratory, plant, robots
                          ▲                      │
  reactor, battery, load order                   ▼
soil ──► plant ──► oxygen, metal, parts ──► repairs ──► condition ──► fault risk
                          │                                 ▲
                          ▼                                 │
                    ITV-01, Mars            crew skill, tiredness, daily plan

ship: battery ──► buses ──► pump, fan, radar, computer
        ▲                        │
     load, overload         heat ──► electronics slower ──► alarm 1202, radar errors
crew ──► carbon dioxide ──► cartridge ──► clear thinking, time left
distance ──► radio delay ──► how much Houston can help
```
Working today: power to air and plant, soil to metal to shipyard, bus to pump, distance to Houston's answer. **Not working today:** Sun to power, condition to fault risk, crew to repair, heat to electronics, everything about carbon dioxide.

## 5. Faults
One set of rules for ship, base, rover and later ITV-01. Each fault has the same six steps: sign, finding the cause, decision, action, proof, result.

- **Cause before chance.** Risk grows from wear, heat, dust, load and missed service. The player can see each of these beforehand. Nothing fails without an earlier sign.
- **Three levels.** Easy names the cause and lists the steps. Normal shows the signs and the checklist. Hardcore shows the readings only.
- **Always a way out.** Each fault has a repair, a workaround or a safe retreat.

| Fault asked for | Today | Plan |
|---|---|---|
| Overload, battery wear, cooling failure, ignition | missing | batch 3 |
| Oxygen leak, pressure loss | base only | batches 2 and 3 |
| Thruster fault | code exists, never used by the fault plan | batch 2 |
| Navigation sensor, radio failure | present | batch 2 adds causes |
| Rover breakdown | missing | batch 4 |
| Weaker solar power | dust yes, night no | batch 1 |
| Production stop | through wear and power | batch 1 |

## 6. Roadmap
Cost: S under 300 lines, M up to 800, L more, with new art or scenes. All rules are plain calculations once or a few times per second, so the frame rate cost is expected near zero unless noted. That must be measured each time.

| # | Batch | Value for play | Cost | Needs | Risk |
|---|---|---|---|---|---|
| 1 | **Lunar night and real crew needs.** Solar power follows the Sun at the base. Small reactor as cargo, load order on OPS-01, four people counted | Very high: a rhythm of day and night, a reason to plan | M | calendar | Old saves could run out of air. They get a warning and supplies |
| 2 | **One fault system.** Six steps, wear, signs, three levels. First for base and thrusters | Very high | M | 1 | Too many faults are tiring: limit per flight and per week |
| 3 | **Ship air, heat and overload.** Carbon dioxide and cartridges, cooling, switching loads off | High | M | 2 | No new cockpit layout: existing switches and the computer only |
| 4 | **Suit and rover.** Battery, cooling, walk-back limit | High | S to M | 1, 2 | |
| 5 | **Daily plan on OPS-01.** Work, service, science, rest. Optional tasks can wait | High | M | 1 to 4 | Must not become a list of chores |
| 6 | **Mars Odyssey, first ten days** on the same plan, air and fault rules | High | L | 3, 5 | Interior must stay under the memory limit |
| 7 | **Free route planner.** One burn, its cost, its result | High | M | OPS-01 | |
| 8 | Remaining languages, changeable buttons | Needed for release | M | | |
| 9 | Command module interior | Medium | L | | Memory |
| 10 | ITV-01 departure, then Mars entry and landing | Very high, long | L | 6, 7 | Largest risk of the project |

**Not planned:** building from single blocks, gas per tile, a trading galaxy, weapons, fantasy materials. They do not fit the hardware, the time or the story.

## 7. Speed and structure
- Flight rules and pictures are already separate. The trip, re-entry, station, base and Mars path can be tested without the engine.
- 49 classes run every frame, 18 of them for the whole world. Base rules run in steps of game time. No measured problem today, but a list of what may sleep far away is still missing.
- About 50,000 lines in one module. Splitting it now would be risk without a gain for the player.
- New values go into the existing campaign record with safe defaults. No second save system.
- Xbox Series S has never been tested. There is no development kit.

## 8. Risks
| Risk | Answer |
|---|---|
| Too many systems, none deep | Batches 1 to 5 connect old systems before anything new |
| Realism becomes work | Easy level, optional tasks, robots take routine jobs |
| Old saves | Defaults, a test with an old save in each batch |
| Automatic tests hide poor feel | The owner must play. Questions for him are in each report |
| Memory limit 450 MB | New rooms measured before they stay |
| Invented technology looks real | Labels in the Codex: history, science, model, story |

## 9. Tests for each batch
1. Rules alone: self-test with fixed numbers, including the worst case.
2. Old save opens, nothing is lost.
3. In the game with keyboard and with simulated controller, pictures looked at.
4. Easy, Normal and Hardcore.
5. English, Danish, Turkish: no cut text.
6. Packaged game: errors in the log, frame rate against the version before. A loss over 5 percent or under 47 FPS stops the batch.
7. By hand, by the owner: DualSense, sound, and whether it is fun.

## 10. How the work goes on
One branch per batch, saved before each change, earlier demos stay. Merging to the main branch, pushing to GitHub and the website wait for the owner's word.
