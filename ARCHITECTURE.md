# Architecture — Aether9 — Alternate Space History (Aether-9)
> Project: **Aether9 — Alternate Space History (Aether-9)** · Repository: https://github.com/FenerHotspur/aether9 · Default branch: `dev/aether9-ana` · Docs written 2026-12-17 during the GitHub migration.

## Stack
Unreal Engine 5.8 (EngineAssociation 5.8), C++ module `Aether9` (Source/Aether9), plugins PythonScriptPlugin, EditorScriptingUtilities, EnhancedInput; Blender for meshes (Kaynak_Varliklar/Blender, Tools/blender); Windows batch files for build/package/measure.

## Components / folders
- Aether9.uproject — project file (UE 5.8)
- Source/Aether9/ — C++ gameplay: SpacecraftFlightComponent (6-DOF flight, lunar gravity 162 cm/s²), ShipSystemsComponent (buses, RCS, fuel, battery, O2, heat), SpacecraftTelemetryComponent, CautionWarning (14 warnings + MASTER ALARM), CockpitGauge, DSKY, FDAI, Cockpit/A9PadSyncSubsystem (gamepad ↔ physical cockpit), menu subsystem
- Config/ — engine/device profiles (RX 560X profile ~67–80% internal resolution, Series S/X profiles)
- Content/ — maps, materials, meshes (.uasset/.umap; in git history, see notes)
- Tools/ — Editor Python test/measurement scripts (a9_*.py), Blender scripts, meshgen
- Kaynak_Varliklar/ — source assets (Blender files, generated textures, audio)
- *.bat — build (Derle.bat, Kolay_Derle.bat), package (Paketle_Demo_v*.bat), measure (Olcum_v*.bat), git helpers
- DURUM.md — running status log; PLAN_4HAFTA.md — current goal (A0–A4); KONTROLLER.txt — controls; CLAUDE.md — previous AI working rules

## Key decisions
- 2026-12-15 owner decision: single goal "a good-feeling, playable Moon landing"; the 4-week plan is on hold
- Branches feat/aether9-cockpit, feat/aether9-padsync, fix/aether9-moon-stable merged linearly into dev/aether9-ana (backup tags yedek/2026-12-07/*)
- Packaging only with owner approval; no on-screen button hints; Abort switch is decorative
- Performance budget: RX 560X, 47–60 FPS, < 450 MB

## Sensitive areas
- Config/DefaultEngine.ini and Config/DefaultDeviceProfiles.ini — resolution/perf profiles tuned by measurement
- Source/Aether9/Cockpit/A9PadSyncSubsystem.* — controller mapping; tests in Tools/a9_padsync_test.py
- Content/_Project maps and M_A9_* materials — referenced by C++ and the Python tools
- Do not double-click .bat files in the project root carelessly (Paketle.bat was once started twice by mistake); run PadSync\ scripts from their folder
