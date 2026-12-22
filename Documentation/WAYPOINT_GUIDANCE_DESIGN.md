# Navigation, markers and flight director: design

**Principle.** The sight shows measured values and a computed instruction. If something cannot be computed, it is not drawn. A bearing arrow never stands for a safe path.

| Element | Meaning | Source |
|---|---|---|
| Compass tape | Heading of the craft, target tick | Craft rotation |
| ALT, V/S, DRIFT, SLOPE | Height above ground, vertical speed, sideways speed, ground slope below | Radar altimeter, velocity, ground trace |
| MODE | Program shown by the guidance computer | Guidance computer |
| Bracket marker | Target with range | World position, projected by the active camera |
| Chevron at the frame edge | Direction to a target outside the view | Same projection, clamped |
| Ring and cross | Attitude the flight director asks for, against the present attitude | Range, height, speeds, gravity, tilt limit |

**Solution state.** The flight director reports when it has no valid solution (too low, too far for the remaining height, no target) and then disappears.

**Where it is drawn.** In the cockpit only inside the front window, like a reflected sight. In exterior views it moves to the frame edge. This is the owner's requested exception to the rule "no 2D HUD". `a9.Nisangah 0` turns it off.

**Amount of help.** Guided: marker, chevron, flight director. Standard: marker and data. Advanced: nothing unless the player turns it on (Options > Cameras > Window sight).

**Targets.** LZ-ALPHA is placed on the flattest ground near 70 m ahead. Pinpoint Landing uses its own beacon site, found on the flattest ground within 80 m.

**Studied sources.** Apollo News Reference, LM guidance, navigation and control (https://www.nasa.gov/wp-content/uploads/static/history/alsj/LM08_Guidance-Navigation-Control_ppGN1-48.pdf); Apollo lunar descent guidance R-695 (https://www.nasa.gov/wp-content/uploads/static/history/alsj/ApolloDescentGuidnce.pdf); LM displays and controls TN D-7919 (https://www.nasa.gov/wp-content/uploads/static/history/alsj/tnD7919DsplysCntrls.pdf). The LM pilot also had a window grid that the computer referred to; our sight follows that idea in a fictional craft.
