# Aether9 Game Dev Agent Rules

## Hardware & Rendering Constraints
- Target GPU: AMD RX 560X (4 GB VRAM). Keep VRAM low (~450 MB baseline) and FPS in 47–60 FPS band.
- Keep Lumen and Nanite disabled unless explicitly instructed otherwise.
- Always use real scene coordinates and metric (cm) measurements; never guess dimensions.

## Workflow & Safety
- Always inspect existing files/scene state before editing.
- Work in a dedicated git branch for non-trivial changes; never overwrite working systems silently.
- After visual or geometry changes, capture screenshots from cockpit views and run `a9.Bench` / `Olcum.bat` on packaged builds before declaring success.
- Do not perform final public/release actions without explicit user approval.

## Reference (current state, 2026-12-05)
- Real cockpit measurements: `cockpit_real_measurements.json` (read in PIE by `Tools/a9_olcum_gercek.py`).
- Cockpit shell: `Tools/blender/build_cockpit.py` -> `Kaynak_Varliklar/Blender/SM_A9_LM_Cockpit.fbx`, imported by `Tools/a9_adim15_gercek_kokpit.py`.
- Baseline: 26,908 triangles, 0 occluded instrument/window rays; packaged build avg 59 FPS (VSync), 1% low 52.9, GPU 14.6 ms, ~450 MB committed VRAM.
- Measurement: `Olcum.bat` -> `OlcumSonuc.txt` (packaged game, `a9.Bench 30 quit`).
