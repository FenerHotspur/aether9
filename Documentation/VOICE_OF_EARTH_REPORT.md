# The Voice of Earth: radio report

## State

Since Demo_v27 the player can add own internet stations (`Documents/Aether9/Radyo/istasyonlar.txt`, `Name | address | about`) and own music files (`Muzik` next to it), as truck simulators do. The list that ships is empty. Windows Media Foundation decodes; nothing is stored. With at least one own station the cards below are hidden.

The receiver works offline. It plays three programs that ship with the game. **It does not play any real radio station**, because no broadcaster has given permission for use in a commercial game. The ten stations are cards with a link to their own website.

| Program | Content | Needs a path to Earth |
|---|---|---|
| Aether9 Soundtrack | Eight pieces, one per category, written for this game | No |
| Concert Hall | Bach (Air, Prelude in C), Debussy (Clair de lune, Arabesque No. 1), our own recordings | No |
| Aether Earth Service, 1969 | A fictional evening program with an announcer | Yes |

## Architecture

- `Radio/A9RadioCatalog` lists programs and stations. World stations have no stream address in code, and the self-test fails if one gets a track.
- `Radio/A9RadioSubsystem` holds power, tuning, crossfade, levels, favourites, presets, the radio path and lowering for the mission. It only reads the flight simulation.
- `Radio/A9RadioWidget` draws the 1960s receiver. J opens it in the cockpit, on the surface, in the base, in the lounge and in the station; U turns it off or on at once.
- `Moonbase/A9Lounge`: a folded room that comes by cargo. The robots set it up in eight base hours. Two seats, a window toward Earth, a receiver on the shelf, warm lamps.
- Sounds are read in pieces from disk; nothing long is held in memory. The noise player stops when it is silent.

Mission calls lower the radio to 28 %, launch and landing to 40 %, a master alarm to zero. The last two can be turned off. Mission music (one piece per part of the journey) exists and is off by default. The radio never starts by itself.

## The path to Earth

This is a symbol for the player, separate from mission communications.

| Where | Quality |
|---|---|
| Near side, Earth orbit | 100 % |
| Moonbase before COMMS-06 | 55 % |
| Moonbase with COMMS-06 | 100 % |
| Behind the Moon, no relay | none |
| Behind the Moon, with the Dark Horizon relay | 70 % |
| Far-side surface, relay only | 35 % |
| Far-side surface, relay and antenna | 90 % |
| Re-entry plasma | none |

Tapes on board keep playing everywhere.

## Eras

Historical (1957 to 1969) removes every modern station. Career flights always use it. Modern shows the ten cards. The 1969 program is fictional and says so on the panel. No real archive recording is included: none was found with a licence that was checked for commercial use.

## Stations and licences

No broadcaster was contacted. "Not cleared" means that no permission for a commercial game was found or asked for.

| Station | Country | Website | What was found | Stream address, format | Use in the game |
|---|---|---|---|---|---|
| DR P2 | Denmark | dr.dk | No terms for other apps found. DR's music agreement with Koda and NCB covers DR's own use | Public web radio exists; address not verified | Not cleared, card only |
| WQXR | United States | wqxr.org | New York Public Radio limits its platforms to noncommercial use. Names and logos need written consent ([terms](https://wnyc.org/terms)) | Not verified | Not allowed without consent, card only |
| Radio Orpheus | Russia | orpheusradio.ru | State broadcaster with its own app. No terms for other apps found | Public web radio exists; address not verified | Not cleared, card only |
| Classical FM 94.7 | China | not verified | Nothing official verified | Not verified | Not cleared, card without a link |
| Fine Music Radio | South Africa | fmr.co.za | Community station, streams worldwide. No terms found | Public web radio exists; address not verified | Not cleared, card only. The most realistic first request |
| NHK FM | Japan | nhk.or.jp | A Japanese ministry paper lists its live stream as available in Japan only | Region locked | Not possible outside Japan, card only |
| BBC Radio 3 | United Kingdom | bbc.co.uk/radio3 | The terms page could not be opened. The BBC took its streams out of TuneIn over conditions for other platforms | Not verified | Needs a BBC agreement, card only |
| France Musique | France | radiofrance.fr | Radio France terms ask for prior written permission for some uses, even noncommercial ones ([terms](https://studios.radiofrance.com/en/terms-and-conditions-use)) | Not verified | Not cleared, card only |
| BR-KLASSIK | Germany | br-klassik.de | No terms for other apps found | Not verified | Not cleared, card only |
| ABC Classic | Australia | abc.net.au | ABC is reducing its presence on other platforms | Not verified | Needs an ABC agreement, card only |

Reliability was not measured: the game never connects to these stations. Unreal can play HLS through its Electra player; plain MP3 or AAC streams would need extra work.

## Music sources

| Item | Source | Licence |
|---|---|---|
| Eight pieces | Written for Aether9 as code in `Tools/radyo/beste.py` | Own work, made with AI help |
| Instrument samples | VSCO 2 Community Edition, github.com/sgossner/VSCO-2-CE | CC0 1.0 |
| Bach BWV 846 and BWV 1068, Debussy L. 66 and L. 75 | Compositions in the public domain; Mutopia Project typesettings marked CC0 1.0 | Own recordings from CC0 scores and samples |
| Announcer | Kokoro speech model, text written for Aether9 | Apache 2.0 |

A Satie score was left out because its typesetting is CC BY-SA. A Beethoven and a Chopin score were left out for the same reason.

## Tests

Editor build, 2026-12-23, scenario `rd1`, 1280 x 720.

| Measure | Radio off | Radio on |
| --- | --- | --- |
| Average FPS | 114.0 | 114.6 |
| 1 % low | 88.8 | 92.2 |
| Process memory | About 2,937 MB | The same |

Tuning, tracks, volume and stations without permission (shown as information only) were run by script. Nobody has judged the sound by ear yet.

The large panel was replaced the same night by one small line with two turning reels, as the owner asked. It was seen working in scenario `ln2`.

## Missing

- Live playback of real stations: needs a written agreement with each broadcaster, music rights included, and a stream player. Neither exists.
- Station logos are not used, because they are trademarks.
- Nobody has judged the music by ear in the game yet. Only level, pitch and length were measured.
- Real archive recordings from 1957 to 1969.
