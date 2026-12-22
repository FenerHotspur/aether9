# Earth: rendering design

One actor, three spheres, created once per world by `UA9EarthSubsystem`.

| Layer | Material | What it does |
|---|---|---|
| Surface | `M_A9_Dunya_Yuzey`, opaque, unlit | NASA surface, day side by the real Sun direction, soft orange line at the terminator, cloud shadows, ocean glint that depends on view and Sun, thin blue haze that grows toward the edge, faint city lights at night |
| Clouds | `M_A9_Dunya_Bulut`, translucent, radius 1.004 | Real cloud picture, own slow rotation, thicker toward the edge, lit by the same Sun |
| Air | `M_A9_Dunya_Hava`, additive, radius 1.035 | Thin blue rim from the distance between the view ray and Earth's centre, only on the sunlit side |

**Placement.** 3000 km from the active camera in a fixed direction, so it looks the same in all five cameras and the lunar horizon covers it correctly. The camera is never moved.

**Size.** From the Moon, Earth is 1.9 degrees wide. The menu uses 5 degrees and the game 3.4 degrees, so it can be read through the window. This is an artistic enlargement; `a9.DunyaBoyut 1.9` gives the true size.

**Sun.** Direction and strength are read from the strongest directional light in the scene. Phase follows from that and cannot disagree with shadows on the ground.

**Night lights** are reduced to large cities and kept very dim: 1969, and an eye adapted to sunlight.

**Hidden** in the 1957 scene and in Earth Return, which has its own sky.

**Rollback.** If the three materials are missing, the menu uses the previous Earth (`MI_A9_Menu_Dunya`), which is still in the project.

**Checks.** `a9.Dunya durum | yon <yaw> <pitch> | gunes <yaw> <pitch> | boylam <deg> | normal`.
