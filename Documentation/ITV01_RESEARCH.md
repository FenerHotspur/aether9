# AETHER9 ITV-01, stage 1: research and design choice

23 December 2026. A crewed ship that goes from lunar orbit to Mars orbit and back. It never lands.
Status words used here: **flown**, **in development**, **study** (paper design, never built). Nothing below is an operational Mars ship. No such ship exists.

## What the agencies have published

| Source | What it says | Status |
|---|---|---|
| NASA, Design Reference Architecture 5.0 (2009) and later NTRS papers by Borowski | Nuclear thermal rocket preferred, specific impulse about 900 s. Twenty rocket reactors were ground tested 1955 to 1972 (Rover and NERVA). None has flown | study, engines ground tested |
| NASA, Strategic Analysis Cycle 2021 (NTRS 20210026448) | Hybrid nuclear electric and chemical ship, 4 crew, 760 to 850 days of transit, 2039 example. The authors write that NASA has no formal crewed Mars program and no decision was made | study |
| NASA Glenn, Compass NEP-Chemical Vehicle 1.2 (TM-20210017131) | 1.9 MW electric, 1200 K reactor outlet, xenon at 2600 s, 83.9 N of thrust in the spiral case, methane and oxygen stage at 351 to 360 s, habitat 26.4 t empty | study |
| ORNL and NASA, power concepts for that ship | 20 Hall thrusters of 100 kW, 1.8 MW to the thrusters and 100 kW for the ship, two 15,000 lbf methane engines, NEP stage 75 t dry, 226 to 460 t at Earth departure | study |
| NASA Langley, MARVL radiators (NTRS 20260005820) | A nuclear electric Mars ship is about 100 to 150 m long, with about 3,000 square metres of radiator, about 4 MW of waste heat, radiator inlet 550 K, four 500 kW Brayton engines, panels joined by robots | hardware tests in development |
| NASA, Transit Habitat (NTRS 20220014975) | 4 crew, up to 1,200 days, 26.4 t control mass | in development on paper |
| ESA and Airbus, European Service Module | 33 engines, four solar wings spanning 19 m, 8.6 t of propellant, air and water for the crew | flown |
| CNSA, Tianwen-1 | Orbiter, lander and rover at Mars, 2021 | flown |
| CNSA, Tianwen-3 | Two Long March 5 launches, lander with ascent vehicle, and orbiter with return module. Planned for 2028 | in development |
| Chinese Academy of Sciences, 1.5 MW lithium cooled space reactor | Folds for launch, opens in space. Ground tests used outside heat, not fission (press reports of a paper in Scientia Sinica Technologica) | ground tests |

Open points: ESA's Terrae Novae roadmap and the Chinese crewed Mars studies were not read in the original. They are not used for any number here.

## Propulsion: three choices

| | Nuclear thermal | Nuclear electric only | Hybrid: methane stage and nuclear electric |
|---|---|---|---|
| Thrust | about 100 kN per engine | about 84 N | 133 kN for three burns, 84 N for months |
| Specific impulse | about 900 s | 2600 s | 351 to 360 s and 2600 s |
| Main difficulty | hydrogen must stay liquid for years. The Moon has little hydrogen | very slow climb out of a gravity well with a crew on board | two systems to look after |
| What the Moon can give | almost nothing | metal for structure | oxygen, which is most of the mass of the methane stage |

**Chosen: hybrid.** It is the option NASA's 2021 study describes in the most detail, it needs no liquid hydrogen store, and it uses what the player already makes at the lunar base: oxygen, iron and aluminium. About 78 % of the methane stage's propellant is oxygen.

What comes from Earth and cannot come from the Moon in this game: the reactor and its fuel, xenon, methane, electronics, engines, medicines, food reserve.

## The ship

Game dimensions, not a real specification. Length 128 m, inside the range NASA gives for this class.

| From the front | Module | Why it is there |
|---|---|---|
| 0 to 5 m | Docking node with three ports | landing craft, crew capsule, visiting tug |
| 5 to 13 m | Command module | flight deck, navigation, radio room |
| 13 to 29 m | Transit habitat | cabins, galley, exercise. The storm shelter is its core, inside the water tanks |
| 29 to 37 m | Laboratory and medical module | |
| 37 to 43 m | Airlock, stores, robot arm base | |
| 43 to 57 m | Methane and oxygen stage with two engines, engines on side pods | three large burns |
| 57 to 112 m | Truss, 55 m, with xenon tanks, radiators and the Hall thruster booms | distance from the reactor, and room for the radiators |
| 112 to 122 m | Four Brayton generators, heat exchangers | |
| 122 to 128 m | Shadow shield and reactor | the shield is a cone. Everything the crew uses stays inside its shadow |

