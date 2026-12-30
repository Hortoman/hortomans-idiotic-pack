# T35: a museum worth looking at

**Goal:** redo the zoo's museum wings. · **Owner:** him (design), me (building) · **Row:** T35

## His words (2026-12-29)

"I need the museum layout to be more attractive to the eyes, the exhibits should be well thought out in the order they go and be prettier. By this i mean two wings will be reserved for medium animals, another for small ones and the last for large ones. Each exhibit will have all growth stages for an animal, in the case of beetles or ants who are technically different mobs they will also go together. They will be passive to each other. The exhibits will have terrain resembling the animals biome (just make an exhibit layout for each biome snd assign to each animal). The exhibit walls will not be glass anymore, only the one facing the center hallway, and expanded to occupy the entire museum dome, as currently there is the dome and the exhibits inside, now the dome is the enclosure and the walls partition it. Any questions?"

## His answers (2026-12-29)

- Order along a wing: **by family**.
- Aliens, idiots, astronauts, rock troll, lurkers: **"Basement (and try and fix the issue where all the ponds and waterways have no bottom causing water to rush to the void, same with the nether, give it s nether brick border to prevent lava taking up loading power)"**
- Look-only previews: **"Everything and everytime s mob gets added or updated the zoo is expanded or remodeled as needed, this is why i asked it to be future proof)"**
- Passive to the player too.
- Dome: the painted sky (solid sides matching each biome, glass roof). **"Also before starting i want to ask for each enclosure to have a sign with the name of the species and a button under it that would spawn a tame version at the centre of the museum ready to test, pressing another button would despawn any tames already spawned and replace with the new press"**

## What it means (my reading)

- Wings: two for medium animals, one small, one large.
- One exhibit per animal with every growth stage in it (held at that stage); ants together, each beetle family together. No fighting inside.
- A set of biome layouts; every animal is assigned one.
- The dome is the outer wall and roof. Solid partitions divide it into exhibits that reach the dome; only the face on the central hallway is glass.
- Today: `plan`, `domes` and `museum` in `QoL_BP/scripts/zoo_land.js`; list of animals in `zoo_data.js` (from `make_zoo.py`).

## Tasks

- [x] T35.1 His answers (2026-12-29)
- [x] T35.7 Water and lava held in: every pond and waterway has a bottom and a rim, the Nether ground past the island gets a nether brick border
- [x] T35.8 A sign per exhibit and a button that spawns a tame one at the museum's centre, replacing the last
- [x] T35.9 Basement for aliens, idiots, astronauts, rock troll, lurkers
- [x] T35.2 Plan: which animal goes where, size and biome per animal, shown to him as a list. **Started (2026-12-29, 2.64.0):** `tools/roster.json` holds wing (large, medium, small, basement), family and place of each animal, by hand; `make_zoo.py` passes them to `plan` in `zoo_land.js`, which already sorts today's glass boxes that way. Sizes are a proposal for him to correct. Biomes added in `zoo_catalog.js` (2.67.0); the list itself was not shown to him
- [x] T35.3 Dome, hallway, partitions
- [x] T35.4 Biome layouts
- [x] T35.5 All stages per exhibit, held, peaceful
- [ ] T35.6 He tests it in the game

2.67.0 (2026-12-29, `tests/zoo_test.mjs`, mock only). My choices: the tame one appears just north of the spawn; exhibit animals have resistance and weakness, so they can still posture at you but not hurt; the island's waterways now stop short of the edge.

2026-12-30: rebuilt as version 3 on his order (2.69.0), see [design](../../knowledge/game/museum-v2.md). The test below replaces the 2.67.0 one.
