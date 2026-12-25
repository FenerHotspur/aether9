---
title: The pane of glass that cost three milliseconds
date: 2026-12-25
milestone: Development build
category: PERFORMANCE
summary: We found where the frames went. Four triangles of window glass, and a mistake of our own.
media: rock-last-pictures
commit: bb86e7a
order: 24
---
Since build v35 the view of the Moon through the cockpit window was slower. We had one wrong idea and four tests that showed nothing. This morning we found it.

## How we found it
A game engine can write a bill for every frame: what was drawn, and how long the graphics card worked on it. Usually that bill has large items such as "transparent things". It can also be asked for the name of every single material. We asked an old build and a new build for the same bill.

One line was different. The inner pane of the cockpit window took 0.23 milliseconds in v34 and 3.11 in v37. The pane has only four triangles. But it covers almost the whole screen, and its old material works out every lamp again for every point of it.

## Why it came back
We had made this glass cheap on 23 December. In the night to the 25th we ran an older set-up script again for another reason. That script also put the expensive glass back, and nobody noticed. The mistake was ours, not the engine's.

- The script now keeps the cheap glass
- The game checks at every self-test that the cheap glass is in the window

The view of the surface went from 52.7 to **61.8** frames per second. The powered descent went from 54.0 to 56.3.

## Two other things in this build
**Last pictures.** In the mission A9-NEO-442 each craft now sends one picture a second until it hits. The last one arrives only in part. The pictures are not decoration: they show whether the ground is loose or hard, and that decides how many craft are needed.

**An alarm on the launch pad.** If the asteroid breaks up above the horizon, there are 99 seconds between the light and the shock wave. A handle on the platform sounds a siren and gets people away from the windows.

## Checked
Demo v38 is packaged. 205 of 205 software checks pass in the package. The speeds above are measured in the package, on a Radeon RX 560X at 1920x1080.

## Known issues

- The alarm box is too dark in the package. The sign cannot be read
- The station from outside needs 502 MB of graphics memory. Our own limit is 450 MB
- Nobody has played the new parts by hand
