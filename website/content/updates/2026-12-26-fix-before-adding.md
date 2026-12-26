---
title: A night of repairs
date: 2026-12-26
milestone: Demo_v41
category: ENGINEERING
summary: The view no longer drifts, the way to the capsule is open, buttons do one thing at a time, and vacuum is silent.
media: morning-stack
commit: 7f4f085
order: 28
---
The developer played on a second computer and wrote down everything that annoyed him. It was a long list. We stopped building and repaired.

## Controls
- The right stick moved the view after you let go of it. Fixed at the source
- A worn stick is measured while it rests, so it no longer pulls to one side
- Invert X and Invert Y are now named and shown on the controls page
- One button did two things when two scenes listened at once. Now only the scene on the screen listens

## Places where you got stuck
On the launch tower the player could be stopped by an invisible edge, but only at high frame rates. The walkable areas had a gap between them. They are joined now, and a test walks the whole way.

In easy mode an arrow shows the direction on foot. It follows the real path around buildings and not a straight line through them.

## Hints
Button hints appear when something is new, leave when you have done it and come back when you need them. No text stays on the screen for ever.

## Moon and space
- The dark square edge around the landing site is gone. It is now 20 km of ground
- The dome of the station is real geometry
- The engine is silent outside the ship. There is no air to carry the sound

## Measured
Radeon RX 560X, 1920x1080, packaged Demo v41, average frames per second: menu 60, orbit 70, powered descent 55, Moon surface 61, Moon base 67, station 78, Mars 67, launch 62, Earth base 71, tunnel 67, inside the ship 79.

## Known issues

- The Earth base uses 611 MB of graphics memory and the tunnel 630 MB. Our limit is 450 MB
- Menu, Earth base and launch each had one frame longer than 0.05 seconds in the test
- No real controller was in a hand during these tests
