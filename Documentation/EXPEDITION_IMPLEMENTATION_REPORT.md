# The complete lunar expedition: implementation and verification
22 December 2026, Demo_v18. Every statement marked "packaged" was checked in the Windows demo; "editor" means the project running with `-game`.

## What the player can do
One mission runs from the launch pad to the sea, and is saved at each stage.

| Stage | What happens | What is simulated |
|---|---|---|
| Launch preparation | Checklist in the cabin, view of the pad | Switch positions |
| Countdown and launch | Three-stage rocket, staging, manual or guided pitch | Thrust, falling mass, thin air, drag, dynamic pressure, g load, orbit |
| Earth orbit and departure burn | Wait for the window, burn for the Moon | Two-body flight with patched Earth and Moon gravity; the burn sets the real arrival distance |
| Outbound | Course correction, power fault, radio loss | Trajectory in compressed time; faults change battery and signal |
| Lunar orbit insertion | Braking burn behind the Moon | Orbit from the burn; too little or too much fails |
| Descent and landing | The existing landing flight | Unchanged rigid-body flight |
| Surface | Walk, five samples, science station, seismometer, pennant, inspection, oxygen | Lunar gravity 1.62 m/s², oxygen use by effort |
| Lunar ascent | Upper stage leaves the lower stage behind | Thrust, mass, pitch, resulting orbit |
| Docking | Close the last few hundred metres | Relative motion with thruster pulses, contact speed limit |
| Homeward burn and way home | Burn, vent disturbance, correction | Trajectory; the entry angle that results is handed on |
| Re-entry to recovery | The existing Earth Return flight | Starts with the angle the player flew |

The spacecraft is never moved to Earth by script: the entry angle comes from the burn and the corrections.

## Added in the same build
- **Career 1957 to 1969.** Ten steps. Each briefing shows what happened in history and, separately, that this flight is fiction.
- **Free flight.** Refuels itself and gives no score.
- **Statistics and personal records**, optional goals, and new qualifications.
- **Radio loss** on the way out: the player turns the antenna until the signal returns.
- **Historical Missions**, a read-only archive (`HISTORICAL_MISSIONS_REPORT.md`).
- **Launch site**: tower, platform, assembly building, vehicles, coast (`EARTH_SIDE_ASSET_INVENTORY.md`).

## Definition of done
| Item | State |
|---|---|
| Whole mission from pad to recovery in one session | Packaged v18, one session, test pilot: pad to recovery at sea. Landing 1.52 m/s, score 63; return score 79 |
| Each stage can be resumed from the save | Editor: started at stages 0, 8 and 9. Save write, read and damaged-file recovery pass in the self-test |
| Launch and staging | Packaged v18: stages at 160 s (57 km, 2,865 m/s) and 529 s (185 km, 7,168 m/s); orbit at 7,800 m/s |
| Navigation and burns | Packaged v18: departure burn to 10,864 m/s, arrival after 2 d 18 h at 186 km, orbit at 110 km. The self-test case without a correction burn fails; corrected in the source after this build |
| Surface work with goals | Packaged v18: 272 m, 111 s, 5 of 5 samples, 4 of 4 experiments, no teleports |
| Ascent, docking | Packaged v18: lift-off, docking at 0.18 m/s with no offset, 262 kg of propellant left |
| Way home and entry | Packaged v18: home burn to 1,581 m/s, hand-over to the re-entry flight, splashdown at 10 m/s, recovery |
| Failures and recovery | Bus fault and radio loss handled in flight (editor); entry failures packaged in v17 |
| Existing missions still work | Packaged v18: five career flights completed (First Orbit, Steep Corridor, Docking, Rehearsal, Landing; 79 points each). Return, Emergency, Soft and Far Side were cut off by the test script and are **not verified** in v18 |
| Performance | Packaged v18: 16 of 17 scenes average 47 FPS or more, up to 387 MB. **The surface near the lander does not meet the target: 42.8 FPS** |

## Not finished, stated plainly
- The cabin is the lander cockpit during launch and cruise. There is no command module interior.
- Rendezvous manoeuvres before the last few hundred metres are counted as time, not flown.
- Sunlight has one fixed direction in the local scene.
- The lander's legs are already open during the cruise.
- The surface view is first person; there is no astronaut body, and no people on the launch site.
- The helicopter and the recovery ship are simple models.
- Controller input was injected by the test pilot. Nobody has flown this with a real controller, and no one has judged the sound by ear.

## Results
Packaged v18 on the RX 560X, 1920 x 1080, 30 s per scene:

| Scene | Average / 1 % low FPS | GPU ms | Game VRAM, MB |
|---|---|---|---|
| Main menu (capped at 60) | 59.6 / 59.1 | 1.6 | 305 |
| Lunar orbit | 58.3 / 46.7 | 14.8 | 277 |
| Descent | 56.0 / 41.7 | 15.6 | 332 |
| Earth entry, high | 90.9 / 82.5 | 9.0 | 350 |
| Main parachutes | 93.6 / 82.6 | 8.8 | 349 |
| Sea and recovery | 91.2 / 83.0 | 9.2 | 352 |
| Entry from the cockpit | 48.8 / 40.3 | 18.2 | 361 |
| Canyon walk | 65.5 / 61.7 | 12.5 | 321 |
| Surface near the lander | 42.8 / 33.6 | 19.6 | 331 |
| Landing dust | 62.0 / 57.0 | 13.8 | 305 |
| Prologue | 121.8 / 73.8 | 5.2 | 387 |
| Video panel | 59.3 / 41.4 | 14.6 | 283 |
| Launch pad | 76.3 / 66.3 | 11.3 | 341 |
| Launch | 64.2 / 48.1 | 13.6 | 341 |
| Earth orbit | 50.9 / 47.4 | 17.4 | 340 |
| Moon walk | 78.5 / 69.6 | 10.6 | 305 |
| Historical archive (capped at 60) | 60.0 / 59.9 | 1.6 | 288 |

Self-test 112 of 113. The failed check is the Moon arrival without a correction burn.
