# AI_HANDOVER — Aether9 — Alternate Space History (Aether-9)

> Project: **Aether9 — Alternate Space History (Aether-9)** · Repository: https://github.com/FenerHotspur/aether9 · Default branch: `dev/aether9-ana` · Docs written 2026-12-17 during the GitHub migration.

This file is written for any AI assistant (ChatGPT, Gemini, Claude, …) or human developer taking over. It is self-contained: you do not need previous chat history.

## 1. What the project does
First-person lunar-lander cockpit game in Unreal Engine 5.8 (C++ + Blueprints/Editor Python). Alternate 1969 Apollo-style LM cockpit (DSKY, FDAI, switches, caution/warning panel), lunar orbit → powered descent → landing. Target: ID@Xbox / Windows PC, tuned for an AMD RX 560X 4 GB GPU.

## 2. Technology and architecture (short; details in ARCHITECTURE.md)
Unreal Engine 5.8 (EngineAssociation 5.8), C++ module `Aether9` (Source/Aether9), plugins PythonScriptPlugin, EditorScriptingUtilities, EnhancedInput; Blender for meshes (Kaynak_Varliklar/Blender, Tools/blender); Windows batch files for build/package/measure.

Repository layout:
- Aether9.uproject — project file (UE 5.8)
- Source/Aether9/ — C++ gameplay: SpacecraftFlightComponent (6-DOF flight, lunar gravity 162 cm/s²), ShipSystemsComponent (buses, RCS, fuel, battery, O2, heat), SpacecraftTelemetryComponent, CautionWarning (14 warnings + MASTER ALARM), CockpitGauge, DSKY, FDAI, Cockpit/A9PadSyncSubsystem (gamepad ↔ physical cockpit), menu subsystem
- Config/ — engine/device profiles (RX 560X profile ~67–80% internal resolution, Series S/X profiles)
- Content/ — maps, materials, meshes (.uasset/.umap; in git history, see notes)
- Tools/ — Editor Python test/measurement scripts (a9_*.py), Blender scripts, meshgen
- Kaynak_Varliklar/ — source assets (Blender files, generated textures, audio)
- *.bat — build (Derle.bat, Kolay_Derle.bat), package (Paketle_Demo_v*.bat), measure (Olcum_v*.bat), git helpers
- DURUM.md — running status log; PLAN_4HAFTA.md — current goal (A0–A4); KONTROLLER.txt — controls; CLAUDE.md — previous AI working rules

## 3. Current status
**Works (as recorded by the project files; re-verify before relying on it):**
- Main menu (CONTINUE/NEW GAME/SETTINGS/CONTROLS/CREDITS/QUIT), keyboard/mouse/gamepad navigation
- NEW GAME starts in lunar orbit (P62, 15 km) → descent → P63 at 2500 m; DSKY N60/N63/N67
- 9 live switches + 19 DSKY keys (PIE-tested), gauges, FDAI, caution panel
- PadSync: Xbox controller mapped to ACA/TTCA/MASTER ALARM/DSKY (automated PIE test 59 steps, 0 errors)
- Easy mode a9.Kolay=1 (default): stick released keeps craft level, half lunar gravity (compiles)
- Packaged Windows demos v3–v9; Demo_v8 measured ~51.7/54.4/51.6 FPS (menu/orbit/descent) at ~323 MB

**Does not work / known problems:**
- Packaged build: cockpit too bright/white, surface too dark after transition (v7–v9)
- Never tested by hand with a real Xbox controller (only injected a9.Pad input)
- Demo_v9 (80% resolution) not measured; visual-verification camera poses not calibrated
- Many cockpit switches are baked into the cockpit mesh (decorative, not interactive)

## 4. Install, build, run
1. Install Unreal Engine 5.8 (Epic Games Launcher) and Visual Studio 2022 with "Game development with C++".
2. Right-click Aether9.uproject → Generate Visual Studio project files, or run Derle.bat / Kolay_Derle.bat (edit the engine path inside if UE is not in the default location).
3. Open Aether9.uproject in the editor; Play In Editor (PIE).
4. Package: Paketle_Demo_v9.bat (copy to a new version number first; packaging only with owner approval).

## 5. Test
- Automated PIE tests are Editor Python scripts in Tools/ (e.g. a9_padsync_test.py, a9_h1_salter.py, a9_ucus_testi.py); results are written to Saved/*.json.
- Performance: Olcum_v8.bat (packaged FPS/VRAM), results OlcumSonuc_*.txt.
- No CI: Unreal builds need a licensed Windows machine with the engine installed.

CI: No CI (engine needs a licensed desktop install); see TESTING.md.

## 6. Next tasks (in order)
1. A0: owner plays Easy mode and gives feel feedback; then Houston guide voice
2. A1: 5-minute real-controller feel test
3. A2: verify radar altitude, vertical speed, fuel gauges (C++ already exists, wire + verify)
4. A3: landing result — soft contact = success; hard contact / out of fuel = failure (diegetic: CONTACT LIGHT, alarm, DSKY)
5. A4: fix packaged cockpit brightness, one package (Demo_v10) + measurement (owner approval)

## 7. Important decisions already taken
- 2026-12-15 owner decision: single goal "a good-feeling, playable Moon landing"; the 4-week plan is on hold
- Branches feat/aether9-cockpit, feat/aether9-padsync, fix/aether9-moon-stable merged linearly into dev/aether9-ana (backup tags yedek/2026-12-07/*)
- Packaging only with owner approval; no on-screen button hints; Abort switch is decorative
- Performance budget: RX 560X, 47–60 FPS, < 450 MB

## 8. Do not change without understanding the dependencies
- Config/DefaultEngine.ini and Config/DefaultDeviceProfiles.ini — resolution/perf profiles tuned by measurement
- Source/Aether9/Cockpit/A9PadSyncSubsystem.* — controller mapping; tests in Tools/a9_padsync_test.py
- Content/_Project maps and M_A9_* materials — referenced by C++ and the Python tools
- Do not double-click .bat files in the project root carelessly (Paketle.bat was once started twice by mistake); run PadSync\ scripts from their folder

## 9. What is NOT in this repository (and why)
- Packaged demos (Aether9_Windows_Demo_v3…v9, Aether9_Windows_Test, ~2 GB) — stay on the laptop only
- Binaries/, Intermediate/, Saved/, DerivedDataCache/ — generated
- The working-state branch yedek/calisma-durumu-2026-12-16 does NOT add new Content/ changes (Content in git history is from the last commit); Ekran_Goruntuleri and Kaynak_Varliklar are in history up to the last commit

## 10. History
Full local git history (32 commits), all 7 branches and 5 tags were pushed. Branch `yedek/calisma-durumu-2026-12-16` holds the uncommitted working state of dev/aether9-ana on 2026-12-16 (Config changes, DURUM.md, logs).

## 11. Rules for whoever continues
- The owner (GitHub: FenerHotspur) makes product decisions; ask before purchases, publishing, deleting, or changing visibility.
- Work on a branch, open a pull request, describe what you tested. Never force-push the default branch.
- Never commit secrets: keystores, passwords, API keys, Plex tokens, `.env` files, `local.properties`.
- Keep this file, PROJECT_STATUS.md and CHANGELOG.md updated in the same pull request as the change.
- A successful command is not proof: re-read/re-run to verify, and write down what was not tested.
