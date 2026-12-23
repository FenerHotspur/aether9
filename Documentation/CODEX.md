# Codex, the mission knowledge archive

Started 23 December 2026. Menu: Archive, Codex. Works offline.

## Existing design language it follows
Taken from the Historical Missions archive, which was read before the work began.
- Typeface Archivo, Regular and Medium. Titles in spaced capitals.
- Colours: amber E09A45 for the active thing, dim amber 8E6635 for labels, ivory E6E1D2 for text, grey 9A9688 for secondary text, dark panels 15120E.
- Panels are flat boxes with corner marks. Lists have rows of 54 pixels, a bar on the left of the chosen row and a state on the right.
- Left column narrows down, middle column lists, right card shows. A page has a drawing on the left and text on the right.
- Thin scan lines, no other effects. Everything is drawn in a 1920 x 1080 frame and scaled.

Nothing in the existing screens was restyled. The main menu was cut to four headings on the owner's request of the same day.

## Files
| File | What it does |
|---|---|
| `Kaynak_Varliklar/Codex/*.txt` | Source text of 70 pages and 40 drawings |
| `Tools/a9_codex.py` | Checks ids, conditions, links, sources, drawings. Writes `Content/Data/Codex/codex.txt`. `ceviri` lists untranslated text |
| `Source/.../Codex/A9Codex` | Reads the file, collects facts from the save, decides the state of a page, gives live values |
| `Source/.../UI/A9CodexWidget` | The screen |
| `Kaynak_Varliklar/Dil/kodeks*.txt` | Danish and Turkish |

## States
| State | Meaning |
|---|---|
| Undiscovered | The condition is not met. The page tells what to do |
| Available | Open from the start: ship systems, emergency guide, basic science |
| Unlocked | Earned by something the player did |
| Updated | Paragraphs were added since the page was last read |

Conditions read the real records: landings, dockings, samples, faults noted by the ship, buildings, flight plans, ITV-01 and so on. The Codex keeps no progress of its own. Only the number of paragraphs read is stored, in the personnel file. Old saves load.

## Kinds of knowledge
Each paragraph carries one word: HISTORY for documented events, SCIENCE for established knowledge, MODEL for estimates and the rules of this game, STORY for fiction.

## Limits
- Three paragraphs wait for a Mars orbit or a Mars landing. The game has neither yet.
- Sources are named by title and publisher. The number in the text was checked against the source only where `LUNAR_INDUSTRY.md`, `ITV01_RESEARCH.md` or `MARS_RESEARCH.md` say so, and for the planets, MOXIE and the Mars radiation values. The rest comes from general knowledge of the named works and needs a review by a person.
- Danish and Turkish were not reviewed by a native editor.
