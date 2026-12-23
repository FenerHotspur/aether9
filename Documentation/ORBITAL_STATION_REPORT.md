# Meridian orbital station
A small station in Earth orbit, 400 km up, where the ship can dock, take on propellant and move cargo. It is Aether9's own invention in an alternate 1960s. **No propellant station like this flew in that period.** Source: `Source/Aether9/.../Station/`.

## How to get there
- Mission list: Meridian Station.
- Expedition: in Earth orbit, press M (visit the station first).

The ship climbs from its parking orbit with its own engine. The burn is calculated as a two-impulse transfer between circular orbits: 124.8 m/s, which costs about 5.3 t of the 18.4 t in the tank. That is why refuelling matters: the same tank is needed for lunar orbit and the way home.

## Docking
The player flies the last part by hand or lets the docking autopilot (P) do it. The display shows port, range, closing speed and offset, and says which way to move. Contact that is too fast or off-centre is refused. After contact the latches close and the hatch can be opened.

## Inside
The crew floats. There is no floor to walk on, and each room has its own direction.

| Room | What it is for |
|---|---|
| Node | Joins all rooms. New cargo waits here |
| Airlock | Two suits, two hatches, way to the ship. Crates for the Moon are loaded here |
| Command | Consoles, radio, station log |
| Quarters | Three sleeping places, table, lockers |
| Propellant | Transfer panel, lines, pressurant bottles |
| Cargo hold | Thirty places for crates |
| Workshop | Bench and tools, service work |
| Cupola | Earth below, through seven windows |

## Propellant
- The station stores one kind only: the storable pair used by the ship engine.
- It does **not** store liquid hydrogen for the third stage. The panel says so.
- The player opens the panel, sees both tanks, chooses an amount and starts the transfer. It runs at 55 kg/s, or 90 kg/s after the station has grown. It can be stopped.
- Every kilogram that reaches the ship leaves the station tank.
- Between visits a tanker adds propellant. This happens off screen.

## Cargo and growth
Three supply crates arrive with the ship. When all three are in the hold, one delivery is complete. The station grows after one delivery (new solar wings) and after three (two more tanks and a faster pump). Up to two crates for the Moon base can be loaded. They travel with the next cargo flight.

## Outside view
V changes to the outside cameras. The solar wings follow the Sun.

## Furniture
21 free models from Poly Haven (CC0) are placed inside. See `ASSET_DATABASE.md`. The rooms, panels, suits, hull and crates were made for this project by `Tools/a9_is_mesh.py`. Labels are fictional.

## Limits
- The lander cockpit is used for the flight, because the command module has no interior yet.
- There are no other people on board, only a radio voice.
- Station attitude, air and heat are shown on panels but are not simulated.
- The tanker flights and the building of new parts are not shown.
- There is no spacewalk around the station.

## Test results
Editor build, 2026-12-23, scenario `is1`, played by the built-in test pilot from orbit to the end of the mission. No person has played it yet.

| Step | Result |
| --- | --- |
| Climb and docking | Contact at 0.18 m/s, 0.00 m off centre |
| Propellant | 5,290 kg moved. Ship 13,110 to 18,400 kg, depot 21,000 to 15,710 kg |
| Cargo | Three crates stowed, one Moon base crate loaded into the ship |
| Service | Batteries charged, air tanks full |
| Leaving | Undocked, 45 m away, mission closed with 79 points, saved and read back |

Found in this test: the needles and switches of the propellant panel were painted and did not move. They are now separate parts driven by the real tank values. That change still needs its own test run. The other wall panels are still painted pictures.

Contact faster than 0.45 m/s fails the mission.
