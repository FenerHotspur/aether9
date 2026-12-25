---
title: Four missions you can play
date: 2026-12-25
milestone: Development build
category: MISSIONS
summary: Eternal shadow, 37 minutes, a probe that must obey what you wrote, and a landing that takes an hour. None of them uses dice.
media: shadow-lamp, shadow-rim, debris-lines, debris-own, helios-desk, comet-above, comet-jet
commit: 799f35c
order: 22
---
A few hours ago these missions were numbers on paper. Now they run in the game. They were tested by script, not yet by a person.

One rule holds for all four: **no dice**. The same decisions always lead to the same result. If something goes wrong, the reason can be found.

## SHADOWLINE-14, eternal shadow
A probe slid into a crater that has never seen the Sun. You drive in with a rover. Behind the first ridge there is no light except your own lamp, and no radio.

You carry three masts. Radio only works along a straight line, so each mast must see the next one. The clamps of the probe open only when the chain is complete. Then you choose: its logbook, a core of old ice, or both. Both are heavy on the last slope.

There is no warning text when the signal is lost. There is only a soft tick, and then no tick.

## CASCADE-09, 37 minutes
A cloud of debris will cross the path of the station. Houston gives a chance of 1 in 900. Your own radar will say something very different.

A push of 1.75 metres per second moves the station almost ten kilometres, if it is done early. But the attitude computer has restarted, and it does not know which way is forward. Look at the horizon first. Without that, the push goes sideways.

At 7.8 kilometres per second nobody sees a piece of debris. You see a line of light for a tenth of a second. The slow pieces that tumble past the window afterwards are your own.

## HELIOS-9, trust
Behind the Sun nobody can reach the probe. You write six orders and let it go. Forty hours of base time later it reports, hour by hour, what it did. All of it follows from your orders.

A grain of dust will blind one of its seven sensors. What the probe does then depends on whether you told it to trust a single sensor.

## A landing on a comet
The comet Nivis is two kilometres wide. The lander falls for about an hour and touches at half a metre per second. That is almost the speed at which it would leave again for ever. In dust it stays. On hard ground it needs its harpoon, or it rises and comes back more than an hour later.

On the ground, the battery is too small for every instrument, unless you stand in the Sun. And a drill pushes back: a lander that is not anchored lifts itself off the ground.

## Checked
203 of 203 software checks pass in the editor build. The rules of HELIOS-9 were also run outside the engine with all combinations of orders.

## Known issues

- The missions are not in Demo v35. They are planned for the next package
- The storm's radiation inside the station and the shelter are not built
- HELIOS-9 has no view of the Sun yet
- The comet does not turn, and its jets do not push the lander
