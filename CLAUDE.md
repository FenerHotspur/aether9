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

## Reference (current state, 2026-12-05, branch feat/aether9-complete-loop)
- Real cockpit measurements: `cockpit_real_measurements.json` (read in PIE by `Tools/a9_olcum_gercek.py`).
- Cockpit shell v2: `Tools/blender/build_cockpit.py` -> `Kaynak_Varliklar/Blender/SM_A9_LM_Cockpit.fbx`, imported by `Tools/a9_adim15_gercek_kokpit.py` (via `Tools/a9_adim17_tam_dongu.py`). 33,904 triangles, 0 occluded rays (2,755 eye/window rays, 5 eye positions).
- Materials: `Tools/a9_adim18_firca_mat.py` (brushed matte aluminium, roughness 0.65–0.85; never the metal_plate diamond texture).
- Story loop: `Source/Aether9/.../Mission/A9StoryLoopSubsystem` (a9.Hikaye 0|1|yeniden|geridonus, -A9Hikaye=0). Test: `Tools/a9_hikaye_test.py`.
- Audio: `Kaynak_Varliklar/08_Ses/*.wav` -> `/Game/_Project/Audio/A9` (always cooked via DefaultGame.ini).
- Windows/RX 560X profile: `Config/DefaultDeviceProfiles.ini` [Windows DeviceProfile] (r.ScreenPercentage=67, DF shadows/AO off, VSync off + 60 cap) and `Config/DefaultGameUserSettings.ini` (sg High, Shadow/PP Medium).
- Baseline (packaged, 1920x1080 HDPI, story loop running): avg 49.8 FPS, 1% low 45.6, GPU 17.9 ms, ~402 MB committed RHI memory, RAM ~963 MB.
- Measurement: `Olcum.bat` -> `OlcumSonuc.txt`; sweeps: `Olcum_Tarama*.bat`. Launch .bat files from the editor with `py Tools/a9_bat.py <file>.bat`.
- Git commits from the editor: `py Tools/a9_git_commit.py "message"`.
