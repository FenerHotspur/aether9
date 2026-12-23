# Flight physics

Source: `Source/Aether9/Private/Spacecraft/SpacecraftFlightComponent.cpp`

## Model
| Item | Implementation | Default |
|---|---|---|
| Gravity | Constant acceleration | 1.62 m/s2 in every mode |
| Main engine | T = throttle x Tmax x loss factor; rate-limited response | 45 kN, minimum 10 % |
| Mass | Dry mass + remaining propellant, updated in flight | - |
| Fuel flow | T / (Isp x g0) | Isp 311 s |
| Rotation | Rate command / attitude hold, dead band 0.3 deg | max 14 deg/s, 11 deg/s2 |
| Inertia | Lighter craft turns faster (reference mass / mass, limited 0.5-2.5) | - |
| Centre of mass | Moves with propellant use | up to about 6 cm |
| Gimbal trim | Slow, follows the centre of mass | 0.2 deg/s, max 6 deg |
| Slosh | Damped pendulum, restoring force scales with thrust | 0.35 Hz |
| RCS translation | Body axes, scaled by available quads | 0.25 m/s2 |

## Easy mode differences (complete list)
1. More propellant margin (15 % over full simulation). Gravity is real since 23 December 2026.
2. Hands off the stick: the craft levels itself and keeps its heading.
3. Difficulty "Training": no random failures.
4. P64 sink-rate warning at 14 m/s instead of the stricter limit.
5. Throttle handle starts at 18 %, close to hover, after the orbit hand-over.

Full simulation (`SETTINGS > FLIGHT MODEL`, or `a9.Kolay 0`) has none of these.

## Touchdown verdict
| Verdict | Vertical | Horizontal | Tilt |
|---|---|---|---|
| Success | <= 3 m/s | <= 1.5 m/s | <= 12 deg |
| Hard | <= 5 m/s | <= 3.5 m/s | <= 25 deg |
| Failed | faster, or tip-over beyond 35 deg after contact, or tanks dry above 30 m | | |

The speeds are sampled from the rigid body at the moment of contact, before the landing gear absorbs them.

## Verified by software test
Telemetry speed against the derivative of position, radar altitude change against position change, pitch and roll against actor rotation, fuel used against thrust / (Isp g0), verdict table edges. See QA_Test_Plan.md.

## Not verified / known limits
- Constant gravity: fine below about 15 km, wrong for real orbits.
- No yaw read-out in telemetry; yaw is visible on the FDAI ball only.
- Inertia is isotropic scaling, not a full tensor that changes with fuel.
