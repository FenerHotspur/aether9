# Lunar industry: audit, research and plan

Started 23 December 2026. Branch `feat/lunar-industry`, starting point Demo_v20 (`fe09a5b`).

## Phase A: what the project already has
| System | State | Consequence |
|---|---|---|
| `A9BaseSim` | Ten buildings, cargo flights, power, stores, faults, five stages. Pure rules without the world, half-hour steps | Industry is added here as a sub-record. No second economy |
| Save | `FA9BaseRecord` inside the "Moon" part of each campaign, with copies and checksums | `FA9IndustryRecord` becomes a field of it. Old saves load with default values |
| Resources | Sieved soil, oxygen, water, food, parts, liquid oxygen. One kind of soil, no minerals | Real gap: the player digs without knowing what is in the ground |
| ISRU-04 | 0.40 kg of oxygen an hour from soil, no feedstock used, process not named | To be replaced by named processes in Phase D, same output for old saves |
| Power | 62 kW made, 45 kW used by a full base, 400 kWh battery | 17 kW to spare. Industry cannot start large |
| Priorities | None: with an empty battery everything slows equally | Phase F |
| Rover, drill rig, core, rocks, crates | Models exist (Expedition, Dark Horizon) | Phase B needs no new download |
| Missions | Base board pages, OPS-01 board, Ares Gate steps with live data | Industry missions go on the base board; Ares Gate steps read the new record |
| Speed | Base 70 FPS on average, 312 MB (Demo_v20) | Room for more objects, still instanced and culled |

### Three findings that change the brief
1. **There is no ice here.** The ground model follows the Apollo 15 region at 26 degrees north. Water ice belongs to permanently shadowed ground near the poles. The base will not find ice. Water mining needs a separate polar expedition (after Phase C). Water from hydrogen reduction of ilmenite is possible here.
2. **The Sun never sets in the game.** Real nights at this latitude last about 14 days. Until a day and night cycle exists, the game must not claim that its solar power figures are realistic. Phase F.
3. **The ground is poor in ilmenite.** Local soils hold about 0.2 to 0.7 % ilmenite, the local lava about 6 %. Hydrogen reduction is therefore weak here, and the player should learn that from the samples.

## Phase A: research
Status words used in the game:
**CONFIRMED** measured on the Moon or in returned samples. **PLAUSIBLE** expected, never confirmed as a deposit. **EXPERIMENTAL** shown on Earth in tests. **SPECULATIVE** invented for the story, possible in principle.

| Topic | Finding | Status | Source |
|---|---|---|---|
| Resources in general | Solar energy and loose soil are the better known resources. Ice is called a highly speculative resource | - | USGS Circular 1507, 9 May 2023 |
| Oxygen in soil | 40 to 45 % by weight, bound in minerals | CONFIRMED | ESA, 17 January 2020 |
| Ice at Cabeus | 5.6 +/- 2.9 % by mass at one impact place | CONFIRMED at one place, amount elsewhere open | LCROSS, Science, 2010 |
| Molten regolith electrolysis | December 2024, Kennedy Space Center: 25 kg of simulant in vacuum, about 1400 C to melt and 1700 C while running, up to 9 kW. Reports give 0.07 and 0.1 kg of oxygen an hour. About 0.6 mol O2 per kWh, that is about 52 kWh per kg | EXPERIMENTAL | NTRS 20260006167, 20250004983 |
| Molten salt electrolysis | 950 C in calcium chloride, soil stays solid. 96 % of the oxygen in 50 hours. Leaves Al-Fe, Fe-Si and Ca-Si-Al alloys, not pure aluminium | EXPERIMENTAL | Lomax et al. 2020; ESA 2019 |
| Hydrogen reduction | Ilmenite only. 0.94 % oxygen by weight from an ilmenite-rich Apollo 11 soil. Model: 24.3 +/- 5.8 kWh per kg of liquid oxygen with 10 % ilmenite | EXPERIMENTAL | Sargeant 2020; KIT 1000180152 |
| Sintered bricks | Up to 45 MPa in a laboratory. Hot pressing reached about 220 MPa in small pieces | EXPERIMENTAL | arXiv 2308.14331; US patent 12215926 |
| Laser deposition of soil | NASA Marshall reports technology level 5 in vacuum | EXPERIMENTAL | NTRS 20250010749 |
| Meteoritic matter in soil | About 1 to 1.5 % of mature mare soils | CONFIRMED | NTRS 19780005024 |
| Meteorite at Hadley Rille | 3 mg grain of an enstatite chondrite in soil 15602 | CONFIRMED | Meteoritical Society record |
| Platinum metals in craters | A statistical upper limit: at most 6,500 craters, fewer than about 400 with a stricter limit. Nobody has found such a deposit | PLAUSIBLE | arXiv 2508.03025, 5 August 2025 |
| Magnetic patches | Some are explained by iron from the body that struck. Under discussion | PLAUSIBLE | Wieczorek et al., Science 335, 2012 |
| Fission power on the surface | NASA asks for at least 100 kW with a target of 2030. Nothing has flown | EXPERIMENTAL | NASA directive 31 July 2025; NEI, March 2026 |
| Oxygen from Mars air | MOXIE: 16 runs, 122 g in total, up to 12 g an hour, 98 % pure or better | CONFIRMED on Mars at small scale | NASA/JPL, 6 September 2023 |

