---
title: Your controller moves the cockpit
date: 2026-12-07
milestone: PadSync
category: COCKPIT
summary: Every input now has a physical counterpart. Push the stick and the hand controller tilts; squeeze the trigger and the throttle lever follows.
media: dsky-console
commit: d48b295
---
AETHER9 has no on-screen button prompts. So the controller had to speak through the cockpit itself.

## Mapping
- **Left stick + X/B** tilt and twist the hand controller (±14° pitch, ±12° yaw).
- **Right and left triggers** move the throttle lever, with trigger pressure shown on the lever.
- **A** presses the Master Alarm button; the alarm falls silent.
- **D-pad left/right** press RSET and PRO on the guidance computer.
- **View** runs a verb 16 noun 60 → 61 → 67 macro.
- In panel mode the stick jumps to the neighbouring control, and the trigger previews a key press.

## Tested
In the editor with injected controller input: no errors. A **Controls** page was added to the menu.

## Known issues
- Not yet tried with a physical Xbox controller.
- The abort buttons are decorative for now.
