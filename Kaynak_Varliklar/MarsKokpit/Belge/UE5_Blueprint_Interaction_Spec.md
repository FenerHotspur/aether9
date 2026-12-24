# AETHER9 — UE5 Interactive Cockpit Blueprint & Rigging Specification

Every moving part must be exported as an **independent Static Mesh** (or skeletal bone) with its **pivot point aligned precisely to its real-world mechanical hinge, shaft, or slide axis**. Never merge interactive components into the console housing.

## Component Pivot & Motion Limits

| Asset / Component | Pivot Placement | Local Axis | Range / States | Feedback / VFX Hook |
| :--- | :--- | :--- | :--- | :--- |
| Toggle Switch (`BP_A9_Switch_Toggle`) | Center of threaded collar base | `Pitch (Y)` | `-30°` (OFF) / `+30°` (ON) — 3-pos optional (`0°`) | Mechanical snap audio (`0.04s` interp). |
| Guarded Switch Cap | Hinge pin at top edge of bezel | `Pitch (Y)` | `0°` (Closed) → `-110°` (Open) | Must be open before underlying switch triggers. |
| Rotary Knob (`BP_A9_RotaryKnob`) | Center of shaft bottom face | `Yaw (Z)` | `0°` to `300°` (continuous or 6–12 detents) | Click sound per detent step. |
| Push Button (`BP_A9_PushButton`) | Center of button face (resting) | `Slide (-Z)` | `0.0 cm` → `-0.35 cm` travel | Momentary spring return (`0.08s`). |
| Guarded Abort Button | Base center (button) / Top hinge (guard) | `Z` / `Y` | Guard `0°→-105°`; Button `0→-0.8 cm` | Triggers `OnAbortDescent` event dispatcher. |
| Rotational Hand Controller (`BP_A9_Stick_RHC`) | Center of rubber boot gimbal base | `X` (Roll) / `Y` (Pitch) | `±22°` Pitch, `±22°` Roll, `±15°` Twist | Auto-spring return to `0°` when released. |
| Descent Throttle Lever | Center of quadrant pivot axle | `Pitch (Y)` | `-10°` (Cutoff) to `+65°` (108% Over) | Friction-locked (holds position when released). |
| Analog Indicator Needle | Exact dial center spindle | `Yaw (Z)` | Typically `-135°` to `+135°` | Damped spring interpolation (`InterpSpeed 6.0`). |
| FDAI "8-Ball" Attitude Sphere | Geometric center of sphere | `3-Axis Quat` | Continuous `360°` pitch/roll/yaw | Drive directly from spacecraft actor rotation. |
| Circuit Breaker Pin | Center of collar opening | `Slide (+Z)` | `0.0 cm` (In/Closed) → `+1.2 cm` (Popped/Open) | Reveals painted white indicator ring when popped. |
| Mechanical Landing Gear Flag | Center of drum axle | `Pitch (Y)` | `0°` (`STOW`) / `120°` (`TRANS`) / `240°` (`LOCK`) | Synced to gear deploy timer. |

## Animated Displays & Warning Lamps
- **Flickering / Pulsing Warning Lamps:** Drive `EmissiveBoost` scalar parameter (`0.0` nominal, `12.0` steady warning, `0.5–18.0` sine wave pulse at `2.5 Hz` for `MASTER WARN`).
- **CRT Displays (`MI_CRT_GreenPhosphor`):** Layer a `RenderTarget2D` or procedural canvas over subtle scanline mask, curvature UV distortion (`0.08`), phosphor persistence ghosting, and gentle `60 Hz` brightness micro-flicker.
