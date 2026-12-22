---
title: Type on the guidance computer — and a measured Demo_v6
date: 2026-12-07
milestone: Demo_v6
category: COCKPIT
summary: The guidance computer can be operated from the keyboard, aiming at its keys got stricter, and Demo_v6 was measured as a packaged build on the RX 560X.
media: dsky-v16n68, dsky-console
commit: 66fabcd
order: 1
---
The guidance computer (the DSKY) no longer needs a mouse.

## What changed

- **Keyboard entry** in panel mode: digits 0–9, Verb, Noun, Enter, Clear, Reset, Proceed,
  Key Release and +/−. Each key press moves the physical key in the cockpit and plays its sound.
- In panel mode, the V key no longer spins the outside camera.
- **Stricter aiming:** looking at Enter now needs to be within 0.1° — the focus no longer
  slides to a neighbouring key.
- Internal resolution lowered from 67 % to 60 % for the RX 560X profile.

## Measured

Demo_v6, packaged Windows build, Radeon RX 560X 4 GB, 1920×1080, 60 % internal resolution,
30-second runs:

- Menu: **52.4 FPS**
- Lunar orbit: **54.7 FPS** (1 % low 51.1)
- Descent: **51.9 FPS**
- About 315 MB of game video memory.

## Checked

Throttle lever, engine arm switch and DSKY input by keyboard, mouse and controller were tested
in the editor's play mode. The controller input was injected, not a physical controller.
