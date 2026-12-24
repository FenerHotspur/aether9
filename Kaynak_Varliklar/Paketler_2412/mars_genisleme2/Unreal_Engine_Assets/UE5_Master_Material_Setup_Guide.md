# UE5 Master Material Setup Guide (Aether9 Mars Expansion II)

1. **`M_Mars_Landscape_SlopeBlend`**
   - Layer 1 (`IronOxide_Regolith`): Flat plains (Slope < 22°).
   - Layer 2 (`Basalt_Volcanic`): Mid-slopes & dark sand basins.
   - Layer 3 (`Sedimentary_Strata_Layered`): Steep canyon walls (Slope > 35°), world-aligned Z triplanar projection to eliminate UV stretching.
   - Macro Variation: Multiply world-space noise (`0.002` scale) over albedo to break up tiling at drone altitudes.

2. **`M_Mars_Rock_Instanced`**
   - Uses `T_*_Albedo`, `T_*_Normal`, `T_*_Roughness`, `T_*_AO`.
   - Adds **Up-Vector Dust Accumulation**: `lerp(RockAlbedo, DustColor, saturate(VertexNormalWS.Z - DustThreshold))`.
   - Zero tessellation; relies on crisp normal maps + LOD1/LOD2 for RX 560X 4GB performance.

3. **`M_Mars_Sky_Scatter`**
   - Non-volumetric gradient sky dome driven by `Mars_Sky_Presets.json` RGB vectors + directional sun disc (`0.35°` angular diameter) + Mie forward-scattering blue sunset halo.

4. **`M_Mars_Dust_Vortex`**
   - Unlit/masked soft-alpha billboard sheet using `Dust_Opacity_Noise_512.png` with dual-scrolling UV panner. Zero expensive raymarching.
