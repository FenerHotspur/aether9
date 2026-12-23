# Crew and letters

All people here are fictional.

## The crew at the Moonbase
| Person | Job | Arrives when | What they really do |
| --- | --- | --- | --- |
| Mira Solberg | Engineer | The habitat runs | Walks to a faulty building and repairs it in 40 s. She uses the same spare parts as the player |
| Tomas Okafor | Doctor | The medical building runs | Tops up the suit oxygen of a player who stands beside him, up to 80 % |
| Ines Duarte | Geologist | The science building runs | Works out on the plain and slowly adds science |

They look at the player, wave, and say one short line as text. Lines depend on the last landing, open faults and stocks. There are no levels, points or dialogue trees.

### How they walk
There are no recorded animations. The foot on the ground stays where it was put, the other foot goes to the place where the body will be when it lands, and the legs are solved from the hip to the ankle. On long ways they change to a lope with a short flight under lunar gravity. They leave footprints.

Files: `A9CrewMember` (movement), `A9BaseCrew.cpp` (work and words), `Tools/a9_mr_mesh.py` (suit, made for this project), `Tools/a9_kp_kur.py` (materials).
Test: `a9.Ekip getir | yuru 0 5 | el | is | durum`. `durum` prints the largest slip of a planted foot.

### Limits
- They have no voices.
- They stay outside and cannot open hatches.
- They walk around buildings, the lander and the rover, but not around single rocks.
- They do not answer. The player cannot start a conversation.

## Letters From Home
Eleven letters. Thomas Marlow flies from 1957 to 1969 and his daughter Nora writes to him, from age 6 to 18. In 2029 Nora writes to her granddaughter Ida, who commands the base.

- A letter arrives only after the flight or find it belongs to. The menu shows what is still missing.
- Read letters are stored in the campaign.
- The last one needs a walk to an old landing site. A line is scratched into the landing leg there, and it answers a question from the letter of 1968.

Files: `A9Letters`, `A9LetterWidget`. Test: `a9.Mektup hepsi 1`.
