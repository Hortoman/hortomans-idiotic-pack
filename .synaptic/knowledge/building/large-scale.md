---
description: "A world that looks full at the price of a few animals: what an animal really costs, herds that travel as a record, groups drawn as one thing, a director. Prototypes, all off by default"
type: technique
status: draft
updated: "2027-01-01"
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

**Saving.** One text holds 32,767 bytes, one more throws: some 850 records of the land as they are written now. 600 cost 1.4 ms to write; seven letters a region instead of 38 would hold 4,600. It is bytes and not letters: 10,922 of those that take three. 64 MB in all were kept whole, and writing 1, 16 or 64 MB took 6, 52 and 167 ms (official server on a fast computer, 2027-01-01; a phone will be slower). Scripts: a search within 64 blocks among 400 animals .07 ms, reading 400 places .55 ms.

**When the game is killed** (official server, nine kills, 2027-01-01). After a clean stop text and animals come back the same. After a kill they come back from **different moments**: the texts of the world are saved every 30 seconds, and the animals and blocks may be older or newer than them. So whoever keeps an animal both as a record and as a body:
- writes a number that goes up, in the record and on the body; the higher one is right
- never deletes the record while the body lives
- on loading mends both ways: a record without a body, a body without a record, two bodies of one record (keep the higher number)

Only the first half is measured; of the rules, the number was tried afterwards (below); the other two follow from it.

**Animals that must still be there: no record (raced 2027-01-01).** 200 animals of ours, the player away, ten rounds with three clean stops and seven kills, on the official server at simulation distances 4 and 6, no phone:

| | Asleep with their land | A record, and a body near the player |
|---|---|---|
| Lost or twice | 0 | 0 |
| No body after he walked through, at 4 | 0 | 14 to 56 |
| The same at 6 | 0; untied, up to 4 had strolled out of reach | 0 to 5 |
| Script at each pass, 99th of 100 | 1 to 2 ms | 5 to 10 ms |

- **How:** no `minecraft:despawn` in the file ([who stays and who leaves](spawns.md#who-stays-and-who-leaves)). Each awake animal gets the time written on it once a second, a tenth of the herd at a time. Time older than 30 seconds: it slept. Then it is put somewhere else round its home, only if the old and the new place are both out of sight; else it stays.
- **Tie them to a home,** `minecraft:home` with a `restriction_radius`, **in the base of the file** ([why there](bedrock-traps.md)). Without it, at 6, some strolled to the edge of the awake land and fell asleep where the player does not come. With a rope of 24 none of 200 was missing in nine rounds with eight kills, and the cost stayed the same. Put them back inside the rope after an absence: whoever is beyond it comes back slowly or not at all.
- **Store moments, not counters:** when it was born, when it ate. Age and hunger are then a subtraction and never have to be mended.
- **Why the record leaves holes at 4:** awake land ends 64 to 80 blocks away and nothing may appear in front nearer than 64, so there is a second or two to place a body.
- **If there is a record, the number is needed:** without it the 200 had 302 bodies after four rounds.
- A record is for what must **happen** while nobody looks: a herd that travels, a hunt.
- Nobody takes these animals away, so their number needs a ceiling of ours. Not tried: whether the owner of a tamed one is kept (the player made of script is somebody new at each start).

**Slopes for wide bodies (2026-12-31).** Level from side to side, never a step over a corner, and they leave a road on the level before they drop; otherwise they cut the road in two. The digger of nests needs the whole box loaded, so the width in chunks is the risk, not the number of blocks: dig storey by storey, the lowest last, and open the mouths at the end (planned for the [super nests](../game/hortoark-nests.md), never dug).

Related: [the world that remembers](ecosystem.md) · [measuring performance](performance.md) · [module map](module-map.md)
