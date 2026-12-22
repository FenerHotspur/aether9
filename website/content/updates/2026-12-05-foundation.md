---
title: Foundation — a cockpit, a lander and a performance budget
date: 2026-12-05
milestone: Foundation
category: ENGINEERING
summary: The first working cockpit, a Lunar Module modelled in Blender, and a rendering profile built for a 4 GB laptop GPU from day one.
media: pilot-view, fdai
commit: e6f02f4
---
AETHER9 started with constraints. The target machine is a laptop with a **Radeon RX 560X and 4 GB of video memory**, so Lumen and Nanite are off and every effect has to earn its place.

## Technical changes
- First working cockpit (26.9 k triangles), followed by a second, denser version built to real measurements.
- Lunar Module exterior modelled in Blender in six phases and imported into Unreal Engine 5.8.
- Story-loop subsystem, sounds and a first flashback post-process volume.
- Windows profile for the RX 560X: 67 % internal resolution, distance-field shadows and AO off.

## Measured
49.8 FPS at 1080p, about 402 MB.
