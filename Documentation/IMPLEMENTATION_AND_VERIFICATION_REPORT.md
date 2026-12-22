# Reason to play: implementation and verification

| System | Implemented | Tested in packaged v17 |
|---|---|---|
| Graded missions, 0 to 100 points | Yes | Landings scored 67 to 79, returns 79 to 80 |
| Six challenges | Yes | Run `meydan`: all six completed by the test pilot |
| Qualifications and rank | Yes | Test save reached 9 qualifications, rank Commander |
| Short mission from orbit to splashdown | Yes | Run `zincir` |
| Three flight models | Yes | Guided and hand-flown (Standard) landings; run `fiz1` scored 67 and 68 without guidance |
| Recorded flights and best results | Yes | Flight log written and read back between runs |
| Failure with a named reason | Yes | Run `erariza` |

Guided flights are capped at 79 points, so the top grade needs a flight without help.

Added after v17 and reported in `EXPEDITION_IMPLEMENTATION_REPORT.md`: full expedition, career 1957 to 1969, free flight, statistics.

## Not verified
- No real controller has been used. Controller input was injected by software.
- No person has flown this build during the tests. Flights were made by the built-in test pilot.
- Sound was checked by level and timing, not by ear.
- 3840x2160 was not measured. The target computer runs at 1920x1080.
