---
title: Leave Earth, walk on the Moon
date: 2026-12-22
milestone: Demo_v18
category: MISSIONS
summary: The missing halves of the journey. Launch from the pad, the burn for the Moon, work on the surface, lift-off, docking and the burn for home, joined to the landing and the return.
media: launch-lift-off, launch-staging, surface-station, surface-lander, surface-earth, surface-lift-off
commit: be2be03
order: 6
---
Until now the game began in lunar orbit. The new **Expedition** starts on the launch pad.

## What changed

- Launch with a three-stage rocket: gravity, thrust, drag and falling mass are calculated, not animated
- Earth orbit, the burn for the Moon, a small correction on the way and the braking burn on arrival
- Work on the surface on foot: five kinds of rock, a science station, a seismometer, a pennant and an inspection of the lander
- Lift-off in the upper half of the lander. The lower half stays where it stood
- Docking by hand, then the burn that ends in the re-entry corridor
- The mission saves at every stage, in two files that check each other
- Career: ten flights from 1957 to 1969, each a part of the journey

## Checked in the packaged game
All of this was flown by an automatic test pilot, not by a person.

- Launch, staging at 160 seconds and 57 km, 2,867 m/s
- A full surface visit: 118 seconds, 284 metres on foot, five of five samples, all four experiments
- Lift-off from the surface

## Known issues

- The packaged self-test passes 112 of 113 checks. The one that fails is the arrival at the Moon without a correction burn. The cause is a time step that is too coarse at engine cut-off; it is corrected in the source for the next build
- The cabin is the lander cockpit for the whole trip. There is no command module interior yet
- No real controller and no human test flight yet
