# AETHER9 QA and performance report

Only runs that happened. Numbers from the editor are marked and never used as a target check.

| When | What | Result |
|---|---|---|
| 26 Dec 00:19 | Build of e325849 | **Failed**, four errors, one cause, corrected |
| 25 Dec 23:44 | Build of 61e80ec | Compiled. Import of the tower materials failed (texture file missing on the laptop), corrected |
| 25 Dec 23:12 | Self-test | 220 passed, 0 failed |
| 25 Dec 23:12 | `a9.BakisTest` | Four stick settings, Xbox and PlayStation names, passed. Input was simulated |
| 25 Dec 23:12 | Walk from lift to cockpit | Passed |
| 25 Dec 23:41 | Station entry after docking | **Not reached** in 160 s; no rumble event while docking |

## Performance

- Target: 47 to 60 FPS, under 450 MB for textures and render targets, RX 560X.
- Last measured packaged build is older than tonight's changes. **The cost of the new shadows, reflections and the white room (about 75,000 triangles) is not measured.**

## Package

v40 is the newest demo. v36 to v40 never went through the release gate `Tools/a9_kapi.py`. v41 is prepared, not built.
