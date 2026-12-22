# Waypoints, flight director and cameras: test report

Packaged Demo_v17.

| Test | Run | Result |
|---|---|---|
| Following the flight director to LZ-ALPHA | `hedef` | Soft landing, 1.83 m/s, 78 points, 9.2 m from the target |
| Director alone, no cinematics | `direktor` | Soft landing, 1.81 m/s, 79 points |
| Pinpoint target | `toz1` | Soft landing, 1.69 m/s, 75 points, 7.5 m from the target |
| Window, External, Landing cameras | `kam1` | Correct picture, no effect on flight |
| Cockpit, External orbiting the craft, top view, cockpit return | `kam2` | Correct picture |
| Free camera from below | `kam2` | The craft is almost black against space: no light reaches its underside |
| Self-test for navigation and camera rules | `oztest` | Passed, part of 98 checks |

Some cockpit frames in `kam1` look at the ceiling because the script held the look stick; this was the test, not the camera.

## Not verified
- No real controller has been used. Controller input was injected by software.
- No person has flown this build during the tests. Flights were made by the built-in test pilot.
- Sound was checked by level and timing, not by ear.
- 3840x2160 was not measured. The target computer runs at 1920x1080.
