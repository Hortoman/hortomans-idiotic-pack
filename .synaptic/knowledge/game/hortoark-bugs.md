---
description: "The bugs of Hortoark: one great family of insects, arachnids and other small life, usable outside it, with narrow places, one switch for what is invented, six families, and today's big five in quarantine"
type: design
status: draft
updated: "2026-12-31"
tags: [game, mobs, biomes]
---

# Hortoark: the bugs

**State: a design of the megafauna's designer (2026-12-31), on paper. The owner has not seen it. Nothing is built.** It replaces "the big arthropods get a theme of their own". Read [Hortoark](hortoark.md) and [ranks](../building/species-ranks.md) first; what the bugs do today is in [arthropods](arthropods.md) and [ants](ants.md).

| Settled for the designer | A guide | Open |
|---|---|---|
| a branch inside Hortoark, families under it, several ranks, filled little by little | the six families, who is in them | which bug is whose version |
| bodies can serve outside: enchantment, dungeons, another pack; some may be Hortoark's alone | three layers, one switch | the insect house: where |
| dangerous ones have narrow places, small life is everywhere it belongs | tiers of minions | the bee: where it is born |
| fantasy is allowed and is told apart from what is known | the medal and the canonical mode | |
| today's big five wait until each has its Hortoark version; the solifuge is welcome as it is | | |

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

Small life fills a place with trades, not with numbers: it recycles, pollinates, warns, and passes one event on to the next. Today the scorpion, whip scorpion, solifuge and mantis are born on the open surface of vanilla biomes: the owner's to change.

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

## Nests, to deepen (ideas; the ants are the owner's)

- **A maze that can be read.** The nest already has a spiral trunk, winding tunnels, rooms, a store and the queen at the bottom. Missing is a rule the player can learn, the same in every nest: a worker with a leaf walks to a garden, one with rubbish to a dead end; each kind of room has its own floor, light and loot.
- **Termite mounds:** today a mound for the museum and tests, none in the wild, and five kinds that stand still. Idea: a chimney, where the air says how deep the king's room is, and rooms that close when the wall is broken.
- **Events that follow each other:** a robbed store starts a raid; a mound left empty is taken by whip spiders; a mound opened by the *Palorchestes* leaves black earth.

## A bee of our own (the designer's choice, 2026-12-31)

Built on the game's bee so that it uses the same things of the world: flowers, hives, crops. The game's file is not replaced: that would touch every bee and clash with other packs. In our lands it has a trade (where bees work, something grows); outside it is a plain bee.

**Tried on the official server** (1.26.71, a copy of Mojang's published `bee.json` with another identifier, beside the game's bee): it visits flowers, enters the game's nest, comes out as itself, fills it with honey as fast, and grows wheat. Look, sounds, breeding and anger not tried.
- **Keep the property `minecraft:has_nectar` by that name.** Renamed to our own, the bee still enters but leaves after about 600 ticks and gives no honey: the engine reads it by name.
- Nests that the world generates keep the game's bees. Ours need their own nest or place of birth.
- It works the same if Hortoark lives in the Overworld or in a dimension of its own, **which is still open**. In a dimension change one filter: going home at night or in rain asks for the biome tag `overworld`.

## Museum, the owner's decision

Proposal: an **insect house** as an area of its own beside the museum, for the whole branch, even if a bug shows up again in its family's hall; the big five wait there too. He holds the museum's layout sacred, so nothing moves without his yes. Counted: solifuge, whip spider, scorpion and whip scorpion are 34 % of the faces at the museum's heaviest spot.

## Facts

- Bane of Arthropods acts on the family `arthropod`. Beetles, termites and the redrawn solifuge lacked it until 2026-12-31.
- The only raid of bugs in the pack is My ANTagonist. No event is called "Bane of Arthropods": ask the owner which one he means.

## Sources (search summaries, pages not read whole)

[Gigatitan](https://en.wikipedia.org/wiki/Gigatitan) · [wings of Titanoptera](https://www.cambridge.org/core/product/1DCAB5685FAFFED4BD702B3936B0957E/core-reader) · [Manipulator, 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC9409346) and [2015](https://ui.adsabs.harvard.edu/abs/2015GCarp..66..133V) · [Pulmonoscorpius](https://en.wikipedia.org/wiki/Pulmonoscorpius) · [Arthropleura](https://www.cam.ac.uk/stories/giantmillipede) and [its head](https://nhm.ac.uk/discover/news/2024/october/largest-ever-millipede-head-revealed.html) · [Euphoberia, a millipede](https://en.wikipedia.org/wiki/Euphoberia) · [Geralinura](https://en.wikipedia.org/wiki/Geralinura) · [whip spiders](https://research.manchester.ac.uk/en/publications/the-phylogeny-of-fossil-whip-spiders/) · [solifuges](https://palass.org/publications/palaeontology-journal/archive/39/3/article_pp583-604) · [Kalligrammatidae](https://pmc.ncbi.nlm.nih.gov/articles/PMC4760178) · [Pebasiconcha](https://en.wikipedia.org/wiki/Pebasiconcha_immanis) · [Titanomyrma](https://en.wikipedia.org/wiki/Titanomyrma)
