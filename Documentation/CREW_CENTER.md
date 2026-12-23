# Crew Selection Center and astronaut careers

Directives: owner, 2026-12-23 16:46 (selection) and 17:07 (careers). One system, one save record.

## What exists
| Part | File |
|---|---|
| 24 fictional candidates in three languages | `Kaynak_Varliklar/Ekip/adaylar.txt` -> `Tools/a9_ekip.py` -> `Private/Crew/A9CrewPeople.inl`, `Dil/ekip_kisi.txt` |
| Portraits (Google Gemini, 6 x 4 atlas, 8-bit grey, loaded only while the screen is open) | `Kaynak_Varliklar/Ekip/T_EK_Portre.png` |
| Rules, notes, signature, self-test | `Crew/A9CrewCenter.*` |
| Record | `FA9CrewFile` inside `FA9CareerFile` (career save). Fields are only added |
| Screens: Registry, Dossier, Crew, Selection Rules | `UI/A9CrewWidget.*`, menu: Play Game > Crew Selection Center |

The candidate order is the portrait order and is stored in saves: never reorder, only append.

## Rules
- Six posts, four to six people, at most two posts per person. The commander is never also the pilot.
- Prime and backup crews must both be complete before the player signs. Any change removes the signature.
- Skills are words (No training to Expert), not points. There is no compatibility score. Hidden traits only appear as written observations.
- Medical screening shows a status, never a reason.

## Fact and fiction
- Fact (NASA History; NASA fact sheet FS-2011-11-057-JSC): 1959 criteria, 508 files, 110 qualified, 7 chosen; June 1965 first scientist-astronauts; 1978 first women, 6 of 35.
- Fiction: every candidate, the age limit of 50, international and mixed selection in the 1960s, the post requirements.

## Next stages
1. **Calendar and training.** Courses take days of campaign time. A person in a course cannot fly.
2. **Experience ledger.** One list of events: day, person, skill, what happened, result. Every number on screen is computed from this list, so it can be checked and never disagrees with the history. Sources are real game events only (landing, docking, fault repaired, sample analysed, EVA), never time spent. The same action again counts less each time.
3. **Proficiency.** Experience never falls. Readiness falls slowly for skills that are not used, and a refresher restores it.
4. **Mentors.** Speed depends on the mentor's real level. Takes weeks.
5. **Certificates and careers.** From training + assessment + practical proof. Several paths; not everyone becomes a commander.
6. **Debriefs and history.** Written from the ledger after each mission.
7. **Five playable tests.** First one: the bus B overload.
8. **Consequences.** Repair time, health care, sample value and how early the crew reports a fault. Skills never fly the ship for the player.

## Not done yet
Stages 1 to 8. Today the signed crew is stored, but it does not change flights.
