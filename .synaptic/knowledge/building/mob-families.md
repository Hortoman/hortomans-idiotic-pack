---
description: "How to design a family of mobs that live together: one trait each, cycles, signals between families"
type: playbook
status: draft
updated: "2026-12-28"
tags: [building, mobs]
---

# Mob families

For three or more animals meant to live together. One mob alone: [mob recipe](mob-recipe.md). First example: the [megafauna](megafauna-family.md), designed outside this repo.

**Designing outside this repo?** Read [rejected](../owner/rejected.md) and the note of each piece before drawing. When you come back, start from the newest `main` and bring only the notes you wrote, never a whole folder.

1. **One trait per animal.** A verb: it digs, it waits above. The player meets the same trait five times: wild (it does it to you), taming (you do it back), riding (you drive it), young (it does it badly), material (the thing does it for you). An idea that does not fit the trait belongs to another animal.
2. **One job each, and one limit.** Say what it does not do, so that somebody else is needed: the one that harvests does not store.
3. **Cycles, not lists.** What one leaves behind is what the next one needs, and it comes back round. Draw it as a loop. No loop: it is decoration.
4. **They change vanilla blocks.** The world tells who lives there before you see it, and the player can use the same trick.
5. **The live animal is worth more than the dead one.** Gear unlocks, never gives permission.
6. **The player can always answer** without a tamed animal: distance, material, light.
7. **Real first.** What the animal really did gives better ideas than invention. Mark the licences. Only the player's experience may overrule a fact.
8. **Three things it does for nobody.** Scratch, sneeze, roll over. A mob that only works or attacks is a machine; its habits when idle are what people remember. Each one should leave something small in the world, use a pose no other mob has, and never interrupt its work. The young do it badly.

Before inventing a feature, look up the [mechanic and signal](mob-mechanics.md).

## Between families: signals, not names

**Inside a family, names are fine:** they arrive together. Across families an animal looks for a **signal** in the world, and anybody may leave or read one. A name across families only for a scene worth it, written down with its reason and a plan B.

| Signal | Left by, for example | Read by, for example |
|---|---|---|
| empty burrow | Palorchestes | Whollydooleya; any small hunter that wants a home |
| tag `prey` | kangaroo, farm animals, whatever comes | Thylacoleo; any hunter |
| bones, meat on the ground | any kill | Whollydooleya, seagull |
| dung cube | Diprotodon | leafcutter ants, mushrooms |
| turned soil | Palorchestes | grazers |
| scream | Whollydooleya | whoever is afraid of it |

- **Test:** take one family out of the pack. Nothing breaks; the others only have less to do. Every reader needs a plan B: no burrow, it scrapes one.
- A new mob says two things in its folder: which signals it leaves, which it reads. One of each is enough.
- A new signal needs two readers, or it is only a feature.
- Numbers for a phone: few animals near the player, one change to the land every few minutes, only natural ground.

## The goal is an ecosystem, not mods that touch

Look at a place, not at a pair of animals. Who eats plants, who hunts, who cleans up, who digs, who carries seeds, who gives shelter? **The next mob fills the empty job of that place**, it does not add one more hunter.

At 2.38.0, by breeding food: 28 animals, 4 fed only on plants (trilobite, kangaroo, therizinosaurus, whip spider's berries); most of the rest hunt or fish. Ants are the only ones that clean up and farm. So plant eaters, cleaners and diggers are worth more than another predator, and the hunters already there would get something to hunt: tag the new plant eaters `prey` only if losing one is not a loss for the player.
