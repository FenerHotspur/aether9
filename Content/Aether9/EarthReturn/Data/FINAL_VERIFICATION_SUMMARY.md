# Earth Return: final verification summary

Packaged build `Aether9_Windows_Demo_v17`, built 22 December 2026 18:22.

## Completed and verified in the packaged game
| Part | Evidence |
|---|---|
| Whole return: separation, heat shield turn, entry, drogues, mains, splashdown, recovery | Runs `zincir`, `meydan`, `erariza`. Splashdown 12.5 m/s, peak 6.3 to 6.5 g, peak heating 166 to 168 W/cm2 |
| Skip-out failure | Run `erariza`: 0.2 g peak, result SKIPPED OUT OF ATMOSPHERE |
| Parachutes opened too fast | Run `erariza`: result CHUTES OPENED TOO FAST |
| Steep, Shallow and Two Good Mains challenges | Run `meydan`: all graded and saved |
| Moon landing followed by return in one mission | Run `zincir`: MoonHome completed, menu opened with the evaluation |
| Self-test | 98 passed, 0 failed (whole game) |

## Completed but with a known performance gap
Cabin view during entry: 48.5 FPS average, 36.1 FPS 1 % low. The average is inside the 47 to 60 target; the low is 11.8 FPS worse than v16. Cause under work: pictures taken for the visor reflection.

## Placeholders in the game
Helicopter (1,708 triangles), rotor (120) and distant carrier (328) are simple original shapes. Rescue swimmers are heard on the radio but never shown.

## Blocked
- Fab assets need the owner's Epic sign-in, and prices and licences are only visible after it.
- The Smithsonian command module scan has conflicting licence statements and about 721,000 triangles.

## Remaining manual actions
1. Sign in to Fab and check https://www.fab.com/listings/346d91e8-dfab-4cbf-a1d4-c3b3a264c622 and https://www.fab.com/listings/b3310b38-be12-44e3-9e43-ef1778de6587 . Nothing has been bought.
2. Fly one return with a real controller.

## Not verified
- No real controller has been used. Controller input was injected by software.
- No person has flown this build during the tests. Flights were made by the built-in test pilot.
- Sound was checked by level and timing, not by ear.
- 3840x2160 was not measured. The target computer runs at 1920x1080.
