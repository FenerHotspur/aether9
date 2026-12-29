# Realism register

The owner's rule of 23 December 2026: evidence, model, simplifications, limits, tests. Status: **sound** (agrees with a source inside its limits), **simplified** (right direction, rough), **wrong** (to be corrected), **story** (invented and labelled).

| System | Reference | Model | Simplifications and limits | Tests | Status |
|---|---|---|---|---|---|
| Landing flight | Apollo lander data | rigid body, 1.62 m/s2, thrust, fuel flow, slosh | constant gravity, one inertia value | self-test, automatic landings | sound below 15 km |
| Easy mode | - | real gravity since today, 15 % more fuel, attitude hold, automatic final descent | was half gravity until 23 December | landed safely in an automatic flight, 23 December | corrected |
| Easy Drive | Apollo guidance flew automatic landings in P65 and held attitude and descent rate in P66 | same point mass, 1.62 m/s2, 45 kN engine with a 10 % floor, tilt at most 20 degrees; the controller asks for a horizontal speed (at most 4.5 m/s) and a descent rate that falls with height | attitude rate asked for is 7 degrees/s instead of 2.5; sensors are perfect; the site is the flattest of the measured points | does not avoid single rocks | self-test with three simulated flights; school landed at 2.4 m/s, 24 December | new |
| Trip to the Moon and back | two-body field of Earth and Moon | RK4, burns, prediction | one plane, no Sun, Moon on a circle | self-test | sound for its plane |
| Course error on the way home | every real burn ends with a small error | 0.25 m/s left over from the burn, grows along the path until the correction | the size is an estimate; until 23 December a push of 3.2 m/s was called venting, which was wrong | path code run outside the engine: 0.2 m/s changes the entry angle by about one degree | corrected, flown on 23 December: entry angle -5.46, then -6.39 degrees |
| Trip faults | Apollo cabins had fans and gyros that needed care; the numbers are ours | a fan bearing with its own life (5 to 12 hours of flight) draws more and more current. The player can change to fan 2 before the breaker opens. Gyro drift turns the antenna away after 14 to 18 hours | the same flight number is the same craft; bearing life and drift rate are guesses; two faults per trip | self-test | simplified |
| Bus B help in Easy | - | the co-pilot closes the breaker after a minute | until 23 December the ground did it, which is impossible for a breaker in the cabin | tested in the game, 23 December | corrected |
| Lander faults | [About 13 % of the computer's time was stolen by the rendezvous radar on Apollo 11](https://www.nasa.gov/history/alsj/a11/a11Eyles.html) | one weak part per craft (two in Apollo level). Radar: heats up, gets noisy, cuts out, comes back when cool. Alarm 1202: load over 100 % for six seconds, only with the stolen time and an extra display open. Injector: worn by hard throttle. Pump: worn bearing trips bus B. Radar also loses the ground in a steep bank below 300 m | which part is weak is drawn; when it fails is not. Temperatures, loads other than the 13 %, and part lives are game values. Bus A no longer trips without a cause | self-test | simplified |
| Cabin air | [NASA limits: 3.8, 7.6 and 15 torr](https://ntrs.nasa.gov/api/citations/19760005585/downloads/19760005585.pdf); 0.84 kg oxygen and 1 kg carbon dioxide a day | mass balance for 6.7 m3 and two people | filter never fills up, no humidity | self-test | sound for a landing |
| Hull temperature | - | one number that moves toward a limit; a quarter of it reaches the radar antenna | a hot hull shortens the time until a weak radar cuts out; nothing else depends on it yet | self-test | simplified |
| Batteries | - | energy in, energy out | no voltage, no ageing, no cold | self-test | simplified |
| Base power | [14.5 days of night](https://www.nasa.gov/technology/power-propulsion/nasas-fission-surface-power-project-energizes-lunar-exploration/) | Sun height from date and place, arrays, battery, reactor, load order | flat horizon; the Sun stands in one compass direction in the picture | self-test | sound |
| Base reactor | [20 kW plan](https://www.nasa.gov/directorates/rtmd/nasa-seeks-partners-to-design-first-nuclear-reactor-for-the-moon/) | 12 kW and 20 kW units, about 150 kg for each kW | no such reactor has flown | self-test | story, on real plans |
| Greenhouse | light energy of 9 kW | feeds about 1.8 people | yield is an estimate, no crop failure | self-test | simplified |
| Oxygen from soil | published laboratory tests | about 30 to 45 kWh a kg | scale is a guess | self-test | simplified |
| Printed buildings | laboratory and field demonstrations | mass and time for each layer | speed and robots are invented | self-test | story, on real research |
| Suit | Apollo, about seven hours; an emergency oxygen flow also cooled the astronaut | 25 minutes of oxygen, cooling water and battery. Running uses water fastest. Without cooling the emergency flow uses oxygen 2.5 times as fast. A warning comes when the way back on foot takes more oxygen than is left | time is shortened for play; the rates are game values | automatic walks | simplified, the shortened time must be said in the game |
| Rover battery | Apollo rover: 92 km design range | 9 km, uphill costs up to four times more, slow below 10 %, charges at the lander or base | range shortened with the suit time; the Apollo rover could not be charged | to be tested in the game | simplified |
| Wear and faults at the base | - | life of a part, condition, cold, dust, landings | part lives are guesses | self-test | simplified |
| Technology program | published mission records, `TECHNOLOGY.md` | 39 technologies with order, teams, prototypes and one stated fault each | times, costs and percentages are game values; lunar construction comes decades early | self-test | story, on real history |
| Mars lander cabin | owner's MarsCockpit library (specification and four pictures) | every gauge, tube and lamp reads the landing simulation: height, speeds, thrust, propellant, wind, attitude, slope. Outside temperature falls 2.5 K for each km from -28 C, pressure follows from density | the cabin is a design, no such ship exists. One propellant value stands for both tanks. Overhead switches, breakers and side panels are fixed and marked as not used in landing. Cabin pressure is not simulated and has no gauge | to be tested in the game | story, on real instrument types |
| Mars abort | Apollo could stop a landing and climb away | full thrust, upright first; the run ends 120 m up | the ship does not carry enough propellant to reach orbit from here, so this is a training stop, not a rescue | self-test | simplified |
| Crew health, radiation | `HEALTH_AND_RADIATION.md` | see there | see there | self-test | simplified |
| ITV-01 | NASA and ORNL studies, `ITV01_RESEARCH.md` | masses, two engines, numerical path | a concept; nothing like it was built | self-test | story, on real studies |
| Water recovery | [98 % on the station](https://www.nasa.gov/wp-content/uploads/2025/08/g-657270-59-hp-environmental-control-and-life-support-system-eclss.pdf) | small steady loss | equipment is not shown | - | simplified |
| Exercise room | [Station practice, about two hours a day](https://www.nasa.gov/missions/station/iss-research/astronaut-exercise): piston resistance machine, treadmill with harness, bicycle; Tanaka 2001 for highest pulse | pulse follows effort; minutes count only with good load, rhythm or pulse; result feeds `A9Health::Live` | the clock in the room runs 20 times faster; strength (130 kg) and step rates are round figures; the same machines are used in one-sixth gravity | self-test | simplified |
| Light in the cockpit | path tracing of the game's own cockpit model, 105,000 triangles, five bounces | the response of 4,536 points to 144 light directions is computed beforehand; the game mixes it for the present Sun and for the ground below | surface reflectances are estimates; one light colour; the ground below is a flat disc with reflectance 0.12; the map's fill lights stay at 40 percent and are not physical | being tested | simplified |
| Zero-g indicators | crews hang a small toy to see when weight is gone | string and body follow thrust, turning (Euler, centrifugal, Coriolis) and gravity after landing | air drag and the weak ventilation draught are guesses | pendulum period on the Moon in the self-test (not yet run) | sound |
| Earth from the station | NASA Worldview, Suomi NPP VIIRS true colour, 20 March 2021, and Black Marble | real picture under the orbit, light and clouds shaded in the material | one still day; one straight strip; a seam near the date line | seen in the game, 24 December | simplified |

Every row marked wrong or decorative is work, not a feature.

### Mission tablet and soil at the Moon base (2026-12-24)
| System | Reference | Model | Simplification | Tests |
|---|---|---|---|---|
| Mission tablet | The Apollo DSKY used a green electroluminescent panel. The flat plasma panel was invented in 1964 at the University of Illinois (Bitzer, Slottow, Willson). | A hand-held box with a one-colour dotted panel. The SHIP page reads the same component as the cockpit gauges. | A panel of this size with free text did not exist in 1969: alternate history. Real crews carried a paper flight plan. | See DURUM.md |
| Soil banks and spoil hills | Regolith cover is a studied protection against radiation and small meteoroids. | Slope 33 degrees, inside the range measured on lunar soil. The bank starts at the printed wall and meets the measured ground. | No settling, no slides, no change over time. Shielding value is not calculated from the bank. | See DURUM.md |

### Owner's object packs in play (2026-12-24)
| System | Reference | Model | Simplification | Tests |
|---|---|---|---|---|
| Dust on the visor | Apollo crews reported that lunar dust clings to everything and scratches visors when wiped. | Dust collects from steps, jumps, digging and the rover, lower edge first. Wiping clears the path of the glove and adds fine scratches that stay. A brush in the airlock removes dust, not scratches. | Amounts are game values. Charge on the grains is not simulated. | See DURUM.md |
| Leaking door seal | Gas that leaves into vacuum expands and its moisture freezes. | Straight jet of ice grains from the seal while pressure lasts. No curling mist: there is no air to curl it. | Jet size is drawn, not calculated from the leak rate. | See DURUM.md |
| Fuse repair | A sound fuse reads near zero ohms, a blown fuse reads infinite. | Needle with spring and damping. Three fuses, one blown. Replacing a sound one wastes a spare part. | One spare part of the base store counts as one fuse. The circuit is not drawn. | See DURUM.md |
| Gauge board | - | Needles read the base simulation: pressure, temperature, battery, oxygen, water, dose rate. | During a solar storm the dose needle shows the mean of the event, not the changing rate. | See DURUM.md |
| No smoking sign | Fire spreads more easily when the oxygen share is high. | Sign only. | - | - |

### Crew life aboard ITV-01 (2026-12-24)
| System | Reference | Model | Simplification | Tests |
|---|---|---|---|---|
| Moving without weight | Crews on stations glide head first, push off with the hands and hold on with feet and rails. Skylab measured the relaxed posture without weight. | Nobody walks in the ship. Short ways upright, long ways head first, about 0.5 m/s. Hands reach for real panels by two-bone solving. | Push-off forces on the ship are not simulated. | See DURUM.md |
| Day and watch | Stations plan the day by one clock, with one person able to answer alarms. | Work, three meals, own time and sleep. One person has the night watch; it changes every seven days. | The ship day runs in 32 minutes of play. Pairs of real crews often sleep at the same time. | See DURUM.md |
| Fire drill | Cut the power, fight the fire with CO2, watch the crew's air. | Engineer to the rack, pilot to the seat, doctor to the first aid. They leave the work to the player first and act alone late. | Smoke does not harm lungs in the model yet. | See DURUM.md |
| Fan bearing fault | A stuck motor draws more current and heats up. | Stages: smoke, flame, dead. Power off first, or the flame returns. | Bearing life (620 h) is a game value. | See DURUM.md |
| Hatch 03 | - | The hatch mesh does not open. Crew change rooms only while neither place is in view. | A picture trick, written here so nobody calls it simulation. | - |

## Crew indoors at the Moon base (A9BaseLife.cpp, 24 December 2026)
- **Reference:** Apollo suits were put on and taken off in the cabin; every planned base puts an airlock between vacuum and rooms. Lunar gravity 1.62 m/s2. Sleep of about eight hours and three meals, as on stations.
- **Model:** three people, one always on the opposite shift. A person walks to the hatch, the outer hatch closes, pressure rises, the inner hatch opens. Only one hatch can be open. Nobody works outside during a solar proton event. The engineer stays out while a building is broken and a spare part exists.
- **Walking:** a foot that carries weight does not move; the other foot steps to the place where the body will be. Speed 0.65 m/s. The legs are solved to the feet.
- **Simplifications:** the suit change takes a few seconds and is not shown; pressure change takes 4 seconds instead of minutes; no pre-breathing. The base breathes 34.5 kPa oxygen-rich air, so pre-breathing would be short.
- **Unknown:** the natural indoor gait at one sixth gravity over months. Nobody has done it. The slow short step is a guess.
- **Tests:** self-test (shifts, sleep 8 h, at most two asleep, two beds), scenario `ev1`.


## Side rooms of ITV-01: RING HUB 01, observation room, greenhouse (24 December 2026)
- **Reference:** the station Cupola has seven windows of thick layered glass and outside shutters; Veggie and other plant units on stations grow leaf vegetables under lamps. A closed plant system that makes all the air for a crew does not fly yet.
- **Model:** a round hub behind the crew quarters with four hatches: quarters, exercise room, observation room (port), greenhouse (starboard). The observation desk repeats the ship status of the flight deck. Crew members work at the desk, look out, tend the beds.
- **Simplifications:** hatches do not open; the picture fades, as at Hatch 03. The Moon, Earth and Sun outside are the same as at the other windows. Plants do not grow and do not change the air numbers.
- **Not done, stated openly:** the mass of these rooms (several tonnes each) is not in the ship's mass table yet. Outside shutters against small meteoroids and heat are not built. Large windows shield less than tanks, so nobody should stay here in a solar storm; the game does not enforce this yet. The rooms are not visible from outside yet.
- **Tests:** scenario `yo1`.

## Planetary drones and the Mars ground (24 December 2026)
- **Reference:** NASA Ingenuity (1.8 kg, 1.21 m rotors, about 350 W in flight, up to 10 m/s, 24 m high, 72 flights); the Intuitive Machines Micro Nova hopper for flight on thrusters over the Moon (35 kg). Mars: 610 Pa, CO2, 3.72 m/s2, 590 W/m2. Moon: vacuum, 1.62 m/s2.
- **Model, Moon:** thrust along the body only, no drag, gas use by the rocket equation (specific impulse 220 s, assumed), tilt limits the sideways push, so braking takes long. About 6 minutes of hover.
- **Model, Mars:** air density from pressure and temperature, momentum theory for rotor power with one loss factor (0.25) fitted to Ingenuity, thrust ceiling falls with density, wind with gusts that grows with height, cold batteries hold less. About 7 minutes of hover.
- **Radio:** free-space loss (6 dB for each doubling of distance) and 22 dB when terrain hides the drone. When the link is lost the drone returns by itself. Local control and the light time to Earth are shown apart. The Earth-Mars delay uses the mean distance, not yet the date.
- **Cameras:** the thermal picture is an estimate from the Sun's angle and shadow (radiation balance), not a measured heat map: warm machines do not glow in it yet. Night vision amplifies the finished picture. The mineral camera sorts surface colour into three classes; colour alone does not prove a mineral.
- **Place:** the Mars plain is invented. It is not a measured height map. Dust devils move at 4 to 10 m/s and carry no lightning.
- **Not done:** six of the eight drones, wing flight, picture in picture, focus and aperture controls, racks, charging, maintenance bench, crew talk, dust raised by thrusters, map drawing.
- **Tests:** self-test "drone", scenarios `dr1` (Mars), `dr2` (Moon).

## Science laboratory (SCI-02, ITV-01) - 24 December 2026

| Station | Model | Source of the numbers | Simplification |
|---|---|---|---|
| Biology | plate count of recycled water, 48 h incubation, limit 50 colonies per millilitre | station potable water limit for heterotrophic bacteria | the count follows the wear of HAB-01 linearly; not measured data |
| Chemistry | FeTiO3 + H2 -> Fe + TiO2 + H2O; one oxygen atom per ilmenite: 10.55 % of its mass | atomic masses; TiO2 share from the Apollo 15 analyses in `LUNAR_INDUSTRY.md` | upper limit: all TiO2 is taken as ilmenite and all of it reacts |
| Physics | free fall in an evacuated bell jar, t = sqrt(2h/g), g = 1.625 m/s2 | Apollo 15 hammer and feather experiment | none |
| Botany | red lettuce, 28 days, 8 litres of water, half a day of food | duration of the station lettuce experiments | yield is a game value |
| Robotics | drone repair, 3 h | none | game value |
| Telescope | Earth seen under 3.2 degrees; Earth itself is about 2 degrees wide from the Moon | geometry | when Earth stands lower than 36 degrees the light comes over a roof mirror (coelostat); the mirror has no model of its own yet |
| Micro-gravity rack (ship) | Rayleigh oscillation of a free drop, second mode: f = sqrt(8 s / (d R^3)) / 2 pi = 3.8 Hz for 1 cm water | classical result; same method is used for surface tension in free fall | the drop is not shown |

## Mars powered descent, MHLV
**Reference.** Mars gravity 3.71-3.73 m/s2 and surface density near 0.015-0.020 kg/m3 (NASA Mars fact sheet). Two-point guidance with acceleration linear in time is the simple form of the Apollo descent equation. The vehicle itself is fictional; its shape comes from the owner's drawings and pictures.
**Model.** Point mass with an attitude: thrust along the hull axis, at most 400 kN, throttle 16-100 %, specific impulse 360 s (methane/oxygen class), 26 t dry and 8 t of propellant at the start. Hull turns at most 12 degrees a second. Drag with an exponential atmosphere. Starts at 2.4 km, 4.2 km from the pad, about 215 m/s. Touchdown is judged by descent rate, drift, lean and ground slope under the four feet.
**Simplifications.** No rotational inertia, no slosh, no engine failure, no ground effect. The ship moves its mass without change of its centre. Wind is a slow gust. Dust is a picture effect: sheets thrown outward from about 60 m down; the height at which a real 30 t lander raises dust on Mars is not known.
**Limits.** Entry, heat shield and braking before this stage are not simulated, and the game says so. The pack's landing profile uses parachutes; for a crewed lander of tens of tonnes parachutes are not enough on Mars and published studies use supersonic retropropulsion, so its numbers are not used. Its order also puts leg deployment (50 m) after the dust phase (20 m).
**Tests.** `A9MarsLanding::SelfTest`: twelve approaches from twelve headings, eight of them with the mark moved in flight. In a container build of the same source: worst miss 0.2 m, touchdown 0.83 m/s, least fuel left 1,355 kg, most load 1.30 g; a ship short of fuel falls at 64 m/s and is lost.
**Help levels.** Physics is the same everywhere. The autopilot lands on the mark; the manual setting holds the descent rate on Easy, and leaves the throttle to the player otherwise.

## Mars robot site (24 December 2026)
- **Reference:** surface pressure near 6 mbar, gravity 3.7 m/s2, dust optical depth about 0.5 in clear weather; regional storms reach 2 to 5 and the 2018 global storm about 10. Hydrated minerals and shallow ice are measured from orbit; the water share of a given soil is not known before it is dug.
- **Model:** a 40 kW reactor and a 12 kW array feed a battery. An excavator digs 0.9 t an hour, a hauler carries 1.5 t, a plant heats 0.25 t an hour at 25 kW and keeps 2 % of the mass as water. Machines lose charge, wear, break and wait for the service rover; parts come from Earth after 210 days. Soil is counted: dug = pit + hopper + done + on the way.
- **Dust front:** 8 km high, moves at 10 m/s. It comes over the horizon at about 230 km (planet radius 3,390 km), so it is seen about six hours before it arrives. Its height on the sky is geometry, not a timer. After it arrives the optical depth rises in 18 hours and falls slowly.
- **Simplifications:** the storm calendar is fixed by a formula, not by season; rates, charge and part life are game values; nobody has mined Mars yet. The front has the same shape each time (picture by the owner), only its height, heading and light change.
- **Limits:** the plain is invented. The machines on the plain take their work from the record, but their road is a straight line.
- **Tests:** self-test "Mars robot sahasi" (400 days alone, soil balance, shelter in storms, fronts seen 4 to 9 hours ahead), scenarios `ot2`, `hv1`.

## Autonomous base (24 December 2026)
- **Reference:** crews in space work in planned shifts of about eight and a half hours of sleep and keep one person awake; station work is planned on the ground and can be changed by the crew.
- **Model:** each half hour the base lists what is needed from its own state (faults, wear, cargo, crates, research), ranks it by the player's goal and gives it to a person or a machine that can do it. A task ends through the same rules as the player's own work and uses the same parts, oxygen and money.
- **The player's hand:** on, off, emergency stop, goal, four limits, do first, cancel for a day, stop one worker.
- **Simplifications:** work times are game values; moods and quarrels do not slow the work; planning is a ranking, not an optimiser.
- **Limits:** the first cargo landing waits for the player, because the place is not known yet. Machines on the Moon other than the digger, the carrier robots and the drone have no tasks yet.
- **Tests:** self-test "otonom" (ten buildings without a command, then 200 days alone, off and stop, limits, cancel).

## Lunar excavator, ISRU-1 look (24 December 2026)
- **Reference:** NASA RASSOR: counter-rotating bucket drums, so the digging force of one side holds the other and a light machine can dig in one sixth gravity.
- **Model:** the machine keeps the old digger's rules (route, load, charge). Drums turn only while it digs. Grains fall on parabolas at 1.62 m/s2 without air, on Mars at 3.72 m/s2 with a small drag.
- **Limits:** the soil surface is not cut; the pit is a decal and a mound. Grain count is a picture choice, the tonnes come from the record.

## Library in HAB-01 (24 December 2026)
- **Reference:** paper books have flown; mass is the reason why there are few. The bookcase follows the owner's picture: books in clear boxes so that they stay in place when the base shakes.
- **Model:** 19 books whose authors and translators died at least 70 years ago. Texts from Project Gutenberg with its name and licence text removed, as its terms ask for changed copies; publisher pages and the forewords of others are cut from two books. The place in each book is kept in the save.
- **Not on the shelf:** The Art of War in the translation of Lionel Giles (he died in 1958), although it is in the owner's list.
- **Limits:** English only. The bindings are pictures of old leather bindings, not of the first editions.
- **Tests:** self-test "kitaplik", scenario `kt1`.

## Mars ascent vehicle (24 December 2026)
**Reference.** [Polsgrove and others 2017, NASA](https://ntrs.nasa.gov/api/citations/20170003391/downloads/20170003391.pdf): 42.9 t at liftoff, cabin 4.2 t, 25.0 t oxygen, 7.9 t methane, 300 and 100 kN, two stages, delivered before the crew.
**Model.** Flight in a vertical plane with real Mars gravity, thin air, rotation (239 m/s to the east) and falling mass. Result of the simulation: engine off after 463 s at 73 km, coast to 250 km, then one more burn to the one-sol orbit of ITV-01 with 1.7 t of propellant left. With 70 % of the oxygen it does not reach the ship.
**Chosen here, not in the source.** The split of dry mass and propellant between the stages, specific impulse 360 s, frontal area 16 m2, pitch programme, 12 kWh for each kg of oxygen (the theoretical minimum is about 4.9), 25 kW plant, 500 days of filling.
**Limits.** No steering errors, no engine failure, no rendezvous yet. There is no model and no playable flight yet.
**Tests.** `A9Ascent::SelfTest`.

## Production floor (24 December 2026)
**Reference.** Owner's asset pack (`Kaynak_Varliklar/Paket/Belge`): recipes, machines and crops.
**Limits.** Game values, not measurements: growth in 36 to 480 hours (real lettuce needs about 30 days, potatoes 90 to 120), one plant bed uses a tenth of its water because the dryer returns the rest, 1.8 kg of food for one person and day. The oxygen recipe uses 3.5 kWh for each kg of water; splitting water needs at least about 4.4 kWh, so this number of the pack is too low and is marked for the owner's decision.
**Tests.** `A9Prod::SelfTest`.

## Launch: body, eyes and consciousness (24 December 2026)
**Reference.** Saturn V flight: strongest buffeting between the speed of sound and maximum dynamic pressure; fore and aft oscillation near 5 Hz late in the first stage (Apollo 6). Launch heart rates of the Apollo 11 crew 88 to 110 beats per minute (NASA). Lift of the Mobile Launcher 600 feet a minute, 3.05 m/s. Written from general knowledge of these flights, sources still to be linked.
**Model.** Shaking is driven by the flight simulation: thrust, dynamic pressure, Mach number, propellant left, G. The head is a spring pushed back by G, so engine cut-off throws it forward. Blurred sight follows the shaking. On the pad the sound arrives after the light, distance divided by 343 m/s. Ice falls with 9.81 m/s2.
**Consciousness.** A normal launch never causes a blackout: the crew lies on its back and about 4 G is tolerated. Blackout only when more than 9 G is held, or when the rocket breaks up.
**Chosen, not measured.** Size of the shaking, 9 G limit and the time at higher G, lamp dips (at most three a second, for people sensitive to flashes), start of the ice, strength of vapour.
**Limits.** The dawn is fixed: every launch starts before sunrise. Vapour are cards, not a fluid simulation. The Prandtl-Glauert cone always appears below 12 km; in reality it needs humid air.
**Tests.** Not run yet in a package.

## Launch weather: rain, snow, lightning (24 December 2026)
**Reference.** Apollo 12 lifted off in rain on 14 November 1969 and was struck by lightning 36.5 s and 52 s after lift-off; the fuel cells dropped off the buses and were put back on line by the crew. Written from general knowledge, sources still to be linked.
**Model.** Each launch has rain or snow. Lightning needs a charged cloud (rain only, about one launch in three). Cause: rocket and exhaust are a long conductor. Sign: flash, thunder in the hull, bus B falls. Solution: the bus comes back after about 3 s.
**Chosen, not measured.** Snow at the launch site is alternate history: in Florida it is extremely rare. Chance of lightning and time without the bus.
**Limits.** No wind load, no icing of the vehicle, launch weather rules are not modelled.
**Tests.** Seen in the editor on 24 December: strike at 1892 m, bus back after 3.1 s. Not run yet in a package.

## Rocket flame (24 December 2026)
**Model.** Emission and absorption along the view ray through an analytic plume. Kerosene: narrow and bright at sea level, dull band behind the nozzle, widens as air thins. Hydrogen in vacuum: faint and wide; real plumes are fainter still.
**Limits.** Shape, colour and turbulence are drawn from noise, not a flow solution. The five engines are one plume.

## Living Earth (24 December 2026)
**Model.** Cloud cover drifts between the approved clear view and heavy cloud in about five hours. Cloud map from the owner's Earth pack, seam repaired.
**Limits.** Faster than real weather; clouds do not follow the seasons or the winds.

## Cape Halcyon, Launch Complex 9 (25 December 2026)
**Status.** Fictional place, named by ADA at the owner's request. It must never be presented as a real site. No agency emblem and no flag is used.
**Reference.** The owner's look pictures (AI-generated, 25 December) and general features of 1960s launch sites. Written from general knowledge, sources still to be linked.
**Model.** Real scale in metres. Seven propellant and power arms turn 78 degrees in 1.8 s, finished 0.1 s before the holding clamps let go. Crew arm turns from 13 s to 7 s before lift-off, unchanged.
**Chosen, not measured.** Number and height of the arms, size and distance of the tanks (oxygen and hydrogen about 690 m apart), fence at 440 m.
**Limits.** All arms move together; on real rockets several of them move after first motion. Pumps, tanks and the substation are scenery: no fuelling simulation. The mission control console of the pack is not built.
**Tests.** See MILESTONES for the date it was seen in the game.

## Weather library (owner's pictures, 25 December 2026)
| Subject | Reference | Model | Simplified or chosen | State |
|---|---|---|---|---|
| Blue sunset on Mars | Fine dust scatters blue light forward (Pathfinder, Spirit, Curiosity pictures) | Sky formula fitted with least squares to the owner's picture A9-M-ATM-001 | The picture is a generated reference, not a measurement | Written |
| Time of day on Mars | One turn in 24.66 h | Each drone flight falls on the next local hour of a fixed sequence, 7.0 to 18.3 | Highest sun 45 degrees is a chosen season and latitude | Written |
| Morning frost on Mars | Thin water frost seen by Viking 2 and Phoenix | Sits on surfaces that face up, gone when the sun has climbed | Thickness and patches are chosen | Written |
| Small meteoroid near the player | Bodies of a centimetre at 10 to 70 km/s give a flash far below a second and a cone of soil without smoke | 70 ms flash, 45 to 58 degree cone, every clod flies its own parabola at 1.62 m/s2, never closer than about 12 m | **Far more frequent than in reality**; grains thrown from a distant impact are slow and do not flash | Written |
| Solar wind | The Moon has no global magnetic field: the wind hits the surface and is absorbed, an empty wake stays behind (ARTEMIS, Kaguya, Chandrayaan-1) | Not built. The owner's picture shows the wind bending round the Moon, which is not what happens there | Will be an instrument view, not weather | Open |
| Air burst of a 35 m piece | Collins, Melosh, Marcus 2005; checked with Chelyabinsk 2013 (model 31 km, 511 kt; observed about 30 km, 500 kt) | Path, height of break-up, energy, light, delay of the sound and wind behind the wave from `A9Defense` | Pressure on the ground is a rough far-field rule without reflection; brightness is chosen for the screen | Written, not compiled |
| Asteroid deflection | DART 2022 (model 3.0 mm/s, measured about 2.7) | Push with beta, drift of three times push times time, keyhole share | Real orbits need full integration | Rules only |
| Probe near the Sun | Parker Solar Probe: 9.86 solar radii, 7 limb sensors | Speed, sunlight, shield temperature, shadow geometry, wheel filling from `A9Helios` | Mass, inertia and pressure offset of our probe are own estimates | Rules only |

## Four missions and the locker (25 December 2026)
| Subject | Reference | Model | Chosen or simplified | Tests |
|---|---|---|---|---|
| SHADOWLINE-14, cold and power | Heat radiation (Stefan-Boltzmann), LRO Diviner temperatures of shadowed craters | Two heat stores: insulated body, bare wheel motors. Grease thickens below 220 K. Ground 200 K in the Sun, 90 K in shadow, 40 K in the pit | Rover mass, areas and motor power are assumptions. One minute of play is one base hour | Self-test; route simulated outside the engine: 4,534 Wh left at the probe on a good route |
| SHADOWLINE-14, radio | Straight-line propagation | Ray between antenna tops over the real terrain mesh | No diffraction, no fading with distance | Link lost and restored in the game, 25 December |
| SHADOWLINE-14, light | Sun 1.5 degrees high near the pole | Sunlight and light from the lit rim computed beforehand per vertex | Fictional crater. Lamp 42,000 candela is chosen. Eye adaptation is faster than in reality | Seen in the game |
| CASCADE-09, escape | Clohessy-Wiltshire equations | Shift of the orbit from burn time to crossing | A chance above 30 % always hits. Real chance would be a draw; here the same decision must give the same result | Self-test and game |
| CASCADE-09, debris | Relative speed near 7.8 km/s | Lines of light for 0.12 s, no sound | Density of the cloud is chosen. Brightness is chosen | Seen from the window |
| CASCADE-09, attitude | Radiation can restart a computer | Before the horizon check every burn goes 71 degrees sideways | The angle is chosen | Self-test |
| HELIOS-9 | Parker Solar Probe | Kepler orbit, sunlight pressure, wheel filling, shadow of the shield, second by second for 40 h | Mass, inertia, data rates and the 30 minutes a part survives in light are own estimates | All combinations of orders run outside the engine |
| Comet Nivis | Rosetta and Philae, 2014 | Gravity of a sphere of 530 kg/m3, bounce from measured speed | Share of speed lost in dust, crust and ice; energy per instrument. The comet does not turn, jets do not push | Self-test and game |
| Suit locker | Look of 1960s suits | Spare helmet replaces a cracked visor, back after 24 base hours | How the spare arrives is not shown | Seen in the game and in package v35 |
| Cooling garment | Apollo A7L: water in thin tubes carries body heat to the sublimator; work on the surface 229 to 352 W (780 to 1,200 Btu/h, NASA TN D-7883; 270 W is used for walking), backpack 469 W on average and 585 W at peak (1,600 and 2,000 Btu/h, Apollo News Reference) | `FA9Garment`: heat made, heat carried, heat stored in a 70 kg body. A pinched tube carries less, so the water gauge falls more slowly while you get hot. Sign: loud fast breathing in the helmet. Solution outside: slow down. Solution at home: straighten the tube by hand | How much a fall (32 %) or an hour in the rover seat (5 %) pinches is chosen, no measurement exists. Body has one temperature. Time runs at the same speed-up as the other suit supplies. | Rule test passes (editor, 206 of 206). Garment and tube seen in the editor game; the heat itself was not played |
| A9-NEO-442, looking | How impact chances of real asteroids rise and fall; 25 degree limit near the Sun | Error falls with the square root of observing time. Chance = share of a bell curve inside the gap | Ranges and hours per order are chosen. One dimension only | Self-test |
| A9-NEO-442, weighing | Hayabusa2 and OSIRIS-REx stayed beside their targets | At 1 km the pull is larger than the push of sunlight, at 10 km smaller | Error after 14 days: 6 %, chosen | Self-test |
| A9-NEO-442, blow | DART, 2022 | Momentum with recoil factor, drift = 3 x push x time | Three fictional rocks. Second gap is chosen. Aim at the bright side loses 12 % | Self-test and game |

## Base bicycle (2026-12-25)
- Reference: Meijaard, Papadopoulos, Ruina, Schwab, "Linearized dynamics equations for the balance and steer of a bicycle", Proc. R. Soc. A 463 (2007); Martin et al., "Validation of a mathematical model for road cycling power", J. Appl. Biomech. 14 (1998).
- Model: point-mass lean dynamics with steer angle and steer rate; a rider who steers into the fall (lag 75 ms, limited hand speed); power balance of air, rolling and slope; wheels follow the height of the road surface; tyre, saddle and arms as springs. 240 steps a second.
- Simplifications: no tyre slip angle, no gyroscopic terms, no fall (the rider puts a foot down). Rolling and grip values per surface, CdA 0.62 m2, rider power 125 W (330 W sprint) and roughness heights are our estimates, not measurements.
- Tests: Tools/a9_bisiklet_test.cpp (13 checks), self-test entry "bisiklet".

## Forest road and Ulumay Lagoon (2026-12-25)
- Reference: the name follows old maps, where the lagoon now called Banana River appears as Ulumay Lagoon. The plants are common in Brevard County: slash pine, live oak with Spanish moss, cabbage palm, saw palmetto, sea grape; roadside flowers: Coreopsis, Gaillardia, Phlox drummondii, Lupinus.
- Model: 3.0 km paved, about 1 km of sand road, then the shore. The road is a curve table; tiles of 24 m follow it.
- Simplifications: the length and shape of the road are fictional. Lupines bloom in spring and the other flowers mostly from spring to autumn, so all of them together is an artistic choice by the owner. Light spots under the trees are noise, not computed shadows. Dust is a set of growing sprites, its amount is an estimate.
- Tests: seen in the editor on 2026-12-25 (first version with old asphalt). The new road, flowers and dust are not seen in the game yet.

## Silo-4 tools (2026-12-25)
- Reference: painted outlines and counting tools back are long-standing practice against foreign objects left in a vehicle. The torch is a generic angle-head flashlight.
- Model: masses from 0.18 to 0.72 kg, gravity 9.81 m/s2, sound by material.
- Simplifications: masses, torch brightness (15,000 cd) and the count lamp are estimates. A tool that falls into the pit comes back to its place, so the count can always be finished.
- Tests: not seen in the game yet.

## Soyuz 11, alternate history (2026-12-26)
- Reference: NASA Office of Safety and Mission Assurance, "Descent Into the Void"; Sven Grahn, "The Soyuz-11 disaster"; russianspaceweb.com.
- Model: choked flow out of a 4.0 m3 cabin. Only a 35 mm opening empties it in about the recorded time (computed 121 s, recorded 112 s); 10 mm does not. Limit for the crew 55 kPa.
- Simplifications: the height curve between separation and landing is approximate. Burn length differs between sources; 187 s is used. The cabin layout is approximate.
- Alternate history: the changes the player chooses were made after 1971. All three men live in every difficulty. The recorded loss is told on its own page and never shown.
- Tests: self-test "tarihi ucuslar" passed on 26 December (editor). Trial seen in the editor.

## Soyuz 1, alternate history (2026-12-26)
- Reference: The Space Review 3226 and 3229; russianspaceweb.com "Soyuz-1 investigation".
- Model: capsule 2,800 kg from 9.5 km, small parachute 17 s to about 40 m/s, main parachute 1,000 m2, reserve 570 m2. Under the small parachute alone it lands at 25 m/s (sources give 26 to 30, one gives 40) and 11.6 minutes early (source: more than 10).
- Assumptions: contact area and friction in the container are not published. They were chosen to give the recorded result and are marked as assumptions in the code.
- Simplifications: turning the ship is one axis only; the capsule has no wind and does not swing.
- Alternate history: Vladimir Komarov lives in every difficulty. If the player is late, the reserve is freed automatically.
- Tests: numbers checked outside the game; self-test written, not run yet.

## Base vehicles, passing car and media (2026-12-26)
- Vehicle sound: computed, no recordings. Engine loops follow the crank speed; tyre, brake, gear and body sounds follow speed, load and surface.
- Passing car: classical Doppler shift for a moving source, f'/f = c / (c - v), c = 343 m/s. At 6.7 m/s this is 1.0199 closing and 0.9808 leaving. Level falls with 1/distance from 3.5 m; walls and the cab are a simple low-pass filter, not a room model.
- Limits: no wind effect on sound, no ground reflection. The car keeps to one loop of roads and gives way.
- Radio: two archive recordings with a known source (Kennedy, 22 October 1962; Apollo 8, 24 December 1968). The Sputnik sound is labelled reconstruction because its origin could not be verified. All other programmes are written and synthetic, and are labelled reconstruction. Sources: Kaynak_Varliklar/Paketler_2612/medya/ARSIV_KAYNAKLAR.txt.
- Television: five film strips made from this project's own films (AI-generated pictures). Each carries the words "FILM - RECONSTRUCTION". None is historical footage.
- Plaques: Sputnik 1 (83.6 kg, 96 min), Vostok 1 (108 min), Vostok 6 (48 orbits), Voskhod 2 (walk about 12 min), Apollo 8 (first crew in lunar orbit, 24 December 1968). Common published figures; the sixth plaque is fictional.
- Tests: self-test "geçen araba: Doppler" and "arac: hepsi park yerinden kalkabilir" passed on 26 December (editor). Car heard only through its log values, not by ear.


## Records office, tape recorder and street lamps (2026-12-26)
- Tape recorder: 7 1/2 inches per second (0.1905 m/s). Each reel turns at tape speed divided by the radius of its own tape pack, and the pack radius follows the length of tape on it (thickness 38 micrometres). The level needles read the real envelope of the sound that plays (300 ms rise, as a VU meter); 71 of 100 is 0 VU.
- Simplifications: both channels carry the same mono recording; winding speed is fixed at 14 times; changing a tape is one short pause, there is no threading by hand.
- Tapes: Kennedy (22 October 1962) and Apollo 8 (24 December 1968) are archive recordings, only cut. Sputnik is labelled reconstruction. Joan Hale is an invented person with a synthetic voice. The tape "Nine" is empty on purpose.
- Street lamps: mercury vapour colour (bluish white). Light strengths of lamps and headlights are set for the fixed daylight exposure of the base, so their numbers in candela are not real lamp values. Real headlights of the period gave roughly 10 to 40 thousand candela.
- Tests: see QA log of the day; not measured in a packaged build yet.

## Motorcycle (2026-12-26)
- Reference: standard single-track vehicle dynamics (normal load transfer, friction circle, chain and gear ratios). Model: `Source/Aether9/Public/Expedition/A9MotoSim.h`, 960 steps per second. The machine is invented and unbranded; its numbers are typical of a heavy 1950s-60s V-twin, not of a real model.
- Model: 412 kg with rider, wheelbase 1.63 m, telescopic fork 150 mm, twin rear shocks 105 mm, drum brakes front and rear, four gears, clutch, kick start, engine braking, separate tyre grip for asphalt, concrete, gravel, sand and grass, dry and wet, potholes as real height of the ground.
- Simplifications: the balance is a rider model (steering and body), not a full Whipple solution; one tyre curve per ground; no tyre temperature; friction values are estimates from the usual published ranges, not measurements of these surfaces.
- Difficulty: the forces are the same. Help is the skill of the rider: easier levels ease the throttle in wheelspin, ease a locked brake and ease the front brake while leaning.
- Tests: `Tools/a9_moto_test.cpp` (computed: 0-100 km/h 9.1 s, top 144 km/h, 80-0 km/h 36 m on dry asphalt, 38 m wet). In game (editor, 26 December): riding, leaning 22 degrees, hard braking, fall and lift. Not yet in game: wet road, potholes, packaged build.

## Living sky (2026-12-26)
- Reference: classical retarded sound (a listener hears where the source was, not where it is), c = 343 m/s; typical published flight speeds for jets, airliners and ship helicopters of the 1960s.
- Model: every aircraft and rocket has a position by time. Its sound is played from the place it had when the sound left it, so a distant launch is seen about half a minute before it is heard. Pitch follows the change of the delay (Doppler). The rocket climbs on a precomputed path and its trail widens with age; the flame grows as the air thins.
- Simplifications: no wind or temperature layers in the sound, no reflection from the ground, Doppler shift limited to plus or minus 75 percent, aircraft fly fixed paths without flight dynamics. Nobody can board them.
- History: a 1969 world has no shuttle. The return from space is a capsule under three parachutes with a recovery helicopter.
- Tests: launch and trail seen in the game (editor, 26 December). Capsule, birds and aircraft: not yet judged on a frame.

## Fishing at the lake (2026-12-26)
- Model: line as a spring (45 N/m), reel brake slips at 17 N, the knot breaks at 30 N. The fish pulls and tires; slack line can let it go. Line tension bends the rod.
- Simplifications: the numbers are chosen inside usual values for light freshwater tackle; the line has no drag from the water; four kinds of fish with invented size ranges; bites are random in time but the kind of fish does not decide a result by itself.
- Difficulty: the forces are the same in all levels.
- Tests: a test bot fished in the game (editor, 26 December): three bites, two fish landed (2.15 kg in 42 s, 1.94 kg in 39 s, line pull 6 to 20 N). Not yet played by a person.

## Forklift and stacked crates (2026-12-26)
- Reference: ordinary counterbalance trucks of the period: front axle fixed, rear axle steers, the engine casting balances the load. Mast lift speeds of a fraction of a metre per second.
- Model: the truck turns around its front axle. The load is not picked by a key: the forks must stand under the deck (offset below 17 cm, angle below 13 degrees) and lift it. The crate rests on the ground or on the lid of another crate. With a load the pump lifts slower and the truck is limited to 2.2 m/s.
- Simplifications: numbers are chosen inside usual ranges, not taken from one machine. No tipping, no slipping load, no mast tilt.
- Tests: in the game (editor, 26 December, scripted): crate taken, carried 3.9 m, set on a second crate at 1.15 m. Not yet driven by a person.

## Diesel generator and hand pump (2026-12-26)
- Reference: four pole 60 Hz sets run at 1800 rpm.
- Model: starter 1.6 s, speed, voltage follows speed, fuel burned in proportion to speed (5 L/h chosen for a part-loaded 30 kW set), last drops make it hunt before it stops. A rotary hand pump gives 0.25 L per turn (chosen value).
- Failure: cause empty tank, sign falling fuel needle and hunting speed, solution crank the pump.
- Tests: in the game (editor, 26 December, scripted): started on 22 mL, stopped after 18 s, would not start dry, ran again after 1.25 L.

## Mission control projection (2026-12-26)
- Reference: two-body circular orbit, spherical Earth (R 6371 km, mu 398600.4 km3/s2), node drift about 7.4 degrees a day at 300 km and 28.5 degrees; approximate solar declination and equation of time. Tracking station places are the real towns of the 1960s network; Cape Halcyon is fictional.
- Model: ground track, day and night line, five degree station horizon, next contact. Station calls are played when the computed satellite crosses the horizon.
- Simplifications: no drag, no J2 change of the argument, no refraction; error of the Sun line up to about half a degree. The satellite is a fictional training target.
- Tests: not yet judged in the game.

## Railway, Port Halcyon to the base (2026-12-26)
- Reference: NASA SP-4206 ch. 10 (rail branch to the space center, tank cars for propellant). Port Halcyon, the line name and its station are fictional.
- Model: a 5 km line; the train keeps 17.9 m/s, pulls away at 0.32 m/s2, brakes at 0.62 m/s2 and at 1.25 m/s2 for a person on the track. The station clock shows the base clock.
- Simplifications: one speed limit, no slack between cars, no grade resistance.
- Tests: in the game (editor, 26 December, scripted): the train braked for a person on the track and stopped. Station, clock and boarding: not yet judged.

## Morse from the switchboard to the Moon (2026-12-26)
- Reference: ITU-R M.1677-1 (dash 3, letter gap 3, word gap 7 units); PARIS timing; 88 is a telegraphers' number for love and kisses. Light time 1.28 s for 384,400 km.
- Model: the player's key presses are measured and decoded; dot and dash are separated by the player's own speed. The answer follows 2.56 s of travel plus 1.1 s of thinking (chosen).
- Simplifications: constant Earth-Moon distance. A telephone operator tapping on a mission line is fiction; no such record is claimed.
- Tests: decoder outside the game, 24,000 messages: all read up to 20 percent timing error, about two in three at 30 percent. In the game: not yet tested.

## MAY, tank truck (2026-12-27)
- Reference: linear water waves in a rectangular tank, first mode w2 = g pi/L tanh(pi h/L). Newton cooling. Air brakes of the period: about 120 psi, spring brake below about 60 psi.
- Model: compartments of 2.2 m between baffles, liquid 0.75 m deep, about 0.55 Hz, damping ratio 0.055 (chosen). The wave pushes the truck and is heard from the same oscillator. Exhaust metal warms with engine load (time constant 70 s) and cools in 165 s; every contraction tick is drawn with a rate proportional to the cooling rate.
- Simplifications: one mode, no lateral slosh, tank always half full, one temperature for the whole exhaust.
- Tests: see Documentation/MAY.md.

## A voice from the Moon, 1968 (2026-12-27)
- Reference: Project Diana (1946) for the radio path to the Moon; Vanguard 1 for solar powered transmitters; positions of Sun and Moon for 8 November 1968 computed with an ephemeris.
- Model: 1 W at 108 MHz, 15 dBi farm antenna, 10 Hz filter: path loss 184.8 dB, received -139.8 dBm, noise about -158 dBm. Audible only as very slow keying, only while the Moon is up and the transmitter is in sunlight.
- FICTION: the transmitter, its flight in 1958 and everyone involved. No such mission existed.
- Tests: see Documentation/SON_YAYIN.md.

## 8 Kasım 1968 gazetesi (Courier68) ve gece göğü
- Kaynak: Pioneer 9'un 8 Kasım 1968'de Cape'ten güneş yörüngesine kalkışı (en.wikipedia.org/wiki/November_1968); 5 Kasım seçiminin dar farkı (The Michigan Daily, 7 Kasım 1968). Apollo 8'in Ay kararı 12 Kasım'da açıklandı.
- Kurgu: gazetenin adı, "radyoda uğultu" haberi. Sayfada RECONSTRUCTION yazar.
- Gece göğü (`Tools/a9_ev_yildiz.py`): 55 parlak yıldız, Ay'ın yeri ve doğuş saati ephem ile hesaplandı. Sönük yıldızların yeri doldurmadır.
- Sınır: gökyüzü 60 dereceye kadar çizilir; ev bütün gecelerde aynı yıldızları kullanır.

## Sahadaki vinç (Ağır Kurtarma, 28 Aralık 2026)
- Model: 22 t kamyon vinç, ayaklar açıkken devrilme çizgisi eksenden 2,36 m; yükün devirme etkisi (halat kuvveti × devrilme çizgisine uzaklık) ağırlığın ve karşı ağırlığın tutma etkisine bölünür. Beşte dördünde zil çalar, birde bom daha fazla yatmaz.
- Tahmin: karşı ağırlık 6 t, eksenin 2,6 m gerisinde (kaynaktan alınmadı). Sınırda bomun durması yardımdır; o yılların pek çok vincinde yalnız zil ve yük tablosu vardı (kaynağı henüz doğrulanmadı).
- Yük kabinin üstünden geçirilmez, arkadan dolaşır.
- Durum: oyunda denenecek.

## Vinç helikopteri (Ağır Kurtarma, 28 Aralık 2026)
- Dayanak: S-64 sınıfının yayımlanmış ölçüleri: rotor 21,95 m, altı pala, boş 8.724 kg, en çok 19.051 kg, iki türbin 2 × 4.500 shp, kuyruk rotoru 4,88 m, dingil arası 7,43 m.
- Model: rotorun itkisi ve gücü pala alanı, devir ve hava akışından; hızlı dik alçalmada kendi akışına düşer (vorteks halkası). Kancadaki yük halattan gövdeyi çeker, sarkaç gibi salınır.
- Tahmin: atalet, sürükleme alanı, 185 devir/dk, kumanda hızları.
- Sadeleştirme: kolay düzeyde bırakılınca olduğu yerde durur. Pusulada sapma alınmadı. Ses gerçek kayıt değil, sentezdir.
- Sınama: `Tools/a9_sky_test.cpp`; oyunda vh1 (28 Aralık 17:38). Koni 2.320 kg KABUL.

## Meteorolog balonu (28 Aralık 2026)
- Model: pilot balonun yükselişi V = 72 (L³/(L+W)²)^0,208 m/dk; açıölçerin iki okuması arasındaki yer değişiminden o katmanın rüzgârı hesaplanır.
- Sadeleştirme: okumalar 20 saniyede birdir, gerçekte dakikada birdi. Balonun ağırlığı 30 g ve kaldırması 125 g KABUL.

## BAY 3 kabul muayenesi (28 Aralık 2026)
- Model: kaydedicinin ibresi, görevin gerçekten ölçtüğü en sert hız değişimini gösterir. İbreli ohmmetrenin ölçeği R/(R+10) ile yatar; bu yüzden sonsuz sağda değil soldadır.
- KABUL: 0,55 m/sn'den sert değişte bir fiş yuvasından çıkar; üç devre 9,4, 10,2 ve 11,1 ohm; kabulde yalnız bu denetimler yapılır. Gerçek kabul işleminin kaynağı henüz bulunmadı; oyunda gerçek işlem diye sunulmaz.
- Neden, belirti, çözüm: sert indirme, kalkmayan ibre, fişi yerine itme.
- Durum: kod yazıldı, oyunda denenmedi.


### Florida kompleksi: Ay ekipmanının üretildiği yer (kurgu, 2026-12-29)
Gerçekte Ay modülü New York'ta (Grumman), giysiler Delaware'de (ILC) üretildi; Florida'da birleştirme, test ve yükleme yapıldı. Oyunda üretim de buraya toplanır: kurgudur, öyle etiketlenir. Ağırlığı kaynaktan bilinmeyen her nesnenin kartında 'tahmin' yazar.

## Cep pusulası (29 Aralık 2026)
- **Model:** iğne, dünyanın alanında dönen sönümlü salınım (periyot 1,25 sn, sönüm oranı 0,16). Kapak kapalıyken kilitlidir, açılınca serbest kalır. Gövde dönerse mil sürtünmesi iğneyi biraz sürükler.
- **Kullanım:** gerçekteki gibi: gövde, N mavi ucun altına gelene kadar döndürülür; bileziğin kırmızı işareti hedefin kerterizine ayarlanır ve yönü gösterir.
- **Basitleştirmeler:** manyetik kuzey gerçek kuzeyle aynı sayılır (sapma yazılmadı: bölgenin 1969 değeri kaynaktan doğrulanmadı). Araçların çeliği iğneyi şaşırtmaz; gerçekte şaşırtır. Pusula göze 47 derece yatık tutulur; gerçek iğne bu eğimde kapağa sürterdi. Periyot ve sönüm tahmindir, ölçülmüş bir pusuladan alınmadı.
- **Sınama:** `a9.Pusula durum`; pu1.

