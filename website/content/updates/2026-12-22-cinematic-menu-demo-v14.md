---
title: A cinematic main menu, flight records and a straighter horizon
date: 2026-12-22
milestone: Demo_v14
category: RELEASES
summary: The game now opens on the Moon itself. A new menu, saved flight records, captions and video settings — and the dark-ground bug after leaving orbit is gone at the root.
media: main-menu, orbit
commit: e0a5e12
order: 2
---
The first thing you see is no longer the cockpit behind a list of words. The new menu shows a huge Moon with a small 1960s command module, and a quiet text list on the left: **Play Game, Options, Mission Select, Flight Records, Exit Program**. It works with keyboard, mouse and controller, at 16:9 and 21:9.

Every landing is now written to your **flight records** and survives a restart. A second mission, **Final Approach**, starts you at 900 metres for quick practice.

## Technical changes
- Menu, records and settings live in their own subsystems; the cockpit is no longer rendered behind the menu.
- Video settings: three quality levels, resolution, window mode and frame limit.
- Radio captions (off by default), invert pitch and look speed.
- Breathing that follows the pilot's stress.
- UI scale follows the screen: 1.0, 1.333 and 2.0 at 1080, 1440 and 2160 lines.

## Fixed
- The menu ignored keyboard and controller when the window was not focused at launch.
- Graphics quality always read "Custom", and stepping it cut the resolution to 50 %.
- Changing resolution did nothing in borderless mode.
- The ground looked dark after leaving orbit, depending on how long the orbit lasted. The horizon sphere now settles on the face that matches the terrain.
- An engine warning about reflection captures was visible to the player.

## Measured
On the development laptop (Radeon RX 560X 4 GB, 1080p, 80 % internal resolution): orbit **56.0 FPS**, descent **52.0 FPS**, 257–267 MB of game video memory. Menu GPU time fell from 17.5 ms to 0.9 ms; the menu is capped at 60 FPS.

## Known issues
- Never flown with a real Xbox controller — all controller tests used injected input.
- Some breaker labels are still in Turkish.
- The menu backdrop is cut from an AI-generated image; this will be declared on any store page.

## Next
- A short power-up checklist before leaving orbit.
- A checkpoint save at 900 m.
- A Shipping build.
