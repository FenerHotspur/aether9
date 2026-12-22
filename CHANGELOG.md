# Changelog — Aether9 — Alternate Space History (Aether-9)

## 2026-12-22 - Demo_v12, v13, v14
### Added
- New cinematic main menu: Play Game, Options, Mission Select, Flight Records, Exit Program. Keyboard, mouse and controller; 16:9 and 21:9; UI scale 1.0 / 1.333 / 2.0 at 1080 / 1440 / 2160 lines.
- Flight records, kept between sessions.
- Final Approach mission (starts at 900 m).
- Video settings: three quality levels, resolution, window mode, frame limit.
- Radio captions (off by default), invert pitch, look speed.
- Breathing that follows stress.
- Test commands: `a9.Fare`, `a9.MenuDurum`, `a9.MenuCiz`.

### Fixed
- The menu ignored keyboard and controller when the window was not active at launch.
- Graphics quality always read "Custom", and stepping it cut the resolution to 50 %.
- Changing the resolution did nothing in borderless mode.
- The ground was dark after leaving orbit, depending on how long the orbit lasted.
- Engine warning text was visible to the player.
- An uninitialised variable in the dust component.

### Changed
- The cockpit is no longer drawn behind the menu: GPU time there fell from 17.5 ms to 0.9 ms. The menu is capped at 60 FPS.

## 2026-12-17 — GitHub migration
- Project moved to GitHub (https://github.com/FenerHotspur/aether9) as a private repository.
- Added handover documentation (AI_HANDOVER, PROJECT_STATUS, ARCHITECTURE, BUILD_INSTRUCTIONS, TESTING, DEVELOPMENT_GUIDE, ROADMAP, CONTRIBUTING), PR/issue templates.
- History: Full local git history (32 commits), all 7 branches and 5 tags were pushed. Branch `yedek/calisma-durumu-2026-12-16` holds the uncommitted working state of dev/aether9-ana on 2026-12-16 (Config changes, DURUM.md, logs).
