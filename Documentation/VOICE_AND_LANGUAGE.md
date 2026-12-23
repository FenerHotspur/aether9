# Talking to Houston, and three languages

## What the test computer can do (measured 23 December 2026, Windows 10 Home 26H2)
| | English | Danish | Turkish |
|---|---|---|---|
| Installed Windows voice | Zira | Helle | none |
| Installed offline speech recogniser | none | none | none |

So Houston can speak English and Danish here, and answers Turkish as text. **Speaking into the microphone does not work on this computer yet**, in any language. The game says so and never sends sound anywhere.

## How it works
1. Push to talk: right Ctrl, or LB and RB together. The microphone is off until the player turns it on. A bar shows that it listens.
2. Speech becomes text through an interchangeable recogniser. Today only the Windows one exists.
3. `A9TalkMind` finds the topic by keywords, reads the ship's real values and fills in an answer. 25 topics, three languages. It never invents a value.
4. A Windows voice speaks it through a radio filter, with the real delay.
5. Notes of events (bus lost, landing, piece joined) are numbers without language, so memory survives a change of language.

This is not a language model. Free conversation is not possible with it.

## Test, editor build, scenario ko1
Questions were typed by the test tool, not spoken.
| Question | Answered by | Right |
|---|---|---|
| How much fuel do we have left (English) | Houston, passed to the chief engineer | yes, 32 %, 2600 kg |
| What if we lose bus B (Danish) | Houston, passed to the chief engineer | yes |
| Oxygen level (Turkish) | flight surgeon | yes, text only |
| In simpler language (English, after Turkish) | flight surgeon | the topic was kept, the wording was not simpler |
| Our height (Danish) | flight dynamics | yes, 1201 m |
| Capital of France | flight dynamics | says that it has no answer |
| Do you remember what happened (Danish, after a fault) | Houston | yes |

Making the voice took 0.09 to 0.81 s. Processor and memory use were not measured.

## Language files
English text is the key. `Kaynak_Varliklar/Dil/*.txt` holds English, Danish and Turkish side by side. `Tools/a9_dil.py` checks them and writes the game files. Unreal's own FText system was not used, because most text is built from live numbers at the moment it is drawn, and the language can change while the game runs.
