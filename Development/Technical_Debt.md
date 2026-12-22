# Technical debt register

| ID | Debt | Risk | Suggested fix |
|---|---|---|---|
| TD-01 | The laptop's local git has no remote; GitHub is updated from a second clone | Histories can drift | Add the remote on the laptop once, then push normally |
| TD-02 | Easy mode is one global switch read in several systems | Hidden differences | One settings struct with named values |
| TD-03 | The landing runs in `A9StoryLoopSubsystem` (about 1,500 lines), not in a mission asset | New missions copy code | Move step by step to `UMissionDataAsset`, keep the old path until equal |
| TD-04 | Guide text is English literals in C++ | No localisation | String tables |
| TD-05 | Dozens of logs and one-off bats in the project root | Hard to navigate | Move to `Tools/` after the owner agrees |
| TD-06 | Demo map name is hard-coded in the menu subsystem | Second level cannot show the menu | Property on the game mode |
| TD-07 | Development build is what gets packaged | Console open to players, slower | Add a Shipping profile |
| TD-08 | `DefaultEngine.ini` contains an Android file-server token, a default entry of no use to this game | Noise in a public repository | Remove when Android is ruled out |
| TD-09 | Most cockpit switches are part of one mesh | Not interactive | Split per panel when a mission needs them |
