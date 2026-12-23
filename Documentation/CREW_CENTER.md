# Crew Selection Center and astronaut careers

Directives: owner, 2026-12-23 16:46 (selection) and 17:07 (careers). One system, one save record.

## What exists
| Part | File |
|---|---|
| 24 fictional candidates in three languages | `Kaynak_Varliklar/Ekip/adaylar.txt` -> `Tools/a9_ekip.py` -> `Private/Crew/A9CrewPeople.inl`, `Dil/ekip_kisi.txt` |
| Portraits (Google Gemini, 6 x 4 atlas, loaded only while the screen is open) | `Kaynak_Varliklar/Ekip/T_EK_Portre.png` |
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

## Careers (`Crew/A9CrewGrowth.*`)
All numbers in this section are game rules (estimates chosen for play), not a real training plan.

| Topic | Rule |
|---|---|
| Calendar | One program day. The Moonbase clock drives it when a base exists. Without a base the player lets weeks pass. Flights add their own hours |
| Common training | Basic 28 days, mission 21 days, for both crews |
| Course | One skill, one level: 14, 21 or 42 days. Four places at a time. No course leads to Expert |
| Mentor | Crew member who works at Qualified or higher and above the student. 15 % or 30 % shorter. Both are busy. The mentor learns a little and stays current |
| Experience | Only from tasks that really happened: launch, docking, landing, return, samples, faults, health and air watch. Failed work counts half, clean work one and a half. The same task again within 90 days counts less. Flight time alone gives nothing |
| Expert | At least three completed tasks in real flights |
| Readiness | Piloting, repair and medical care: refresher due after 120 days, lapsed after 180. Other skills: 240 and 360. A lapsed skill works one level lower. A refresher takes 3 days. Experience never falls |
| Certificate | Both crews signed, common training complete, main skills trained and not lapsed, nobody in a course |
| Backup | Takes the seat when the prime person is in a course on the day of the flight |
| Titles | Flight experienced, Senior specialist, Proven commander, Exploration veteran: from flights, commands and expert skills |
| Debriefing | Written from the ledger: tasks, skills practised, lesson, recommended training |

Effect on flight today: with a certified crew in Easy, the engineer closes the bus B breaker after 30 to 90 seconds, depending on electrical skill (60 without a crew).

## Next
1. Five playable tests, first the bus B overload.
2. More consequences: how early a fault is reported, sample value, health care, people at the Moonbase.
3. Named certificates (EVA, lunar operations, Mars), isolation training, work at the Moonbase in the ledger.
4. Relations between people that change with shared flights.
