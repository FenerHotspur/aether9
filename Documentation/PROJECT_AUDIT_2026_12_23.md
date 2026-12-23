# Aether9: what exists, 23 December 2026

## 1. Working and verified in the packaged game
| System | Where |
|---|---|
| Lunar descent, landing judgement, faults, guide | `Spacecraft/`, `Mission/A9StoryLoopSubsystem`, `Mission/A9LandingGuideSubsystem` |
| Expedition: launch, Earth orbit, trip out, lunar orbit, landing, walk, ascent, docking, trip home, splashdown | `Expedition/`, `EarthReturn/` |
| Moonbase: ten buildings, cargo flights, crew, geology, processing plant, lounge | `Moonbase/`, `Industry/` |
| Meridian Station, far side mission | `Station/`, `Horizon/` |
| OPS-01: eight flight problems, sky map, logbook, calculator, time | `Operations/` |
| Career flights 1957 to 1969, personnel file | `Mission/A9MissionProgram`, `Career/` |
| Campaign saves with check sum, backup, undo | `Save/` |
| Controller layer, menu, cameras, helmet, radio, letters, films, photo mode | `Gamepad/`, `UI/`, `Camera/`, `Player/`, `Radio/`, `Letters/`, `Cinematics/`, `Photo/` |

## 2. Present but incomplete
| System | Missing |
|---|---|
| Mars: orbit mathematics, launch windows, ship flight (`Operations/A9OrbitMath`, `Itv/A9ItvFlight`) | nothing to fly yet |
| ITV-01: construction rules and orbit scene (`Itv/A9ItvYard`, `Itv/A9ItvOrbit`) | first test in the game, interior, departure |
| Mars Odyssey: 210 written days on a calculated path | rules, rooms, playable days |
| Sound: cockpit machines in space (`Audio/A9SoundscapeSubsystem`) | first test. Base, station and suit are still flat sound |
| Talk to Houston (`Talk/`) | first test. Speech recognition depends on what Windows has installed |
| Danish and Turkish (`Language/`) | menu, cockpit, expedition, surface and base written. Terminal, career, missions, letters, films not yet |
| Lunar day | clock only. View and power do not follow it |

## 3. Broken or disconnected
Nothing known in v22. Fixed today: base clock stopping after 341 days, radio without a controller button, prompts that always showed keyboard keys.

## 4. Completely missing
Mars ground, sky, entry, landing and base. Ship interior. Crew sleep and health. Rebinding of buttons. Shipping build, Steam and Xbox work. Tests by people with real controllers.

## How the parts depend on each other
Base clock -> calendar, sky map, launch windows, Mars Odyssey. Moonbase -> oxygen and metal -> Ares Gate -> ITV-01 -> Mars Odyssey -> Mars landing. Ship systems -> warnings, cockpit sound, Houston. All of it is kept in one campaign record.
