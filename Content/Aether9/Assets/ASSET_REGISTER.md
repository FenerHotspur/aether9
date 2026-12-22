# Asset register

One list for everything that came from outside the project, 22 December 2026. "Integrated" means the player can see or hear it in the game. Detail lists: `Documentation/EARTH_SIDE_ASSET_INVENTORY.md`, `LUNAR_ASSET_INVENTORY.md`, `EARTH_SOURCE_AND_LICENSE_INVENTORY.md`, `EXTERNAL_ASSETS_LOG.md`, `FREE_ASSET_CATALOG.md`.

**Folders.** The requested categories are used here as headings. Existing assets were not moved: a move changes every reference in maps and code and brings no benefit to the player. New outside assets go under the category folder named in the heading.

NASA licence, all rows marked NASA: free of copyright per https://www.nasa.gov/nasa-brand-center/images-and-media/ ; credit given, no insignia, no endorsement.

| Category | Asset | Source | Licence | Downloaded | Imported | Integrated | Original / used size | Cost | Where in the game |
|---|---|---|---|---|---|---|---|---|---|
| Rockets | Saturn V | https://github.com/nasa/NASA-3D-Resources | NASA | Yes | v18 | v18 | 34,814 / 38,350 triangles in six parts, no source texture | 3 LODs | Launch and stage separation |
| Environments | Mobile Launcher | same | NASA | Yes | v18 | v18 | 19,296 / 19,296 | LODs | Launch tower, swinging arm |
| Environments | Vehicle Assembly Building | same | NASA | Yes | v18 | v18 | 6,458 / 6,458 | Low | Skyline |
| Environments | Crawler | same | NASA | Yes | v18 | v18 | 279,800 / 20,985 | Reduced by 92 % | Beside the pad |
| Spacecraft | Apollo service module | same, `Apollo Soyuz` | NASA | Yes | Yes | Yes | 32,996 / 9,192 | 3 LODs | Earth Return, separation |
| Historical | 37 spacecraft models | same | NASA | Yes | As pictures | v18 | Line drawings, 1024 x 640 | Loaded one at a time | Historical Missions archive |
| Historical | 11 pictures and maps | same, `Images and Textures` | NASA | Yes | As pictures | v18 | 768 x 432 | Loaded one at a time | Historical Missions archive |
| Earth | Blue Marble surface | https://science.nasa.gov/earth/earth-observatory/blue-marble-next-generation/base-topography-bathymetry | NASA | Yes | Yes | Yes | 21600 / 8192 | Streamed | Earth in all views |
| Earth | Clouds | https://science.nasa.gov/earth/earth-observatory/the-blue-marble-true-color-global-imagery-at-1km-resolution/ | NASA | Yes | Yes | Yes | 2048 / 8192 enlarged | Streamed | Cloud sphere |
| Earth | City lights | https://science.nasa.gov/earth/earth-observatory/earth-at-night/maps | NASA | Yes | Yes | Yes | Mask channel | None extra | Night side |
| Moon | LROC colour, LOLA height | See lunar inventory | NASA, GSFC, Arizona State University | Yes | Yes | Yes | 8192 / 4096 | Streamed | Moon from orbit |
| Moon | Hadley Rille height model | See lunar inventory | NASA, GSFC, Arizona State University | Yes | Yes | Yes | 4096 region textures | 3 LODs per tile | Landing site |
| Moon | Regolith texture | https://polyhaven.com | CC0 | Yes | Yes | Yes | 2048 | Streamed | Ground detail |
| UI | Archivo typeface | Google Fonts | SIL Open Font License | Yes | Yes | Yes | - | None | Menus, films |
| Audio | Kokoro-82M voices | https://huggingface.co/hexgrad/Kokoro-82M | Apache 2.0 | Yes | Output only | Yes | - | None | Narrator and radio |
| Cinematics | Nine film pictures | Google Gemini, made by the owner | Owner states commercial rights | Yes | As video | Yes | Original size | One film at a time | Film Archive, briefings |

## Made in the project
Cockpit, lander, astronaut equipment, pad vehicles, particles, all effects and all sounds. Scripts are in `Tools/`.

## Asked for and not found in a usable form
| Need | What was found | What the game does instead |
|---|---|---|
| Rigged Apollo astronaut, free for commercial use | Rigged A7L suits are editorial or paid. NASA's figures have no skeleton | The surface walk is first person. No figure is shown |
| First-person astronaut arms | None free and period correct | Tools act without visible hands |
| Filmed or simulated launch smoke | Fab packs behind sign-in, some paid | Own particle smoke |
| Real mission recordings | https://www.nasa.gov/historical-sounds/ | Not used: they contain real people and callsigns, and the story is fictional |
| Mission patches | NASA insignia are restricted | Not used |
| Mission photographs | NASA's image library is blocked from the build workspace | Drawings made from NASA models |

Nothing was bought and no subscription was started.
