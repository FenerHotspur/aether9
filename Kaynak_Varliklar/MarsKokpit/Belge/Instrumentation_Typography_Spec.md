# AETHER9 — Mars Landing Instrumentation & Typography Spec

All displays follow **1960s–1970s aerospace legibility** (inspired by engraved MIL-STD-33558 / Futura Medium condensed industrial lettering) with coherent metric SI units (plus optional dual-readout bar indicators where noted).

## 20 Required Flight & Descent Instruments

| # | Instrument Name | Readout / Display Type | Units & Scale Range | Typographic & Visual Notes |
| :---: | :--- | :--- | :--- | :--- |
| 1 | Mars Altitude & Surface Distance | Dual Analog Drum + Bar | `0–120 km` (High) / `0–5000 m` (Final) | White on matte black (`#141517`), amber low-alt tape below `300 m`. |
| 2 | Vertical Descent Velocity (VVI) | Analog Needle + Vertical Tape | `-150` to `+20 m/s` | Red hatch band below `-8 m/s` under `100 m` AGL. |
| 3 | Horizontal Velocity | Dual X/Y Cross-Pointer Dial | `-60` to `+60 m/s` | Zero-centered crosshair needle; green safe landing box `±2 m/s`. |
| 4 | Radar Altimeter | Recessed Amber 7-Segment LED | `0.0–2500.0 m` | Refresh `4 Hz`; `LOCK` / `NO TRACK` physical annunciator above. |
| 5 | Landing Radar | Green Phosphor CRT (`525 nm`) | `0–4000 m` slant range | Radial range rings, subtle persistence sweep, velocity vector pip. |
| 6 | Terrain-Relative Navigation (TRN) | Monochrome CRT Topographic Grid | `500 m × 500 m` window | Contours, boulder hazard triangles, dashed target ellipse. |
| 7 | Atmospheric Pressure (External/Cabin) | Dual Bourdon Analog Gauge | `0–12 mbar` (Ext) / `0–105 kPa` (Cabin) | External needle near `6.1 mbar` mean Mars sea-level datum. |
| 8 | External Temperature | Circular Analog Dial | `-140°C` to `+40°C` | Blue band below `-80°C`, amber caution band above `+20°C`. |
| 9 | Wind Speed & Direction | Compass Rose + Needle | `0–45 m/s`, `0°–360°` | Relative to vehicle heading (`HDG`); gust marker bug. |
| 10 | Fuel & Propellant Reserves | Dual Vertical Ribbon Gauges | `0–100%` (CH4 / LOX) | Separate `OXID` and `FUEL` ribbons; ` Bingo` red line at `12%`. |
| 11 | Engine Thrust & Throttle | Analog Dial + Quadrant Detents | `0–110%` (`kN` sub-scale) | Detents engraved at `IDLE (20%)`, `HOVER`, `MAX`, `OVER (108%)`. |
| 12 | Remaining Landing Time | Nixie / Segmented Amber Timer | `T-14:59` to `00:00` | Count-down synchronized to `BP_A9_FlightComputer`. |
| 13 | Landing Gear Deployment | Mechanical Barber-Pole Flags | `STOW` / `TRANS` / `LOCK` | 4 individual leg flags (`L-FWD`, `R-FWD`, `L-AFT`, `R-AFT`) + green lamps. |
| 14 | RCS Control Status | 4-Quadrant Thrust Indicator Lamps | `PITCH / ROLL / YAW / TRANS` | Amber micro-lamps blink during pulse firings; `PRI`/`SEC` tank bar. |
| 15 | Spacecraft Attitude (FDAI) | Electromechanical "8-Ball" Sphere | `±180°` Pitch/Roll/Yaw | Matte gray/black hemispheres, crisp white 10° tick lines, orange needles. |
| 16 | Landing Zone Identification | CRT Marker + Stencil Plate | `LZ-ALPHA` / `LZ-BRAVO` | Crosshair box labeled `SITE 04-B` with elevation datum. |
| 17 | Hazard Detection | Matrix Annunciator + CRT Overlay | `SLOPE >10°` / `BOULDER` / `DUST` | Amber/Red triangular stencil warnings synced to TRN scan. |
| 18 | Navigation Trajectory | Vertical Glide-Slope CRT Plot | `ALT (km)` vs `DOWNRANGE (km)` | Nominal dashed curve vs live actual solid phosphor trace. |
| 19 | Autonomous Landing Computer | Keypad + Amber Numeric Readout | `PROG / VERB / NOUN` (A9 Format) | `A9-GCU-04` engraved plate; backlit tactile legend keys. |
| 20 | Abort Landing Controls | Spring-Guarded Red Push Button | `ABORT / ASCENT SEP` | Diagonal yellow-black hazard frame, clear physical lift guard. |

## Lighting & Readability
- **Nominal Descent:** Dim warm tungsten/amber backlighting (`2700K–3000K`, low luminance) to preserve pilot dark adaptation while reading against bright sunlit Martian terrain outside.
- **High-Glare Entry:** Switchable high-contrast white flood mode (`4500K`) with anti-glare matte panel coatings (`Roughness 0.58–0.78`).
