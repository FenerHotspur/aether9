# Save and load system

One layer (`Source/Aether9/.../Save/A9SaveStore`) now sits under every record the game keeps. The four older save classes stay; only the way they reach the disk changed.

## What the audit found (23 December 2026)

| Finding | Risk | Now |
|---|---|---|
| The Moon and expedition records carried a checksum over their exported text. A new field changes that text. | Every update that added a field would have rejected the older save as damaged. The base, station and Dark Horizon fields added since v18 would have done exactly that. | The checksum covers the raw file block, not the field list. Old files are read without the old checksum and migrated. |
| The flight log returned an empty record when its file could not be read, and the next flight wrote over it. | One damaged file could erase a whole career. | An unreadable file is never written over. |
| The flight log and landing history had one file and no backup. | An interrupted write could lose them. | Three rotating copies each. |
| Every small statistic wrote the file on the game thread, several times per landing. | Disk stalls. | Writes are merged, skipped when nothing changed, and done in the background. |
| Each new demo folder starts with an empty save folder. | A new version looked like lost progress. | On its first start a demo copies the newest records from a neighbouring demo folder. The originals stay. |

## Layout

Each campaign has five parts, each in its own file set: `Career` (flights, grades, qualifications, statistics), `Moon` (sites, tracks, finds, Moonbase, station, Dark Horizon, Ares Gate), `Expedition` (the flight that can be continued), `History` (landed craft), `Campaign` (name, time, summary, picture). Settings, camera, audio and radio choices stay in the user settings file and do not belong to a campaign.

Files: `Aether9_C<1-5>_<Part>_<A|B|C>.sav`. A file holds a marker, a CRC of everything after it, the layout and schema numbers, a sequence number, the time, the game version and the content.

- **Write:** serialise on the game thread, then a background queue writes over the oldest or broken copy, reads it back and compares it byte for byte. The two newest good copies are untouched, so a write that stops halfway cannot harm them.
- **Read:** newest good copy. If a newer copy is broken, the one before it is used and the menu says so.
- **Damaged or newer files:** not loaded and not overwritten. The menu can set damaged files aside under another name.
- **Migration:** `Migrate()` per schema step, then `Repair()` clamps impossible values (duplicate sites or crates, positions that are not numbers, a surface checkpoint without a landing place). It never removes progress.

## Player's view

Play Game > Campaign Records: five campaigns with a picture, mission, place, craft, base, career percentage, time flown and last save. Load, start new, save now, rename, copy to an empty slot, delete (asks once more, and can be undone until the slot is used again). Saving happens by itself after landings, mission parts, finds and base milestones; a small "LOG RECORDED" note appears at most every 20 seconds.

## Limits

- A flight continues from the start of its current stage, not from the exact second. Live physics is not restored on purpose. Career flights and Dark Horizon do not continue mid-flight.
- Loading a campaign restarts the level, so nothing from the old campaign can remain in memory.
- The picture is taken when the pause menu opens. A campaign that was never paused has none.
- Console save behaviour (Xbox) is untested.

## Tests

@@KAYIT_TEST@@
