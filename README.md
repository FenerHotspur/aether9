# Aether9 — Alternate Space History (Aether-9)

First-person lunar-lander cockpit game in Unreal Engine 5.8 (C++ + Blueprints/Editor Python). Alternate 1969 Apollo-style LM cockpit (DSKY, FDAI, switches, caution/warning panel), lunar orbit → powered descent → landing. Target: ID@Xbox / Windows PC, tuned for an AMD RX 560X 4 GB GPU.

**Stack:** Unreal Engine 5.8 (EngineAssociation 5.8), C++ module `Aether9` (Source/Aether9), plugins PythonScriptPlugin, EditorScriptingUtilities, EnhancedInput; Blender for meshes (Kaynak_Varliklar/Blender, Tools/blender); Windows batch files for build/package/measure.

**Official website:** https://fenerhotspur.github.io/aether9/ — source in [`website/`](website/README.md).

## What is new (25 December 2026)

| | |
|---|---|
| ![Aurora from orbit](website/assets/media/aurora-orbit-800.webp) | ![Blue sunset on Mars](website/assets/media/mars-blue-sunset-800.webp) |
| Aurora from orbit | Blue sunset on Mars |
| ![Workshop](website/assets/media/workshop-800.webp) | ![Asteroid air burst](website/assets/media/air-burst-800.webp) |
| A workshop somebody lives in | An asteroid breaks up over the launch pad |
| ![Eternal shadow](website/assets/media/shadow-lamp-800.webp) | ![Comet Nivis](website/assets/media/comet-above-800.webp) |
| A lost probe in eternal shadow | Falling towards a comet |

Pictures are from the editor version of the game. What each one means, the science behind it and what is not finished: [development log](https://fenerhotspur.github.io/aether9/).

## Quick start
1. Install Unreal Engine 5.8 (Epic Games Launcher) and Visual Studio 2022 with "Game development with C++".
2. Right-click Aether9.uproject → Generate Visual Studio project files, or run Derle.bat / Kolay_Derle.bat (edit the engine path inside if UE is not in the default location).
3. Open Aether9.uproject in the editor; Play In Editor (PIE).
4. Package: Paketle_Demo_v14.bat (copy to a new version number first; packaging only with owner approval).

## Handover documentation
Start with **AI_HANDOVER.md**. Also: PROJECT_STATUS.md · ARCHITECTURE.md · BUILD_INSTRUCTIONS.md · TESTING.md · DEVELOPMENT_GUIDE.md · ROADMAP.md · CHANGELOG.md · CONTRIBUTING.md.

Current state: **AETHER9_MASTER_COMPLETION_REGISTER.md** · AETHER9_TECHNICAL_AUDIT.md · AETHER9_QA_REPORT.md · AETHER9_PERFORMANCE_REPORT.md · AETHER9_BLOCKERS.md · AETHER9_CHANGELOG.md. Design and simulation: `Documentation/`. Store material: `Steam/`.

Licence: all rights reserved by the owner (FenerHotspur). Public repository.
