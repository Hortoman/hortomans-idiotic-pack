---
description: "A world that looks full at the price of a few animals: what an animal really costs, herds that travel as a record, groups drawn as one thing, a director. Prototypes, all off by default"
type: technique
status: draft
updated: "2026-12-31"
tags: [building, mobs, performance]
---

# Large scale

**Measured on the official server (1.26, run by translation on a computer: compare rows, not phones). Drawing is counted, never timed. Nobody has seen any of it in the game.**

**The rule: what costs is being there.** 200 animals on flat land, thread time each tick over an empty world, three runs:

| | ms | |
|---|---|---|
| walking about | 7.1 | |
| standing, or its wish to walk taken out | 6.9 to 7.0 | the same |
| one leads and seven follow | 7.6 | the same |
| a hunter with nobody to hunt, looking every 60 ticks or always | 7.5 to 7.8 | hardly more |
| hunters with prey, half and half | 9.5 | a third more |
| no weight and no collision | 4.6 | |
| the same, smallest body, no breath nor name (on still figures it was the small body that helped, the components alone showed nothing) | 3.3 | half |

So sleep, leaders and slow searches save nothing that shows there. A cow costs what our big ones do: about 40 millionths of a second each with 100, 28 with 400. Uneven ground, with longer paths, was not tried. **Have fewer animals, and draw the rest.**

**Travelling herds** (`herds.js`, `/scriptevent qol:herds on`). A herd is a record: kind, heads, an oval road worked out from the day. Far away it costs nothing. Near: five heads real, the others `qol:far_herd`, seven to a thing. Going away they turn into numbers again and come back with their coat and wounds.
- Somebody's animal (named, tamed, on a lead, ridden) leaves the herd and is never touched.
- Each time a head is made real its number goes up, and it is saved **before** the animal is made. An old copy left in unloaded land has a lower number and goes when that land loads.
- Switched off, animals that stand there stay.

**A group as one thing** (`tools/light/herd.py`). Seven animals: 84 boxes and 15 bones, against 1,260 and 294 of seven plain bodies. The same 33 heads, all real or 5 real and 4 groups: 1.7 against .5 ms. Not for nearer than 36 blocks: there a group goes, so close by one sees 12 to 19 heads. *Taking boxes away ends at about half (180 of 330 for the Diprotodon): with 90 the body falls to pieces, though its outline is off by 8 % only. Look at the picture, not at the number.* Each stands at its own height by an entity property. `minecraft:transient`: never saved. It is a thing, not an animal: it must be in the list `things` of `ecosystem.js`, or it eats the budget of the real ones. The minute that compares both on a phone is in the [performance hall](performance.md).

**The land** (`ecosystem.js`, `walkers`). With herds on, one that crosses a region moves its numbers, plants follow a slow season, and luck is worked out from region and day: the same result whether somebody looks every day or once. This code over 400 days, 256 regions, 8 seeds: no drift, and after ten days 40 % of the regions have changed by 2 or more, against 22 % without herds. **Do not let animals leak evenly between regions:** it flattens the land.

**The director** (`director.js`, `/scriptevent qol:director on`): a deck without repeats, a pause only where there is enough to see, a ceiling by the memory of the device. In an hour on the stand-in: no repeats and twice the kinds for whoever stands still, but 3.5 animals near a walker in place of 5.3. The ceilings are guesses.

**An animal kept whole.** `structureManager.createFromWorld` with entities and `saveMode` World keeps name, health, property, tamed, size, tags, own data, effects; also after a restart (four kinds tried). Only the `id` changes. Three traps: placed while the first still lives, there are two; it takes every animal inside the box; anything that remembers an animal by its `id` loses it. Copying fields by script loses tamed, size and effects.

**Saving.** One text holds 32,767 bytes, one more throws: some 850 records of the land as they are written now. 600 cost 1.4 ms to write; seven letters a region instead of 38 would hold 4,600. Scripts: a search within 64 blocks among 400 animals .07 ms, reading 400 places .55 ms.

**Slopes for wide bodies (2026-12-31).** Level from side to side, never a step over a corner, and they leave a road on the level before they drop; otherwise they cut the road in two. The digger of nests needs the whole box loaded, so the width in chunks is the risk, not the number of blocks: dig storey by storey, the lowest last, and open the mouths at the end (planned for the [super nests](../game/hortoark-nests.md), never dug).

Related: [the world that remembers](ecosystem.md) · [measuring performance](performance.md) · [module map](module-map.md)
