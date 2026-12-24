# AETHER9 — Mars Descent Vehicle Cockpit Asset Library

**Project:** Aether9 Crewed Mars Landing Spacecraft  
**Target Engine:** Unreal Engine 5 (5.3 / 5.4+ compatible)  
**Real-World Scale:** `1 Unreal Unit = 1.0 cm` (Metric, Z-Up in UE5)  
**Art Direction:** 1960s–1970s Apollo & Soviet industrial aerospace hardware fused with believable near-future Mars descent instrumentation. Maintained operational spacecraft with subtle wear—no exaggerated rust, no holograms, no glossy minimalist UI.

---

## Folder Structure

```text
Aether9_MarsCockpit_AssetLibrary/
├── README_AssetLibrary.md                  # This integration & standards guide
├── 01_Documentation/
│   ├── Asset_Master_Manifest.csv           # Full modular inventory, LODs, collisions, dimensions (cm)
│   ├── Instrumentation_Typography_Spec.md  # All 20 Mars landing instruments, ranges, CRT & warning specs
│   ├── UE5_Materials_and_Shaders.md        # PBR ranges, ORM packing, glass, decals & wear guidelines
│   └── UE5_Blueprint_Interaction_Spec.md   # Rigging pivots, travel/rotation limits, animations
└── 02_Blender_Export_Scripts/
    └── export_aether9_ue5.py               # Automated Blender FBX exporter (cm scale, UCX_, pivots)
```

> **Note on Binary Assets:** Sculpted binary `.fbx` meshes and 4K/8K baked `.png` Substance texture sets are authored in Blender/Maya and Substance 3D Painter using the specifications in this package and the companion photorealistic reference plates generated in chat.

---

## UE5 Naming Conventions

| Prefix | Asset Type | Example |
| :--- | :--- | :--- |
| `SM_` | Static Mesh | `SM_A9_Cockpit_Shell_Main` |
| `SK_` | Skeletal Mesh | `SK_A9_PilotSeat_Harness` |
| `UCX_` | Convex Collision Mesh | `UCX_SM_A9_Console_Center_01` |
| `M_` | Master Material | `M_A9_Metal_Brushed_Master` |
| `MI_` | Material Instance | `MI_A9_Aluminum_Brushed_Panel` |
| `T_` | Texture Map | `T_A9_Dashboard_Main_4K_ORM` |
| `BP_` | Interactive Blueprint | `BP_A9_ToggleSwitch_Guarded` |
| `RT_` | Render Target (CRT/Display) | `RT_A9_Radar_TRN_Display` |

---

## Texture Channel Packing (ORM Standard)

To minimize texture memory inside Unreal Engine 5:
- **BaseColor (`_D` / `_BC`)**: sRGB **ON**, `.png` 8-bit
- **Normal (`_N`)**: Linear (sRGB **OFF**), **DirectX Y- (Green flipped for UE5)**, `.png` 16-bit
- **ORM (`_ORM`)**: Linear (sRGB **OFF**), `.png` 8-bit
  - **R**: Ambient Occlusion (AO)
  - **G**: Roughness
  - **B**: Metallic
- **Emissive (`_E`)**: sRGB **ON**, used for backlit gauges, annunciator lamps, and CRT phosphors.

---

## Recommended Resolution Tiers
- **Hero Interactive Assets (Dashboard, Flight Computer, Sticks, Throttles, Gauges, Windows):** `4K` default / `8K` optional hero close-up tier.
- **Secondary Structural Panels (Overhead, Side Racks, Storage, Seats):** `4K` texel density target (`10.24 px/cm` to `20.48 px/cm`).
- **Micro Hardware (Switches, Knobs, Fasteners, Circuit Breakers):** Packed onto shared `4K` Trim/Atlas Sheets (`T_A9_Hardware_Atlas_4K_*`).

---

## Original Fictional Branding
- **Vehicle Designation:** `AETHER9 — MDV-04 "ARES"`
- **Manufacturer Stencil:** `AETHER9 AEROSPACE SYSTEMS`
- **Serial Format:** `A9-MDV-XXXX-R0X` (e.g., `A9-MDV-1042-R03`)
- **Strict IP Policy:** Zero NASA logos, zero Apollo worm/meatball marks, zero protected agency mission patches.
