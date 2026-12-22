# Steam integration readiness

**State: prepared on paper, not enabled.** There is no App ID, and no plugin was added, because nothing could be tested without the Steam client and the owner's account.

| Feature | Plan | Needs |
|---|---|---|
| Initialisation | `OnlineSubsystemSteam` plugin, `[OnlineSubsystemSteam] bEnabled=true`, `SteamDevAppId` | Real App ID. 480 is Valve's shared test ID and must never ship |
| Achievements | Map existing events (below) through one small subsystem that does nothing when Steam is absent | IDs defined in Steamworks |
| Cloud saves | Steam Auto-Cloud on `Saved/SaveGames/*.sav`; exclude graphics settings | Path configured in Steamworks |
| Steam Input | Start with the standard Xbox template; publish an official layout after a real pad test | Physical controller |
| Launch | Default launch option = `Aether9.exe`; restart-through-Steam check in Shipping only | App ID |
| Build upload | SteamPipe depot script with a placeholder ID | Owner login; credentials never in the repository |

## Achievement candidates (events already exist in code)
First contact (soft landing) - Feather (<= 1 m/s) - Still go (1202 cleared) - By the numbers (full simulation landing) - Dead stick (survive a bus failure) - Fumes (land with < 5 % fuel) - Another 1957 (see the flashback).

## Why not enabled now
The project rule is "no unnecessary plugins". Enabling Steam without testing would add a start-up dependency to a working build.

Source: https://dev.epicgames.com/documentation/en-us/unreal-engine/online-subsystem-steam-interface-in-unreal-engine
