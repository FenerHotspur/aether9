# The living Moon
The Moon remembers what happened on it. Source: `Source/Aether9/.../Living/`.

## What stays
| Thing | Kept |
|---|---|
| Landing places | Up to 12, the oldest is dropped |
| Descent stage left behind | Yes |
| Footprints | Up to 1,400 per place |
| Rover tracks | Up to 2,600 points per place |
| Science station, seismometer, pennant, rover | Yes, where they were left |
| Old devices found | Yes |

A new landing is moved so that it is near earlier places but never on top of them. Heights are not saved. They are measured from the ground again when the place is rebuilt.

## What is new to do
- **Quiet moment** after a soft landing: engines off, slow view, two lines of text. It can be skipped.
- **Watch the Earth** from the surface.
- **Follow a signal** to one of several old devices. The text on screen separates the Aether9 story from the real event behind it.
- **Drive the rover**, with tracks that stay.

There is no wind, cloud or weather. The Moon has none.

## Saving
One record in two slots, written in turn, with a checksum. If one slot is damaged, the other is read. The base and the station are inside the same record, so there is one save system.

## Meteoroids (added for v19)
About one every 30 minutes, at a random time from 18 to 42 minutes. The setting is `a9.MeteorDk`.

- **On the Moon** there is no trail and no sound, because there is no air. The player sees a flash of about a second, then soil thrown out in arcs that fall back under lunar gravity. A weak rumble arrives later through the ground. In the lounge the cups rattle.
- **From Earth orbit** a bright streak burns below, in the air about 95 km up.
- Nothing lands closer than 1.8 km, so nobody is hit and nothing is damaged.

What is real and what is chosen for the game:

- NASA has recorded hundreds of impact flashes since 2006. The brightest, on 17 March 2013, lasted over a second and left a crater 18 m wide.
- The Apollo seismometers each recorded several hundred meteoroid impacts a year, and the Moon kept shaking for a long time after each one.
- A large impact within a few kilometres of a person would be extremely rare. The game shows it far more often than reality.
- The rumble is exaggerated. A real one at this distance would probably need an instrument.

Sources: ntrs.nasa.gov 20140003002 and 20140012497, ntrs.nasa.gov 19780005006, science.nasa.gov "A Perseid Below".

## Limits
- The bright mark of a new crater stays only until the level is loaded again.
- The Sun is fixed.
- Tracks and prints are drawn as flat marks. The ground itself is not pressed down.
- Places are given as approximate coordinates in the Apollo 15 region, because the ground model is based on it.

## Test results
Packaged Demo_v19 on the RX 560X, 23 December 2026.

| Point | Result |
| --- | --- |
| Self-test | 128 of 128 |
| Three crew members walk, turn and wave | Seen in pictures. Feet stay on the ground |
| Meteoroid on the Moon | Flash, then thrown dust, seen in pictures |
| Meteoroid below in Earth orbit | A thin bright streak over the clouds, 657 km away, seen in pictures |
| Speed beside the crew, 1280x720 | 108.7 FPS on average, 96.8 in the slowest 1 % |
