# Hopper scouts (planned, not built)

Owner's decision, 23 December 2026: add later, show as COMING SOON. In the game it is one line on the base board, page Geology. Nothing can be started.

## Real reference
NASA MoonFall, JPL: https://www.nasa.gov/missions/moonfall/nasas-moonfall-lunar-drones-taking-shape-at-jpl/ (read 23 December 2026). Planned for the end of 2028, not flown. Three craft and one spare, 2 m across, 1.2 m tall, 250 kg with fuel, six hydrazine engines, up to four hops and about 5 km in one lunar day, next hop within about 72 hours because the Sun moves. Released about 35 km up. Instruments: ten cameras, seismometer, neutron spectrometer, radiation spectrometer, laser reflector. Earlier reports say four craft and longer range; the newer page is used.

## In Aether9
A fictional craft of our own design. No NASA name, logo or vehicle shape. Labelled as inspired by a planned mission.

1. Choose landing places on the map: shadow, slope, fuel.
2. Set angle and speed. Flat ground, no air: range = v^2 sin(2a) / g with g = 1.62 m/s2. 1,250 m at 45 degrees needs 45 m/s, takes 39 s and rises 312 m.
3. Watch or fly the landing. Fuel is a fixed budget; take-off and landing each cost at least the hop speed.
4. The next hop must come before the shadow does.
5. Results feed A9Geo: a hydrogen sign is a reason to drill, not proof of ice.

## Needs
Craft model, hop planner page, polar ground, one save field in `FA9IndustryRecord`, REALISM_REGISTER entry, tests (range, fuel, late hop).
