---
title: A rock that hides beside the Sun
date: 2026-12-25
milestone: Development build
category: MISSIONS
summary: Too little push is a mistake. Too much push is a mistake too. A new mission, new clothes for the crew, and a frame rate we have to win back.
media: rock-desk, crew-coverall, crew-suit
commit: 05430c9
order: 23
---
A9-NEO-442 is 180 metres of dark rock. It comes from the direction of the Sun, so telescopes on the ground cannot see it for the first four months. It passes the Earth in 426 days. The file lies on a desk in ITV-01, and the player has to decide.

## Look, weigh, strike
This time the rock misses the Earth. The danger is a gap in space only 120 kilometres wide. If the rock flies through it, the Earth bends its path and it hits years later. Real astronomers call such a gap a keyhole.

- **Look.** With poor data the chance is about 1 %. With good data it climbs to about two in three. It looks like bad news, but it is only better knowledge
- **Weigh.** A rock this small pulls so weakly that a fast fly-by cannot weigh it. A scout has to stop beside it and go down to one kilometre
- **Strike.** Up to three craft of 580 kilograms, at 6.3 kilometres per second. One blow changes the speed of the rock by about 3 millimetres per second. Over nine months that becomes more than 200 kilometres

There is a second gap, 470 kilometres further on. For a loose heap of stones one good blow is enough. A second one pushes it into the other gap. A hard rock throws out less dust, moves less, and needs two. Each craft can be turned away until the last moment.

If it goes wrong the Earth is not destroyed. The rock comes back seven years later, the file opens again, and everything the player learned is still there.

## Clothes with a reason
The blue coveralls of the crew now have zips, pockets, a belt and name strips. They were made from a picture by the developer. So was the suit for the surface: hose ports in blue and red, hoses to the backpack, straps, grey joints that can bend, pockets that close.

## What we found while measuring
The view of the Moon through the cockpit window became slower between v34 and v35. We ran both packages in the same scene, one after the other: 61.3 and 51.8 frames per second. So the loss is real, about three milliseconds of work for the graphics card. It sits in the layer where transparent things are drawn. Our first idea was the drawing of a crack in a visor. We were wrong: the build with that repair is not faster. Then we switched off the helmet, its reflection, the Sun and the Earth, one by one. Nothing changed. So the search goes on, and the number stays on the list below.

## Checked
Demo v37 is packaged with all of this. 204 of 204 software checks pass in the package, for the first time without an exception. The mission was run by script in the game, in three languages.

## Known issues

- The view of the surface: 52.7 frames per second, about 3 milliseconds slower than in v34
- The desk has its own calendar. 426 days pass there, not in the rest of the game
- The rock, its gaps and its three kinds of ground are fictional. The way they behave is not
- You read the strike as a report. There is no picture of it yet
- Nobody has played it from start to end by hand
