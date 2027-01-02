---
description: "Where and how often an animal is born: the three hands that put animals in the world, how to change one, what proves that it appears, and who is still there when the player comes back"
type: playbook
status: draft
updated: "2027-01-01"
tags: [building, mobs, spawns]
---

# Where an animal is born

Read from the code on 2026-12-31. **Nobody has yet followed one animal from its rule to the screen of his phone,** so the last step below is still open for every animal.

## Three hands, all only in the Overworld

| Hand | File | Decides |
|---|---|---|
| The game itself | `QoL_BP/spawn_rules/<name>.json`, written by `make_spawns.py` (older ones by the generator of the animal: `make_beasts.py`, `make_claws.py`, `make_critters.py`, `make_kangaroo.py`, `make_mantis.py`, `make_trilobite.py`) | biome, ground, light, weight, size of the group, how many at once |
| Our helper | `scripts/spawns.js`, `tryAmbientSpawn`: every 10 seconds, for one player at a time, 26 to 48 blocks away, on the surface | one animal out of a pool by ground, height and hour. Stops at 6 of ours within 64 blocks |
| Our gate | the same file, on `entitySpawn` | takes away what the player switched off by family, and part of it when the rate is under Normal (65 %, 35 %). Named, tamed, from an egg, of an event or of the zoo: never |

With [the world that remembers](ecosystem.md) or the director on, the cap of 6 gives way to their own budget. Both are off by default. Guards of dungeons: `guards.js`. Herds: `herds.js`.

