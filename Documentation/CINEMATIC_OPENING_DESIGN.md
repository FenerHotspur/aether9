# The Human Frontier: design

**Idea.** A documentary film from an alternate 1969 looks back at twelve years. It is calm. It speaks about responsibility, not victory. References named by the owner (Blade Runner's opening text, Apollo hardware, Alien: Isolation's sound) are used for mood only: no shot, line, sound or typeface is taken from them.

**Form.** 16:9 film inside the game, five acts, one Level Sequence per act (`LS_A9_PR_1` to `5`). Six of the owner's film clips cover 45 of the first 90 seconds; the other half is rendered live by the game. It is 16:9 without bars because the clips are 16:9 and must not be cropped or stretched. On a wider screen the sides are black. Colour starts nearly drained and grained in 1957 and becomes cleaner toward 1969.

**Mark.** The AETHER9 emblem and name sit at the lower right in every shot. In the clips it is part of the video; over live shots the widget draws the same mark in the same place.

**Light.** One strong source per shot: sunrise behind Earth, the map wall, launch flame, engine flame, a warming vacuum tube, the real mission Sun. The rest stays dark.

**Typography.** Archivo (SIL Open Font License), capitals, wide spacing. Chapter: large year, thin amber line that draws itself, small title. Subtitles sit low and centred, clear of the emblem, and follow the voice. A very slight brightness movement suggests an old projector.

**Sound.** Everything is synthesised by `Tools/a9_prolog_ses.py`: low drones, detuned saw "strings", relay clicks, static, a distant launch, engine noise. Act IV is almost silent. The music opens to D major in act V, stops before the title, and returns with one low hit and a long chord. It drops under the narrator.

**MetaSounds.** Not used. The film needs sample-exact timing against the voice, so the score is one rendered track. MetaSounds are useful when sound must react to play; nothing here reacts.

**Narrator.** Kokoro-82M (Apache 2.0) run locally, no paid service. The voice is a blend of two stock voices, so it is nobody's voice. Measured fundamental about 90 Hz, a baritone.

**Player control.** First launch plays it once. Main menu > Watch Intro replays it. Enter, Space, Esc, A or B skips. A mouse click first shows the hint, a second click skips. The simulation is paused the whole time, so no mission value changes.

**Fallback.** Missing clip: the in-engine shot under it is shown. Missing sequence: the menu opens directly. Missing sound: the film continues with subtitles on its own clock. Missing set: that object is absent and a warning is logged.
