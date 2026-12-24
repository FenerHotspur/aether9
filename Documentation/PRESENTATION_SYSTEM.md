# Presentation of important moments

Source directive: `gorev_sunum_2026-12-24.txt`. The approved menus are not part of this system and were not changed.

## How it works
| Part | File | Job |
|---|---|---|
| Rules | `Presentation/A9Moment.*` | Kinds, sound, length, priority, one queue. No world needed, so it can be tested |
| Look | `Presentation/A9MomentWidget.*` | Eight different forms: flight document, ceremony, still notice, drawn mark, map, teleprinter strip, survey drawing, letter |
| Events | `Presentation/A9PresentationSubsystem.*` | Listens to the real game state: mission, base, research, station, drone, Mars, crew |
| Import | `Tools/a9_sunum_kur.py` | 24 sounds |

**Rules kept.** One card at a time. The same event is never announced twice in a session. News that is too old is dropped. Nothing appears in menus or films. Small events have no words, only a drawn mark for a second or two. Cards never take the controls. On wide screens the card stays in the middle 16:9 area.
**Music.** Four quiet layers follow danger and calm. Silence is the normal state: a calm piece may play only after more than two minutes without events.

## Settings and tests
- `a9.Sunum 0` turns the cards off, `a9.MuzikKatman 0` turns the layers off. The game's reduced-motion setting removes movement.
- `a9.An <kind>` shows one card. Scenario: `Saved/A9S_sn1.txt`, ten kinds.
- `A9Moments::SelfTest`: one queue, no repeats, no overlapping stingers, music mostly silent.

## Verified on 24 December 2026 (editor game, 1280x720)
Ten kinds seen in pictures. 24 of 24 sounds loaded. A crash in the first frame of a card was found by the self-test (a line of zero length) and fixed in `UI/A9Type.cpp`; three self-test runs since then passed 184 of 184.

## Open
- Packaged build: pictures and speed before and after, with v34.
- The owner's opinion on the sounds.
- Ultrawide and gamepad check by hand.
