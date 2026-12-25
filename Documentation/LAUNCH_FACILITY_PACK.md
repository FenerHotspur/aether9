# 1969 launch facility pack (owner, 25 December 2026, 11:07)

Six pictures (AI-generated, directed by Alpis Bayram) with prompts, for Cape Halcyon, Launch Complex 9. `Kaynak_Varliklar/Paketler_2412/tesis_1969/`. Originals stay on the laptop and out of the public repository: they carry NASA marks and "Complex 39". In the game every sign says Cape Halcyon and Launch Complex 9, and vehicles carry no emblem.

State (25 December, 12:35): **05 and 02 are in the game** and were looked at in the running editor game. They ship with demo v40. The others are not started.

| No | Picture | Where | Purpose |
|---|---|---|---|
| 05 | Blast doors and exit tunnel | New start of the walk to the rocket | From dark concrete into the open air; the rocket stands at the end of the road. First to be built |
| 02 | Underground corridor | Before the tunnel, later | Clock with the real countdown time, signs, extinguisher box |
| 04 | Equipment room, freight elevator | Later | Switchgear with real states of the pad: power, water, purge |
| 01 | Firing room | Mission Control at the Cape (console exists as an idea in ACIK_ISLER) | A desk with a job in the countdown: poll, hold, release |
| 03 | Briefing room | Before the mission | Weather and flight plan on paper and chalkboard instead of a menu page |
| 06 | Pad from the road | Cape Halcyon: slope of the pad, road, fence, gate house, vans | Colour and wear reference for the outside |

## To check
- Vans and pickups must not look like one real model of a real maker.
- Flame trench, slope and crawler way exist already; the picture is used for surface and dirt.
- Crowds: 01 and 03 show 12 to 25 people. RX 560X carries about six of our figures. Fewer people, or backs far away in simple form.

## Built: corridor and exit tunnel
- **Way:** start in the corridor (x -50.6 m), 18 m to the door PAD TUNNEL, 34 m of tunnel, gate, van at 16 m. Reaching the van: fade, deck of the launcher. Enter / A skips. `a9.Sefer tunel X Y` puts the player there (test).
- **Textures:** the owner's pictures 02 and 05 are unfolded onto planes (vanishing point and known sizes): `Tools/a9_kr_doku.py`, `Tools/a9_tn_doku.py`. NASA and "39" are replaced by Cape Halcyon and LC-9. The dials of the switchgear are redrawn with values that fit together: 480 V, 212 A, 0.85, 150 kW, 60 Hz.
- **Light:** Cycles, 6 diffuse bounces, own UV set: `Tools/a9_tn_pisir.py`. Lamps in RGB, sky for the dark morning in A; a second texture holds blue sky, light from the grass and the bounce of the sun. The direct sun, the mirror image of lamps, sky and sun, and the dusty shaft are calculated per pixel in `Tools/a9_tn_kur.py`. No Lumen, no real lights.
- **Gain, honest:** daylight inside the tunnel is shown twice as bright as calculated, because the eye adapts and the screen does not.
- **Eyes:** from inside, the outside is 1.25 stops brighter; it settles within seconds at the gate.
- **Clock:** 09:20 on a clear launch day, 05:40 before dawn; it runs.
- **Sound:** steps with the echo of a concrete tunnel, 120 Hz hum of the lamps (60 Hz mains), birds by day only. All synthesized.
- **Position:** the gate stands 330 m from the rocket, on the side where the morning sun (yaw 215, 12 degrees) comes in from the front left.
- **Measured** (editor game, 1280x720): graphics card 5.1 to 5.6 ms. Package at 1920x1080: see OlcumSonuc of v40.

## Prop pack (owner, 25 December, 11:18) and site pack (11:19)
Fourteen props: fire cabinet, clock, three signs, fire door, fluorescent lamp, switchgear, pipes and duct are used in the corridor. Telephone, ashtray and mug, filing cabinet, desk, chair, console, chalkboard and stairs wait for the briefing room and the firing room. On the chalkboard two of the formulas are not real physics; they will be written correctly.
Six outside parts: gate house, liquid oxygen sphere, gate with fence, light tower, van, pickup. The van in the game is still our older, simpler model.

## Open
- The fire cabinet cannot be opened yet. No loose things to pick up in the corridor.
- Nobody has walked the way by hand.
