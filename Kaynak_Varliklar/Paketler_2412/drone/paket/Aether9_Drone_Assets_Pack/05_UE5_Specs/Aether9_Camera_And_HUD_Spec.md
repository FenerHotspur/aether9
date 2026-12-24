# Aether9 — Camera Payload & HUD Specification

## Camera Modes (`BP_DroneCameraSystem`)
1. **Optical Camera**: Wide / Standard / Telephoto FOV presets, optical zoom, manual/auto focus (DoF), exposure/aperture/shutter simulation, sensor noise, subtle lens distortion.
2. **Thermal Camera (LWIR)**: Post-process heat signature ramp mapping temperature tags on habitats, engines, electrical panels, and solar arrays. Concept ref: `04_Camera_HUD_Concepts/HUD_01_Optical_And_Thermal_PiP.jpg`.
3. **Night Vision (White Phosphor / Monochrome)**: Low-light amplification with adjustable gain slider, fine grain noise, subtle vignette, and realistic shadow visibility limits. Concept ref: `04_Camera_HUD_Concepts/HUD_02_NightVision_Monochrome.jpg`.
4. **Scientific Imaging (Multispectral VIS-NIR-SWIR)**: False-color overlay highlighting mineral composition and potential water-ice deposits with spectrometer readout bar. Concept ref: `04_Camera_HUD_Concepts/HUD_03_Multispectral_Scientific_Mars.jpg`.
5. **Navigation Cameras**: Forward, Downward, Rear, Landing, and Obstacle inspection feeds (toggleable single-view or low-res PiP).

## AMD RX 560X (4GB VRAM) Optimization Rules
- **Main Drone View**: Native viewport camera with lightweight post-process materials per mode.
- **PiP / Thermal Inset**: `USceneCaptureComponent2D` capped at **512x288**, **30 Hz** (update every other frame), `bCaptureEveryFrame = false`, manual tick timer, disabled volumetric fog/SSAO inside capture.
- **UI**: UMG vector widgets (`WBP_DroneCameraHUD`) using lightweight dynamic materials; avoid heavy Gaussian blur shaders.

## Default Control Mapping (Enhanced Input)
| Action | Keyboard / Mouse | Gamepad |
| --- | --- | --- |
| Throttle / Ascend-Descend | `Space` / `C` (or `Q`/`E`) | Left Stick Y (Alt: Triggers) |
| Move Forward / Back / Strafe | `W` `A` `S` `D` | Right Stick / Left Stick (configurable) |
| Yaw Left / Right | `Q` / `E` (or Mouse X) | Left Stick X |
| Gimbal Look | Mouse Move | Right Stick |
| Optical Zoom | Scroll Wheel | D-Pad Up / Down |
| Cycle Camera Mode | `1`–`5` / `Tab` | `Y` / Triangle |
| Hover Stabilization / Safe Mode | `H` / `X` | `LB` / `L1` |
| Return-to-Home (RTH) | `R` | Hold `B` / Circle |
| Toggle Recording | `F9` | D-Pad Right |
