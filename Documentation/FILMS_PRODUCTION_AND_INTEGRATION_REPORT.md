# Nine films: production and integration

Pictures: AI-generated with Google Gemini by Alpis Bayram. Narration: Kokoro (Apache 2.0). Text: `FILM_NARRATION_SCRIPTS.md`.

| No. | Title | Where it plays in the game |
|---|---|---|
| 1 | First Light | Archive; briefing of the re-entry flights |
| 2 | The Pad | Archive; briefing of the expedition |
| 3 | The Room | Archive; briefing of Radar Silence |
| 4 | The Seal | Archive; briefing of Cold Cockpit |
| 5 | Alone | Archive; briefing of Moon and Home |
| 6 | The Ground | Archive; briefing of approach flights |
| 7 | Orbit | Archive; briefing of Lunar Descent |
| 8 | Earthrise | Archive; between landing and return |
| 9 | Dust and Light | Archive |

- The AETHER9 emblem covers the generator's mark in all nine films.
- The originals are unchanged: 9 of 9 SHA-256 values match.
- Resolution and shape are those of the originals; nothing is stretched or cropped.

## Tests in packaged v17
| Test | Result |
|---|---|
| Archive list, moving pictures beside it, play, skip, return | Passed, runs `film1`, `menu17` |
| Briefing pictures | Passed for five briefings, run `menu17` |
| Film 8 between landing and return | **Failed**, run `gecis`: no picture, black screen until skipped. A guard was added after v17 |
| Frame rate during playback | 57.7 FPS average, 38.8 FPS 1 % low |

The lander in the films differs from the lander in the game.
