# Aether9 — Alternate Space History (Aether-9)

First-person lunar-lander cockpit game in Unreal Engine 5.8 (C++ + Blueprints/Editor Python). Alternate 1969 Apollo-style LM cockpit (DSKY, FDAI, switches, caution/warning panel), lunar orbit → powered descent → landing. Target: ID@Xbox / Windows PC, tuned for an AMD RX 560X 4 GB GPU.

**Stack:** Unreal Engine 5.8 (EngineAssociation 5.8), C++ module `Aether9` (Source/Aether9), plugins PythonScriptPlugin, EditorScriptingUtilities, EnhancedInput; Blender for meshes (Kaynak_Varliklar/Blender, Tools/blender); Windows batch files for build/package/measure.

## Quick start
1. Install Unreal Engine 5.8 (Epic Games Launcher) and Visual Studio 2022 with "Game development with C++".
2. Right-click Aether9.uproject → Generate Visual Studio project files, or run Derle.bat / Kolay_Derle.bat (edit the engine path inside if UE is not in the default location).
3. Open Aether9.uproject in the editor; Play In Editor (PIE).
4. Package: Paketle_Demo_v9.bat (copy to a new version number first; packaging only with owner approval).

## Handover documentation
Start with **AI_HANDOVER.md**. Also: PROJECT_STATUS.md · ARCHITECTURE.md · BUILD_INSTRUCTIONS.md · TESTING.md · DEVELOPMENT_GUIDE.md · ROADMAP.md · CHANGELOG.md · CONTRIBUTING.md.

Licence: all rights reserved by the owner (FenerHotspur). Private repository.
