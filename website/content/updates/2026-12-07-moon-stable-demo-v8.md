---
title: A steady Moon through the window
date: 2026-12-07
milestone: Demo_v8
category: BUG FIXES
summary: On close approach the lunar surface used to swim, flicker and blur. Two fixed detail scales with a cross-fade keep it still.
media: braking-moon-grows
commit: b6d2974
---
Flying down towards the Moon, its surface texture crawled as the detail tiling changed scale. The orbit material now uses **two fixed tiling levels with a cross-fade** between them, so the detail never slides.

The look of the Moon, the cockpit, the camera and the render settings were left exactly as they were.

## Measured
Demo_v8 on the RX 560X: menu 51.7, orbit 54.4, descent 51.6 FPS, about 323 MB. No swimming or flicker was seen on a live approach.

## Known issues
- The cockpit was still too bright in packaged builds (fixed in Demo_v11).
