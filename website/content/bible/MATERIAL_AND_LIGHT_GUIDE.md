# Material and light guide

Method taken from studying Half-Life 2 (Valve, 2004). We use its methods, never its textures, models, logos, names or layouts.
Every new room, vehicle or prop is checked against the list at the end.

## What the study found

| Lesson | Who said it | What it means in Aether9 |
| --- | --- | --- |
| Bounce light is solved offline and stored in low-resolution light maps, about 4 inches per texel | Valve, SIGGRAPH 2006 course notes | Closed rooms are baked with Cycles (`Tools/a9_ln_mesh.py`). Shadows from the Sun stay real time |
| Characters take light from six-sided samples of the room, so they belong in it | Same notes | Loose props and crew sample the room, not a flat grey fill |
| Highlights are kept dim and broad, stronger at grazing angles | Same notes | Roughness below 0.2 only for glass, lacquer and wet or polished metal |
| Physics sounds need material pairs and separate sounds for hitting and scraping | Jay Stelly, commentary 1 | One table of materials decides sound, bounce and friction |
| Small things were made movable on purpose, to set the expectation that the world is physical | David Sawyer, commentary 116 | Anything a hand can lift should be liftable, or fixed down for a visible reason |
| Models tuned to look good alone looked wrong in the world. Following real light looked worse alone and right everywhere | Ken Birdwell, commentary 275 | Judge a prop inside the game, never in a viewer |
| A quiet task after an intense one resets the player | David Speyrer, commentary 104 | The lounge, the radio and the letters come after landings, not before |
| Few sounds at a time, mixed by priority | Kelly Bailey, commentary 7 | Alarm, then crew voice, then machine, then music |
| Players miss even a giant tower until something moves toward it | Eric Kirchmer, commentary 134 | Lead the eye with one moving or lit thing per view |
| Control is almost never taken from the player | Bill Van Buren, commentary 146 | No cutscene where a player could walk instead |
| Training works when failing costs nothing | Jay Stelly, GDC 2006 | First use of any tool happens in a safe place |
| Photographs were reworked before use, and small overlooked details were valued | Raising the Bar, through a secondary summary | Scanned CC0 assets are retinted and regraded to our palette |
| Warm outdoor light against artificial indoor light, with the usual palette reversed | Same summary | Outside is hard and neutral. Inside is warm. Red is kept for things a person touches |

Sources: valvesoftware.com/publications, combineoverwiki.net developer commentary, gamedeveloper.com report on Stelly's talk, artsee.cc on the art book.
The last one is a translated paraphrase, so treat its wording as approximate.

## Materials

One name, one look, one sound, everywhere in the game.

| Material | Where | Roughness | Sound |
| --- | --- | --- | --- |
| Painted aluminium | Hulls, wall panels | 0.42 to 0.60 | Short, dull |
| Bare aluminium | Handles, frames | 0.30 to 0.45 | Ring, 0.3 s |
| Insulation foil | Outside only | 0.20 to 0.45, wrinkled | Crackle, through the glove |
| Lacquer | Consoles, lounge | 0.18 to 0.25 | Knock |
| Leather | Seats | 0.45 to 0.65 | Creak |
| Ceramic | Cups | 0.15 to 0.30 | Clink, 0.07 s |
| Stone | Chess pieces, samples | 0.40 to 0.70 | Tick, 0.01 s |
| Printed regolith | Base shells | 0.90 | None in vacuum |

Outside there is no air. A sound is heard only through the suit: low and muffled.

## Checklist

1. Does the room have one main light, and does the eye go where it should?
2. Is indirect light baked, and do loose things take it from the room?
3. Can every visible surface be named from the table?
4. Does each thing within reach move, or show why it cannot?
5. Does dirt or wear have a cause: a hand, a boot, dust, exhaust?
6. Was it judged in the game, at the real exposure, on the RX 560X?
7. Is there something that could be removed?

## Work order (owner's request, 2026-12-23)

All eight are wanted. A line is marked done only after it has run in the game.

