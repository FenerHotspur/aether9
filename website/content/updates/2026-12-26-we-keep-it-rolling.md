---
title: We keep it rolling
date: 2026-12-26
milestone: Development build
category: GAMEPLAY
summary: A motor pool with a pickup you can drive, vehicle sounds built from scratch, and a passing car that loses patience.
media: motor-pool, motor-pool-inside
commit: 1a20e95b
order: 32
---
This is work for the next demo. You cannot play it yet.

## The pickup
Our own design, with a V8 and the quickest of the four things on four wheels here. It lives in bay 2 of the new motor pool garage. The garage has no door to load behind. You drive in.

On the board are this week's work orders. The pickup's says: runs, do not improve.

## Sound
Doors, gears, brakes, springs, horns and tyres are calculated, not recorded. Tyres sound different on asphalt, on gravel and in rain, and they follow speed and grip. The vans and the pickup have an AM radio.

The car that drives around the base now has an engine you can hear. Its pitch rises a little as it comes closer and drops as it leaves, by the ordinary Doppler formula. If you stand in its way it stops. After three and a half seconds it uses the horn.

## A crash we are glad about
One of our own tests crashed. Four threads were filling the same list of parked cars at the same time. The same mistake was waiting on the forest road. Both are fixed.

## Checked
The pickup was driven out of the garage in the editor build. The passing car was checked by its logged numbers. 231 of 231 software checks pass. Not packaged, speed not measured.

## Known issues

- The first version of the pickup was parked against a wall and could not move. A new check now makes sure every vehicle can leave its place
- Headlights are written and not yet seen in the game
