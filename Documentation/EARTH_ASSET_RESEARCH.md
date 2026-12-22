# Earth: asset research

Date: 22 December 2026.

| Candidate | Facts found | Licence | Decision |
|---|---|---|---|
| NASA Blue Marble Next Generation, July 2004, topography and bathymetry | 21600 x 10800 | NASA, credit required | **Integrated** (surface) |
| NASA Blue Marble clouds, 2002 | 2048 x 1024 works; the 8192 file no longer opens on the NASA server | NASA, credit required | **Integrated** (cloud sphere) |
| NASA Black Marble 2016, grey | 13500 x 6750 | NASA, credit required | **Integrated**, reduced to large cities only |
| Fab: [FREE] Planet Project for UE5 | 8K NASA textures, volumetric clouds and air; the page names both 5.3/5.4 and 5.6/5.7 | Not shown on the page | Not integrated: needs the owner's Epic sign-in, volumetric clouds are too heavy for 4 GB, same NASA textures |
| Fab listing 2ee6c4d5 (80K Earth) | Asks for a 12 GB RTX 3080 class card and a 3000 to 10000 MB texture pool | Not shown | Rejected: our whole budget is 450 MB |
| SweetAtmosphere (GitHub) | Single scattering, no UE version stated | MIT | Not integrated: unknown engine version, a plugin for an effect that needs a few pixels at our size |
| sebh/UnrealEngineSkyAtmosphere (GitHub) | Reference code for the engine's own sky | MIT | Studied only. The engine sky colours the whole scene; the Moon has no air |
| Pixel Lab free globe blueprint | UE 5.2, CC 4.0 textures | mixed | Not integrated: same NASA textures without the layers we need |

No paid asset was bought. Nothing was downloaded from mirrors.

**Why our own material:** from the Moon, Earth covers 2 to 5 degrees of the sky. All needed effects (day and night, glint, clouds, air) fit in three small unlit shaders without shadow maps, volumetrics or plugins.
