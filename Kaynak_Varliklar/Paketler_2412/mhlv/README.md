# PROJECT: AETHER9 — Human Mars Landing Vehicle (MHLV) Asset Library v1.0

Welcome to the Aether9 MHLV starter-to-production asset pack, engineered with real-world aerospace proportions and **AMD Radeon RX 560X (4GB)** Unreal Engine 5 compatibility.

## Folder Structure
- `Meshes/Exterior/` — 18 modular exterior GLB & OBJ assets (including `SM_MHLV_FullAssembly`)
- `Meshes/Propulsion/` — Main engine assembly, 4x engine cluster, propellant manifold
- `Meshes/Interior/` — Cockpit console, crew seat, compartment shell, ECLSS rack, power rack, airlock, workstation
- `Meshes/Cameras/` — Multi-lens aerospace camera housing
- `Meshes/LODs/` — `LOD0`–`LOD3` for `SM_MHLV_FullAssembly`
- `Meshes/Collisions/` — `UCX_*` collision hulls
- `Textures/` — 16 seamless PBR materials × 6 maps (BaseColor, Normal, Roughness, Metallic, AO, Height) + `materials_ue5.json`
- `TechnicalDrawings/` — 7 NASA-style blueprint PNGs + 1 PBR swatch contact sheet
- `ConceptRenders/` — Photorealistic exterior & cockpit concept renders
- `Blender/` — `build_aether9_mhlv_blender.py` master scene builder & FBX exporter
- `UnrealEngine5/` — `ue5_import_and_materials.py` + `UE5_RX560X_Optimization_Guide.md`
- `LandingSequence/` — 16-stage EDL state machine JSON
- `Documentation/` — `Asset_Manifest.json/csv`, `camera_profiles.json`, `Cinematic_Scenes_Spec.md`, `QC_Verification_Report.md`
