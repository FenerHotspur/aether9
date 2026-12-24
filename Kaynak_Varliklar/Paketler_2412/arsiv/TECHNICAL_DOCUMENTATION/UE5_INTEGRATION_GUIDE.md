# Aether9 Humanity Archive — Unreal Engine 5 Integration Guide

## 1. Asset Import Settings
- **Scale & Units**: All `.obj` meshes are authored in metric meters (`1 unit = 1m`). Import into UE5 with `Import Uniform Scale = 100.0` (converting to UE5 centimeters).
- **Pivot Convention**: Closed books use bottom-center-spine pivot for flush shelf seating and hinged opening. Open variants rest flat at `Z=0`.
- **LOD Strategy**: Use UE5 Auto-LOD (`LOD0 = 100%`, `LOD1 = 50%`, `LOD2 = 25%`, `LOD3 = 10%`) or Nanite enabled for hero library wall shots.
- **Collision**: Generate Simple Box Collision matching cover + page block extents (`UCX_SM_Book_XX`).

## 2. Master PBR Material Graph (`M_Aether9_Book_Master`)
- `BaseColor` -> `T_Book_XX_BaseColor.png` (sRGB ON)
- `Normal` -> `T_Book_XX_Normal.png` (Normal compression, sRGB OFF)
- `Roughness` -> `T_Book_XX_Roughness.png` (Masks/Linear, sRGB OFF)
- `AmbientOcclusion` -> `T_Book_XX_AO.png` (Masks/Linear, sRGB OFF)
- Optional parameter: `DustAmount` scalar lerping upward-facing normals toward subtle micro-dust tint.

## 3. Dual-Mode Interactive Reading Architecture
- **Physical Mode**: Spawns `OpenMesh` in front of player camera with animated page-turn bend curve and dynamic RenderTarget text projection.
- **Accessible Mode**: Switches seamlessly to `UAether9ReadingWidget` (UMG) with adjustable font size, brightness, chapter navigation, search, and bookmark toggle.
- Both modes read/write the exact same `CurrentPage` index on `AAether9InteractiveBook` and persist via `UAether9ReadingSaveGame`.

## 4. Eight Space Station Configurations (A–H)
See `LIBRARY_ENVIRONMENTS/station_configurations.json` for exact book assignments, lighting color temperatures, and zero-G/micro-G restraint types.

## 5. Acceptance Tests (All 8 Required Before Sign-Off)
1. Complete verified public-domain text ingested via `fetch_public_domain_texts.py` (no placeholder text).
2. Every chapter opens directly from Table of Contents.
3. Forward/backward page navigation updates both Physical & Accessible modes.
4. Bookmarks add/remove and jump accurately.
5. Reading progress persists across game restart (`UAether9ReadingSaveGame`).
6. Physical book supports pickup, open, read, close, and return-to-shelf transform restore.
7. Cover/spine and page text legible at 1080p/1440p gameplay resolution.
8. Zero missing chapters or truncated placeholder paragraphs.
