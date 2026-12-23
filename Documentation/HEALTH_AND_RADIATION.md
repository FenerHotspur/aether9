# Crew health and radiation

Code: `Health/A9Health` (rules), `Moonbase/A9BaseSite` (base, storms), `Expedition/A9ExpeditionController::TickBody` (flight), base board page "Crew health", Codex pages Radiation and Space Medicine.

## What existed before (audit, 23 December 2026)
Nothing was calculated. Houston had some sentences about feeling ill, the Codex explained the subject, Doctor Okafor topped up suit oxygen. No system was replaced.

## Four different numbers
| Number | Unit | Used for |
|---|---|---|
| Absorbed dose | mGy | energy left in the body, cosmic rays and belts |
| Dose equivalent | mSv | the same, weighted for the kind of radiation, as a badge detector gives it |
| Organ dose of solar storms | mGy-Eq | acute risk for the blood-forming organs |
| Effective dose | mSv | NASA's limits. **The game does not calculate it.** It needs organ transport calculations. The page shows the limit beside the badge and says so |

They are never added together.

## Radiation rates
| Place | mGy/day | mSv/day | Shield for storms, g/cm2 | Basis |
|---|---|---|---|---|
| Low orbit | 0.30 | 0.53 | magnetic field | [station badges below 0.3 mGy/day](https://pmc.ncbi.nlm.nih.gov/articles/PMC10919966); Moon value divided by 2.6 |
| Deep space | 0.48 | 1.84 | 5 | [Curiosity in transit, 1.84 +- 0.33 mSv/day](https://arxiv.org/pdf/2610.00167); absorbed rate from the same instrument, from general knowledge |
| Moon, suit | 0.32 | 1.37 | 1 | [Chang'E 4, 1,369 microsievert a day](https://www.sci.news/space/radiation-dose-rates-lunar-surface-08893.html) |
| Moon, lander | 0.32 | 1.37 | 2 | wall thickness is an estimate |
| Moon, printed building | 0.16 | 0.70 | 100 | **estimate**: half of the outside |
| Mars, outside | 0.21 | 0.64 | 18 | [Curiosity on the ground, 0.64 +- 0.12 mSv/day](https://arxiv.org/pdf/2610.00167) |

Belts: 1.5 mGy for each crossing. This is an estimate that keeps a flight inside the range of the Apollo mission averages.

## Solar storms
- Strength is given as a share of August 1972. A crew on the Moon then [would have received about 130 rem](https://www.nasa.gov/wp-content/uploads/static/history/alsj/WOTM/WOTM-Radiation.html) to the blood-forming organs. Behind 10 g/cm2 of polyethylene a model gives [0.10 Gy for one event](https://arxiv.org/pdf/2610.00167). The curve between the two points is exponential. Beyond 10 g/cm2 it falls more slowly; that part is an estimate.
- How often: [77 events in cycle 22 and 92 in cycle 23](https://emmrem.unh.edu/papers/general/WRMISS12_MK.pdf), so about one in 45 days, more near the solar maximum. The size follows a wide distribution. Its width is an estimate.
- Storms come from the calendar date, not from a dice roll during play. The same day is the same in every campaign. They are **not forecasts**.
- Warning: half an hour between the flare and the first protons, most of the dose within 15 hours. Real events vary from minutes to many hours.
- Limits: [600 mSv for a career, 250 mSv for one storm](https://www.nasa.gov/wp-content/uploads/2023/03/radiation-protection-technical-brief-ochmo.pdf), both effective dose. For storm protons the organ dose is used as a stand-in. No single threshold decides about illness, so the game gives advice and never a diagnosis.

## Body
| Part | Model | Basis |
|---|---|---|
| Hip bone | 1.5 % a month without load; exercise removes up to 75 % of it; half returns in nine months on Earth | [Mir crews 1.5 % a month at the hip](https://ntrs.nasa.gov/api/citations/20205006791/downloads/Bone%20TeleEcho%20Sibonga%20Presentation.pdf). The effect of exercise and the return are estimates |
| Leg strength | goes toward -30 % in about 60 days without load | estimate; [losses remain on the station even with training](https://pmc.ncbi.nlm.nih.gov/articles/PMC9898566) |
| Oxygen capacity | goes toward -31 % without exercise, about -15 % with it | [bed rest: 31 % and 17 %](https://pmc.ncbi.nlm.nih.gov/articles/PMC5440781) |
| Blood plasma | -13 % within a day or two, back in days | estimate; [fainting after landing is an accepted risk](https://ntrs.nasa.gov/api/citations/20150007319/downloads/20150007319.pdf) |
| Sleep | three quarters of the planned time | [8.5 hours planned, about 6 slept](https://www.news-medical.net/news/20140810/Space-missions-affect-sleep-patterns-in-astronauts.aspx) |
| Exercise | benefit levels off after about 1.5 hours a day | [station crews: about 600 minutes a week](https://pmc.ncbi.nlm.nih.gov/articles/PMC9898566) |

**Partial gravity is the largest unknown.** Nobody has lived in one sixth of a g for more than about three days. The model assumes that protection grows in step with gravity. The page says that these numbers are estimates.

## Not modelled, and why
- Vision changes: they happen on long flights, but no accepted model says who gets them. A check-up can be added, not a prediction.
- Body mass, food energy and water balance per person: next stage. The base already counts food, water and oxygen for four people.
- Illness by chance: left out on purpose.
- Storms during the trip to the Moon: the expedition has no calendar date yet.
- Crew members walking outside get the indoor rate. This is too low for the geologist.

## Decisions for the player today
Hours of exercise, hours for sleep, going inside when a flare is reported, and how long to stay on the Moon. A tired engineer repairs more slowly.

## Tests
Self-test "saglik": six months with and without training, step size, plasma and return, short sleep, storm behind 1, 10 and 100 g/cm2, number of storms in 21 years. The rules also ran outside the engine on 23 December 2026. Results of the test in the game are in the report of that day.
