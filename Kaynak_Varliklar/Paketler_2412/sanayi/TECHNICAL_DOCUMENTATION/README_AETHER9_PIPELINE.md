# PROJECT AETHER9 — LUNAR & MARTIAN INDUSTRIAL ASSET LIBRARY (UE5)

## Package Contents
- **LUNAR_EXCAVATION/** — `SK_A9_LunarExcavator_RASSOR.obj`, `UCX_` collision hull, flagship Hasselblad-style exterior render.
- **MARTIAN_EXCAVATION/** — `SK_A9_MarsMiningExcavator.obj`, flagship Martian mining & core-drill render, actuator macro close-up.
- **REGOLITH_PROCESSING/** — `SM_A9_RegolithBucketDrum.obj`, `SM_A9_ScrewConveyor_Module.obj`, exploded bucket-drum engineering render.
- **INDUSTRIAL_POWER/** — `SM_A9_FSP_40kWe_Reactor.obj`, `SM_A9_LunarSolarArray_Vertical.obj`, lunar FSP outpost wide render.
- **INDUSTRIAL_FACILITIES/** — Martian mining & conveyor facility wide render, modular variant specifications (operational + damaged).
- **SOIL_PHYSICS/** — `lunar_regolith_physics.json`, `martian_regolith_physics.json` (real NASA LHS-1/LMS-1/MGS-1/BP-1 engineering values).
- **ELECTRICAL_VFX/** — `vfx_niagara_vacuum_vs_mars.json` (14 core Niagara systems differentiated by vacuum vs 610 Pa CO2).
- **VEHICLE_ANIMATIONS/** — `aether9_rig_and_anim_specs.json` (bone hierarchies, IK targets, 15 animation sequences).
- **PBR_MATERIALS/** — 512x512 tileable procedural preview PBR sets (BC, N, R, M, AO) for 6 core Aether9 materials.
- **UE5_BLUEPRINTS/** — `master_asset_catalog.csv` / `.json` (54+ industrial assets) & `ue5_import_and_setup.py`.

## UE5 Import Checklist
1. Import `.obj` meshes at **Scale = 100.0** (Meters -> Unreal Centimeters), Z-Up.
2. Enable **Nanite** only for static rigid architecture, hoppers, pipes, and terrain rocks; keep **Skeletal Meshes** non-Nanite for articulating excavators, arms, and cable spools.
3. Pack Roughness/Metallic/AO into an `ORM` texture for shader efficiency.
4. Set Lunar `SkyAtmosphere` OFF and directional sun to `130,000 lux` with `0.53 deg` source angle for authentic pitch-black crater shadows.
5. Set Martian `SkyAtmosphere` Rayleigh/Mie scattering to salmon-ochre dust optical depth with `2-7 m/s` surface wind Niagara ribbon emitters.
