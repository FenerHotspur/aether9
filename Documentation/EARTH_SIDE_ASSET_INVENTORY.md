# Earth-side asset inventory

Checked 22 December 2026. "Not stated" means the page that was read does not give the value. Prices on Fab are hidden without an Epic sign-in, so a Fab price is "not visible", never a guess. "Integrated" means the asset is in the project and used by the launch sequence. Test results are in `EXPEDITION_IMPLEMENTATION_REPORT.md`.

## 1. Free and ready to use

Nothing found was ready to use without conversion. Free Fab packs need the owner's Epic sign-in, so they are listed in section 3 or 4.

## 2. Free, converted and integrated

Source for all four: https://github.com/nasa/NASA-3D-Resources. The repository README describes the material as "free and without copyright". NASA media guidelines still apply: no insignia and no implied endorsement. The original textures carry flags, "USA" and the agency emblem, so **no original texture is used**. Files are Draco-compressed GLB. They were opened with gltf-transform and rebuilt by `Tools/a9_ed_mesh_uret.py`.

| Asset | Original triangles | In game | Original textures | Animation | Blueprint / Niagara | Use in Aether9 | Status |
|---|---|---|---|---|---|---|---|
| Saturn V | 34,814 | Cut into six separating parts: 32,486 / 2,664 / 1,224 / 312 / 992 / 672, with 3 LODs above 3,000 triangles. Upper-stage engines and bulkheads were added | 4 at 1000x1000 | None | None | The launch vehicle, real height 110.6 m | Integrated |
| Mobile Launcher (assembled) | 19,296 | 17,474 tower and 1,822 swinging access arm | 2 at 512x512 | None | None | Launch tower. The arm swings away before ignition | Integrated |
| Vehicle Assembly Building | 6,458 | 6,458 | 400 and 1768 | None | None | Skyline, 5.4 km from the pad | Integrated |
| Crawler | 279,800 | 20,985 | None | None | None | Parked on the crawlerway | Integrated |

Performance concerns: the crawler and first stage are too heavy as supplied, so they are decimated or have LODs. Nothing needs Nanite or Lumen.

## 2b. Free, researched and not used

| Asset | Source | Triangles | Why not |
|---|---|---|---|
| Space Shuttle A to D, External Tank, Solid Rocket Booster | Same repository | 6,326 and 4,136 for tank and booster | Wrong decade. The mission is set in 1969 |
| Gemini and Mercury spacesuits | Same repository | 114,067 and 110,252 | Not rigged. Standing still beside a rocket they would look like mannequins |
| Astronaut, EVA suit, Advanced Crew Escape Suit | Same repository | 6,381 / 6,430 / 88,872 | Shuttle era, not rigged |
| Agena, Gemini, Apollo Lunar Module | Same repository | 31,290 / 38,840 / 97,588 | The game already has its own lander; the others are not part of the story |
| Apollo 11 Command Module scan | https://sketchfab.com/3d-models/apollo-11-command-module-combined-372bb6781922471cada4e0a9bd5c61fb | 721,400 | Marked CC0 on Sketchfab, but far too heavy for 4 GB. Download needs a sign-in |
| Fuel tanker (animasterstudio) | https://www.cgtrader.com/3d-models/car/suv/typical-fuel-truck | 26,541 polygons | Free, royalty-free license. Download needs a sign-in, and nothing on the page dates it to the 1960s |
| NASA historical sounds | https://www.nasa.gov/historical-sounds/ | Not applicable | Real mission recordings contain real astronauts and callsigns. Aether 9 is fictional, so all launch sound is made for the game |
| Poly Haven, ambientCG | https://polyhaven.com , https://ambientcg.com | Not applicable | Both sites are blocked from the build workspace. Ground, paint and concrete are procedural materials instead |

## 3. Commercial, worth considering

Nothing was bought. These need the owner's decision, sign-in and payment.

