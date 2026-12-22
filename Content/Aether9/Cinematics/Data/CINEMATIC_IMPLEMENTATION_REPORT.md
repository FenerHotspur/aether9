# Cinematic implementation report

Six in-engine sequences, chosen in `CINEMATIC_PRIORITY_AUDIT.md`, run in packaged Demo_v17 (run `cine`).

| Sequence | Trigger | Result |
|---|---|---|
| Zarya-1, 1957 | After the 1202 alarm is handled | Plays. Dial faces blank in v17, corrected in the source |
| Orbit, braking, descent | Story phases | Three outside shots, craft and Moon visible |
| Touchdown | Landing verdict from the physics | Soft landing sequence plays; a failed landing has none |

- The simulation continues behind every sequence. Views return to the cockpit.
- Skip: Enter, Space or A. Switch off: Options > Flight > Cinematic Moments.
- Launch, lunar ascent and the burn home have no separate film. They are played and shown live by the expedition cameras.

## Fault found in v17 films
In run `gecis` the "Earthrise" film between landing and return never started: the player was ready, time stayed at 0 and the screen was black for more than 100 seconds. Enter would have skipped it. After v17 a guard was added: if no picture arrives in 4 s the file is opened again, the third time without sound, and then the mission continues. The cause inside the media player is not known.

## Not verified
- No real controller has been used. Controller input was injected by software.
- No person has flown this build during the tests. Flights were made by the built-in test pilot.
- Sound was checked by level and timing, not by ear.
- 3840x2160 was not measured. The target computer runs at 1920x1080.
