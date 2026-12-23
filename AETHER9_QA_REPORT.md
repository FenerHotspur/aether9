# AETHER9 QA report
22 December 2026. All results are software tests on one laptop (RX 560X). Controller, keyboard and mouse events were injected through the engine's own input path. **No physical controller was used.**

## Demo_v19 and Demo_v20, 23 December 2026
| Test, packaged game | Build | Result |
|---|---|---|
| Built-in self-test | v20 | 129 of 129 |
| First start plays the film, second start does not | v20 | Passed |
| Letters menu | v20 | Passed |
| OPS-01 mission control | v20 | Passed (v19: blank screen and board) |
| Dark Horizon from orbit to orbit | v20 | Passed, 92 points (v19: failed, rover caught) |
| Crew and meteoroid | v20 | Passed |
| Saves: save, load, copy, delete, undo, failed write, damaged file | v19 | Passed |
| Moonbase from the first site to ten buildings | v19 | Passed, 10 of 10 |
| Meridian Station | v19 | Passed, 79 points |
| Expedition from launch to re-entry | v19 | Passed |
| Radio, lounge, photo mode, all cameras | v19 | Passed |

## Older: Demo_v14. Flights marked v13 ran on the build before it; v14 only hides engine warning text
| Test | Where | Result |
|---|---|---|
| Built-in self-test | Packaged | self-test 57 of 57 |
| Orbit to touchdown, test pilot | Packaged | Soft landing: 1.71 m/s down, 0.18 m/s drift, 11 % fuel (Demo_v14) |
| Too fast | Packaged | v13: 14.80 m/s, MISSION FAILED, too fast |
| Fuel runs out | Packaged | v13: dry at 749 m, 20.97 m/s, MISSION FAILED, fuel exhausted |
| Hard landing band | Packaged | v13: 3.26 m/s, HARD LANDING |
| Restart after a result | Packaged | New flight started by itself in every run |
| Full simulation, test pilot | Editor build | Landed at 2.46 m/s down, 0.71 m/s drift, 2 % fuel left |

## Main menu
| Item | Wired to | Result |
|---|---|---|
| Play Game > Continue / Resume Flight | `UA9MenuSubsystem::ActionContinue` | v13: resumed a paused flight; started at 900 m after a logged flight; disabled when there is no flight |
| Play Game > New Mission | `ActionNewGame` | Starts in orbit |
| Options > Video | `CycleQuality`, `CycleResolution`, `CycleWindowMode`, `CycleFrameLimit`, `ApplyDisplay` | Quality and resolution changed and restored |
| Options > Audio | `SetVolume01`, `ToggleCaptions` | Volume slider and captions changed |
| Options > Controls | `ToggleInvertPitch`, `CycleLookSpeed`, layout pages | All three rows changed |
| Options > Flight | `ToggleAssist`, `ToggleGuide` | Both switch |
| Options > Credits | static text | Opens and closes |
| Mission Select > Lunar Descent | `ActionNewGame` | Starts in orbit |
| Mission Select > Final Approach | `ActionFinalApproach` | Starts at 900 m |
| Flight Records | `A9FlightLog::Load` | Lists the test flights with date, verdict, speed, fuel |
| Exit Program | `ActionQuit` | Game closed |
| Back (Esc, B, right click, prompt) | `UA9MainMenuWidget::Back` | Works on every panel |

Settings after a restart: v13: quality, volume, captions, invert pitch, look speed, flight model and guide were all kept.

Sizes: 1280x720, 1280x800, 1536x720 and 1920x1080 on screen; 2560x1440, 3840x2160, 2560x1080 and 3440x1440 drawn off-screen. UI scale measured 1.000, 1.333 and 2.000 at 1080, 1440 and 2160 lines.

## Not tested
Physical controller; sound by ear; Alt+Tab by hand; monitors above 1080p; sessions over 10 minutes; a full mission flown by a person; other graphics cards; Xbox.
