---
title: Through a curved visor
date: 2026-12-22
milestone: Demo_v17
category: COCKPIT
summary: A new helmet with a domed visor that reflects the real cabin, lettering on every panel, a real map of the Moon and Earth, and landing dust that behaves as it did in 1969.
media: helmet-worn, helmet-shelf, dust-landing, canyon
commit: 0000000
order: 5
---
The old helmet had a problem anyone could see: its opening was a rectangle with round corners. The new one is a **true oval**, and the glass is an ellipsoid that curves both ways.

## Reflections of the real scene
The game takes two small pictures from the pilot's head, one forward and one back, and the visor bends them along its curve. Turn your head and the lamps slide across the glass. Take the helmet off with H and it stands on a fold-down shelf with a gold visor that reflects the same cabin.

## Panels you can read
Every breaker, switch and gauge now carries English lettering in the style of the 1960s. The nine live switches say what they really do. The window has an etched scale; its ticks are true angles below the horizon.

## Dust without air
On the Moon nothing hangs in the air, because there is none. Researchers at NASA measured the Apollo landing films and found that dust left the ground at one to three degrees. Ours does too: flat, fast streaks that stop when the engine stops. A new landing camera (F7) sits beside a footpad to watch it.

## A real Moon and a real Earth
The lunar globe uses NASA colour and height maps. The landing area follows a Lunar Reconnaissance Orbiter terrain model of the Apollo 15 region. Earth has NASA continents, clouds and city lights, with day and night in the right place.

## Measured
Packaged game, 1920×1080, on the RX 560X the game is built for:

- Lunar orbit 60.6 FPS average, 1 % low 45.6
- Descent 55.6 FPS, 1 % low 39.5
- Landing dust 63.5 FPS, 1 % low 56.2
- Low over the ground through the window 45.3 FPS, just under the 47 FPS target
- Re-entry from the cabin 48.5 FPS, 1 % low 36.1

The 1 % lows are worse than in the build before. The visor reflections are the likely cause and are being made cheaper.

## Known issues
- The view outside in the reflections can be a few seconds old.
- Earth is drawn larger than its real size in the lunar sky.
- Craters and rocks smaller than about ten metres are added by the game, not measured.
- No real controller and no human test flight yet.
