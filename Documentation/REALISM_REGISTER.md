# Realism register

The owner's rule of 23 December 2026: evidence, model, simplifications, limits, tests. Status: **sound** (agrees with a source inside its limits), **simplified** (right direction, rough), **wrong** (to be corrected), **story** (invented and labelled).

| System | Reference | Model | Simplifications and limits | Tests | Status |
|---|---|---|---|---|---|
| Landing flight | Apollo lander data | rigid body, 1.62 m/s2, thrust, fuel flow, slosh | constant gravity, one inertia value | self-test, automatic landings | sound below 15 km |
| Easy mode | - | real gravity since today, 15 % more fuel, attitude hold, automatic final descent | was half gravity until 23 December | landed safely in an automatic flight, 23 December | corrected |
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
| Crew health, radiation | `HEALTH_AND_RADIATION.md` | see there | see there | self-test | simplified |
| ITV-01 | NASA and ORNL studies, `ITV01_RESEARCH.md` | masses, two engines, numerical path | a concept; nothing like it was built | self-test | story, on real studies |
| Water recovery | [98 % on the station](https://www.nasa.gov/wp-content/uploads/2025/08/g-657270-59-hp-environmental-control-and-life-support-system-eclss.pdf) | small steady loss | equipment is not shown | - | simplified |

Every row marked wrong or decorative is work, not a feature.
