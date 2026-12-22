# Earth Return: external assets log

Checked 2026-12-22. Rule: an asset is listed as integrated only if it exists in the project and is used in the mission. "Not stated" means the source page did not give the value; nothing here is guessed.

## Integrated

| Field | Value |
|---|---|
| Asset name | `Apollo Soyuz.glb` (only the Apollo service module part) |
| Source | https://github.com/nasa/NASA-3D-Resources (folder `3D Models/Apollo Soyuz`, commit `11ebb4ee043715aefbba6aeec8a61746fad67fa7`), linked from https://science.nasa.gov/3d-resources/ |
| License | Free. The repository README says the assets are "free and without copyright". NASA's media guidelines still apply: no NASA insignia, no implied endorsement, acknowledge NASA as source. https://www.nasa.gov/nasa-brand-center/images-and-media |
| UE5 compatibility | Verified by import into this project, UE 5.8 (converted to FBX in Blender) |
| Original polygon count | 32,996 triangles (whole Apollo + Soyuz model) |
| Final triangle count | 9,192 (LOD0, service module plus a front cover disc), 3 LODs |
| Original texture size | 1000x1000 and 403x403 (flag, lettering and hull textures) |
| Final texture size | None. No source texture was imported, so no flag, lettering or logo is in the game |
| Dependencies | None |
| Nanite / Lumen | Disabled / not required |
| Aether9 integration | `/Game/Aether9/EarthReturn/Environments/Meshes/SM_ER_ServisModulu` |
| Mission state | ServiceModuleSep |

## Reviewed, not downloaded

| Asset | Official URL | Why it is not in the project |
|---|---|---|
| Apollo Command Module (Grotex.3D) | https://www.fab.com/listings/346d91e8-dfab-4cbf-a1d4-c3b3a264c622 | Page shows "Buy now" and no price or license terms. Free status **unverified**. Triangle count and texture size not stated |
| Apollo command and service module (Grotex.3D) | https://www.fab.com/listings/b3310b38-be12-44e3-9e43-ef1778de6587 | Same. Page mentions 4K textures. Free status **unverified** |
| Advanced Aircraft Carrier | https://www.fab.com/listings/564f6956-159d-406e-a5f4-0733beb83392 | Described as a *modern* carrier, wrong for 1969. Price not checked further |
| Niagara Examples Pack (Epic Games) | https://www.fab.com/listings/0e188eca-4e54-4fb2-a9ed-d8b8a565e600 | Announced by Epic as free for UE 5.7. Download needs the owner's Epic sign-in. Not required: the effects here are native lightweight Niagara systems |
| Apollo 11 Command Module scan (Smithsonian) | https://3d.si.edu/object/3d/d8c63e8a-4ebc-11ea-b77f-2e728ce88125 | Conflicting terms were found on Smithsonian pages (public domain on one record, non-commercial on another). The combined version is about 721,000 triangles. Rejected until the license is clear |

No free, period-correct Sea King type helicopter, 1960s carrier or Apollo parachute was found on Fab with a verifiable free license. Fab downloads also need an Epic account sign-in, which only the owner can do.

## Built for this project

Made in Blender by `Tools/a9_er_mesh_uret.py`.

| Mesh | Triangles | Status |
|---|---|---|
| `SM_ER_Kapsul` command module | 2,632 | Final proportions (3.91 m base). Exterior is the supplied `A9_REENTRY_Capsule_01`, repeated around the body |
| `SM_ER_IsiKalkani` heat shield | 2,048 | Real spherical radius 4.694 m |
| `SM_ER_Parasut` canopy and lines | 2,376 | Shape computed in the material from the simulated opening ratio |
| `SM_ER_Yaka`, `SM_ER_Toplar`, `SM_ER_Sal` | 4,032 / 2,520 / 1,308 | Collar, uprighting balls, raft |
| `SM_ER_Helikopter`, `SM_ER_Rotor` | 1,708 + 120 | **PLACEHOLDER**: original shape in the style of a 1960s naval rescue helicopter |
| `SM_ER_Gemi` | 328 | **PLACEHOLDER**: distant carrier silhouette, about 1.6 km away |
| `SM_ER_Plazma`, `SM_ER_Okyanus` | 3,136 / 11,904 | Shock layer shell, ocean grid |

Rescue swimmers are **missing**. The radio mentions them, but no figure is shown.

Sounds are synthesized by `Tools/a9_er_ses_uret.py`. Radio voices are Kokoro TTS (Apache 2.0). No recorded historical audio is used.

## Built-in Unreal systems

| System | Use |
|---|---|
| Niagara | Six lightweight (stateless) sprite systems, duplicated from the engine templates `FountainLightweight` and `DirectionalBurstLightweight` |
| Material Parameter Collection | `MPC_EarthReturn` drives sky, ocean, plasma and exposure |
| Static mesh LODs | Capsule, service module, helicopter, collar, balls |
| Water plugin | **Not enabled.** A single unlit ocean material is cheaper on 4 GB VRAM and matches the sky dome at the horizon |
| Sequencer | **Not used.** Shots are chosen in C++ from the mission state, so the camera stays correct when the flight ends differently |
