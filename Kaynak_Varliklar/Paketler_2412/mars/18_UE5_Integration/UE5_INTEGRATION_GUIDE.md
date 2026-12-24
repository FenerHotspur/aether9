# Aether9 MARS — Unreal Engine 5 Integration Guide

Target hardware baseline: **AMD RX 560X (4 GB VRAM)** and **Xbox Series S** (with optional scalability up to PC High/Ultra). **Lumen and Nanite are strictly optional — not mandatory.**

## 1. Rendering & Lighting Fallbacks
- **GI & Reflections:** Use **Baked Lightmaps / Distance Field AO** or lightweight **Screen Space GI / Reflection Captures** on Low/Medium scalability instead of forcing Lumen.
- **Atmosphere:** Use standard `SkyAtmosphere` + `ExponentialHeightFog` (avoid expensive high-sample volumetric fog passes on RX 560X). Configure Mie Anisotropy `~0.82` for accurate **blue sunsets**.
- **Weather (Dust Devils / Storms):** Cap Niagara dust particle overdraw via soft depth-fade, low-res noise masks (`512x512`), and strict view-distance culling. No lightning unless scientifically justified.

## 2. Geometry & World Partition
- **Scale:** Real-world metric scale (`1 UU = 1 cm`).
- **Nanite-Free Path:** Author **3 LODs** per rock/habitat static mesh (`LOD0` hero, `LOD1` ~50% tris, `LOD2` ~20% tris) + simple `UCX_` convex collision hulls.
- **Scatter:** Use **Hierarchical Instanced Static Meshes (HISM)** / Procedural Foliage/PCG volumes for basalt rocks, pebbles, and boulders with aggressive screen-size culling.
- **World Partition:** Tile expansive Martian deserts into `256m–512m` runtime cells with HLOD proxy meshes for distant canyons and Olympus/Valles silhouettes.

## 3. Texture & VRAM Budget (4 GB GPU Safe)
- **Max Streaming Pool:** Target `1500–2000 MB` texture streaming pool for RX 560X 4GB.
- **Packing:** Always channel-pack `ORM` (`R=AO`, `G=Roughness`, `B=Metallic`) into a single texture map.
- **Terrain Materials:** Use `1K–2K` BC/N/ORM landscape layers with macro-scale world-aligned noise to eliminate tiling without adding extra samplers.
