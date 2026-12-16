# Build instructions — Aether9 — Alternate Space History (Aether-9)
> Project: **Aether9 — Alternate Space History (Aether-9)** · Repository: https://github.com/FenerHotspur/aether9 · Default branch: `dev/aether9-ana` · Docs written 2026-12-17 during the GitHub migration.

1. Install Unreal Engine 5.8 (Epic Games Launcher) and Visual Studio 2022 with "Game development with C++".
2. Right-click Aether9.uproject → Generate Visual Studio project files, or run Derle.bat / Kolay_Derle.bat (edit the engine path inside if UE is not in the default location).
3. Open Aether9.uproject in the editor; Play In Editor (PIE).
4. Package: Paketle_Demo_v9.bat (copy to a new version number first; packaging only with owner approval).

## Not in the repo (install or restore separately)
- Packaged demos (Aether9_Windows_Demo_v3…v9, Aether9_Windows_Test, ~2 GB) — stay on the laptop only
- Binaries/, Intermediate/, Saved/, DerivedDataCache/ — generated
- The working-state branch yedek/calisma-durumu-2026-12-16 does NOT add new Content/ changes (Content in git history is from the last commit); Ekran_Goruntuleri and Kaynak_Varliklar are in history up to the last commit
