---
title: The cockpit answers the mouse in the packaged build
date: 2026-12-06
milestone: Demo_v4
category: CONTROLS
summary: Mouse interaction was confirmed in the packaged game, and the gaze focus no longer jumps to a neighbouring guidance-computer key.
media: dsky-v16n68
commit: 7722267
---
A cockpit that works in the editor does not always work in the shipped program. This one was
checked where it counts.

## What changed

- Clicking switches and keys works in the packaged EXE (Demo_v4).
- Focus is found with a thin line first and a sphere second, so a key next to the one you look at
  can no longer steal the focus.
- A test helper (`-A9BakisSira`) and `[A9]` log lines for checking it again.

## Checked

In the packaged build, with the mouse. Controllers were not part of this test.
