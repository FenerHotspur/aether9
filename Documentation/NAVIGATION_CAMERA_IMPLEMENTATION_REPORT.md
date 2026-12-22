# Waypoints, flight director and cameras: implementation

Design: `WAYPOINT_GUIDANCE_DESIGN.md`, `CAMERA_SYSTEM_DESIGN.md`.

| Part | State |
|---|---|
| Compass tape, height, speed, drift, slope | Implemented |
| LZ-ALPHA and Pinpoint target markers, off-screen chevron | Implemented |
| Flight director ring and cross, hidden without a valid solution | Implemented |
| Cockpit F1, Window F2, External F3, Free F4, Cinematic F5, Landing F7 | Implemented |
| Key, controller button, speed, distance and transition settings | Implemented and saved |

Code: `Source/Aether9/*/Navigation`, `Source/Aether9/*/Camera`.

Limit: Earth Return and the expedition have their own cabin and outside views. The other cameras are not available there.
