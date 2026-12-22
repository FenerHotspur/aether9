---
title: The cabin gets its light, paint and glass right
date: 2026-12-06
milestone: Interior pass
category: GRAPHICS
summary: Three passes on the cockpit interior — dimmer fill light with narrow amber accents, matte worn paint on panels and frames, and window glass that finally shows black space.
media: window-frame
commit: bfd27d0
---
Three small passes on how the inside of the lander looks. No new textures or geometry, only
light and material settings.

## What changed

- **Light:** the flat fill light was turned down. A cold grey bounce from the Moon and three
  narrow amber accent spots now shape the cabin.
- **Paint:** panels and metal frames use one shared material — matte paint, a faint brushed
  line, light wear, and smudges where hands touch most.
- **Glass:** windows and instrument glass share a glass material. The grey veil over the
  windows is gone, space reads black, and the instruments are readable through their covers.
  Dust and glare on the CRT glass were reduced.

## Checked

In the editor's play mode only. These passes were not measured in a packaged build at the
time; later packaged builds include them.