| # | Rule | First place | Then | State |
| --- | --- | --- | --- | --- |
| 1 | Things can be touched | Lounge cups and chess pieces | Base tools, rock samples outside | Works in the lounge (tested in the editor) |
| 2 | One material table for look, sound and friction | Lounge ceramic and stone | Footsteps, switches, hatches, everything | Table written, used in the lounge and in OPS-01 |
| 3 | Baked room light | Lounge | Base buildings, then the station | Lounge and OPS-01 done. Base buildings and station still to do |
| 4 | One moving or lit thing leads the eye | Porch lamp of OPS-01, base beacon | Rover lamps, station approach, crater mission | Porch lamp done |
| 5 | The player keeps control | Crew speech | All later scenes | Crew greet and speak while the player walks on |
| 6 | Movement tells the story | Crew turn, make room, hand over a cup | Hard landing reactions | Crew turn and wave. The cup is not done |
| 7 | First try costs nothing | Mission plans in OPS-01 | Rescue training | Wrong plans cost nothing and get a reason |
| 8 | Marks have a cause | Floor worn between hatch and desk in OPS-01, line on the landing leg | Boot dust at airlocks | First two done. The landing leg is not tested |

A gauge, lever or lamp that a player can read must show a real value. The painted propellant panel on Meridian broke this rule and is being replaced with moving parts.

## The owner's taste: check before showing anything (2026-12-24)
Every new room, vehicle, prop, screen or sign passes these five questions first.
1. **Is it worn?** Cracked, scratched, patched, dusty or folded, with a cause for each mark. Nothing looks new.
2. **Is it free of words on the screen?** During play there are only signs and keys (`a9.EkranYazi 0`). Words live on objects: the mission tablet, a label, a letter.
3. **Could it exist in its year?** Name the real technology behind it. If it is earlier or smaller than in history, say that it is alternate history.
4. **Is the colour quiet?** Few colours, pale and close to white, period paint. No neon.
5. **Does it belong to someone?** No empty or generic place: each thing shows who used it and for what.

### Reference object: the owner's tablet (2026-12-24)

Picture: `Documentation/Referans/sahibin_tableti.jpg` (AI-generated with Google Gemini, directed by Alpis Bayram). It is the measuring stick for every panel, box, console and hand tool.

| Part | What it is | Colour measured on it (sRGB) |
|---|---|---|
| Body | Thick cast box, matt warm cream paint, rounded corners | 212 208 193 |
| Edges | Paint gone only at corners, lips and screw recesses; grey metal below | not measured |
| Screen | Set deep behind a bevelled frame; dark ink on a pale grey-green ground | 213 210 189 |
| Keys | Black, dished, square, one short engraved word each | 61 60 59 |
| Hook-and-loop strips | Stitched, worn, where a hand or a wall holds it | 170 163 146 |
| Lamps | Small windows; the only warm light on the object, lit for a reason | amber |

Rules taken from it:
1. **Heavy and made to be held.** Visible screws, a metal guard beside every toggle switch, one real connector. Every part has a job.
2. **One body colour, one dark, one metal, one accent.** The accent (amber, hazard stripe) covers very little of the surface.
3. **Wear sits where hands and corners are.** Large flat areas stay nearly clean. Evenly spread chips or patches look like camouflage and are wrong.
4. **Dirt is thin and collects in corners.** No brown filter over everything.
5. **The screen is quiet.** Thin line drawing, a few large numbers, much empty ground. No glow, no boxes in boxes.
6. **Type is small, plain, engraved or stencilled,** and always names something that is there.

## İki sınır (Ay Donanım, 29 Aralık 2026)
- **Pürüz (dokunun alfası) 0,27-0,32 arasında durmaz:** oda malzemesi 0,30'un altını parlak, üstünü mat okur; sınırda gezinen beton kurt yeniği gibi görünür. Metal bandı 0,225-0,268'dir. Boya, taş, ahşap: en az 0,33.
- **Işık haritasının payı göze göre verilir:** zemin ve göz hizası büyük, çatı ve üst raflar küçük ada alır (`pay_`, `Tools/a9_oda_pisir.py`). Yoksa eşya havada durur.
- **Kapalı parçanın her yüzü dışa bakar** (`disa`): içeriden görünmeyen yüz ters dönerse dışarıdan saydam olur.
