# Lunar environment: research

Date: 22 December 2026. Status words used in all lunar documents: **Implemented**, **Tested** (editor `-game` run), **Verified** (packaged build), **Planned**, **Blocked**.

## Priority 1: official data (used)

| Source | What it is | Resolution | Address | Use in Aether9 |
|---|---|---|---|---|
| LROC colour map, CGI Moon Kit | Real global colour of the Moon | 8192 x 4096, 16 bit | https://svs.gsfc.nasa.gov/4720 | Orbit globe colour (Implemented) |
| LOLA GDR `LDEM_16` | Laser altimeter height, whole Moon | 5760 x 2880, 16 px per degree | http://imbrium.mit.edu/DATA/LOLA_GDR/CYLINDRICAL/IMG/ | Orbit globe normal map (Implemented) |
| LROC NAC DTM `APOLLO15_2` | Stereo height model of Hadley Rille and the Apollo 15 plain | 5 m per pixel, 10673 x 2984 | https://data.lroc.im-ldi.com/lroc/view_rdr/NAC_DTM_APOLLO15_2 | Landing region terrain (Implemented) |
| LROC NAC orthophoto, same product | Photograph fitted to the height model | 5 m per pixel (1.2 m also exists) | same page | Broad brightness of the ground (Implemented) |

Studied and not used: SLDEM2015 (https://pgda.gsfc.nasa.gov/products/54), USGS LOLA points, SVS 5001 near-side mosaic. They add nothing at the scales the player sees.

**Failed download, recorded:** the displacement TIFFs on the SVS page arrive as JPEG previews of about 100 KB. The PDS copy of the same LOLA data was used instead.

NASA images are generally not subject to copyright in the United States. NASA must be named as the source, its logos may not be used and no endorsement may be implied (https://www.nasa.gov/nasa-brand-center/images-and-media/). The LROC page states no separate terms.

## Priority 2: Fab listings named by the owner

The public pages hide the price from a visitor who is not signed in, so **no price is stated here**. None was bought or imported.

| Listing | Facts on the page | Decision |
|---|---|---|
| Brushify Moon Pack (JoeGarth) | UE 5.4+, 4K rock and 8K distance textures, 5 LODs per mesh, 1,000 to 80,000 vertices | Best candidate if the owner wants to buy one. Needs a Landscape actor; our terrain is static mesh |
| Moon Landscape (DevTon Studio) | Landscape master material, 4K textures, displacement | Not suitable: material for a Landscape actor, displacement cost |
| Moon Environment (OpenWorlds Horizon) | UE 5.2+, six levels, 16 km2, Nanite and Lumen tags | Rejected: the project runs with Nanite and Lumen off |
| Lunar Landscape (OpenWorlds Horizon) | 4033 x 4033 height map, Nanite tessellation | Rejected for the same reason |
| Moon Terrain Crater 1 and Flat 1 (Desertsage) | 8K colour and normal, for medium and far shots | Not needed: real height data covers the same distance |

**Blocked:** signing in to Fab (owner's Epic account) to see prices or add a free item. Nothing in the result depends on it.

## What real lunar photographs show, and what follows

- The ground is dark. Brightness depends mostly on the angle between Sun and viewer: it brightens when the Sun is behind the viewer (opposition effect).
- There is no air, so shadows are black and distant hills are as sharp as near ones.
- Fresh craters are bright with raised rims, old ones are shallow and soft. Most craters are old.
- Rocks lie around fresh craters, not evenly.
- Landing dust leaves as thin, flat, fast sheets and stops at once when the engine stops.
