# Unreal Engine 5 Integration — AMD RX 560X (4GB VRAM)

- **Disable Mandatory Lumen & VSM**: Use `DefaultScalability_RX560X_4GB.ini` to switch to classic baked/stationary directional lighting + SSR.
- **No Nanite Dependency**: Export classic LOD0–LOD3 static meshes (starter `.obj` files provided).
- **Texture Streaming Pool**: Cap `r.Streaming.PoolSize=1400` MB so GPU memory remains safely below 4GB alongside framebuffers and shader caches.
- **Texture Resolution Tiers**:
  - Low: 512–1024 px | Medium: 1024 px | High: 2048 px (reserve 4K/8K strictly for offline cinematics or hero globe close-ups on >8GB GPUs).
- **Atmospheric & Dust Performance**: Replace dense volumetric raymarched dust storms with layered `ExponentialHeightFog` + camera-facing scrolling dust flipbooks driven by `A9_WX_Dust_Opacity_Presets.json`.
- **DirectX Normal Convention**: All included `*_Normal_*.png` maps use **DirectX (Y-down)** tangent space ready for UE5 with zero green-channel flipping required.
