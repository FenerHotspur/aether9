# Physics and world integrity: bug register and verification
22 December 2026. Build under test: the code that becomes Demo_v18. "Editor" means the project running with `-game`; "packaged" means the Windows demo.

## How it was measured
Four console commands were added so that the same test can be repeated:

- `a9.Fizik <name> <seconds>` samples every frame after all actors have moved: change of craft velocity between frames, rotation rate, how often the rotation reverses, and how far the craft and a fixed ground point jump on the screen (pixels at 1080 lines).
- `a9.Birak <east m> <north m> <sink m/s> <drift m/s> <tilt deg>` drops the lander from 2.5 m on any spot.
- `a9.Ayak [otur]` prints the gap between each footpad and the visible ground.
- `a9.Denge 0` switches the new stabilisers off, to compare before and after in the same build.

## Bug register
| ID | Severity | Symptom | Root cause | Correction | Status |
|---|---|---|---|---|---|
| PW-01 | Critical | Lander buried to the ascent stage during the surface walk | An expedition that starts or resumes at the surface used the lander's place in the map, which belongs to an older hull whose feet were 2.50 m below its origin. The present hull needs 4.29 m, and the terrain has been replaced since | The lander is set on its four footpads before the walk: height and tilt come from the ground under each pad | @@PW01@@ |
| PW-12 | Critical | Lander stutters and jumps during the whole descent, in every camera | Physics runs in its own thread at 120 steps per second, and the picture is drawn between two steps. The engine keeps 2 steps (17 ms) in reserve. At 45 to 60 frames per second the next step was often not ready, so the craft stood still for a moment and then jumped about 2 cm at 3 m/s | Reserve raised to 4 steps (33 ms) with `p.AsyncInterpolationMultiplier=4` in `DefaultEngine.ini`. Flight physics are unchanged; the picture is 17 ms later | @@PW12@@ |
| PW-02 | Critical | Launch platform in open ocean | Two causes. The faces of the ground mesh pointed down, so the ground was not drawn. The sky shader behind it only knew open ocean | Faces turned up. The shader now draws the real coastline from the NASA Earth map at the launch site the simulation already used (28.6 N, 80.65 W), with a fine coast near the pad. The ground mesh ends at the same line | @@PW02@@ |
| PW-03 | High | Lander trembles after touchdown | The attitude hold kept firing thrusters to hold the craft level or at its last attitude while the feet stood on a slope: two systems fought over the rotation | With the engine off and feet on the ground the thrusters release the attitude, the gear damps the motion, and the craft parks when it is still. Thrust releases it | @@PW03@@ |
| PW-04 | Medium | Fine rotation chatter in flight | Thruster command jumped at the edge of its dead zone | The command now starts from zero at that edge | @@PW04@@ |
| PW-05 | High | Outside view of the lander jumps near the ground | The camera moved in one frame when a rock or bump came in the way, and followed every bump of the ground | Both corrections are eased; a hard limit still keeps the camera above ground | @@PW05@@ |
| PW-06 | Medium | Slow drift and a sudden jump back in orbit and in expedition scenes | Scripts held the lander by zeroing its velocity once per frame while gravity acted between frames. It drifted up to 0.5 m (1 m in orbit) and was then moved back | One hold state inside the physics step | @@PW06@@ |
| PW-07 | Medium | Cabin shake flickers with the thrusters | Shake strength followed each thruster pulse | Strength is smoothed; engine shake stays | @@PW07@@ |
| PW-08 | Medium | Astronaut could walk through the lander | Hull and legs ignore the pawn channel so that the pilot can sit inside | The astronaut is kept outside the descent stage and the footpads | @@PW08@@ |
| PW-09 | High | The surface goal could not be finished: the station had to be carried farther than the marked spot | The suggested spot could lie closer than the allowed 20 m | The spot is now searched inside the allowed ring | @@PW09@@ |
| PW-10 | High | View dropped through the cabin floor during lunar lift-off | The camera was computed before the lander moved in the same frame | The view is recomputed after the move | @@PW10@@ |
| PW-11 | Low | Start height 1.8 m too low after a long drift | Same old 2.50 m foot distance in the start position | Uses the lander's own value | Fixed in code; no separate test |

## Before and after, editor build, same scripts
**Steady descent at 4 to 5 m/s, no thrust change.** The number is how much the visible speed differs from one frame to the next (root mean square). A perfect result is near zero.

| Frame rate | Reserve 2 (before) | Reserve 3 | Reserve 4 (now) |
|---|---|---|---|
| about 100 | 92 cm/s | 0.8 cm/s | 0.8 cm/s |
| 60 | 136 cm/s | not measured | 1.4 cm/s |
| 48 | 250 cm/s | 88 cm/s | 1.7 cm/s |
| 30 | 2.7 cm/s | not measured | 2.7 cm/s |

**Complete landing with the test pilot.** Before: 42 to 170 cm/s in every six-second window. Now: 0.01 to 13 cm/s; the two higher windows contain a single peak at a thrust change.

**Standing after touchdown, eight drops** (0.8 to 2.5 m/s down, up to 0.6 m/s sideways, up to 6 degrees tilt, ground slopes 0 to 7.7 degrees, crater rims):

| | Before | Now |
|---|---|---|
| Rotation after settling | 0.008 to 0.047 degrees/s | 0.000 in all eight |
| Creep in six seconds | up to 2.4 cm | 0.0 cm |
| Footpad gap to visible ground | -3 to 27 cm | -4.5 to 14 cm in seven, 62 cm under one pad in the eighth |

**Start at the surface.** Before: feet 4.0 m underground. Now: all four pads 2 cm in the dust, measured twice, before and after the walk.

## What remains
- **One pad can hang over a hole.** At one of eight test spots, on a crater rim, the lander stands on three pads and the fourth is 62 cm above the bottom of the hole. The legs are rigid; the real ones could shorten by up to 80 cm. Legs that adjust one by one are not built.
- The lander does not leave marks in the ground.
- All landings here were flown by the test pilot or dropped by script. No person has flown them yet.

## Packaged build
@@PAKET@@
