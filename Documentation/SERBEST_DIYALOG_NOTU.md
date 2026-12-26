# Free dialogue: notes for later (2026-12-26)

Status: NOT IMPLEMENTED. Proposal only, after v42.

- Base: the existing offline system (`A9TalkMind`, `UA9TalkSubsystem`). No second dialogue system. No cloud service in the game.
- Reviewed by reading only: "Aether9DialogueAI v0.2.0" (written by Gemini, sent by the owner). Not adopted: broken string literals, a setting that does not exist, memory and lore never reach the model, one fixed fallback line, tests outside `Source/`.
- Ideas kept: drop an answer whose request id is no longer current; cap the pause at 0.5 s in danger; pair a deadpan character with a plain one.
- Rules: facts come from the game, the model only words them; story and danger always cut free talk; real historical people never get generated words.
- Open owner decisions: offline only, who may speak freely, text first or voice.
- Unknown (needs measurement): speed and memory of a local model on the Ryzen 5 2500U beside the game.
