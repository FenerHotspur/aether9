# Technology program

Owner's directive of 24 December 2026 (`gorev_teknoloji_2026-12-24.txt`). A new campaign starts with the technology of the 1960s. Later machines come from research, not from money.

## How it works

- Three teams on Earth (machines, computers, life) each work on one project. The player starts projects and approves prototypes. Teams suggest, they never start by themselves.
- A project needs its earlier technologies, data, team time, sometimes a discovery, and money for the prototype.
- Data comes from flights (12 for each new grade, paid once), from a quarter of the base's science, and 20 for each discovery.
- Each scored flight gives the teams one month of work. At the base they work with base time. While nobody lives at the base the player can let a week pass.
- The first test of many prototypes finds a fault with a stated cause. It costs time. It is fixed for each technology, not random.
- An old save has no research record: everything stays open and no rate changes.
- The era moves on when half of its technologies are in use.

Code: `Research/A9Tech`, record `FA9TechRecord` inside the base record, page in `Moonbase/A9BaseTech.cpp`. People's jobs are never locked.

## What is real

The history lines are facts from published mission records. Hours, data, money and percentages are game values. Technologies marked "story" have not been built. "Construction machines" come decades earlier than in reality: this is alternate history and the game says so.

| Technology | Era | Needs | History line | In the game | Kind |
|---|---|---|---|---|---|
| Chemical rockets | 1957-1969 |  | Every crewed flight of the 1960s left Earth on them. | Your spacecraft and cargo landers fly on them. | real |
| Guidance computer | 1957-1969 |  | The Apollo computer had 2,048 words of memory it could change. | The display with verbs and nouns in the cockpit. | real |
| Long distance radio | 1957-1969 |  | Three large ground stations around the Earth kept Apollo in contact. | Houston, and the radio in your helmet. | real |
| Air cleaning canisters | 1957-1969 |  | Lithium hydroxide took the carbon dioxide out of the cabin. Each canister worked once. | People can live in a cabin for days, not for months. | real |
| Fuel cells | 1957-1969 |  | Gemini 5 was the first crewed flight with them, in 1965. | Electricity and drinking water from hydrogen and oxygen. | real |
| Hand tools and hand drill | 1957-1969 |  | Hammers, scoops, tongs and core tubes came home with rocks. | You collect samples yourself. | real |
| Integrated circuits | 1957-1969 | GuidanceComputer | The Apollo computer was one of the first machines built with them. | Smaller and safer computers. Later work is built on it. | real |
| Remote manipulator | 1957-1969 | HandTools | Surveyor 3 dug trenches on the Moon with a small arm in 1967. | Equipment goes into a new building a quarter faster. | real |
| Rover driven from Earth | 1970s | Manipulator, Radio | Lunokhod 1 was driven from Earth in 1970. It worked for ten months. | Construction machines and robots need it. | real |
| Construction machines | 1970s | DrivenRover, Circuits | Nobody has built with lunar soil yet. In this story it happens decades early. | You can order the construction robots. The base can grow. | story |
| Sealed core tubes | 1970s | HandTools | Luna 16 brought 101 grams of soil home without a crew in 1970. | One spare part makes five core tubes instead of three. | real |
| Microprocessor | 1970s | Circuits | The Intel 4004 of 1971 was the first one on sale. | One chip does the work of a cabinet. Almost everything later needs it. | real |
| Automatic cargo landing | 1970s | Microprocessor, Radio | Surveyor 1 landed on the Moon by itself in 1966. | Cargo landers come down while you sleep or fly. | real |
| Water from the cabin air | 1970s | AirCleaner | Soviet stations collected water from the cabin air in the 1970s. | The crew uses 40% less water. | real |
| Exercise on long flights | 1970s | AirCleaner | Skylab crews trained more on each flight and came home stronger. | The crew works 10% faster. | real |
| Small mass spectrometer | 1970s | SampleTubes; CoreRead | The Viking landers carried one to Mars in 1976. | Tests in SCI-02 take a third less time. | real |
| Long robot arm | 1980s | Manipulator, Microprocessor | The arm of the Space Shuttle flew first in 1981. It was 15 metres long. | The carrier robot handles cargo by itself. | real |
| Air recovery | 1980s | WaterRecovery; NightLived | Skylab cleaned its air with a filter that could be used again. | The crew uses 30% less oxygen. | real |
| Long life batteries | 1980s | FuelCell; NightLived | The Hubble telescope was launched with nickel-hydrogen batteries in 1990. | The base battery holds half as much again. | real |
| Station of many modules | 1980s | Builders | Mir was put together in orbit from modules, starting in 1986. | Equipment goes into buildings a third faster. | real |
| Relay satellites | 1980s | Radio, Microprocessor | The first NASA relay satellite went up in 1983. | Contact with machines that do not see the Earth. Mars needs it. | real |
| Machines that see the ground | 1990s | Microprocessor, DrivenRover | Sojourner went around rocks on Mars by itself in 1997. | The lunar drone can fly under your control. | real |
| Self driving | 1990s | TerrainSight | The Mars rovers of 2004 chose their own way for part of each drive. | The lunar drone looks over the base every day without a pilot. | real |
| Computer that finds faults | 1990s | Microprocessor; LongStay | In 1999 a program on Deep Space 1 ran the spacecraft for a short time and dealt with simulated faults. | Buildings wear out 25% slower, because small faults are found early. | real |
| Planning by computer | 1990s | Microprocessor | The observing plan of the Hubble telescope was made with a planning program. | You can give the crew a goal: science first, or fill the stores. | real |
| Ion engine | 1990s | FuelCell, Microprocessor | Deep Space 1 flew on one in 1998. The thrust was about the weight of a sheet of paper. | The shipyard can begin ITV-01. | real |
| Robots that repair robots | 2000-2029 | LongArm, FaultFinder | In 2007 one satellite refuelled another and changed a battery, without a crew. | A service rover for Mars. | real |
| Supply without orders | 2000-2029 | Scheduler, AutoLanding | European cargo ships docked with the space station by themselves from 2008. | Mission control orders parts, air and food before they run out. | real |
| Printing with soil | 2000-2029 | Builders, Modules; CoreRead | In 2013 a test block of 1.5 tonnes was printed from imitation lunar soil. | The printer lays 25% more soil in an hour. | real |
| Oxygen from the ground | 2000-2029 | AirRecovery, Spectrometer; CoreRead | A box on the Perseverance rover made oxygen from the air of Mars in 2021. | ISRU-04 makes 40% more oxygen. | real |
| Plants under lamps | 2000-2029 | WaterRecovery, Exercise; LongStay | The space station crew ate lettuce they had grown themselves in 2015. | GREEN-08 grows 30% more food. | real |
| Small reactor | 2000-2029 | Batteries; NightLived | A small test reactor for space ran for 28 hours in Nevada in 2018. | You can order reactors for the long night. | real |
| Rotorcraft for thin air | 2000-2029 | SelfDriving, Batteries | Ingenuity flew on Mars in April 2021. The air there is about one hundredth as dense as ours. | The Mars drone, for you and for the robot site. | real |
| Surfaces that throw off dust | 2000-2029 | Batteries, SampleTubes | A dust shield with electric fields was tested on the Moon in 2025. | Half as much dust settles on the solar arrays. | real |
| Landing on an engine from high speed | 2000-2029 | AutoLanding, TerrainSight | A rocket stage came back from space and landed upright in 2015. Heavy landings on Mars need the same. | You can fly the Mars lander. | real |
| Mining machines for Mars | 2030-2050 | Microprocessor, SelfDriving, LongArm, TerrainSight, Batteries, Relays, Builders; CoreRead | Nobody has mined on Mars. The parts of the machine exist, the machine does not. | A digger and a hauler start to work on Mars. | story |
| Water from Martian soil | 2030-2050 | MarsMachines, SoilOxygen; MarsSoil | Curiosity found about two percent water in Martian soil. Nobody has collected it. | A plant on Mars turns soil into water. | story |
| Machines that work together | 2030-2050 | MarsMachines, RobotCare, Scheduler; MarsSoil | Small groups of robots have shared a job in tests. A mine is still ahead of us. | The digger and the plant on Mars do 25% more. | story |
| A settlement that runs itself | after 2050 | Teamwork, AutoSupply, SoilPrinter, LampPlants; LongStay | This is a goal, not history. | You can give the goal to expand: the base orders, places and finishes its own buildings. | story |

## Limits

- "Guidance computer", "Long distance radio" and the other five starting technologies describe what the game already has. They cannot be researched.
- "Relay satellites", "Integrated circuits" and "Microprocessor" have no machine of their own. They open later projects.
- The Mars missions in the flight program are not locked by research. Only the machines on the base board are.
- History lines were written from general knowledge of the missions and were not each checked against a source yet.
