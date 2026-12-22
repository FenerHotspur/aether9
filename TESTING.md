# Testing — Aether9 — Alternate Space History (Aether-9)
> Project: **Aether9 — Alternate Space History (Aether-9)** · Repository: https://github.com/FenerHotspur/aether9 · Default branch: `dev/aether9-ana` · Docs written 2026-12-17 during the GitHub migration.

- Automated PIE tests are Editor Python scripts in Tools/ (e.g. a9_padsync_test.py, a9_h1_salter.py, a9_ucus_testi.py); results are written to Saved/*.json.
- Self-test inside the game: console `a9.OzTest quit`, result in `Saved/A9_OzTest.txt` (57 checks).
- Scripted runs: `a9.Sira <file>` plays a list of timed console commands. The lists are in `Tools/senaryolar`. `a9.TestPilot 2` flies the whole mission; `a9.Pad` and `a9.Fare` inject controller and mouse input; `a9.MenuDurum` logs the menu state; `a9.MenuCiz <w> <h> <name>` draws the menu at any size.
- Performance: `Olcum_v14.bat` (packaged FPS and VRAM), results `OlcumSonuc_*.txt`. Let the laptop cool for two minutes after packaging.
- No CI: Unreal builds need a licensed Windows machine with the engine installed.

## CI
No CI (engine needs a licensed desktop install); see TESTING.md.

## Last verified run
- 22 December 2026, Demo_v14. See `AETHER9_QA_REPORT.md`.
