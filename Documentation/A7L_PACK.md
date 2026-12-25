# Suit and locker pack (owner, 25 December 2026, 04:41)

Five pictures (AI-generated, directed by Alpis Bayram) with prompts. `Kaynak_Varliklar/Paketler_2412/apollo_a7l/`.
**State (25 December, 05:12): the locker with suit, helmet and two doors is modelled from the picture and stands in HAB-01, seen in the editor game.** Doors open by hand; the spare helmet replaces a cracked visor and comes back after 24 base hours. **08:55: the coverall is on all nine crew bodies (`Tools/a9_tulum.py`) and the crew surface suit is rebuilt after picture 02 (`Tools/a9_mr_mesh.py`): both seen in the editor game.** The visor keeps its own rounded rectangle, and the chest box is mechanical. The visible cooling garment is not built. The pack holds pictures and prompts, no meshes.

**25 December, 10:05: the cooling garment (picture 03) is modelled (`Tools/a7l/sogutma.py`, 26,000 triangles) and hangs on the wall beside the locker; seen in the editor game (10:56).**

NASA emblem, US flag and the NASA/Apollo lettering are replaced by the Aether-9 mission patch, plain cloth and `PEL-A9-03` (`Tools/a9_a7l_temizle.py`). `asil/` (originals) stays on the laptop and out of the public repository; only `temiz/` is used. Very small unreadable print on the locker papers gets our own text when the model is made.

| Picture | Planned use | What it does |
|---|---|---|
| 01 Locker | First house on the Moon (beside or in place of the three-bay `SM_AL_Dolap`, which stays until this one is proven) | Opens by hand; empty when you wear the suit; hoses refill oxygen and water, gauges show the real stock |
| 02 Suit | Surface suits of the crew: cloth, hose ports, straps, dusty boots | Dust grows with time outside; brush it before the hatch |
| 03 Cooling garment | Locker, crew quarters | The cooling water of the suit simulation gets a body: a pinched or leaking tube is a cause for a hot suit |
| 04 Coverall | Clothing of the crew indoors: pockets, zips, name strip | Names from the real crew list |
| 05 Helmet | Locker shelf, held in the hand | Gold visor and clear bubble are two separate parts. The view from inside the player's helmet is not changed |

Order: locker with suit and helmet, then coverall, then crew surface suits. Each has to pass the five touch rules.
To check before building: which hose colour is supply and which is return, suit mass, order of putting the suit on.
