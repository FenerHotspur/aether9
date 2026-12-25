# Cockpit, EVA visor, Mars habitat and wheel track kit

Owner's pack, 25 December 2026 (`Kaynak_Varliklar/Paketler_2512/kokpit_eva`). Textures and shader are the owner's; originals stay out of the public repository, the game-ready versions are in `temiz/`.

| Part | Decision | State |
|---|---|---|
| Visor scratches and glare | Added to the existing visor glass (`M_TZ_Vizor`), not a second screen effect: the glass already carries dust, wiping, cracks and the glove. Mask 2K, linear, one channel. Glare follows the kit's formula: `pow(saturate(dot(forward, sun)), 6)`, only when the Sun really reaches the glass | written, not seen in the game yet |
| Visor fog | Driven by the suit's stored heat (`Garment.Fever`). Comes in about half a minute, leaves faster, starts at the edge | written, not seen yet |
| Chevron tracks | The kit's height map with loosened edges replaces the old rover print. Tracks on the Moon were already kept forever in the save game, so no Runtime Virtual Texture is needed (it would cost video memory for the same picture) | written, not seen yet |
| Tracks on Mars and Earth | Mars: fade with wind. Earth: wash out with rain. Needs a drivable rover on Mars first; the forest road on Earth can use it now | planned |
| Glass cockpit | The 1969 lander keeps its approved analogue cockpit. OLED displays and guarded switches belong to the 2029 Mars ship | planned |
| Mars habitat and pressurised rover | Domes, tunnel, radiators, solar arrays, cables; roughness 0.78 to 0.92 under dust, dust by upward normal | planned, first building block of the Mars base |
| Acoustic profile | Vacuum: already no outside sound, only through the suit and the hull. Mars: added with the first walk there | partly |

**One number corrected.** The kit gives 206 m/s for sound on Mars. Perseverance measured about 240 m/s below 240 Hz and about 250 m/s above it (Maurice et al., Nature, 2022). The game will use the measured values, and the strong loss of high tones in carbon dioxide.
