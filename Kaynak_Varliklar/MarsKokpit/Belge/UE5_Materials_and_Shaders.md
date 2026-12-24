# AETHER9 — UE5 PBR Materials, Shaders & Microdetail Specification

Every asset maintains the aesthetic of a **well-maintained, operational spacecraft prototype**—subtle finger-oil darkening on switches, micro-abrasions on chamfered painted edges, faint lens reflections, and crisp serial plates. Avoid heavy rust or peeling derelict grime.

## Master Material PBR Reference Table

| Material Instance | Metallic | Roughness Range | Albedo (sRGB Hex Range) | Microdetail / Normal Notes |
| :--- | :---: | :---: | :--- | :--- |
| `MI_Aluminum_Brushed` | `1.0` | `0.24 – 0.42` | `#B8BCC0` – `#CFD3D6` | Fine directional brushed grain (`scale 8–12x`), light chamfer edge wear. |
| `MI_Aluminum_Anodized_Dark` | `0.88 – 0.95` | `0.32 – 0.50` | `#2B2E33` – `#3D4249` | Satin bead-blasted bump, slight gloss around fastener recesses. |
| `MI_AerospaceSteel_Slate` | `0.15 – 0.35` | `0.55 – 0.78` | `#4A525A` – `#5B646E` | Hammered/orange-peel aerospace enamel paint; bare metal edge reveal via mask. |
| `MI_Bakelite_Black` | `0.0` | `0.18 – 0.38` | `#171615` – `#242220` | Subtle glossy polish where crew fingers grip switch/joystick crowns. |
| `MI_RubberSeal_Black` | `0.0` | `0.72 – 0.88` | `#1B1C1E` – `#27292C` | Matte vulcanized rubber molding seams; light reddish Mars dust trapped in crevices. |
| `MI_WornPlastic_Keycap` | `0.0` | `0.35 – 0.62` | `#C8C2B4` – `#9B9588` | Slight yellowing, rubbed-smooth center concavity on keypad digits. |
| `MI_Fabric_Olive` | `0.0` | `0.82 – 0.95` | `#565B46` – `#6A7057` | Heavy ripstop/Nomex weave normal map, subtle compression creases in seat pan. |
| `MI_Leather_Trim` | `0.0` | `0.48 – 0.68` | `#3A2D24` – `#4E3D31` | Fine grain bump, stitched border normal decal. |
| `MI_SapphireGlass_Scratched` | `0.0` | `0.04 – 0.14` | Translucent (`IOR 1.52`) | Thin-film reflection, micro-scratch roughness breakup, corner dust gradient mask. |
| `MI_Anodized_Red` | `0.85` | `0.28 – 0.44` | `#8F1D1D` – `#B32626` | Reserved strictly for `ABORT` / `MASTER WARN` critical controls. |

## Glass Window Shader Setup (UE5)
1. **Material Domain:** `Surface`, **Blend Mode:** `Translucent`, **Lighting Mode:** `Surface ForwardShading`.
2. Layer dual-pane parallax reflection using a subtle `InteriorCubemap` or `SceneCaptureCube` dimmed to `8–12%` opacity.
3. Drive edge dust accumulation using a `UV` border mask tinted with Martian ochre (`#A65E3E`), keeping center pilot sightlines crystal clear.

## Decal & Marking Standards
- **Stencils & Serial Plates:** High-res alpha decal sheets (`T_A9_Decals_4K_BC` / `_N`) covering part numbers (`A9-MDV-XXXX`), torque marks (red lacquer witness stripes on bolts), and hazard caution striping (`#D4A017` / `#191919`).
