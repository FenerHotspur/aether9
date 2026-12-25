---
title: The way to the rocket starts in the dark
date: 2026-12-25
milestone: Development build
category: ENVIRONMENTS
summary: A corridor, a door, a tunnel, and then a green sunny morning with a rocket at the end of the road.
media: cape-tunnel
commit: ae71487
order: 25
---
Until now the walk before a launch began on the deck of the launcher. The rocket was simply there. Now you have to come to it.

## The way
You start in a corridor under Cape Halcyon. Pipes, signs, a switchboard, a clock. At the end is a steel door that opens when you push it. Behind it lie 34 metres of old concrete tunnel. At the far end you see a bright rectangle, and in it a small piece of the rocket.

The first launch of a career is now always on a clear morning. Space is dark enough. Rain and snow come at later launches.

## Light that was calculated beforehand
Our graphics card, a Radeon RX 560X from 2018, cannot follow bouncing light while you play. So we let it bounce earlier. A ray tracer followed the light of every lamp, of the sky, of the grass and of the morning sun through the tunnel, up to six bounces. The game reads the result like a photo.

Some things cannot be stored in a photo, because they change when you move: the mirror image of lamps in a wet floor, the patch of sun by the gate, the dust in the sunbeam. Those are worked out for each point while you walk.

One honest note: the daylight inside the tunnel is shown twice as bright as calculated. A real eye gets used to the dark. A screen does not.

The walls come from pictures the developer made with an image generator. We unfolded them onto flat surfaces, like opening a cardboard box.

## A bug that had been there for days
Nine materials of the launch site missed one setting. The engine then quietly used a grey-black replacement for bushes, fence and towers. Nobody had asked why the bushes were so dark. They are green now.

## Also new since v38
- **Two films.** Touchdown plays after your first safe landing on Mars, Home after splashdown
- **A heavy door in the Moon base.** First the wheel turns, then the door moves
- **The alarm on the launch pad can be read.** It has its own small lamp

## Checked
Demo v40 is packaged. 209 of 209 software checks pass in the package. At 1920x1080: menu 60 frames per second, orbit 73, powered descent 56, view of the lunar surface 63, Mars 68.

## Known issues

- Single slow frames still happen. In v40 one of them lasted about 0.15 seconds. We do not know the cause yet
- The station from outside needs 502 MB of graphics memory. Our own limit is 450 MB
- The van at the gate is an old, simple model. A better one is being built
- Nobody has walked the way by hand yet. The pictures were taken with test commands
