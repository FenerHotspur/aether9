---
title: Earth Return: the capsule comes home
date: 2026-12-22
milestone: Demo_v16
category: MISSIONS
summary: A new mission flies the way home. Drop the service module, turn the heat shield forward, ride out the plasma, and hang under three parachutes until the sea.
media: er-plasma-window, er-heatshield, er-mains, er-helicopter
commit: 0000000
order: 3
---
Until today, a flight in AETHER9 ended at contact light. Now there is a way home. **Earth Return** starts 20,000 km out, with Earth growing in the window, and ends with a helicopter over a floating capsule. It takes about five minutes.

You can watch it from the cabin or from outside. In Assisted mode the capsule flies itself. In Full Simulation you separate the service module, turn the craft, roll its lift through the entry and open the parachutes yourself.

## It is a simulation, not a film
The mission has no fixed ending. The flight code solves the entry fifty times per simulated second: air density, drag, lift, gravity and heating. The pictures follow the numbers.

- The heat shield glows with the heat flux and chars with the total heat it has taken.
- Each canopy opens to the size the drag calculation says it has.
- Come in too shallow and you skip back out. Too steep, and the load ends the mission. The panel tells you which.

## Measured
Automatic entry in the packaged build: **6.8 g** peak load, **170 W/cm²** peak heat flux, **10.2 m/s** at the water. The numbers are close to those of real Apollo returns, which is the point.

On the development laptop (Radeon RX 560X 4 GB, 1080p, 80 % internal resolution), re-entry seen from the cabin runs at **54.0 FPS**. The outside views run above 90 FPS. The lunar descent is unchanged at 52.1 FPS.

## Technical changes
- Re-entry flight code with ten automatic checks in the self-test, which now covers 67 conditions.
- One sky for the whole trip: the same shader draws Earth from 20,000 km and the clouds above the waves.
- Lightweight Niagara effects for plasma, thrusters, spray and rotor wash.
- Service module geometry adapted from NASA's public 3D resources, without insignia.

## Known issues
- The helicopter and the recovery ship are placeholder models.
- The cabin is still the lander cockpit. A command module interior is not built.
- Rescue swimmers and the crew hoist are missing.
- No human has flown the manual entry yet, and it has never been tried with a real controller.

## Next
- The burn out of lunar orbit, so that both missions become one journey.
- A command module interior.
