---
title: The lander stands still
date: 2026-12-22
milestone: Demo_v18
category: BUG FIXES
summary: Twelve faults in physics and scenery found and corrected, from a stutter during the whole descent to a launch platform in the ocean. Each one was measured before and after.
media: launch-pad, surface-lift-off
commit: be2be03
order: 7
---
Three faults were easy to see: the lander trembled, it sank into the ground, and the launch platform stood in the sea. Looking for their causes turned up nine more.

## The stutter
Physics runs 120 times per second in its own thread. The picture is drawn between two of those steps, and the engine kept only two steps in reserve. At 45 to 60 frames per second the next step was often late, so the lander stopped for a moment and then jumped about two centimetres. Four steps in reserve cure it.

## The sinking
A mission that began on the surface used a place from an older, shorter lander. The present one stands 4.29 metres above its feet, so it was buried by four metres. It is now set down on its four footpads.

## The ocean
The ground around the platform faced downwards and was never drawn. Behind it the sky knew only open sea. The coast now comes from the same NASA map as the rest of Earth, at the latitude the simulation already used.

## Measured
Packaged game. The first line is the change in visible speed from one frame to the next, root mean square.

- Steady descent at 48 FPS: 250 cm/s before, 1.7 cm/s now
- Rotation after touchdown, eight test drops: 0.000 degrees per second in all eight
- Footpads at a surface start: 2 cm into the dust, before and after a 284 metre walk

## Known issues

- The legs are rigid. On a crater rim one of the four pads can hang over a hole; in one of eight drops the gap was 59 cm
- The lander leaves no marks in the ground
