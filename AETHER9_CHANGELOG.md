# AETHER9 changelog
Latest entries. Older ones are in `CHANGELOG.md`.

## 2026-12-25 - Demo_v40
### Added
- The walk to the rocket now starts underground (owner's pictures 02 and 05 and his prop pack): a corridor with a wall clock, switchgear, signs, a fire cabinet and a door that swings open, then the 34 m exit tunnel, the blast doors, and a van waiting in front of the rocket.
- The light in both rooms is computed beforehand with bounces and real shadows. Lamps, sky and sun are mirrored in the worn floor. On a clear morning the sun shines through the gate.
- Grass, birds and a green field at the gate. Footsteps echo in the concrete.
- First house on the Moon: the inner door of the airlock is a pressure door with a wheel (owner's picture 03).
### Changed
- The first launch is on a clear, sunny morning. Rain and snow come with later launches.
### Fixed
- Launch site: bushes, fence and light towers were drawn with the engine's spare material because one setting was missing. They were black or grey.

## 2026-12-25 - Demo_v39
### Added
- Cooling garment (from the owner's picture) in the first house on the Moon. Falls and long rides pinch its tubes: less water is used, the body gets hot, the breath in the helmet gets loud and fast. Slow down outside; straighten the tube at home.
- CASCADE-09: the watch panel shows the storm dose where the player floats and behind the tanks. The dose goes into the health record.
- Two films from the owner's videos, with narrator and music: Touchdown (after the first safe landing on Mars) and Home (after splashdown). In the film Touchdown the engines no longer light again after the landing.
### Fixed
- Launch pad: the alarm sign has its own small lamp. It was too dark to read in the package.

## 2026-12-25 - Demo_v38
### Added
- A9-NEO-442: the last pictures of the craft, one a second, before each blow. They show whether the ground is loose or hard.
- Launch pad: an alarm handle and a siren. After the flash of the air burst there are 99 seconds to get people away from the windows.
### Fixed
- Cockpit window: the inner glass had fallen back to an expensive material on 25 December at 01:39. It cost 2.9 ms in every frame with a view through the window. A software check now guards it.

## 2026-12-25 - Demo_v37
### Added
- A9-NEO-442: a dark rock beside the Sun. Look, send a scout, weigh, strike, and turn craft away in time. Too much push is also a mistake.
- Crew: coveralls with zips, pockets and name strips, and a new surface suit, both after the developer's pictures.
### Fixed
- Helmet glass: the drawing of a crack is skipped when there is no crack. (No measurable gain; the loss since v35 had another cause, see v38.)
- Station: large textures of the Moon are let go while the player is in Earth orbit.

## 2026-12-25 - Demo_v36
### Added
- SHADOWLINE-14: a rover drive into a crater without sunlight, three radio masts, a lost probe, a choice of load.
- CASCADE-09: a debris watch in the station. Four decisions, no dice: the same decisions give the same result.
- HELIOS-9: six orders for a solar probe, 40 hours of silence, a report hour by hour.
- Comet Nivis: a lander that falls for about an hour, bounces, and has too little battery for everything.

## 2026-12-25 - Demo_v35
### Added
- Recorded voices for the crew: four voices, 456 lines each, made offline.
- Launch pad: crouching, and once in a career an asteroid that breaks up above the pad.
- Station dome: a window seat with the live Earth, aurora and city lights.
- Moon house: a suit locker with doors and one spare helmet.
- Workshop: four fuses, a leak to find by sound and paper. The crew of the Mars ship catches thrown things.
- A cave under the Moon, falls and suit leaks, a comet, dynamic events, Cape Halcyon by day and night.
- Mars: blue sunset, morning frost. One subtitle system in three languages (off by default).

## 2026-12-24 - Demo_v27
### Added
- Mission computer in Easy Drive: eight timing games instead of formulas. One value runs by itself, the player presses one button at the right moment. The same orbit and rocket calculations as in the other levels judge the result. No failure is final.
- The stick works on the mission computer. With a gamepad the formula page says how to turn the digits.
- Radio: the player's own internet stations from a text file, and the player's own music folder. The game ships with an empty list, because no broadcaster has given permission. It connects only when the player tunes to such a station.
- Helmet breathing has its own volume, standard 50 %.

## 2026-12-24 - Demo_v26
### Added
- Easy Drive, the new default flight model: the computer balances, throttles and lands. The left stick only says where to go. Gravity, mass, thrust and fuel are the same as in the other levels.
- Flight School, the first row of Play Game for a new player: seven lessons, one button at a time, with a large card and a picture of the button (Xbox, PlayStation or keyboard).
- One button for everything the card asks: switches, alarms, go on, fly again. No panel mode and no button combinations in Easy Drive.
- Every switch of the dark cockpit says what it is for. Houston flips it after 30 seconds without input.

### Known limits
- Landing, the dark cockpit and the school were tested by scripts with an injected gamepad, not by a person with a real controller.
- Docking, moon walks and the Moonbase keep their own controls.

## 2026-12-23 - Demo_v25
### Added
- The first three rooms of the Mars ship ITV-01 can be entered and floated through.
- The crew talk among themselves on the ship: 36 scenes with word lists, 121 different talks in a simulated 210-day trip, first repeat after 30 days. They remember, argue and make up. The player may answer.
- Exercise room on the ship and at the Moonbase: resistance machine, treadmill with harness, bicycle. Minutes done feed the health record.
- Faults have causes and early signs: radar heat, stolen computer time, worn fan and injector.
- Suit cooling water, walk-back limit, rover battery. Named certificates. The certified crew works at the base.
- Danish and Turkish for missions, station, return, archive, films and Nora's letters.
- Project Ares Gate, a 50-second concept film, marked as not gameplay.
- Hopper scouts are announced on the Geology page as COMING SOON.

### Known limits
- The crew on the ship are voices only: no bodies, no faces yet. Computer voices, not actors.
- Danish and Turkish were not read by a native speaker.
- No test yet with a real controller, headset, microphone or a human voice.

## 2026-12-23 - Demo_v24
### Added
- A new career starts with an application form (name, country, background), a first day in a dark cockpit and a greeting from Houston. Quick start skips the form.
- Crew Selection Center: 24 fictional candidates, prime and backup crew, written observations instead of a compatibility score.
- Crew careers: courses, mentors, experience from real tasks, readiness and refreshers, flight certificate, debriefings and a flight record.
- Gloved hands, visible only while they are used.
- An overload with a cause: a worn pump, a warning, a breaker that opens by itself.
- Crew health and radiation at the Moonbase.
- Offline speech recognition with Whisper. English and Danish were tried with computer voices only.

### Known limits
- The crew affects one thing in flight so far: how fast bus B comes back in Easy.
- No test yet with a real controller, headset, microphone or a human voice.

## 2026-12-23 - Demo_v21
### Added
- Geology: an orbital survey marks eight places. X-ray reading, magnetic reading and a core drill in the field, three tests in SCI-02, four missions. The chemistry comes from real Apollo 15 samples.
- Processing plant: choose the ore and one of four processes. Oxygen, iron, aluminium alloy, iron-nickel and paving slabs, each with a use and a mission.
- Products can be seen: slabs in front of the habitat, metal bars at the storage. The digger drives to the chosen ore.

### Changed
- The window glass of the lander costs far less to draw. Frame rate near the lander is up.
- Making oxygen needs about twice the power, as in published tests.
- The highest graphics level is now called Ultra.

## 2026-12-23 - Demo_v20
### Fixed
- Blank computer screen and mission board in the packaged game.
- 66 floating boulders on the far side.
- The rover stopped at even slopes; it now looks at the step between wheel and front.
- Colour bands on the crew suits.
- Slogan and first line of the main menu touched each other.

## 2026-12-23 - Demo_v19
### Added
- Five campaigns with safe saving: checked writes, three copies, recovery, copy, delete and undo.
- Photo mode (F9).
- World radio with original, licensed and public-domain music. One small line with two turning reels.
- Observation lounge rebuilt: baked light, real furniture (CC0), cups and chess pieces that can be picked up and fall at lunar speed.
- OPS-01, the first lunar mission control: one computer and one mission board. Eight navigation missions with real orbit math, in two modes (Explorer and Flight Dynamics), a sky map with real planet positions, a calculator and a logbook. The Moon route that you plan is used by the cargo flights.
- Three crew members work at the base.
- Letters from home: eleven letters that arrive after real flights and finds.
- Meteoroids: impact flashes on the Moon and streaks below in Earth orbit, about one every 30 minutes.
- Meridian Station, Moonbase, cargo flights and lunar rover.

### Changed
- The lunar rover climbs even slopes. It used to stop at slopes of about 20 degrees as if they were walls.
- The propellant panel on Meridian shows the real tank levels. It used to be a picture.
- Base buildings have riveted panels, crinkled foil and dust near the ground.

## 2026-12-22 - Demo_v18
### Added
- The complete expedition: launch, orbit, departure burn, cruise, lunar orbit, landing, surface walk, ascent, docking, way home, re-entry. Saved at each stage.
- Surface work: five samples, science station, seismometer, pennant, inspection, oxygen.
- Career 1957 to 1969 (ten flights), Free Flight, statistics, personal records, optional goals, radio loss.
- Historical Missions: 234 real missions from 1957 on, read only.
- Launch site with tower, platform, assembly building and vehicles, on the real coastline.
- Test commands `a9.Fizik`, `a9.Birak`, `a9.Ayak`, `a9.Denge`, `a9.Sefer`, `a9.Gorev`, `a9.Arsiv`.

### Fixed
- Stutter of the lander during descent: the picture now runs four physics steps behind instead of two.
- Trembling after touchdown: thrusters no longer hold attitude against the ground; the craft parks.
- Lander buried 4 m when an expedition started or resumed at the surface.
- Launch platform in open ocean.
- Outside camera jumped at rocks and bumps.
- Drift and jump of the held spacecraft in orbit.
- Astronaut could walk through the lander.
- A film that never started left a black screen; it is now reopened, then skipped.

## 2026-12-22 - Demo_v17
### Added
- Domed helmet with live reflections, panel lettering, NASA Moon and Earth maps, dust in thin flat sheets, landing camera, opening film "The Human Frontier", nine films with an archive.

### Known at release
- The Earthrise film between landing and return could stay black until skipped (fixed in v18).
- 1 % lows fell in the cabin views, probably from the visor reflections.

## 2026-12-22 - Demo_v15, v16
### Added
- Earth Return: re-entry, parachutes, splashdown, recovery. Moon and Home mission, six challenges, helmet, three flight models, cold cockpit, mission guide, short outside shots.

## 2026-12-22 - Demo_v12, v13, v14
### Added
- New cinematic main menu: Play Game, Options, Mission Select, Flight Records, Exit Program. Keyboard, mouse and controller; 16:9 and 21:9; UI scale 1.0 / 1.333 / 2.0 at 1080 / 1440 / 2160 lines.
- Flight records, kept between sessions.
- Final Approach mission (starts at 900 m).
- Video settings: three quality levels, resolution, window mode, frame limit.
- Radio captions (off by default), invert pitch, look speed.
- Breathing that follows stress.
- Test commands: `a9.Fare`, `a9.MenuDurum`, `a9.MenuCiz`.

### Fixed
- The menu ignored keyboard and controller when the window was not active at launch.
- Graphics quality always read "Custom", and stepping it cut the resolution to 50 %.
- Changing the resolution did nothing in borderless mode.
- The ground was dark after leaving orbit, depending on how long the orbit lasted.
- Engine warning text was visible to the player.
- An uninitialised variable in the dust component.

### Changed
- The cockpit is no longer drawn behind the menu: GPU time there fell from 17.5 ms to 0.9 ms. The menu is capped at 60 FPS.

