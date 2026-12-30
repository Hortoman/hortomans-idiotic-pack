---
description: "The next zoo museum: two floors like a mall, Victorian stone, iron and glass. Designed with him, not ordered to build"
type: note
status: active
updated: "2026-12-29"
tags: [zoo, museum]
---

# Museum, next version

Proposals P42 and P43. **Not built; waits for his order.** It replaces the 2.67.0 layout (T35) when he gives it.

## What he decided (2026-12-29)
- A second floor like a mall: terraced walkways, open down the middle, looking down on the first floor.
- **Taller domes** rather than lower rooms.
- Who goes where is my call. He floated: big animals below, medium and small up top. It must grow both **up and out** as animals are added.
- Style: the **Museo Geominero** in Madrid and London's **Natural History Museum**: Victorian, stone with iron and glass, an academic institution.

- **Sketches first; do not build or release it yet** (2026-12-29).
- Lag while loading is fine. Optimise by **spawning an exhibit's mobs only when someone is near it, and removing them when nobody is**, so they are never all there at once.

## My design (my choice, he can change any of it)
- Every wing has two floors. Ground: tall rooms for the large, then the medium that do not fit above. Upstairs: small and medium. Where possible a family's small ones stand above its big ones, so the family order he chose survives.
- Built in equal bays, so a new animal adds a bay outwards. A third floor only when wings get too long to walk.
- Ground floor under an upstairs walkway, the middle open to the roof. A bridge every few bays. A grand staircase in the hub.
- Roof: long glass vault on iron ribs, with a coloured skylight over the hub (Geominero). This replaces the low-sided dome, so upstairs rooms lose no depth.
- Materials: buff and blue-grey stone, round arches, dark wood cases and railings of iron bars, hanging lanterns. Hub: hanging skeleton (London) over a fountain.

- Sketch of 2026-12-29 (sent to him, not kept in the repository). Ground: east kings and large claws; north sea; south arthropods; west giants (megafauna, Hatzegopteryx, kangaroo). Upstairs: east chupacabra, Komodo, spitter; north trilobite and shore birds; south ants, termites, beetles; west microraptor, sharovipteryx, shrew.

## Check before building
- Spawning by distance replaces today's "a missing one comes back" in `populate` (zoo.js). Tame test animals are left alone.
- Real heights of the tallest models; room height follows.
- Room is for upstairs animals too: signs, tame buttons, the basement and `tools/zoo_map.py` (one plan per floor).
- Build time and lag on a phone: more blocks, 65+ animals. The zoo itself is still untested by him.

## Block technique (2026-12-30, he asked for a polished build that follows the game's logic)
The game has no domes or ribs; fake them.
- Curve: sample the arch in half blocks, then turn each block into a full block, a bottom or top slab, or a stair. Only those shapes. A study of one 41-wide arch used 25 full, 14 slab, 22 stair and reads as a curve.
- Depth: ribs every few blocks standing in front, glass one block behind them (also hides the notches of stairs), walls set back from columns.
- Glass in the curve: full blocks, not panes (panes leave gaps on steps).
- Palette of three: darker base, buff body, dark trim for ribs. Corbels (top slabs) under walkways.
- `minecraft:copper_bars` and `copper_chain` exist (Microsoft's block list); bars for railings, chains only hang straight.
- Odd widths, so each bay and arch has a centre block.
- Still to do at build time: stair states per direction, check in a mock test that every op is a real block and state, and his look in game.
