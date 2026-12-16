# Project status — Aether9 — Alternate Space History (Aether-9)
> Project: **Aether9 — Alternate Space History (Aether-9)** · Repository: https://github.com/FenerHotspur/aether9 · Default branch: `dev/aether9-ana` · Docs written 2026-12-17 during the GitHub migration.

## Works
- Main menu (CONTINUE/NEW GAME/SETTINGS/CONTROLS/CREDITS/QUIT), keyboard/mouse/gamepad navigation
- NEW GAME starts in lunar orbit (P62, 15 km) → descent → P63 at 2500 m; DSKY N60/N63/N67
- 9 live switches + 19 DSKY keys (PIE-tested), gauges, FDAI, caution panel
- PadSync: Xbox controller mapped to ACA/TTCA/MASTER ALARM/DSKY (automated PIE test 59 steps, 0 errors)
- Easy mode a9.Kolay=1 (default): stick released keeps craft level, half lunar gravity (compiles)
- Packaged Windows demos v3–v9; Demo_v8 measured ~51.7/54.4/51.6 FPS (menu/orbit/descent) at ~323 MB

## Broken / unverified
- Packaged build: cockpit too bright/white, surface too dark after transition (v7–v9)
- Never tested by hand with a real Xbox controller (only injected a9.Pad input)
- Demo_v9 (80% resolution) not measured; visual-verification camera poses not calibrated
- Many cockpit switches are baked into the cockpit mesh (decorative, not interactive)

## Next
1. A0: owner plays Easy mode and gives feel feedback; then Houston guide voice
2. A1: 5-minute real-controller feel test
3. A2: verify radar altitude, vertical speed, fuel gauges (C++ already exists, wire + verify)
4. A3: landing result — soft contact = success; hard contact / out of fuel = failure (diegetic: CONTACT LIGHT, alarm, DSKY)
5. A4: fix packaged cockpit brightness, one package (Demo_v10) + measurement (owner approval)

## Migration check (2026-12-17)
- Source copied from the owner's laptop into this repository (originals untouched).
- Secrets scan: keystores/keys/.env excluded by .gitignore; see AI_HANDOVER §9.
- Build/test during migration:
- not run (copy only)
