# Simulation architecture

One spacecraft actor owns components. Each component has one job, and every instrument reads the simulation.

```
Input (pad / keyboard)
  -> AstronautPawn, A9PadSync ....... moves the physical handles in the cockpit
  -> SpacecraftFlightComponent ...... forces and torques on the physics thread
  -> ShipSystemsComponent ........... buses, battery, O2, pumps, heat, propellant
  -> SpacecraftTelemetryComponent ... derives speed, altitude, tilt from the rigid body + radar trace
  -> GuidanceComputerComponent ...... P62 P63 P64 P66 P68, state vector, radar filter, 1202
  -> CautionWarningComponent ........ 12 lamps, master alarm
  -> FailureDirectorComponent ....... planned and conditional failures
  -> Gauges, FDAI, DSKY, CRT, light driver
Mission layer
  A9StoryLoopSubsystem ....... orbit start, descent, 1202 break, verdict, retry
  A9LandingGuideSubsystem .... message unit, radio voice, control highlight, test pilot
  MissionDirectorSubsystem ... data-driven missions (UMissionDataAsset)
  LegacySubsystem ............ permanent landing records
```

## Rules
1. **No decorative numbers.** A gauge must name a telemetry source (`CockpitGauge::GetSource`). `a9.OzTest` compares gauges with the simulation.
2. The physics step runs at a fixed rate, independent of frame rate.
3. Easy mode must never leak into the full simulation. Each difference is behind `Aether9CVars::IsEasyMode()`.
4. New content is data: a new mission is a `UMissionDataAsset`, not new C++.

## Module map for the long-term programme
| Module | State | Reuse for later craft |
|---|---|---|
| Lunar Module | Flying | - |
| Electrical, consumables, thermal | Implemented for the LM | Component is craft-agnostic |
| Command / Service Module | Not started | New actor + mission asset, same components |
| Orbital mechanics | Orbit start is an approximation (KI-07) | Needs a two-body propagator before missions 05-07 |
| Cabin pressure | Not simulated | Extend ShipSystems |
| Launch, docking, translunar | Not started | - |

## Data classification
| Class | Examples |
|---|---|
| **Historical** | Lunar gravity 1.62 m/s2; throttleable hypergolic descent engine of about 10,500 lbf (47 kN); DSKY verb/noun concept; program numbers P63 / P64 / P66 / P68; alarm 1202 |
| **Approximation** | Engine limit 45 kN with a continuous 10-100 % throttle (the real engine avoided the range between about 60 % and full thrust); radius of gyration 1.6 m; slosh as one damped pendulum; orbit speed and altitude profile |
| **Fictional** | Agency, call signs, Aether-9 and Zarya-1, N67-N69 landing pages, warning-panel layout, the 1957 story |

Source for the engine figures: https://en.wikipedia.org/wiki/Descent_propulsion_system
