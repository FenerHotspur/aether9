# Earth: implementation

| Item | State |
|---|---|
| Surface from NASA imagery with day and night side | Implemented |
| Ocean glint that follows view and Sun | Implemented |
| Separate cloud sphere with cloud shadows | Implemented. Cloud source is 2048 pixels wide |
| Thin blue air, sunlit side only | Implemented |
| Dim city lights | Implemented |
| Same Earth in every flight camera | Implemented |
| Volumetric clouds | Not implemented. Too costly for the target card, and invisible at this distance |

Earth is drawn 3.4 degrees wide in flight and 5 degrees in the menu; the true size from the Moon is 1.9 degrees. This is a deliberate enlargement. Sources and licences: `EARTH_SOURCE_AND_LICENSE_INVENTORY.md`.
