# QA test plan and results

Four kinds of evidence are kept apart. **A software test is never reported as a hardware test.**

## How to repeat
| Test | Command | Output |
|---|---|---|
| Self-test (54 checks) | `a9.OzTest` | `Saved/A9_OzTest.txt` |
| Full flight by the test pilot | `a9.TestPilot 2` | log lines `[A9] Ucus` and `Sonuç` |
| Timed command list | `a9.Sira <file in Saved>` | log |
| Performance | `a9.Bench 30 quit` or `Olcum_vN.bat` | `OlcumSonuc_vN_*.txt` |
| Controller mapping, simulated | `Tools/a9_padsync_test.py` | `Saved/A9_PadSync_Test.json` |

Scenario files are in `Tools/Senaryo/`; copy them to `Saved/`.

## Results, 22 December 2026
### 1. Automated software tests
| Test | Editor `-game` | Packaged EXE |
|---|---|---|
| Self-test | 54 / 54 | 54 / 54 |
| Orbit to soft landing | Passed: 1.31 m/s down, 0.15 m/s drift, 11 % fuel | Soft landing: 1.71 m/s down, 0.18 m/s drift, 11 % fuel (Demo_v14) |
| Crash (free fall from low altitude) | Passed: 14.8 m/s -> MISSION FAILED, sink rate | Passed (v13): 14.80 m/s |
| Fuel exhaustion | Passed: dry at 746 m -> MISSION FAILED, fuel | Passed (v13): dry at 749 m |
| Restart after each outcome | Passed; engine works on the next run | Passed |
| Settings menu and saved settings | - | Passed (v13): seven settings kept after a restart |

The self-test covers: verdict table edges, telemetry against position, radar, pitch and roll, fuel flow, battery, oxygen, hull temperature, DSKY N60 / N61 / V37 / error / reset, 1202, 8 gauges against their source, bus A and B failure, simultaneous warnings, zero fuel, 29 switches and keys, backlight dial, easy-mode default, sun-shadow regression.

### 2. Editor checks
Screenshots before and after the lighting change: `Ekran_Goruntuleri/Paket_Dogrulama/v14_20261222/`.

### 3. Packaged build
Performance: see Performance_Report.md. Fixed camera poses checked by eye: orbit, DSKY, left panel, 2,300 m, 420 m, menu.

### 4. Physical hardware
**Not done.** No real Xbox controller, no second PC, no second person. The simulated pad test (59 steps, 0 errors, 15 December) does not replace it.

## Not covered by any test
Tip-over in real physics, hard-landing band in flight, yaw display, other resolutions and ultrawide, long sessions (over 10 minutes), save and load during a mission (feature does not exist), audio by ear, full simulation mode flown to a landing.

## Regression rule
Run the self-test and one full flight in the packaged EXE before any demo is called finished.
