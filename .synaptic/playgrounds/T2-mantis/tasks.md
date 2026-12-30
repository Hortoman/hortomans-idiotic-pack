# Mantis

**Goal:** the giant mantis in the game: beautiful, terrifying, rideable. · **Owner:** him (looks), me (building) · **Row:** T2 · **Recipe:** [mob recipe](../../knowledge/building/mob-recipe.md)

## Specs

His request of 2026-12-26, tidied:

- S1: aggressive, tameable, mountable, attacks while mounted.
- S2: scythe attacks: slower than the solifuge's, hit harder. Lunges fast forward and a little up, a longer lunge than the solifuge's.
- S3: jumps like a maxed horse, with a double jump in the air, wings visibly beating.
- S4: wanders until it sees prey (long sight), then stays frozen; lunges when the prey is in range and turns aggressive.
- S5: female larger and rideable. Male smaller, faster, less damage, not rideable.
- S6: drops its head, worn like a pumpkin: the female does not attack the wearer. Feeding her meat while wearing it is the only way to tame her.
- S7: weak to Bane of Arthropods (family `arthropod`).
- S8: attack button = attack, use button with the reins = ability, like every mount.

## Tasks

- [x] T2.1 Three looks · `design/arthropods2.py`, `images/mantis_options.gif` (in the history before 2.91.0): A green hunter, B dead leaf, C devil's flower
- [x] T2.2 He picks · all three colours on one body, head 1 (`images/mantis_heads.gif`), 2026-12-26
- [x] T2.3 (S5) Build female and male: model, texture, walk
- [x] T2.4 (S2, S4, S7) Wild behaviour: watch, freeze, lunge, scythes
- [x] T2.5 (S6) Head item, worn, and taming
- [x] T2.6 (S1, S3, S8) Riding, attack, lunge, double jump with wings
- [ ] T2.7 He tests it in the game
- [ ] T2.8 One lesson for the recipe, or none

## Log

- L3 [2026-12-27] Built in 2.31.0 (`make_mantis.py`, `scripts/mantis.js`, mounts.js), mock test `tests/mantis_test.mjs`. High jump = the game's own horse jump; second jump = `playerButtonInput` + levitation. Neither tried in game. Health, damage, spawns are my choice.

- L1 [2026-12-26] Pieces that exist: [mount](../../knowledge/building/piece-mount.md), [taming](../../knowledge/building/piece-taming.md), [variants](../../knowledge/building/piece-variants.md), [wings](../../knowledge/building/piece-wings.md). New: head worn as disguise, double jump while ridden.
- L2 [2026-12-26] Risk: the double jump of a ridden mob is not researched yet. Check it before T2.6.
