# AETHER9 blockers
Updated 22 December 2026. Each item needs something that code cannot supply.

| Blocker | What is missing | What is ready without it |
|---|---|---|
| Real controller test | A physical Xbox pad and the owner's hands | Every binding answers injected input; the on-screen glyph switches |
| Xbox Series S performance | A dev kit through ID@Xbox | Device profile without Lumen, Nanite or virtual shadow maps |
| Steam App ID, achievements, cloud | Owner's Steamworks account, fee, identity and tax forms | `Documentation/Steam_Integration.md`, store text, art drafts |
| Final capsule art | Owner's choice of direction | Drafts from real game renders in `Steam/Assets/` |
| 1440p, 4K and 21:9 on a real screen | A monitor of that size | The menu was drawn off-screen at those sizes and checked as images |
| Judging sound | Human ears and speakers | Loop levels and triggers are logged |
| Comparing v3-v8 visually | Builds deleted on 21 December with the owner's approval | Their measurement files remain |

## Security note for the owner
The repository is public. `Config/DefaultEngine.ini` contains an Android file server token that Unreal generated. The game does not use it. It was left alone because changing security settings needs the owner's decision.
