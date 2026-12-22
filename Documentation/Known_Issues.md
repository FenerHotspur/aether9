# Known issues

| ID | Issue | Severity | State |
|---|---|---|---|
| KI-01 | Cockpit white and washed out (v7-v10) | High | **Fixed.** `sg.ShadowQuality=1` reduced the sun to one shadow cascade, so sunlight leaked through the hull. Windows now uses 3 cascades like the Xbox profiles. A self-test guards it |
| KI-02 | Ground dark after leaving orbit | High | **Fixed in v13.** The first fix (v11, v12) only worked for some orbit times. The sphere now settles on one face that matches the terrain |
| KI-03 | Bus trip survived a retry and left the engine dead | High | **Fixed** 22 Dec |
| KI-04 | Real Xbox controller never tested | High | Open: needs the owner and a pad |
| KI-05 | Menu has one long hitch shortly after start | Medium | Closed: it is the switch to full screen |
| KI-06 | High-resolution screenshots smear while descending | Low | Capture artefact only; the live picture is sharp. Use `Shot` in motion |
| KI-07 | The approach orbit before the landing is a scripted profile | Medium | Partly solved in v18: launch, cruise, lunar orbit insertion, ascent and return are simulated. The braking phase that leads into the landing is still a profile |
| KI-08 | No yaw read-out in telemetry | Low | FDAI ball only |
| KI-09 | No save inside a stage | Low | v18 saves the expedition at each stage. A stage that is interrupted starts again |
| KI-10 | Controls cannot be rebound (captions, invert pitch and look speed exist since v13) | Medium | Open: needed before a Steam release |
| KI-11 | Craft rests at 7 deg on a slope after some landings | Low | Within limits; site dependent |
| KI-13 | Some breaker labels were in Turkish | Low | **Fixed in v17** |
| KI-14 | Menu artwork comes from an AI-generated image | Info | Must be declared on Steam |
| KI-12 | Demos v3-v8 no longer exist on disk (removed 21 Dec to free space) | Info | Only their measurement files can be compared |
| KI-15 | Lander stuttered during descent | High | **Fixed in v18.** See `PHYSICS_WORLD_INTEGRITY_REPORT.md` |
| KI-16 | Lander buried when an expedition started at the surface | Critical | **Fixed in v18** |
| KI-17 | On a crater rim one footpad can hang up to about 60 cm above the hole | Low | Open: legs do not adjust one by one |
| KI-18 | "Earthrise" film stayed black in v17 | High | Guard added in v18: reopened twice, then skipped. The cause inside the media player is unknown |
| KI-19 | Cabin during launch and cruise is the lander cockpit | Medium | Open: no command module interior |
| KI-20 | Films contain AI-generated pictures | Info | Credited in the game; must be declared on Steam |
