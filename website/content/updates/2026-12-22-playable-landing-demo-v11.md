---
title: The landing is playable — with a verdict
date: 2026-12-22
milestone: Demo_v11
category: GAMEPLAY
summary: Touchdown is now judged — soft, hard or failed — and the cockpit can guide you through your first descent with a radio voice and a highlighted control.
media: approach, breaker-panel
commit: d7d0f21
order: 1
---
This is the build where Aether-9 became a game rather than a cockpit. Every landing is judged on contact speed, drift and tilt, and the panel tells you exactly what went wrong.

## What you can do now
- **Land, crash or run dry.** Soft, hard and failed landings each come with a reason. Run out of fuel and the engine stops.
- **Retry** straight away; the craft and its systems reset cleanly.
- **Be guided.** A message unit under the window, 19 radio lines and a highlighted control take you through the descent step by step.
- Turn the **instrument backlight** dial, and choose the flight model and the guide in the settings.

## Fixed
- **The white cockpit (v7–v10).** One sun-shadow cascade let sunlight leak through the hull and wash out the cockpit. Windows now uses three cascades, like the Xbox profiles, and a self-test guards it at every quality level.
- The horizon sphere was far darker than the terrain.
- A bus trip survived a retry and left the engine dead.

## Measured
The built-in self-test passed **54 of 54** checks in the editor and in the packaged game. Later packaged flights with the same flight code (Demo_v13) were judged correctly: a soft landing at 0.9 m/s, a hard one at 3.3 m/s and a crash at 14.8 m/s.

## Next
- A cinematic main menu and saved flight records (done in Demo_v14).
