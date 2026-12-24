# Aether9 — UE5 Modular Architecture Checklist

## Core Blueprint / C++ Modules
- [ ] `BP_DroneBase` — Shared mass/inertia, power/battery drain, damage state, socket attachment points for modular payloads.
- [ ] `BP_LunarDrone` — 1.62 m/s² gravity, vacuum (zero lift/drag), reaction-control thrust vectors, regolith exhaust particle triggers.
- [ ] `BP_MartianDrone` — 3.71 m/s² gravity, thin atmospheric density, wind vector & dust storm drag, temperature-based battery efficiency.
- [ ] `BP_DroneFlightController` — Enhanced Input handling, sensitivity/inversion curves, hover assist, emergency stop, gamepad haptics.
- [ ] `BP_DroneCameraSystem` & `BP_DroneGimbal` — 5 camera modes, zoom/focus/exposure, throttled SceneCapture2D PiP.
- [ ] `BP_DroneNavigation` — Waypoint arrays, live minimap/terrain scan, elevation readout, obstacle proximity, RTH pathing.
- [ ] `BP_DroneCommunication` — LOS terrain occlusion check, habitat/rover/orbiter relay chaining, signal strength, Mars-Earth latency separation.
- [ ] `BP_DroneMissionManager` — Reconnaissance objectives (crater survey, landing zone check, habitat inspection, ice deposit scan).
- [ ] `BP_DroneRecoverySystem` & `BP_DroneMaintenance` — Storage rack, charging dock, workbench battery/payload swap, pre-flight checklist.
- [ ] `WBP_DroneOperations`, `WBP_DroneCameraHUD`, `WBP_DroneMissionPlanner`.

## Audio Notes
- **Moon**: No external air-propagated rotor sound; use muffled frame-conducted thruster vibration, servo whines, and radio telemetry clicks.
- **Mars**: Subtle attenuated high-RPM rotor acoustics adjusted for thin CO2 density and wind noise.
