---
description: "The names of a new animal: its two lines of text, which names must agree between files, what only our own tests ask for, and which family to write in the roster"
type: reference
status: draft
updated: "2026-12-31"
tags: [building, mobs]
---

# The names of an animal, and its family

Read from the files and the tests on 2026-12-31. The example is the kangaroo, whole and simple.

## The two lines of text

In `QoL_RP/texts/en_US.lang`, the only language of the pack, with the full identifier in both:

```
entity.qol:kangaroo.name=Kangaroo
item.spawn_egg.entity.qol:kangaroo.name=Spawn Kangaroo
```

Without the first the game shows the key itself where the name should be. **No check asks for them.** Today `devils_horse` and `rock_troll` lack both. The second is for the egg (`is_spawnable` in the behaviour file, its two colours under `spawn_egg` in the client file); nine more animals are `is_spawnable` without that line and without colours.

## Which names must agree

| This | with this |
|---|---|
| `identifier` in `QoL_BP/entities` | `identifier` in `QoL_RP/entity`, in the spawn rule, in the two lines above and in every script |
| `geometry.*` in the client file | the identifier written inside the model file |
| `textures/entity/...` in the client file | the path of the picture, without `.png` |
| `animation.*`, `controller.animation.*` in the client file | the names inside those files |
| a name under `animate` | a short name given under `animations` in the same client file |
| a bone in a clip | the same bone in the model |
| the render controller | `controller.render.default` is the game's own and enough for one body with one sheet; only coats or hidden parts need one of ours |

**The name of a file means nothing to the game,** but our tools and tests look for `<id>.json` in `entities` and `spawn_rules` and for `<id>.png` among the portraits. Some old files are named otherwise; name a new one like its animal.

## What the game needs, what only we need

Of the [rows a new animal needs](mob-recipe.md#the-rows-a-new-animal-needs), the game asks for 1, 2 and, for a readable name, 3; for 5 if it is wild and 9 if it has a script. Rows 4, 6, 7, 8 and 10 (growth, roster, portrait, dance, book) are ours: without them it lives, and our checks or menus miss it.

## Family: eight values in `tools/roster.json`

It decides two things: its page in Spawn Mobs and with whom it stands in the museum.

| `family` | Who is in it today |
|---|---|
| `kings` | Therizinosaurus, Baryonyx and their looks |
| `clawed` | big hunters and claws, and some small: Maip, Deinocheirus, chupacabra, komodo, spitter, shrew |
| `megafauna` | the seven |
| `sky` · `sea` | what flies or glides · what swims: mosasaur, *Anomalocaris*, the two sea scorpions |
| `arthropods` | ants, termites, mantises, arachnids, beetles, the trilobite |
| `mars` | aliens and astronauts |
| `misc` | the rest: kangaroo, idiot, rock troll, Humbaba |

**Choose** (my choice, he has given no rule): where would a player look for it in the menu? Two fit: take the one of its nearest neighbour in the table; today's rows do not agree (the sea scorpions are under `sea`, the trilobite under `arthropods`). None fits: `misc`. A new value needs a page in `MOB_FAMILIES` (`menu.js`) and a wing in `zoo_land.js`. Written wrong, nobody shouts: the menu puts it under `misc`, the museum in the shortest wing.

**Two other things bear the same word:** `SPAWN_FAMILIES` in `spawns.js`, seven, the switches for wild animals ([spawns](spawns.md)); and the 29 of [Hortoark](../game/hortoark-families.md), a **draft**, in no file of the game: never write one of them in the roster.
