---
description: "The order in which a creature is painted, mob or boss: ten steps, the tool for each, what he liked, and how a coat changes in play"
type: playbook
status: draft
updated: "2026-12-31"
tags: [building, mobs, bosses, looks]
---

# The order of paint

One page over the notes on looks, so that mobs and bosses are painted by the same hand. Each step goes **on top of** the last; skip what the creature does not need. He called Humbaba's first body "perfect" in this order. Seen by him in pictures, not yet reported from the game.

| # | Step | How | Note and tool |
|---|---|---|---|
| 1 | **Base by areas:** two to four materials, each with its own place | below and behind two tones darker, what stands out lit | [looks](mob-looks.md), `light` in [`flesh.py`](../../../tools/remodel/pieces/README.md) |
| 2 | **Direction:** hair, muscle, scales, wrinkles run with the limb | along long soft shapes one tone the whole length, rings uneven | [coats](coats-and-skin.md) |
| 3 | **Folds before detail** | dark line, lit edge below it | [coats](coats-and-skin.md#lips-folds-and-light-on-a-face) |
| 3b | **Height, not only colour:** every brush says how high it stands; the light is baked from that | red in the half shade, glints only where wet; materials far apart in tone | [`brush.py`](../../../tools/ik/README.md), [clay heads](clay-heads.md) |
| 4 | **Shadow baked in,** by groups that move together | look at the widest move, not the resting pose | [boss checks](boss-checks.md), `mesh.py` |
| 5 | **Uneven at every size:** noise of four sizes as overlay | this is what takes the plastic away. It must melt together at 5 blocks: **paint that turns to grain from afar** has too much of it, or scales smaller than five texels ([distance first](mob-looks.md), [scales](coats-and-skin.md)) | [grime](mob-grime.md) |
| 6 | **Dirt into the hollows, then runs downwards** | multiplied; the baked shadow says where | [grime](mob-grime.md) |
| 7 | **Blood, bile, mud from a named place** | red near the wound, runs further off, a brown rim. Bone and teeth get half | [grime](mob-grime.md) |
| 8 | **Few colours at the end** | 160 for a body; keep eyes and gold out of it | `few` in [`mesh.py`](../../../tools/ik/README.md) |
| 9 | **Eyes, teeth, claws last,** untouched by the dirt | the strongest contrast sits in the face | [eyes](mob-eyes.md), [mouths](mob-mouths.md) |
| 10 | **What glows** | alpha 130 of 255 with `entity_emissive_alpha`; first use in the swords, not seen in the game | [chainsword](../game/chainsword.md) |

**For a mob** 1 to 4 (with 3b) and 9 usually do. 5 and 8 are cheap and worth a try on every older animal that looks like plastic. **For something that should frighten,** all ten.

## Coats that change in play

One body, several sheets, chosen by a number the script sets (`qol:coat`): whole and bloody, tar that runs off in six pictures, bones that go to dust in eleven. Made by one rule over all texels ("gone when its moment is past"), so the edge runs over the whole body. A rim one texel wide in a pale colour makes it read as burning or crumbling. A sheet of 512 x 512 takes 1 MB in memory: some twelve are fine for a body that is there for seconds, not for a herd. A wound, a season, an age or a mud bath of an animal can use the same.

**Cheaper than a sheet a stage** (2027-01-01, counted; not seen on a phone): *dissolving*, one common sheet and a body a stage ([how](lean-bodies.md#several-forms-of-one-being-one-sheet-a-body-a-form)): 39 % of the memory when an edge runs over the body, 93 % when spots open all over, so let it run as an edge. *Reddening*, `overlay_color` in the render controller with a formula for its strength: one sheet; under half strength, or the drawing fades. `color` does nothing on an add-on's animal ([bug](https://mojira.dev/MCPE-183985)). The ender dragon dissolves with two drawings (`entity_dissolve_layer0.skinning` with a mask, `entity_dissolve_layer1.skinning` with the skin, threshold in the alpha of `is_hurt_color`): whether an animal of ours may use it is not known.

## Check

Small, black and still · front, side, below · beside the last thing he liked, same camera · bright ground behind the mouth · one frame of the widest move. **One thing, one look:** what appears on the creature, on the ground, as item and in the hand is painted from the same ramp.

**Several looks of one body quickly** (Nyarlathotep, 2026-12-31, drawings only): all brushes take their colours from the ramps in `tools/ik/brush.py`. Change the ramps in place, lay one last grade over every picture (`B.last`), add a few big pieces for the outline: fifteen bodies in three looks, one script (`nyarlathotep/living/styles.py`). What made the difference was not detail but **one colour for the flesh, one pale thing to look at, and one large simple shape behind the head**.
