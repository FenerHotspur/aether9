# Historical Missions archive

Main menu > Historical Missions. 234 real missions, 25 programs, 1957 to 2026. Every record is COMING SOON.

## Records

| Program | Missions | Years |
|---|---|---|
| Early Space Age | 10 | 1957-1960 |
| Vostok and Voskhod | 8 | 1961-1965 |
| Mercury | 7 | 1961-1963 |
| Gemini | 10 | 1965-1966 |
| Apollo | 15 | 1967-1972 |
| Luna | 12 | 1959-1976 |
| Ranger and Surveyor | 11 | 1962-1968 |
| Lunar Orbiter | 5 | 1966-1967 |
| Lunokhod | 3 | 1969-1973 |
| Zond and N1 | 4 | 1968-1969 |
| Soyuz | 6 | 1967-2018 |
| Salyut and Skylab | 8 | 1971-1982 |
| Apollo-Soyuz | 1 | 1975-1975 |
| Space Shuttle | 13 | 1981-2011 |
| Mir | 6 | 1986-1997 |
| International Space Station | 7 | 1998-2022 |
| Mars | 26 | 1960-2025 |
| Venus, Mercury and the Sun | 15 | 1961-2018 |
| Voyager and Deep Space | 18 | 1972-2024 |
| Chinese Space Program | 11 | 1970-2026 |
| Indian Exploration | 5 | 2008-2023 |
| Chang'e | 6 | 2007-2024 |
| Commercial Spaceflight | 13 | 2004-2026 |
| Artemis | 2 | 2022-2026 |
| Modern Lunar Exploration | 12 | 2009-2025 |

The archive is a selection, not a full launch list. It includes failures and accidents: 26 failed, 19 partial, 5 with loss of crew.

## How a mission becomes playable

`Content/Data/HistoricalMissions.json` holds history only. A record can start only if its own `status` is `AVAILABLE` **and** its `simulation` field names a mission that exists in `UA9MissionProgram`. There is no switch that opens all missions. The screen has no launch code: the button only shows HISTORICAL SIMULATION IN DEVELOPMENT.

## Sources and checking

- Lunar and Mars launch dates, rockets and outcomes were compared with https://en.wikipedia.org/wiki/List_of_missions_to_the_Moon and https://en.wikipedia.org/wiki/List_of_missions_to_Mars (read 22 December 2026).
- Chinese crewed flights: https://spacepolicyonline.com/wp-content/uploads/2013/06/Chinese-HSF-Launches-Automated-and-Crewed-Nov-30-2026-1.pdf . That list gives 19 July 2012 for Shenzhou 9; the archive keeps 16 June 2012.
- BepiColombo arrival: https://www.esa.int/Science_Exploration/Space_Science/BepiColombo/Latest_updates_BepiColombo_s_arrival_at_Mercury . Crew-12 dates: https://www.spacefacts.de/iss/english/exp_75.htm
- **Not individually checked against a source in this session:** Mercury, Gemini, Vostok, Voskhod, Shuttle, Mir, Skylab, Salyut, deep-space and commercial records, and most mission details such as sample mass and picture counts. They were written from general knowledge and need a fact check before release.

## Pictures

- 37 schematics are drawn from NASA 3D Resources models, 44 from simple models made for this game. The second kind is labelled REPRESENTATIVE SCHEMATIC, NOT TO SCALE. One drawing can serve several similar craft.
- 11 pictures of worlds and hardware come from https://github.com/nasa/NASA-3D-Resources . Globes made from surface maps say so in the caption.
- **Missing:** a photograph of each mission. NASA's image library could not be reached from the build workspace.
- No agency logo or mission patch is used.

## Tests

Packaged v18: the archive opens with 234 missions, 25 programs and 11 countries. The run ended normally with no errors in the log. 60.0 FPS (capped), 288 MB. No mission in it can be started.

## Files

New: `Source/Aether9/*/Archive/A9HistoricalArchive.*`, `Source/Aether9/*/UI/A9ArchiveWidget.*`, `Content/Data/HistoricalMissions.json`, `Content/Data/Archive/*.img`, `Tools/a9_arsiv_uret.py`, `Tools/a9_arsiv_gorsel.py`, `Tools/arsiv/*`.
Changed: `A9MainMenuWidget.*`, `Aether9SelfTest.cpp`, `Aether9.Build.cs` (Json module), `Config/DefaultGame.ini` (stage `Content/Data`).
