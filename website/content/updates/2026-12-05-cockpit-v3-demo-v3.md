---
title: Cockpit v3 and the first packaged demo
date: 2026-12-05
milestone: Demo_v3
category: COCKPIT
summary: A new Blender interior with 230 interactive parts, a demo map that wires it to the guidance computer, switches and lamps, and a script that packages a Windows demo.
media: cockpit-front
commit: 086a03c
---
The third cockpit is the one the game still builds on.

## What changed

- **Cockpit v3:** a new interior modelled in Blender with **230 interactive parts**, imported into
  Unreal and checked from the pilot's eye position.
- **Demo map:** the new cockpit and the dressed exterior together; the guidance computer,
  switches, attitude ball and warning lamps are wired, and the landing legs detect contact.
- **Packaging:** a script that builds the Windows demo (Demo_v3) and keeps the previous package.

## Checked

The eye position was checked on a test map. Demo_v3 was packaged, but no test of the
packaged build is recorded for these commits.
