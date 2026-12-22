# Camera system: design

| Camera | Key | What it is for |
|---|---|---|
| Cockpit | F1 or B | The pilot's own view. Always the home camera |
| Window | F2 | Close to the front glass, for the last metres |
| External | F3 | Follows the craft and its heading with a short lag, 9 to 45 m |
| Free look | F4 | Fixed to the world, 7.5 to 120 m |
| Cinematic | F5 | Plays the sequence that fits the present mission moment, then returns |
| Old hull cameras | F6 | Kept as they were |

V steps through the cameras (T, G or X can be chosen instead). On a controller: D-pad up for the next camera, D-pad down for the cockpit. Zoom: mouse wheel, Page Up and Page Down, or RB with the right stick.

**Rules**
- A camera changes the view only. It never writes to position, speed, throttle or stick.
- One reused camera actor for the Window, External and Free look views.
- Inside the cabin the view glides for 0.6 s. Going outside is a cut followed by a short settle, because a flight through the wall would look wrong.
- Outside cameras stay 1.2 m above the ground and in front of obstacles.
- The game returns to the cockpit by itself for panel work, power-up and the 1957 scene.
- Look speed, distance, key, controller layout and smooth change are in Options > Cameras and are saved.

**Limit.** Earth Return keeps its own two views (cabin and outside). The five cameras are not available there.

Reference: https://dev.epicgames.com/documentation/en-us/unreal-engine/cameras-in-unreal-engine
