# AETHER9 master completion register

**Newer list:** `ACIK_ISLER.md` (23 December 2026, evening). This page describes the state up to Demo_v20.
Updated 23 December 2026. One line per task. Status words mean exactly this:

- **VERIFIED**: in the project, and checked by running the packaged game (software tests).
- **BUILT**: in the project, not yet checked at run time.
- **PARTIAL**: some of it works; the missing part is named.
- **BLOCKED**: needs something outside this project.
- **NOT STARTED**.

No test here used a real controller. Controller input was injected through the engine's own input path.

## P0 Critical
| ID | Task | Status | Evidence or gap |
|---|---|---|---|
| P0-1 | Project loads, compiles, packages | VERIFIED | Demo_v20: build successful, self-test 129 of 129 |
| P0-2 | White, washed-out cockpit | VERIFIED | Three sun-shadow cascades; self-test guards every quality level |
| P0-3 | Bus trip survived a retry and killed the engine | VERIFIED | Packaged retry flight |
| P0-4 | Menu ignored keyboard and controller when the window was not active at launch | VERIFIED | Found by the menu test on 22 December; focus is now restored every frame |
| P0-5 | Graphics quality always showed "Custom" and stepped to 50 % resolution | VERIFIED | Own three levels; Medium is the measured one |

## P1 Core mission
| ID | Task | Status | Evidence or gap |
|---|---|---|---|
| P1-1 | Orbit to touchdown in one flight | VERIFIED | Soft landing: 1.71 m/s down, 0.18 m/s drift, 11 % fuel (Demo_v14) |
| P1-2 | Success, hard landing, failure, with reasons | VERIFIED | Success 0.9 m/s, hard 3.3 m/s, failed 14.8 m/s; packaged Demo_v13, same flight code |
| P1-3 | Fuel runs out: engine stops, mission fails | VERIFIED | Dry at 749 m, impact 21 m/s, reported as failed; packaged Demo_v13 |
| P1-4 | Retry and automatic restart | VERIFIED | Packaged flights |
| P1-5 | Cockpit guide: text, voice, highlighted control | VERIFIED | Packaged screenshots |
| P1-6 | Full simulation mode can be landed | PARTIAL | Test pilot landed once in the editor: 2.46 m/s down, 0.71 m/s drift, 2 % fuel. Very little margin; no human has flown it |
| P1-7 | Mission preparation before departure (power-up, checklist) | NOT STARTED | The flight begins in orbit with the systems on |
| P1-8 | Real-controller flight | BLOCKED | Needs the owner and a pad |

## P2 Systems
| ID | Task | Status | Evidence or gap |
|---|---|---|---|
| P2-1 | Main menu: Play Game, Options, Mission Select, Flight Records, Exit | VERIFIED | `AETHER9_QA_REPORT.md`, menu section |
| P2-2 | Continue and New Mission | VERIFIED | Continue resumes a paused flight, or starts at 900 m once a flight has been logged |
| P2-3 | Flight records saved between sessions | VERIFIED | Four test flights listed correctly after restarting the game |
| P2-4 | Settings saved between sessions | VERIFIED | Quality, volume, captions, invert pitch, look speed, flight model and guide all survived a restart |
| P2-5 | Save in the middle of a flight | VERIFIED | Expedition saved at each stage; five campaigns with checked writes and three copies; packaged save tests in Demo_v19. A single landing flight still restarts from orbit or 900 m |
| P2-6 | Two missions in Mission Select | PARTIAL | Both use the same site. Other sites and years are design only |
| P2-7 | Real orbital mechanics | VERIFIED | Expedition from launch to re-entry flown by the test pilot in packaged Demo_v19. The short landing mission still uses its scripted orbit |
| P2-8 | Rebinding controls | NOT STARTED | Invert pitch and look speed exist |
| P2-9 | 1957 Zarya-1 chapter | NOT STARTED | Only the short flashback exists |

## P2b Program (new in Demo_v18 to v20)
| ID | Task | Status | Evidence or gap |
|---|---|---|---|
| PR-1 | Expedition: launch, Moon, surface, docking, way home | VERIFIED | Packaged test flight, docking at 0.18 m/s, entry angle -6.61 degrees |
| PR-2 | Moonbase, ten buildings | VERIFIED | Packaged: 10 of 10 working after 652 base hours |
| PR-3 | Meridian Station: docking, fuel, cargo | VERIFIED | Packaged: 5290 kg pumped, one delivery, 79 points |
| PR-4 | Operation Dark Horizon, opened by ten real conditions | VERIFIED | Packaged Demo_v20: complete flight by the test pilot, 7 of 7 devices, 92 points. No person yet |
| PR-5 | OPS-01 mission control, stage 1 and 2 | VERIFIED | Packaged Demo_v20: missions 001 and 007, board, stage 2 equipment. The equipment of stage 2 has no controls yet |
| PR-6 | OPS-01 stage 3 and 4 | NOT STARTED | Lunar mission control and deep space room |
| PR-7 | Observation lounge, crew, letters | VERIFIED | Packaged pictures |
| PR-8 | World radio | PARTIAL | Original and public-domain music plays. Real stations stay locked: no written permission yet |
| PR-9 | Meteoroids | VERIFIED | Packaged pictures: impact flash and dust on the Moon, a thin streak over the clouds of Earth |
| PR-10 | Rescue mission, solar eclipse | NOT STARTED | |
| PR-11 | Landing traces of 1969 found in 2029 | BUILT | Text is in; not yet tested |
| PR-12 | Ares Gate | NOT STARTED | Foundation document and a program board only |

## P3 Presentation
| ID | Task | Status | Evidence or gap |
|---|---|---|---|
| P3-1 | Engine, hull, RCS, cabin, alarm, contact sounds | VERIFIED | Loops run; the mix has never been judged by ear on real speakers |
| P3-2 | Breathing that follows stress | BUILT | Loop is loaded and driven by the stress value; nobody has listened to it yet |
| P3-3 | Radio captions (off by default) | VERIFIED | Screenshot from the packaged game; all 19 lines have sound and text |
| P3-4 | Dark ground just after leaving orbit | VERIFIED | The brightness depended on which face of the turning sphere was below. It now settles on one face that matches the terrain (24-37 before, about 90 now) |
| P3-5 | Some breaker labels are in Turkish while the game is in English | NOT STARTED | Needs new label textures |
| P3-6 | Engine warning text shown to the player | VERIFIED | "Reflection captures need to be rebuilt" appeared in packaged builds up to v13; hidden since v14 |

## P4 Release
| ID | Task | Status | Evidence or gap |
|---|---|---|---|
| P4-1 | 47 FPS or more on the RX 560X, under 450 MB | VERIFIED | `AETHER9_PERFORMANCE_REPORT.md` |
| P4-2 | Xbox Series S performance | BLOCKED | No dev kit |
| P4-3 | Steam store text and art drafts | PARTIAL | `Steam/`; capsules need a native render and the owner's choice |
| P4-4 | Steamworks: App ID, achievements, cloud | BLOCKED | Needs the owner's account and fee |
| P4-5 | Shipping build | NOT STARTED | All demos are Development builds with a console |
| P4-6 | Session longer than 10 minutes | VERIFIED | Packaged automatic sessions of 25 and 30 minutes without a crash. No person yet |

## Next session starts here
1. Owner plays the latest demo for 10 minutes: handling, volume, readability.
2. PR-6 OPS-01 stage 3.
3. PR-10 rescue mission and solar eclipse.
4. P1-7 short power-up checklist before the burn.
5. P4-5 Shipping build.
6. P3-5 English breaker labels.
