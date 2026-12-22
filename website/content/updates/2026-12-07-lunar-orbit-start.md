---
title: New Game begins in lunar orbit
date: 2026-12-07
milestone: Orbit O1
category: FLIGHT SYSTEMS
summary: The flight now starts 15 km above the Moon. Brake, watch the surface fill the window and hand over seamlessly to the powered descent.
media: orbit-moon-window, braking-moon-grows, descent-600m, touchdown
commit: 4f76bc9
---
Instead of starting low over the surface, a new game now begins in **lunar orbit at 15 km**. The Moon hangs in the window as a sphere; braking brings it closer until it turns, without a cut, into the distant horizon.

## Technical changes
- Orbit phase with the Moon as a sphere in the window, blending into the far horizon.
- Program 63 begins at 2,500 m.
- Guidance computer nouns 60 and 63, plus a new noun 67 for the landing area, with safe and unsafe zones.

## Tested
In the editor from orbit to touchdown: no errors.
