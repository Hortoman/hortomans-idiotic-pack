# T35: a museum worth looking at

**Goal:** redo the zoo's museum wings. · **Owner:** him (design), me (building) · **Row:** T35

## His words (2026-12-29)

"I need the museum layout to be more attractive to the eyes, the exhibits should be well thought out in the order they go and be prettier. By this i mean two wings will be reserved for medium animals, another for small ones and the last for large ones. Each exhibit will have all growth stages for an animal, in the case of beetles or ants who are technically different mobs they will also go together. They will be passive to each other. The exhibits will have terrain resembling the animals biome (just make an exhibit layout for each biome snd assign to each animal). The exhibit walls will not be glass anymore, only the one facing the center hallway, and expanded to occupy the entire museum dome, as currently there is the dome and the exhibits inside, now the dome is the enclosure and the walls partition it. Any questions?"

## What it means (my reading)

- Wings: two for medium animals, one small, one large.
- One exhibit per animal with every growth stage in it (held at that stage); ants together, each beetle family together. No fighting inside.
- A set of biome layouts; every animal is assigned one.
- The dome is the outer wall and roof. Solid partitions divide it into exhibits that reach the dome; only the face on the central hallway is glass.
- Today: `plan`, `domes` and `museum` in `QoL_BP/scripts/zoo_land.js`; list of animals in `zoo_data.js` (from `make_zoo.py`).

## Tasks

- [ ] T35.1 His answers (questions asked 2026-12-29)
- [ ] T35.2 Plan: which animal goes where, size and biome per animal, shown to him as a list
- [ ] T35.3 Dome, hallway, partitions
- [ ] T35.4 Biome layouts
- [ ] T35.5 All stages per exhibit, held, peaceful
- [ ] T35.6 He tests it in the game
