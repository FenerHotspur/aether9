# Replayability design

## Reasons to fly again that exist in the game
| Reason | How it works | Deterministic? |
|---|---|---|
| A better grade | 0-100 points from touchdown speed, drift, tilt and distance, or peak g and splash speed. 60 = Skilled, 85 = Exceptional | Yes, pure function, covered by the self-test |
| Flying without help | Guided flights cannot pass 79 points, so Exceptional needs Standard or Advanced | Yes |
| Challenges | Six flights with one thing already wrong | Yes, same start every time |
| Qualifications | Eleven, each earned by one real flight result | Yes |
| Rank | Counted from qualifications: Astronaut Candidate, Pilot, Senior Pilot, Commander, Chief Astronaut | Yes |
| Advanced variation | One random descent failure; entry angle error up to 0.5 degrees, derived from the number of logged flights | Entry: repeatable. Descent failure: random |

There are no experience points, no upgrades and no statistics that fly the craft for the player.

## Challenges
| Challenge | Start | What is wrong | Pass |
|---|---|---|---|
| Pinpoint Landing | 900 m | Beacons 70 m ahead, 30 m right | Safe landing within 50 m |
| Short Tanks | 900 m | 45 % of the usual fuel (Guided) or 80 % (others) | Safe landing |
| Radar Silence | 900 m | Landing radar lost below 700 m; the message unit shows the computer's estimate | Safe landing |
| Steep Corridor | Re-entry | 7.3 degrees | Recovery |
| Shallow Corridor | Re-entry | 5.6 degrees | Recovery |
| Two Good Mains | Re-entry | One main parachute fails | Recovery |

The usable corridor was calculated with the game's own simulation (automatic flight): 5.4 degrees skips out, 5.6 to 7.3 survives, 7.6 exceeds the g limit.

## Later, not started
Alternative landing sites, launch, surface work, ascent and rendezvous missions, daily fixed-seed flight, ghost of the best landing.
