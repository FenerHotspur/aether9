# Aether9 semiotic standard

Owner's decision, 2026-12-24. One sign language for every ship, station and screen. Mood taken from 1970s industrial signage; every symbol was drawn for this project (`Tools/a9_simge.py`), nothing is copied from a film, a game or NASA branding.

**Single source:** `Source/Aether9/Public/Semiotic/A9Semiotic.h` (states, colours, shapes, marks, tones) and `Tools/a9_simge.py` (symbols, lettering, place colours). A screen never writes its own amber or red.

## 1. States

| State | Colour | Shape | Mark on text screens | Sound | What the player does |
|---|---|---|---|---|---|
| Critical | red | octagon | `!!!` | master alarm, repeats until answered | act now |
| Caution | amber | triangle | `!` | one caution tone, once | act soon |
| Normal | green | disc | none | none | nothing |
| Information, navigation | blue | diamond | none | none | read |
| Neutral, identification | white | square | none | none | read |
| Off, unavailable | grey | line | none | none | nothing |

Colour is never alone: shape, number of marks and wording say the same thing.

## 2. Controls

| Control | Look | Word |
|---|---|---|
| Active | lit | ON |
| Inactive | unlit, readable | OFF |
| Locked | amber, "refused" tone when pressed | LOCKED |
| Damaged | red, slashed | BROKEN |
| Unavailable | grey, striped | NOT AVAILABLE |

- A critical or irreversible action needs two separate movements: guard then switch, or arm then fire.
- A thing that looks like a control is a control. Painted keys in the stations are being replaced or marked as fixed panels (see Open work).

## 3. Plates

- **Square** = place, **circle** = system, **triangle** = danger.
- **Filled plate** = air inside. **Outlined plate** = vacuum, helmet on.
- **Bar at the bottom** = a floor to stand on. **No bar** = weightless.
- Letter and edge colour name the place: M Meridian orange, T ITV-01 blue, H OPS-01 green, L Moon base ochre, D Dark Horizon violet-grey, A Ares Gate rust.

## 4. Lettering

| Use | Typeface (all SIL OFL 1.1) |
|---|---|
| Names of places and panels | Michroma, thickened |
| Codes, keys, instructions | Barlow Condensed SemiBold |
| Screens | Share Tech Mono |

## 5. Tones

Fewer than ten, each with one meaning: warning, caution, done, refused, radio, click.

## 6. Evidence and what we took from it

| Source | Taken |
|---|---|
| 14 CFR 25.1322 (FAA), <https://www.law.cornell.edu/cfr/text/14/25.1322> | red warning, amber caution; both must reach two senses; other coding on single-colour displays |
| FAA human factors guidance ch. 4.3, <https://hfcc.dot.gov/publications/docs/GeneralGuidance/zz_FAA_GeneralGuidanceDoc_Chapter_04_Section_03.html> | one tone for warnings, one for cautions, fewer than ten in all; cautions sound once |
| NASA TN D-7919, Apollo displays and controls, <https://www.nasa.gov/wp-content/uploads/static/history/alsj/tnD7919DsplysCntrls.pdf> | flags: grey working, striped off, red failed; guards on switches; labels say what, not how |
| NASA display standard, <https://www.nasa.gov/?p=808242> | non-colour cue for critical information; contrast at least 6:1; confirmation or two actions for irreversible commands; fixed-width digits |
| IEC 60073 (read through secondary sources only) | green normal, white and grey neutral |

**Where we differ on purpose:** IEC 60073 uses blue for "mandatory action"; the owner chose blue for information and navigation, which matches NASA's blue advisories.

## 7. State of the work, 2026-12-24

| Part | State |
|---|---|
| Central states, colours, marks, tones | written, compiling |
| Cockpit message unit, landing guide, expedition, station, navigation HUD, chase view | read the central colours |
| Meridian signs and panels | done, seen in game |
| Locked switch tone | written, not heard yet |
| OPS-01, ITV-01, Moon base signs | open |
| DSKY and CRT pages, Mission Control, crew health, Codex, menus | open |
| Exterior markings on ships | open |
| Confirmation for every irreversible action: audit | open |
| Meridian painted keys that do nothing | open |
| Dark, emergency light and low-resolution legibility test | open |