| Asset | URL | Price | License | Engine | Content as described | Recommended use | Concern |
|---|---|---|---|---|---|---|---|
| Saturn V with Apollo spacecraft and launch tower (stephendowdy) | https://www.cgtrader.com/3d-models/space/spaceship/saturn-v-launch-vehicle-with-apollo-spacecraft-and-launch-tower | Not recorded | Check at purchase | Not stated | Separate stages, engines, lunar module, tower with swing arms, 4K textures | Best single upgrade for close shots | Needs LODs and new markings |
| Apollo Saturn V Rocket (Unity Asset Store) | https://assetstore.unity.com/packages/slug/91229 | $59.99 | Single Entity | Unity | Rocket, pad, red tower, sky dome, made for mobile and VR | Lighter option | Check that the license allows use outside Unity |
| Rocket VFX | https://www.fab.com/listings/af9649ae-dd50-42b7-844c-38c92f6dc989 | Not visible | Fab | UE5 | 20 effects, 23 textures at 4K and 8K, animated parachutes | Launch smoke | The seller says the smoke is made for cinematic or fixed cameras |
| Starship Thrusters VFX | https://www.fab.com/listings/e251f51e-316a-431f-a4e4-5706fbb44663 | Not visible | Fab | UE5 | 40 Niagara effects with distance culling, including a pad ignition. No sound | Launch and staging | Not tested on RX 560X |
| Rocket Launch Site, 500+ assets | https://www.fab.com/listings/0dec9fe7-1f9c-4a58-8bc4-a3c3753fa7a9 | Not visible | Fab | Not recorded | Modular launch site with 32 launch vehicles | Ground buildings and equipment | Check the art style before buying |
| Kennedy Space Center Launch Complex and Endeavour | https://www.fab.com/listings/b9407900-d7a7-40cf-9792-1c48a9d8b727 | Not visible | Fab | UE, Unity | Shuttle stack and pad | None | Shuttle era |
| Realistic Astronaut, rigged and animated | https://www.fab.com/listings/ae73924d-ee0f-40c8-bb4a-00db4b4215c1 | Not visible | Fab | UE5 | Rigged, animated astronaut | Crew walk-out scene | Not an Apollo suit |

## 4. Unsuitable or incompatible

| Asset | URL | Reason |
|---|---|---|
| Saturn Apollo and Mobile Launcher (TurboSquid) | https://www.turbosquid.com/3d-models/3d-saturn-apollo-launch-mobile-launcher-model-1353899 | Editorial use only, 2,981,408 polygons, listed at $519 |
| Apollo 11 A7L Spacesuit Rigged | https://www.cgtrader.com/3d-models/character/sci-fi/apollo-11-space-suit-rigged | Editorial license, $75. Not allowed in a commercial game |
| Rocket Launch VDB Effects Pack | https://forums.unrealengine.com/t/one-studio2-rocket-launch-vdb-effects-pack/2616439 | Volumetric smoke. Too heavy for an RX 560X |
| Fire truck packs, fully driveable | https://www.unrealengine.com/marketplace/en-US/product/fire-truck-ladder-driveable | Modern vehicles, and not moved to Fab by the seller |

## Made for this project

Built by scripts in `Tools/`, so there is no outside license.

| Asset | Triangles | Use |
|---|---|---|
| Tanker, fire truck, van, crane truck in 1960s shapes | 1,744 / 1,116 / 972 / 1,608 | Pulled back to the perimeter road, as before a real launch |
| Fuel sphere, floodlight mast, water tower, control building | 2,212 / 168 / 400 / 120 | Launch site |
| Launch site ground, 18 km across | 2,208 | Pad mound, crawlerway, roads, lagoons, scrub |
| Two bushes, up to 1,400 instances | 104 / 64 | Vegetation, culled at 1.1 km |
| Rocket flame, vacuum plume | 3,456 / 1,920 | Every engine in the mission |
| Smoke, steam and water | 84 camera-facing cards | Venting, water deluge, flame trench, flight trail |
| Rocket roar outside and in the cabin, ignition, staging, docking, footsteps | Synthesised | Launch, docking, Moon walk |
| 45 radio lines | Kokoro-82M, Apache-2.0 | Mission control and crew |

## What is still missing

- **People on the ground.** No free, rigged, animated 1960s launch crew was found. The pad is empty at launch, which is also what really happened: it was cleared for kilometres. Mission control staff appear in the existing film "The Room".
- **Support aircraft.** Not found under a usable free license.
- **Filmed smoke.** The launch cloud is a shader on cards. A commercial flipbook pack would look better close up.
