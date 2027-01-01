---
description: "Animal designs that are not in use: three kept as ideas (Condor, Cassowary, Crane), three that left the pack, where each one lies, and how to retire a body without hurting a saved world"
type: knowledge
status: active
updated: "2027-01-02"
tags: [building, mobs, archive]
---

# Designs kept, and designs that left

## Three Therizinosaurus kept as ideas

Condor, Cassowary and Crane are whole animals of the pack (body, coat, eight moves, egg), but not wild. In the zoo they stand in the Archive of the [Pantheon](../game/zoo-isles.md#the-pantheon) and nowhere else. Those in a saved world stay as they are. **Do not delete them and do not put them back in use: take from them.**

| | The idea | What worked (my reading of the drawings; nobody has judged them in the game) |
|---|---|---|
| **Condor** | a great scavenger bird with claws | The bare, ringed, wine-red neck out of a white ruff: head, neck and body read apart from far away. Black and white fans on the forearms are closed at rest and open only when it warns: the threat is a change of outline |
| **Cassowary** | a helmet and the weight of *Gastornis* | One huge pale bill on a small blue head: known by its outline alone. Few strong colours (blue, orange, black) in large flat areas, and two wattles that hang at the front, where the player looks |
| **Crane** | a display bird | The barred crest and the barred fan repeat one pattern at both ends, so head and arms belong together. Grey body, one red spot round the eye: the eye is found at once |

- **Same skeleton family, same eight moves** (`idle`, `walk`, `warn`, `attack`, `snub`, `soft`, `comb`, `wind`): a head or a fan can move from one to another.
- **What did not carry over** to the animal in use (Canon): the fans and crests. That one is calmer, with hair in locks.
- **Files:** sources `tools/therizinosaurus/models/{condor,cassowary,crane}`; the earlier round, with pheasant, hornbill, female and young, in [its archive](../../../tools/therizinosaurus/archive/first-round/README.md). In the pack every file begins with `look_therizinosaurus_<name>`. Into the pack again: `python3 tools/looks_to_zoo.py therizinosaurus_condor`.
- Ideas they still hold: a threat that changes the outline, a crest that opens, combing and winding fibre (`comb`, `wind`).

## Three bodies that left the pack

| Left | Who took its place | In a saved world |
|---|---|---|
| first Therizinosaurus, `qol:therizinosaurus` | `qol:look_therizinosaurus_canon` | becomes the new one |
| first Baryonyx, `qol:baryonyx` | `qol:look_baryonyx_concept` | becomes the new one |
| first body of the giant solifuge | its new body, **under the same id `qol:solifuge`** | owner, name, age, health and wild places untouched: it only looks new |

**They last stood in commit `1ca9b91c`; the last release with them is 2.109.0.** One file back: `git show 1ca9b91c:QoL_RP/models/entity/baryonyx_a.geo.json`.

- **Saved:** 0.61 MB of download and 1.8 MB of pictures in memory (Therizinosaurus 0.22 and 0.7, Baryonyx 0.17 and 0.6, solifuge 0.22 and 0.5). Their figures in the Pantheon went with them.
- **The new solifuge in the game:** 585 faces for 2,550 and 17 bones for 43, but 1.67 MB of coats for 0.44, and its bristles have holes, so it wears the dearer material ([why](performance.md)). Each leg is one stiff bone: it has no fitted dance any more, it hops.
- **What nobody has any more:** the first two had young ones, grew, and could be picked for a fight in the arena. Their heirs have no young and no side to fight on. In the endless waves the new Therizinosaurus fights in the old one's place, with its own script.

## To retire another body

1. **Is it the same animal with a new body?** Put the body under the old id, as with the solifuge. Nothing has to be converted and nobody loses a pet.
2. **Does another id take over?** The game drops a saved animal whose file is missing. So leave a bare file under the old id and give it a line in `QoL_BP/scripts/heirs.js`; `heirs_test` shows what must survive.
3. **Follow the name** through `rg "<id>"`: menus, book, safari, arena, waves, spawns, dances, coat points, roster, pictures, tests. `make_pantheon.py` last.
4. Look what it could do that its heir cannot, and say so.

Related: [state of each body](mob-status.md) · [claw mobs](../game/claw-mobs.md) · [the zoo in islands](../game/zoo-isles.md)
