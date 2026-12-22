# The Human Frontier: test report

Packaged Demo_v17.

| Check | Result |
|---|---|
| First launch plays the film | Passed, run `ilk` |
| Skip | Passed, run `ilk`: menu opens |
| Second launch goes to the menu | Passed, run `ikinci` |
| Full playback, acts I to V | Passed, runs `pro1`, `pro2` |
| Replay from the menu | Command replay passed; the menu row itself was not pressed in v17 |
| Mission state unchanged | The simulation is paused during the film |
| Sound against picture | Compared by clock, not by ear |
| 1280x720 | Passed |
| 1920x1080 | Measured only: 109.9 FPS average, 71.1 FPS 1 % low |
| Ultrawide and 4K | Not tested |
| Missing file fallback | Not tested in the packaged game |

## Not verified
- No real controller has been used. Controller input was injected by software.
- No person has flown this build during the tests. Flights were made by the built-in test pilot.
- Sound was checked by level and timing, not by ear.
- 3840x2160 was not measured. The target computer runs at 1920x1080.
