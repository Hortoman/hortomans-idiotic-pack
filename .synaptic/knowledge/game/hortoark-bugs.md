---
description: "The bugs of Hortoark: one great family of insects, arachnids and other small life, usable outside it, with narrow places, one switch for what is invented, six families, and today's big five in quarantine"
type: design
status: draft
updated: "2026-12-31"
tags: [game, mobs, biomes]
---

# Hortoark: the bugs

**State: the owner said yes on 2026-12-31 ([his answers](#what-the-owner-answered-2026-12-31)). Four parts are built, tested on the stand-in and on the official server, not seen in the game ([what is built](#built-2026-12-31)); the rest is a design of the megafauna's designer.** It replaces "the big arthropods get a theme of their own". Read [Hortoark](hortoark.md) and [ranks](../building/species-ranks.md) first; what the bugs do today is in [arthropods](arthropods.md) and [ants](ants.md).

| Settled for the designer | A guide | Open |
|---|---|---|
| a branch inside Hortoark, families under it, several ranks, filled little by little | the six families, who is in them | which bug is whose version |
| bodies can serve outside: enchantment, dungeons, another pack; some may be Hortoark's alone | three layers, one switch | |
| dangerous ones have narrow places, small life is everywhere it belongs | tiers of minions | the bee: where it is born |
| fantasy is allowed and is told apart from what is known | the medal and the canonical mode | the first new body: he wants "the mantis that glides" |
| today's big five wait until each has its Hortoark version; the solifuge is welcome as it is | | |

## What the owner answered (2026-12-31)

| Asked | His words |
|---|---|
| Bugs inside Hortoark? | "Sí, como una rama suya" |
| Which event is the bugs' own? | Bane of Arthropods was only the enchantment; "el evento sería Arack Attack, como la película cringe" |
| Where are the big ones born? | "En su bioma, cuevas, mazmorras y eventos" |
| Nests? | "Por lo pequeño, en los de hoy": [today's anthills](ants.md#anthills-more-alive-2026-12-31) first; he has seen [the two super nests](hortoark-nests.md) |
| Ants in the City? | "Sí, se calman al rato, y se puede volver" |
| An insect house? | "Sí, un área nueva" |
| What first? | "La mantis que planea" |

## Built (2026-12-31)

Tested on the stand-in and on the official server; **not seen in the game**.

- **Places** (table below), and **guards**: a monster room of the game gets one or two of them, once, out of sight (`guards.js`).
- **Arack Attack**, the twin of My ANTagonist at night: 20 arachnids in waves of 2, 3, 4, 5 and 6, ours with the game's spiders (`arack.js`). Our choice, he may change it: the night, the waves, and the pay (glow berries, fermented and plain spider eyes, three of each: what tames three of them). Nothing of the film is in it but the name.
- **Today's anthill:** crumbs, a larder, workers that carry the meat: [ants](ants.md#anthills-more-alive-2026-12-31).
- **The insect house** beside the museum: [below](#museum).

## Three layers

| Layer | Holds | Outside Hortoark |
|---|---|---|
| **Body** | model, coats, moves, attacks, the family `arthropod` | whole |
| **Trade** | what it does to its land, who follows it, who fears it | asks "is this my land?"; if not, nothing happens and nothing breaks |
| **Role** | wild · minion · raid | a minion is the same body with less health, no taming, no drops |

Each bug also says its **reach**: `everywhere` · `capped` (body without trade nor licences) · `hortoark` (never born outside). A body never asks for a land by itself; an empty trade is a valid animal.

## What is invented, and the canonical mode

The sheet has three lines: **real** (the fossil or the living animal, with source and true size) · **step** (what is enlarged or deduced, from which trait) · **licences** (as many as wanted, each written down). A bug with no licence wears a **medal** in the book. Each licence is a switch, so the **canonical mode** is only "all licences off", and capping a bug outside Hortoark uses the same switch. Size counts as a step, not a licence.

## Places

| Kind | Where it is born |
|---|---|
| **Small life:** harmless, cheap, a link in a chain | any land that bears it, vanilla biomes too |
| **Dangerous or big** | its land · under the ground · a dungeon or raid that calls it · an egg |

Small life fills a place with trades, not with numbers: it recycles, pollinates, warns, and passes one event on to the next. 

**The big ones, since 2026-12-31** (in the game's files `spawn_rules/`, written by `make_spawns.py`, and in `spawns.js`):

| Animal | Before | Now |
|---|---|---|
| Whip spider | surface of jungle, lush, dripstone; any green land at night | caves under jungle, swamp, lush and dripstone; monster rooms; raid |
| Whip scorpion | surface of mesa, swamp, savanna; any green land at night | caves under mesa, swamp, savanna and dripstone; monster rooms; raid |
| Scorpion | surface of desert and mesa; any green land at night | desert at night; caves under desert and mesa; rooms in dry land; raid |
| Solifuge | surface of desert, mesa, savanna; any green land at night | desert; caves under desert, mesa and savanna; rooms in dry land; raid |
| Mantis, both | surface of jungle, savanna, flower forest | jungle by day |

All of them come from an egg too. "Dunes" is read as the vanilla desert until that land exists. A mantis stays out of caves and rooms: it hunts by sight, among leaves. A room is a spawner on cobblestone, so mineshafts and strongholds do not count.

## Six families

| Family | Thread | Who | Where |
|---|---|---|---|
| **Colonies** | nobody commands and all gets done | ants, termites, *Titanomyrma*, bees | soft soil |
| **Cleaners** | without them the forest chokes | dung, rhinoceros and burying beetles, giant snail | litter, sand |
| **Flower wings** (new) | where they go, something sprouts | Kalligrammatidae, moths, small dragonflies | Redwoods, Jungle, Plain |
| **Coal forest** | when the air let bugs grow | *Pulmonoscorpius*, *Arthropleura*, griffinflies | Swamp, Jungle |
| **Those of the dark** (new) | they feel you before you see them | whip spider, whip scorpion, solifuge, giant centipede | caves, dungeons; the solifuge also Dunes |
| **False mantises** (new) | what looks like a mantis is not one | Titanoptera, *Manipulator* | Jungle |

Snails are no arthropods: they belong to the branch and do not carry the family `arthropod`. The bugs of the sea (trilobite, *Jaekelopterus*, *Mixopterus*, *Anomalocaris*) stay in their water families and do carry it.

**Minions, a guide:** tier 1 swarm (termite, ant) · tier 2 one that changes the fight (solifuge, whip spider) · sub-boss (a grown solifuge or whip scorpion). A dungeon asks for a tier, not for a name.

## The big five

| Today | Hortoark version | What the fossil says | What would change |
|---|---|---|---|
| Solifuge | **stays, as a declared licence.** Fossil cousins: *Protosolpuga*, *Cratosolpuga* | the order is known since the Carboniferous, the oldest one badly preserved | a better body; tier 2 and sub-boss |
| Mantis | *Gigatitan* | Triassic, wingspan 33 to 40 cm by source, spined grasping forelegs, probably glided, ridged wings perhaps for sound | the second jump becomes a glide; it calls with its wings |
| Scorpion | *Pulmonoscorpius* | Carboniferous; whole ones up to 28 cm, one fragment estimated at 70; large side eyes, probably hunted by day | by day, not by night |
| Whip scorpion | *Geralinura* | Carboniferous; spiked arms without pincers | another outline |
| Whip spider | *Weygoldtina* | Carboniferous, about 315 million years; size not found | |

**Other candidates.** *Manipulator*: amber of Myanmar, about 100 million years, tiny; that it hunted is disputed since 2022, it may have fed on flowers: it could wait among them. *Arthropleura*: 2.6 to 2.7 m, probably a plant eater, needs no enlarging. Giant centipede: no giant fossil one was found, so a licence. Kalligrammatidae: lacewings that looked like butterflies long before butterflies, eyespots, a long tube to sip with. *Pebasiconcha*: a land snail with a shell of 25.6 cm.

## Nests (ideas; the ants are the owner's)

- **Deepened in [two super nests](hortoark-nests.md)** (2026-12-31, on paper): a city of ants and a termite house that breathes. The rule the player learns lies in the floor or the air; the animals only confirm it.
- **Termites today:** five kinds that stroll and nothing else: no attack, no drops. A mound stands in the safari's Outback, solid, and in the museum; none in the wild. **In cool wet woods** termites live inside one log, build no mud roads and no mound: there the sign is a hollow log and its pellets; the mound belongs in dry land.
- **Events that follow each other:** a robbed store starts a raid; a mound left empty is taken by whip spiders; a mound opened by the *Palorchestes* leaves black earth.

## A bee of our own (the designer's choice, 2026-12-31)

Built on the game's bee so that it uses the same things of the world: flowers, hives, crops. The game's file is not replaced: that would touch every bee and clash with other packs. In our lands it has a trade (where bees work, something grows); outside it is a plain bee.

**Tried on the official server** (1.26.71, a copy of Mojang's published `bee.json` with another identifier, beside the game's bee): it visits flowers, enters the game's nest, comes out as itself, fills it with honey as fast, and grows wheat. Look, sounds, breeding and anger not tried.
- **Keep the property `minecraft:has_nectar` by that name.** Renamed to our own, the bee still enters but leaves after about 600 ticks and gives no honey: the engine reads it by name.
- Nests that the world generates keep the game's bees. Ours need their own nest or place of birth.
- It works the same if Hortoark lives in the Overworld or in a dimension of its own, **which is still open**. In a dimension change one filter: going home at night or in rain asks for the biome tag `overworld`.

## Museum

**Built, his yes of 2026-12-31:** an insect house on the zoo's plot 4, for the whole branch, even if a bug shows up again in its family's hall. Nine rooms along one walk, low, wood and glass, 30 statues (`zoo_bugs.js`). The museum did not move one block and no animal left its hall. Counted: 27,777 faces at the house's heaviest spot, 55,792 at the museum's. **Missing:** a snail, for no snail has a body yet. Counted before the house: solifuge, whip spider, scorpion and whip scorpion are 34 % of the faces at the museum's heaviest spot.

## Facts

- Bane of Arthropods acts on the family `arthropod`. Beetles, termites and the redrawn solifuge lacked it until 2026-12-31.
- The raids of bugs are My ANTagonist (ants, by day) and Arack Attack (arachnids, by night). "Bane of Arthropods" is only the enchantment (his answer, 2026-12-31).
- **Gigatitan, first version (branch lab/gigatitan, 2026-12-31, untested in the game):** body, moves, glide and call are built, from its egg only; the mantis stays as it is. A script can carry a ridden mount if its riding controls are taken off first: measured on the official server, it lost height in every tick. Its body is made by `tools/gigatitan`, its files by `QoL_BP/make_gigatitan.py`.

## Sources (search summaries, pages not read whole)

[Gigatitan](https://en.wikipedia.org/wiki/Gigatitan) · [wings of Titanoptera](https://www.cambridge.org/core/product/1DCAB5685FAFFED4BD702B3936B0957E/core-reader) · [Manipulator, 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC9409346) and [2015](https://ui.adsabs.harvard.edu/abs/2015GCarp..66..133V) · [Pulmonoscorpius](https://en.wikipedia.org/wiki/Pulmonoscorpius) · [Arthropleura](https://www.cam.ac.uk/stories/giantmillipede) and [its head](https://nhm.ac.uk/discover/news/2024/october/largest-ever-millipede-head-revealed.html) · [Euphoberia, a millipede](https://en.wikipedia.org/wiki/Euphoberia) · [Geralinura](https://en.wikipedia.org/wiki/Geralinura) · [whip spiders](https://research.manchester.ac.uk/en/publications/the-phylogeny-of-fossil-whip-spiders/) · [solifuges](https://palass.org/publications/palaeontology-journal/archive/39/3/article_pp583-604) · [Kalligrammatidae](https://pmc.ncbi.nlm.nih.gov/articles/PMC4760178) · [Pebasiconcha](https://en.wikipedia.org/wiki/Pebasiconcha_immanis) · [Titanomyrma](https://en.wikipedia.org/wiki/Titanomyrma)
