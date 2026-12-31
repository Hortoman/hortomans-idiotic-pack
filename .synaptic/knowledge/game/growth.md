---
description: "Sizes of the animals, growth stages, breeding food and how common they are"
type: knowledge
status: active
updated: "2026-12-31"
tags: [game, mobs]
---

# Growth and breeding

**Now:** in 2.37.0, mock-tested, untested in game. All of it is the game's own growth and breeding, written by `QoL_BP/make_growth.py`.

| size | animals | young |
|---|---|---|
| small | shrew, sharovipteryx, microraptor | none |
| medium | trilobite, seagull, pelican, frigatebird, Mixopterus, Komodo dragon, spitter, kangaroo | young, then adult |
| large | mantis and male, solifuge, scorpion, whip spider, whip scorpion, anomalocaris, mosasaur, elasmosaur, Jaekelopterus, Hatzegopteryx, gigantoraptor, therizinosaurus, deinocheirus, maip, baryonyx, saurophaganax | young, teenage, adult |

| fed with | animals |
|---|---|
| raw meat | mantis, solifuge, Hatzegopteryx, gigantoraptor (also seeds), maip, saurophaganax, Komodo, microraptor (also fish) |
| raw cod or salmon | anomalocaris, mosasaur, elasmosaur, Jaekelopterus, Mixopterus, pelican, frigatebird, seagull (also bread), deinocheirus (also kelp), baryonyx (also meat) |
| spider eye | scorpion, spitter, sharovipteryx, shrew (also seeds) |
| other | trilobite: kelp or seagrass; whip spider: glow berries; whip scorpion: fermented spider eye; kangaroo: carrot; therizinosaurus: apple or wheat |

- **His rules (2026-12-27):** 20 minutes a stage, food speeds it up; tame at any age, ride only adults; non-animals (ants, lurkers, aliens, idiots, astronauts, chupacabra) neither grow nor breed.
- **My choices:** young medium are half size with 40 % health and damage; young large a quarter (20 %, 25 %), teenage 55 %. In the wild 10 % of medium and 20 % of large ones are not grown. Small spawn weight at least 10, large at most 3. Young hunters do not hunt. Mantis breeds female with male. Komodo, spitter and kangaroo count as medium. Small ones breed and the new one is full size.
- **Watch out:** run `make_growth.py` after any generator that rewrites an entity or a spawn rule ([the whole order](../building/release-steps.md#what-to-run-after-what)) (`tests/growth_test.mjs` catches it). A medium or large animal that was already in a world before 2.37.0 does not breed.

Where and how often they are born: [spawns](../building/spawns.md).

What an animal is besides its size, in the note of its kind: [arthropods](arthropods.md) · [birds](birds.md) · [lizards](lizards.md) · [kangaroo](kangaroo.md) · [new beasts](new-beasts.md) · [claw mobs](claw-mobs.md). Things that never grow: [lurkers and idiots](lurkers-idiots.md).