- Radiators: 3,200 square metres counting both faces, so 1,600 square metres of panel: 8 wings of 10 by 20 m. They glow at most dull red in infrared. To the eye they are dark.
- No large solar wings: 1.9 MW from sunlight at Mars would need roughly 10,000 square metres. Two small wings (30 kW at Earth's distance) keep the crew alive if the reactor stops.
- Hall thrusters: a faint blue violet glow close to the outlet. No flame.
- No artificial gravity: spinning a 128 m ship with a reactor and a flexible truss is a separate design. The crew exercises.
- Escape: the crew capsule stays docked for the whole trip. It can bring people home only near Earth.

### Mass, first estimate (tonnes)

| Item | Mass | Basis |
|---|---|---|
| Nuclear electric stage, dry | 75 | ORNL and NASA table |
| Habitat, command, laboratory, stores, 4 crew | 62 | 45 t in the study, plus our extra modules (own estimate) |
| Truss, docking node, robot arm | 14 | own estimate |
| Methane stage, dry | 14 | own estimate |
| Crew capsule | 10 | own estimate |
| Xenon | 124 | study case |
| Methane and oxygen | 160 | study range 80 to 253 |
| Total at departure | 459 | study range 418 to 460 for crewed cases |

At 459 t the electric thrusters give 0.00018 m/s2, about 16 m/s a day. They use about 285 kg of xenon a day. The game must show exactly this: thrust that nobody feels, for months.

## Landing craft

The ship stays in Mars orbit. The landers fly ahead on a cargo ship of the same type without the crew, as in the NASA study, and wait in orbit or on the ground.

| Craft | Job | In the game |
|---|---|---|
| Mars Descent Vehicle | 2 to 4 crew from orbit to the ground, about 46 t. Inflatable heat shield, engines from Mach 2.7. No parachute: none has ever slowed more than about 1 t at Mars | first |
| Cargo lander | power, stores, rover, before the crew | first, lands on its own |
| Mars Ascent Vehicle | back to orbit. Flies ahead without crew and waits on the ground; the descent vehicle never takes off again (owner's decision, 24 December 2026) | second |
| Pressurised rover | journeys of several days | second |

**Ascent vehicle, design basis (decided 24 December 2026, not built yet).** NASA studies also deliver it to the surface before the crew arrives. One study gives 42.9 t at liftoff with a 4.2 t cabin, 25.0 t of oxygen and 7.9 t of methane, two stages, 300 and 100 kN ([Polsgrove and others, 2017](https://ntrs.nasa.gov/api/citations/20170003391/downloads/20170003391.pdf)). Oxygen is the largest part, so a plant on the ground that makes it saves the most mass. Rule for the game: the crew may not land until the ascent vehicle stands on the ground, answers by radio and its oxygen tank is full. The value of the target orbit must be checked against the orbit of ITV-01 before numbers are written in code.

**Descent vehicle mass.** 46 t is the whole craft in orbit. The landing simulation starts later, with the heat shield gone and part of the propellant burned: 26 t dry and 8 t of propellant, 34 t. The step from 46 t to 34 t is not simulated.

The heaviest craft that has really landed on Mars is the Perseverance rover with its landing system, about 1 t on the ground. Everything heavier is a study, and the game says so. See MARS_RESEARCH.md.

## How the player builds it

It extends Project Ares Gate. No second construction system.

1. Moon: the plant makes oxygen, castings and truss parts. Counters come from the industry record that already exists.
2. Lunar orbit: eight deliveries, each a real cargo flight from the existing cargo system or an Earth launch with a date. Each adds one visible piece: node and command module, habitat, laboratory, airlock and arm, methane stage, truss, generators and radiators, reactor. The reactor arrives last and stays cold until departure.
3. Tests: leak test, power, radiators open, thruster test, storm shelter, radio with delay.
4. Departure window from the existing planet calculation (A9OrbitMath: Lambert, launch windows, heliocentric positions).

## Assets

Search result: no free, licence-clear model of a ship like this was found, and generic spaceship models do not fit. The ship is built by our own Blender scripts, with parts that repeat (truss bay, radiator panel, thruster, tank) drawn as instances. CC0 surface textures from Poly Haven and ambientCG are already in the project. NASA 3D Resources can supply reference shapes. Its logos must not be used, and use must not suggest that NASA endorses the game.

Budget: exterior under 150,000 triangles in view, 45 MB of textures, no Nanite, no Lumen. Inside, only the module the player stands in is loaded.

## Order of work

| Step | Content | Proof |
|---|---|---|
| I1 | Ship mathematics: masses, both engines, power, heat, trip with real planet positions | self-test against the numbers above |
| I2 | Exterior model, assembly in eight pieces, lunar orbit view, inspection flight | pictures, FPS |
| I3 | Construction in Ares Gate, deliveries, tests, save | full run, save and load |
| I4 | Interior: flight deck, habitat, laboratory, engineering, shelter, airlock | walk through with a controller |
| I5 | Departure, months of cruise, course correction, radio delay, storm | one complete flight in fast time |
| I6 | Mars orbit, transfer to the descent vehicle, landing (MARS_RESEARCH.md) | landing tests |
| I7 | Ascent, rendezvous, trip home | complete return |

## Sources

- https://ntrs.nasa.gov/citations/20210026448
- https://ntrs.nasa.gov/api/citations/20210017131/downloads/TM-20210017131_errata.pdf
- https://impact.ornl.gov/en/publications/nuclear-power-concepts-and-development-strategies-for-high-power-/
- https://ntrs.nasa.gov/api/citations/20260005820/downloads/ICES_MARVL_STARK_v3.pdf
- https://ntrs.nasa.gov/citations/20220014975
- https://ntrs.nasa.gov/api/citations/20120003776/downloads/20120003776.pdf
- https://www.nasa.gov/reference/european-service-module/
- https://www.esa.int/ESA_Multimedia/Images/2015/11/Orion_ESM2
- https://spacenews.com/?p=505456
- https://www.scmp.com/news/china/science/article/3255889/starship-rival-chinese-scientists-build-prototype-engine-nuclear-powered-spaceship-mars