**Correction for the game:** Ares Gate uses 25 kWh per kg of liquid oxygen. That fits hydrogen reduction of rich ore. The measured value for melted soil is about twice as high. Phase D names the process and uses its own number.

Not checked in the original paper: values quoted from abstracts and search excerpts. The MOXIE page named in the brief could not be opened; the NASA/JPL release was used.

## Compositions used in Phase B
Real analyses of Apollo 15 samples (NASA Lunar Sample Compendium). The game's sites are invented. Their chemistry is not.

| Site type | Sample | SiO2 | TiO2 | Al2O3 | FeO | MgO | CaO | Note |
|---|---|---|---|---|---|---|---|---|
| Mare soil | 15471 | 46.1 | 1.6 | 12.9 | 16.2 | 11 | - | ilmenite 0.6 % |
| Mare basalt | 15016 | 44.6 | 2.3 | 8.5 | 22.7 | 11.2 | 9.3 | pyroxene 64, plagioclase 22, olivine 7.5, opaque 5.9 %; Ni 72 ppm |
| Anorthosite | 15223 grain, 15415 | - | 0.1 | 32.1 | 2.3 | 1.5 | 17.7 | plagioclase 97 % |
| Green volcanic glass | glass in 15015 | - | 0.4 | 7.5 | 20.4 | - | - | |
| KREEP basalt | 15386 | 50.8 | 2.2 | 14.8 | 10.6 | 8.2 | 9.7 | Th about 12 ppm |
| Impact melt | 15223 grain | - | 0.9 | 17.5 | 6.7 | 10.6 | 11.3 | |
| Soil with meteorite metal | 15201 soil | 46.4 | 1.3 | 17.1 | 11.5 | 10.7 | 10.7 | Ni 225 ppm in the real soil. The extra metal at this site is a story element, PLAUSIBLE |

## Plan
| Phase | Content | Done when |
|---|---|---|
| B | Orbital survey, field instruments, core drill, laboratory, four missions | Played in the packaged game, saved and loaded |
| C | Survey rover, ore choice for the digger, separation, storage per mineral, wear and dust. Polar ice expedition as its own mission | Mass balance test |
| D | Three named processes with their real limits, metal stock, first casting. Materials laboratory | Energy and mass balance test |
| E | Sintered blocks, printed parts. No processors, no complete engines | Parts replace real imports |
| F | Day and night, priorities, storage, fission unit as future technology | Base survives a night by a player's decision |
| G | Mars parts list, imported and local mass, lift from the Moon, orbital assembly | Ares Gate steps read real stock |
| H | Growing buildings, distance models, full tests | FPS and memory within target |

## Phases C and D, first part: processing plant
The plant works when ISRU-04 and STORAGE-09 work. It uses only the power that is left over, and only when the batteries are half full. The player makes two choices: where the digger works, and what the plant makes with the power.

| Process | Feed | Product | Energy in the game | Based on |
|---|---|---|---|---|
| Melt the soil | Any soil or rock | Oxygen and iron | 40 kWh per kg of oxygen plus 0.6 kWh per kg of soil | Total of about 52 kWh per kg for iron-rich lava matches the published test. **How it is split is a game value** |
| Pull out metal grains | Loose soil only | Iron-nickel, 0.4 %, or 1.5 % at the meteorite site (4 t in all) | 0.05 kWh per kg | Metal grains in soil are real. **The amounts are game values** |
| Molten salt | At least 15 % aluminium oxide | Oxygen and an aluminium alloy with iron | 45 kWh per kg of oxygen | The process is real. **The energy is a game value: no published figure was found** |
| Bake paving slabs | Loose soil only | Slabs of 48 kg | 1.2 kWh per kg | Sintering is real. **The energy is a game value** |

Oxygen and metal per kilogram come from the measured oxides of each site and the weights of the atoms. Only iron oxide is split in the melt, because silicon needs a higher voltage.

What the products do:
- **Iron, 40 kg**: one cast spare part, for worn machines, core tubes and plant service. Seals and electronics still come from Earth.
- **Alloy, 60 kg, and two parts from Earth**: one solar panel of 5 kW. The cells are imported.
- **Iron-nickel, 15 kg**: cutters that halve the wear of the crusher.
- **36 slabs**: a paved path in front of the habitat. Less dust reaches the solar arrays.

Rock wears the crusher four times faster than soil. A worn plant does less work with the same power.

The old value of 25 kWh per kg of liquid oxygen is gone. The Dark Horizon condition went from 250 to 120 kg, so that it takes about as long as before.

## Rollback
Each phase is its own commit. The record is only extended, never reordered. Demo_v20 stays untouched.
