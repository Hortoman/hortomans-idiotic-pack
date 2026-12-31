---
description: "Giant arthropods: what each one does, damage, taming, his picks and what he tested"
type: knowledge
status: active
updated: "2026-12-31"
tags: [game, mobs]
---

# Giant arthropods

Style he asked for: realistic, crude, terrifying. Special care with the solifuge's jaws, the scorpion's pincers, the mantis' forelimbs and wings. All are weak to Bane of Arthropods (family `arthropod`, like the ants and the devil's horse).

| Animal | State | Looks |
|---|---|---|
| Solifuge | in the pack since 2.27.0 | three colours, random, one body |
| Scorpion | in the pack since 2.28.0 | C, three colours |
| Mantis | [next](../../playgrounds/T2-mantis/tasks.md) | head 1, three colours |
| Trilobite | in the pack since 2.29.0 | A |
| Anomalocaris | in the pack since 2.33.0 | A |
| Amblypygid, uropygid | in the pack since 2.29.0 | body A of each in three colours |

He made the last picks on 2026-12-26 from the pictures `images/*_options.gif`. Designs: `design/arthropods.py`, `arthropods2.py`, `arthropods3.py`.

## What each one does

- **Solifuge:** 40 health, very fast. Chews, 3 per jaw closing, about two bites a second; lunge 10, quick and short. Where all the big ones are born: [places](hortoark-bugs.md#places).
- **Scorpion:** very tanky and heavy. Pincers grab what is weaker than it; on bigger things they only hurt, 6. The sting is weaker, 3, and poisonous.
- **Trilobite:** wild only, no taming, no mount. Turtle-sized flat slab, painted with a detailed texture and spines.
- **Anomalocaris:** body segments wave like a dolphin, two pairs of fins per segment. Flies in water like an elytra; the use button is a rocket-like boost with a beat of the fins. In the air it keeps its momentum but cannot gain any.
- **Both whip animals are rideable** (2026-12-26). Amblypygid: grab, lunge, climbing. Uropygid: grab and poison spray.
- **Amblypygid:** grabs like the scorpion, smaller body, huge splayed legs, climbs, not very powerful.
- **Uropygid:** same grab, more damage than scorpion and amblypygid; second attack shoots poison particles like a poison potion.
- **Soldier ant as a mount:** small grab, climbs walls while ridden. Waits with the [ants](ants.md).

## Where they live now (2026-12-31)

His answer: "En su bioma, cuevas, mazmorras y eventos". They left the open surface everywhere but in their own biome, guard the game's monster rooms and come in the raid Arack Attack: [the table and the choices](hortoark-bugs.md#places). Not seen in the game. The next body he wants is "la mantis que planea".

## Taming

- Solifuge: throw raw meat and stand still, three times. **My choice; he never commented on it.** Tap rides, crouch + tap waits or follows.
- Scorpion: at night, soul lantern in hand, three spider eyes. **My choice.**
- Anomalocaris: idea only: raw fish, under water, three times.
- Whip spider: 3 glow berries. Whip scorpion: 3 fermented spider eyes. Both while standing still. **My choice**, built, not released.
- Mars undead: the mob inside is vanilla; only the suit is ours. The skeleton's is more broken and stained red (his words, 2026-12-26).

## Tested in game

- Solifuge: he rode it on 2.27.0. What he said led to the attack and use buttons, faster turning and the waiting fix of 2.28.0.
- Scorpion, 2.28.0: the sting does not work, **nothing happens** (his words as option A, 2026-12-27). Task T1, fix released in 2.29.0, [waits for his test](../../playgrounds/T3-game-tests/tasks.md). Lead, from reading the code: while ridden, the use button does nothing at all, not even the animation, if no victim is within reach in front, and nothing tells you about its 3 second pause (`tail` in `scripts/mounts.js`, `sting` in `scripts/scorpion.js`). Two more: the grip already stings by itself and uses up that same pause and the button then does nothing; and that sting lands in the same tick as the squeeze, so the game may swallow part of its damage. None is proven to be what he saw.

## Not researched

Climbing walls with a rider is the riskiest; then the double jump in the air. Check before building.

Original: [ARTHROPODS](../../references/raw/2026-12-26/docs/ARTHROPODS.md)

- Anomalocaris in 2.33.0: look-to-steer and a boost (speed effect, water only). Gliding through the air with kept momentum is not built beyond what the game does on its own. Health, damage, boost numbers are my choice.
