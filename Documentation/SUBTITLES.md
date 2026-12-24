# Subtitles

One system for radio, crew, Houston, tapes and the opening film: `Source/Aether9/*/UI/A9Subtitle.*`. Off by default (owner's decision: no text on screen); Options > Audio > Subtitles turns it on.

## Reference and sources
The Last of Us Part II (Naughty Dog) is the reference for the way of thinking, not for its look: size, background, speaker names, name colours, direction and colour can each be set. Reading guidelines used: at most two lines, about 38-42 letters a line, at least one second a line, 46 px at 1080p for a television (Game Accessibility Guidelines, gamedeveloper.com). No design, font or picture was taken from another game.

## Rules
| Rule | Value |
|---|---|
| Sizes at 1080p | Small 26, **Standard 32**, Large 40, Extra Large 50 px (owner, 2026-12-25: not too big; was 30/37/46/58) |
| Letters a line | 44 / 42 / 38 / 32 |
| Lines | two, balanced; longer speech is cut at a sentence into pages timed to the voice |
| Reading speed | 17 letters a second, tail 0.45 s |
| Fade | in 0.16 s, out 0.30 s |
| Two speakers | the unfinished line rises and stays 1.3 s; the new one waits until its place is free; the same speaker replaces himself |
| Background | Off, Soft (fades on all four sides), Darker, Solid |
| Radio, tape | thin lines beside the name, two dots |
| Prompts | the subtitle climbs above any prompt that calls `A9Subs::Occupy` |

The standard size is below the 46 px television guideline by the owner's choice; Extra Large is above it.

## Tests
Self-test "altyazi": every line in the game (1251), three languages, four sizes: no lost word, no third line, no line wider than the screen. Drawings for 4K, 21:9, 32:9, 4:3 and 720p: `a9.AltyaziCiz <w> <h> <name>`. Not tested: a native speaker's review of the Danish text, a real television, a packaged build.
