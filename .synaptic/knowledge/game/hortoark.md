---
description: "Hortoark, working name: the animals that lived as a theme of their own inside the pack: its border, lands, order of work, memory, and how it could leave one day"
type: design
status: draft
updated: "2026-12-31"
tags: [game, mobs, biomes]
---

# Hortoark

**State: a design of the megafauna's designer (2026-12-30), nine rounds on paper. The owner has not seen it, nothing of it is in the game, nothing was tried in the game. Do not build it unless he says so.**

**What it is:** animals that lived, at the largest scale the pack can carry, realistic, light and led by science; found in lands that need them. An idea of the genre, never a copy: no name, design, number or story of another game.

Read with it: [ranks, alphas, cousins and the door](../building/species-ranks.md) · [its 29 families, a draft, and lands](hortoark-families.md) · [the bugs](hortoark-bugs.md).

| Settled for the designer | A guide | Open |
|---|---|---|
| the border | the 29 families and who is in them | the final name |
| ranks, alphas, cousins, the door | counts: about 200 bodies and 60 cousins, a measure, not a goal | legends: which, what they do, how obtained |
| old animals sorted apart, none deleted | the order of work | lands, their map, how they live beside Minecraft's |
| built by families; families and lands ask for each other | the ten lands | when it leaves the pack |

## The border

**In:** animals that lived, and legends with a real source. **Out, and still in the pack:** bosses, events and aliens. What is out needs no sheet and follows no rule from here. The alpha of an epic is the one bridge: an animal, fought like a miniboss.

**The bugs** are [a branch of their own inside](hortoark-bugs.md) (2026-12-31; before, the big ones went out). Today's solifuge, whip spider, whip scorpion, mantis and scorpion wait until each has its Hortoark version. Nothing is deleted.

## Lands

A family names the ground and the climate it bears; who can live in a land is worked out from that, not chosen. Right ground and wrong climate: only through a cousin. Table: [the 29 and the lands](hortoark-families.md).

**A land owes five pieces:** a plant that answers, a resource, a danger, an event with a warning (6 to 20 days of rest, and it belongs to the place, not to the player), and a trace that stays. Two families move it and two others live off it. Each land gives one thing that another one needs.

