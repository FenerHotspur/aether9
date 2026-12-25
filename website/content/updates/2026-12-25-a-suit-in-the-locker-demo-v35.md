---
title: A suit in the locker, voices in the ship (Demo v35)
date: 2026-12-25
milestone: Demo v35
category: RELEASES
summary: A locker that opens by hand, one spare helmet, recorded crew voices, and a morning when something falls out of the sky.
media: suit-locker, window-seat, air-burst
commit: 865566a
order: 21
---
Demo v35 is packaged and measured. It is an internal build and not a public release.

## The locker
In the first house on the Moon stands a cabinet with a surface suit and a helmet. The doors open by hand. If the visor of your helmet is cracked, you can take the spare one. A new spare needs a day of base time, so you cannot break one after the other.

The cabinet, the suit and the helmet were modelled from a picture the developer made with an image generator. Emblems of real space agencies in that picture were replaced by our own.

## Voices
The crew of the ship to Mars now speaks with four voices, 456 recorded lines each. They were generated offline with an open speech model and ship with the game. Nothing is sent to a server. The voices are English in every language; subtitles are translated and off by default.

## The last line
On the sixth launch morning an asteroid of about 35 metres breaks apart high above the sea. First there is only light. The sound needs 99 seconds. The player has that long to find out what the silence means.

## Measured
Radeon RX 560X, 1080p, packaged build, window without focus. Average frames per second: menu 60.0, orbit 71.0, descent 54.1, view of the surface 52.8, base 68.9, cruise 70.8, station from outside 79.4, inside the ship for Mars 81.4, Mars 67.0, archive 56.8.

## Known issues

- The view of the surface gave 62.7 frames per second in v34 and 52.8 now. The cause is not found yet
- The station uses 549 MB of graphics memory from outside, the inside of the ship for Mars 457 MB. The limit is 450 MB
- One of 200 software checks fails in the packaged build and passes in the editor. The check itself was too strict at its edge
- Lowest single moment inside the ship for Mars: 18.5 frames per second
- No person and no real controller has tested this build

**Correction, 08:25:** the values first listed as "inside the station" were measured inside the ship for Mars. The numbers are the same, the name of the place was wrong.
