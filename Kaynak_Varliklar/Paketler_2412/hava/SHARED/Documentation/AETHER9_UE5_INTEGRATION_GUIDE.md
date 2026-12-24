# Aether9 — Unreal Engine 5 Planetary Weather & Environment Integration Guide

## 1. Grounded Planetary Physics Constants (NASA / ESA References)

| Parameter | Earth | Mars | Moon |
| :--- | :--- | :--- | :--- |
| Surface Pressure | ~1013 mbar | ~6.1–6.35 mbar (seasonal 6.8–9.0 mbar at Viking 1) | Hard vacuum (exosphere only) |
| Surface Gravity | 9.81 m/s² | 3.7 m/s² (~0.37 g) | 1.62 m/s² (~0.165 g) |
| Dominant Atmospheric Scattering | Rayleigh (blue sky, red sunset) | Mie dust scattering (butterscotch/orange sky, blue glow near sunset) | None (pitch-black sky, harsh terminator) |
| Optical Depth (Dust / Clouds) | Cumulus τ ≈ 5–200, Stratus τ ≈ 6–80 | Martian clouds τ ≈ 0.05–3.0; Global dust storms τ up to ~9–10 | N/A |
| Surface Thermal Range | Variable (weather-buffered) | Extreme diurnal swing | Equator 96 K–391 K; Permanently Shadowed Regions (PSRs) ≤ 50 K (coldest ~30 K) |
| Fine Particle / Regolith Size | Liquid drops & ice crystals | Micron-scale oxide dust & basaltic sand | Silty regolith mean 45–100 µm; specific gravity ~2.9–3.4 |

## 2. Dynamic Weather Architecture (`MPC_Aether9_Weather`)

All Niagara systems and surface materials read from a single Material Parameter Collection (`SHARED/Materials/MPC_Aether9_Weather_Schema.json`). Switching planets updates atmospheric tint, scattering halo, gravity vector, and locks unsupported modes:
- **Moon Guardrail**: Keep `RainIntensity = 0`, `SnowIntensity = 0`, `CloudCoverage = 0`, `FogDensity = 0`, `WindSpeed_mps = 0`. Only trigger ballistic regolith ejecta (landing PSI plumes, rover wheel kick-up, micrometeorite impacts) using lunar gravity `Z = -162 cm/s²`.
- **Mars Guardrail**: Suppress dense rain/lightning. Drive dust storms using `DustConcentration` and `FogDensity` with Mie forward-scattering blue glow near the Sun disk. Dust devils have no Coriolis preference (randomly cyclonic or anticyclonic) and can reach diameters > 60 m (Perseverance recorded a 210 ft / ~64 m vortex).

## 3. Niagara System Recipes

1. **NS_Earth_Rain_System**: Velocity-aligned sprites using `S_RainStreak_1x1.png`, GPU sim, collision depth-buffer kill with decal/ripple spawn using `T_RainRipple_Normal_Tile.png`.
2. **NS_Earth_Blizzard_Snow**: SubUV 4x4 using `S_Snowflake_4x4_Atlas.png`, Curl Noise turbulence scaled by `WindSpeed_mps`, gentle gravity (`-90` to `-180 cm/s²`).
3. **NS_Earth_Lightning_Bolts**: Sprite/Ribbon emitters using `S_LightningArc_1x4.png`, burst triggered by `LightningFrequency_per_min`, paired with transient `PointLight` flash inside Volumetric Cloud layer.
4. **NS_Mars_DustWall_And_Devil**: GPU ribbon/sprite stack using `S_DustPuff_4x4_Flipbook.png` (4x4 SubUV), tinted rust-ochre (`#B06035`), low density soft fade at edges to preserve thin-atmosphere translucency.
5. **NS_Moon_PSI_LandingPlume**: Dual-emitter GPU system triggered by engine nozzle height above ground trace: (a) radial high-velocity fine dust sheet (`100+ m/s` silt order) + (b) ballistic pebble ejecta following pure parabola under `-162 cm/s²` gravity with zero drag.

## 4. Reference Source & Licensing Matrix

| Source / Institution | Usage in Aether9 | Licensing Note |
| :--- | :--- | :--- |
| NASA Media Library / SVS / JPL | Scientific & visual look-dev reference | Generally not copyrighted in the US for non-commercial/educational use; check third-party credits and avoid NASA logo misuse. See: https://www.nasa.gov/nasa-brand-center/images-and-media/ |
| ESA Image & Video Library | Scientific & visual look-dev reference | Free for informational/editorial/educational use with `©ESA` credit. **Commercial use (e.g., commercial games) requires separate written authorization** unless explicitly CC BY-SA 3.0 IGO. See: https://www.esa.int/terms-and-conditions/terms-and-conditions-for-images-and-videos |
| Generated Aether9 Assets (this package) | Original look-dev references, procedural PBR/VFX textures, HLSL & JSON schemas | Original generated content delivered directly for Aether9 integration. |