**Only the Redwoods are designed**, on the [redwood valley](../../../tools/redwood/README.md):
- the cone stays shut until heat or a boring beetle opens it, as in the real tree ([source](https://www.nps.gov/parkhistory/online_books/science/12/chap10.htm), read as a summary). **Corrected 2026-12-31:** that is the giant sequoia, not the coast redwood; seed falls all year and dies on the litter, so what fire gives is **bare soil**. The plant answers to bare soil, however it was made: fire, a digging beetle, a rotten log. Our wood joins fire (Sierra) and fog (coast): a licence
- bark that does not burn, shed where the Megatherium sharpens its claws
- the low branch: leaves fall without wind, look up
- the quiet fire: a smell of smoke the night before; it burns litter, never trunks nor anything built, every 12 days at most
- a black clearing, and sprouts some days later

The other nine have only first ideas. Special biomes for the [safari](safari.md) come from here, one at a time.

## Beside Minecraft's biomes: three ways

| | How | For | Against |
|---|---|---|---|
| **On top** | each animal appears in the nearest vanilla biome | works today | no plants nor events of ours |
| **Among them** | a biome of ours takes a share of a vanilla one, as the redwood valley | found by walking | noise chooses where, the shape of the land cannot change |
| **A world apart** | a dimension with a drawn map | everything where we want it | the game gives an empty one: our code places every block, as on [Mars](mars.md) |

Proposal: the first now, the third as the goal, and the map only when two or three families are done. For the second, [Microsoft's page](https://learn.microsoft.com/en-us/minecraft/creator/documents/biomes/custompartialbiomereplacement) calls it experimental, while our probe of the redwoods ran on the official server without experiments: check again before relying on it.

## Order of work, no dates

| Step | What | Opens |
|---|---|---|
| 0 | finish the [megafauna](../building/megafauna-family.md): moves, taming, behaviour | |
| 1 | the floor of the Redwoods: ants, termites, beetles, shrew, small ones. Most bodies exist, their trades do not | Redwoods |
| 2 | shore, claws, fish | River, Swamp |
| **stop** | one whole epic, with group and alpha, measured on a phone. The rest hangs from it | |
| 3 | cold blood and the coal forest | Dunes |
| 4 | herds and nests | Plain |
| 5 | tyrants, raptors, long necks | |
| 6 | those with hands | Jungle |
| 7 | sky | Isle |
| 8 | sea | Sea |
| 9 | cold | Steppe, Frozen South |
| 10 | legends | |

Prey before hunter. One family finished before the next begins.

## The animals older than the megafauna

| Proposal | Who |
|---|---|
| Better body first, in this order | shrew, *Sharovipteryx* · *Deinocheirus*, *Jaekelopterus* · scorpion into *Pulmonoscorpius* · *Gigantoraptor* |
| Body done, trade missing | dung beetle, rhinoceros beetle, ants, termites |
| Become cousins | Maip and *Saurophaganax* · frigatebird and pelican |
| Wait for their family | *Microraptor*, *Hatzegopteryx*, seagull, mosasaur, elasmosaur, *Anomalocaris*, trilobite, *Mixopterus* |
| Undecided | Komodo, spitter, kangaroo |

The order differs from [the state of each body](../building/mob-status.md), which is the owner's. His wins.

## Memory, worked out, not measured

Microsoft's line is 150 MB of sheets; today's menus and portraits take 22 of it, so 128 are left.

| 200 bodies and 60 cousins with | MB |
|---|---|
| three bodies for each epic and unique | 284 |
| fossils only in the museum | 242 |
| sheets 35 % lighter as well (measured on one animal) | 157 |
| epics with one body as well | **115** |
| and a whole extra coat for each alpha | 171, does not fit |

So an alpha is told apart by size, scars and light, or by tinting zones of the same sheet (five ways wait in the next picture of the performance hall: [which](../building/performance.md)). Not known: whether the game keeps every sheet of a pack loaded.

## If one day it leaves the pack

Three steps, each useful alone: **a border inside** (own list, folder and one menu entry) → **two packs released together** → **alone**.

- **The border is in lists of names, not in imports** (counted by a script, 2026-12-31, 2.91.102; read, not run). Of 139 scripts 14 are only animals, 49 shared, 37 the pack's, 39 the owner's. Past `main.js` only the menu and the zoo import animal scripts. The names leak through `menu.js`, `spawns.js`, `ecosystem.js`, `mobs.js` (radar), `events.js` and the zoo's lists. So: one row per animal in `tools/roster.json` that the rest reads; moving folders or splitting imports would gain nothing.
- The roster is not the border: ants sit under `arthropods`, looks of a boss under `misc`.
- **The `qol:` names never change**, or animals in existing worlds are lost.
- **Unknown:** whether another pack can read what a world saved under this one. Try on a copy.
- The name holds the name of another game: look at it again before publishing it alone. In reserve: Lazarus (an animal that vanishes from the fossils and is found alive), Strata, Deep Time.

## What it touches here

- **[The two icons](../../playgrounds/T29-two-kings/tasks.md):** the Therizinosaurus is the model epic: groups of two to four, males that dance and shove, territorial and not a butcher (it warns three seconds, shoves or throws you, and fights for real only if you hit back). The *Baryonyx* abilities are left empty: they are the owner's.
- **[Birds](birds.md):** as companions, the pelican and the frigatebird would lose their chest. His decision.
- **Bosses that can be tamed:** his decision; none is named here.

**Lessons for the next design:** agree the system before filling a list. Write animals from what they need, then work out each place's cast; a grid that asks for three residents gets dull ones. Try a rank's rule on the neighbours that nearly pass. Work out the price of a promise of looks before drawing it.