**No rule, on purpose:** the skeletons (only on set places of structures: `bone_homes.js`, the way for any enemy that should belong to a place: [enemy behaviour](enemy-behaviour.md#5-where-they-are)), aliens (Mars, by script), ants (their event), idiots (their meter), looks that only stand in the zoo. The row in `tools/roster.json` says it: `nospawn`.

## Change one

1. **Its rule.** In `make_spawns.py` a line `rule(name, population, ground, biomes, weight, (least, most), light)`. Ground and biomes are lists; a biome is a tag, `tag("plains")`. The names that work are those already in the file: `birch` and `roofed`, not `birch_forest` nor `dark_forest`. A line filled in, one or two animals by day on grass or dirt:

   ```python
   rule("my_owl", "animal", ["minecraft:grass_block", "minecraft:dirt"], [tag("taiga"), tag("roofed")], 10, (1, 2), (7, 15))
   ```

   `light` is the darkest and the brightest it bears, 0 to 15; left out, 7 to 15. `"monster"` in place of `"animal"`: not in Peaceful, one at a time.
2. **Caves or one land only** (his order for the big arachnids): `narrow(name, weight, caves=..., land=(ground, biomes, light))`. Each place is a condition of its own; surface and underground in one condition mean anywhere.
3. **How common.** Weight is a share among all that may be born there, the game's own animals too, not a percentage. The rule of [growth](../game/growth.md), small at least 10 and large at most 3, is applied by `make_growth.py` to the animals of its `SIZES` alone. So the weight is always changed in the generator that writes the rule, never in `SIZES`, which holds only size and food: `make_growth.py`, run after it, raises a small one to 10, cuts a large one to 3 and leaves a medium one as you wrote it. The megafauna are not in it: they stand at 10 to 14, and `spawns_test` asks at least 10 of them. Of the three kings the two Baryonyx have 6 and 4, the Therizinosaurus 2: it hits back, so it is rare.
4. **How many at once.** `minecraft:density_limit`. A rule for a `monster` sets 1 unless you give another.
5. **The helper.** `spawns.js`: the animal in one family of `SPAWN_FAMILIES` (the switch in the menu; not the [family of the roster](animal-names.md#family-eight-values-in-toolsrosterjson)), and in `DESERT_POOL`, `HIGHLAND_POOL`, `GREEN_DAY_POOL` or `NIGHT_POOL`. Nothing for the sea; the helper never puts anything there.
   **Only in certain biomes: in no pool, and always in `NARROW`.** The pools look at ground, height and hour, never at the biome, so an animal in one turns up wherever that ground is. And leaving it out of the pools is not enough: when every animal of a pool is switched off, the helper takes any other of the families that are on, except the sea and whoever stands in `NARROW`. An entry is one of two:

   ```js
   "qol:solifuge": { biome: /(^|:)desert/, day: true },   // the helper brings it there too; the pattern is tried on the biome's name; day: false is night only
   "qol:mantis": null,                                     // never by the helper, only by its rule
   ```

   Two more words an entry may have: `green: true`, only on the ground of `GREEN_DAY_POOL` (the Therizinosaurus and both Baryonyx); `share: 1 / 3`, **how common**: it is a card of the pool one time in three. Without `share` it is one card like the others, so moving an animal to `NARROW` alone makes it no rarer at home: that is how the two Baryonyx are as common at home as any other. With the director on (off by default) `share` cuts little: its deck deals every kind once before any comes twice.

   A third word, `bank: true`, used by the two Baryonyx: **the bank of a river is home too**. A river biome is nearly all water, and the bank one sees bears the name of its neighbour. So green land counts when the biome `river` lies 12 blocks off, in one of four directions (measured: a ring nearer finds next to nothing more, rivers are wide); never in jungle, taiga or snow, and ponds and lakes do not count, for they have no biome. It reads up to 4 biomes more, only for a spot already chosen and only if its animal may come. A rule file cannot see the land beside it, so there the banks are missing.

   **Names and tags differ.** A frozen river bears the tag `river`: leave it out with `{"all_of": [tag("river"), tag("frozen", "!=")]}`. The rule file reads tags, the helper the biome's name: `flower_forest` lacks the tag `forest`, `extreme_hills_plus_trees` has it. Mojang's `bedrock-samples`, `behavior_pack/biomes`, lists both.

   Its family in `SPAWN_FAMILIES` stays. The biomes of the rule file (point 1 or 2) are a second place: write the same land in both. `places_test` proves it for the big arachnids and the mantises, `spawns_test` for the three kings: add yours to one of them.
6. **Run,** from the root: `python3 QoL_BP/make_spawns.py`, then `python3 QoL_BP/make_growth.py` (tried from there; the heads of the two scripts say `QoL_BP`, and that works too). Why in that order, and what else follows: [what to run after what](release-steps.md#what-to-run-after-what).

**One of the older generators' animals:** those scripts are locked, they would bring old bodies back. Change the line in the script, run it with `AGAIN=1`, keep the rule file and take back the rest of the diff ([`guard.py`](../../../QoL_BP/guard.py)). So script and file go on saying the same.

## Prove that it appears

| Step | Tool | It worked when |
|---|---|---|
| 1. The rule says what I meant | `git diff QoL_BP/spawn_rules` | only that animal changed |
| 2. Rule, family and roster agree | `roster_test`, `spawns_test`, `growth_test`; for the lurkers `lurkerspawn_test` ([how](testing.md)) | no line with `FAIL`. Only `places_test` and `spawns_test` try the pools, and only for the animals in `NARROW` |
| 3. The animal can exist at all | the [official server](release-steps.md), step 7: summon it | alive, and the log silent. Six animals had good rules and never loaded |
| 4. The helper finds it a place | he opens `/qol:diag` and taps "Test Overworld Spawn Roll" on its land, a few times | the answer names an animal and where. If not, the reason in words: "wild cap reached", "no clear surface spot", "world spawns OFF" |
| 5. **The game itself bears it** | he walks its biome in new land, at its hour | he has seen it. Only this closes the row |

**What steps 1 to 4 do not prove:** that weight and light really let it be born beside the game's own animals. A count on the official server with a player made of script standing in the biome might show it; **not tried here.** It would need the land loaded, the right hour, and a second run without the rule.

## Who stays and who leaves

Measured on the official server 1.26.71 on 2027-01-01: flat land, simulation distance 4 (the smallest), a player made of script with its own patch of awake land. Nobody has tried it on a phone. Six of each, put there by a script or a command; the player goes 500 blocks away for 15 seconds and comes back. The same in all seven rounds.

| Gone | Still there |
|---|---|
| a cow nobody touched, a wounded one, a wild wolf, an untamed foal | a tamed wolf or horse, a bee |
| a cow **named by a script** (`nameTag`), or given a tag or a property | a cow named with the **name tag item**, or called with `/summon` and a name |
| one of ours with `minecraft:despawn` | one of ours **without** it, or with it **and** `minecraft:persistent` |

- **Distance,** one round, the player standing still: at 28 blocks all stay, at 36 they go one by one within two minutes, from 44 on within 20 seconds.
- **While nobody is there its time stands still:** an effect lost 21 ticks in 1,123. Hunger, growth or healing has to be worked out on arrival.
- **To keep one of ours:** `minecraft:persistent` in the group it gets when it is tamed or matters, as the `qol:tamed` of the pelican does. The name alone is not enough. `spawnEntity` also takes `{ initialPersistence: true }`, which by its description keeps an animal from despawning (read in the types of 2.5.0, not tried).
- **Whoever has no `minecraft:despawn` never leaves by itself.** Read in our files: the wild seagull, pelican, frigatebird and kangaroo. Their `density_limit` of 2 or 3 holds back new births, but those already born stay in the save. Whether they pile up in a long game has not been looked at.
- **The zoo counts on the name** (the comment over `populate` in `zoo.js`). It hardly shows, because the boxes near a visitor are filled again; the tame one from the button, for a kind that cannot be tamed, may be lost. Read in the code, not tried.

Not tried: larger simulation distances, a lead, a saddle, feeding, the ceiling of animals of the game.

## It does not appear: look in this order

1. Summon it. Nothing comes: its file is broken, not its rule ([traps](bedrock-traps.md)).
2. The menu, World & Cheats: world spawns on, its family on, the rate at Normal.
3. It is there and gone again: the gate took it. `spawnStats` in `/qol:diag` counts allowed, blocked, by the helper, cleared.
4. Its light and its land: a night animal at noon, a cave animal on a meadow.
5. `qol:therizinosaurus` and `qol:baryonyx` are old names: whoever appears under one becomes the new animal at once ([heirs](kept-designs.md)).

Related: [the rows a new animal needs](mob-recipe.md#the-rows-a-new-animal-needs) · [growth](../game/growth.md) · [module map](module-map.md)
