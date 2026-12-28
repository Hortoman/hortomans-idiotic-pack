---
description: "Class, tier and looks: how much work a species gets, how good one individual is, and what it looks like. Three things, kept apart"
type: design
status: draft
updated: "2026-12-28"
tags: [building, mobs, game]
---

# Class, tier, looks

**State: ideas of the owner and the designer of the megafauna, talked over on 2026-12-28 and put in order here. Not ordered: do not build it unless the owner says so.** Lines marked *(proposal)* are neither's words.

Three things that are easy to mix up:

| | Belongs to | Decides | Who needs to know |
|---|---|---|---|
| **Class** | the species | how much work it gets, how many mechanics | only whoever builds: it sets what is expected of a mob |
| **Tier** | one individual | its numbers | the player: *have I found a good one?* |
| **Looks** | one individual | size, colour, body | the player, at a glance. Never its numbers |

[Growth](../game/growth.md) (young, teenage, adult) is a fourth thing, and already in the pack.

## Class

Names are for work only, so none says "rare": how often an animal appears is another matter.

| Class *(names: proposal)* | What it is | For example | Tiers? |
|---|---|---|---|
| **Filler** | alive, no use | trilobite *(proposal)* | no |
| **Helper** | one simple use | pelican, kangaroo | yes |
| **Mount** | a plain ride | solifuge *(proposal)* | yes |
| **Star** | many abilities, harder to tame, strong | mantis (big damage, high and double jump, a leaping attack), scorpion (great health, turns shots away, grab, poison) | yes |
| **Icon** | the most worked of all, like the two on the box of a game | Baryonyx, Therizinosaurus | no: it is born perfect |

- The owner meant mantis and scorpion as stars and feels they stopped halfway. The class says what is missing.
- **The two icons are a pair:** each full of abilities, and the two complete each other. Each must still be worth it alone. Today neither can be tamed or ridden, so this is a new design and not a retouch.

## Tier

Working names: **regular, great, epic, perfect**. Better names are welcome.

| *(numbers: proposal)* | Regular | Great | Epic | Perfect |
|---|---|---|---|---|
| Chance | 75 % | 18 % | 6 % | 1 % |
| Health | x1 | x1.15 | x1.35 | x1.6 |
| Damage | x1 | x1.1 | x1.2 | x1.3 |

- **Damage grows less than health, and a surprise never kills from full health** *(proposal)*. A hidden cat that drops for 16 would do 21 as a perfect one, and a player has 20: cap such blows at 18.
- **Tier is not in the coat.** A plain brown one may be perfect. So something else must tell: its tier beside the name when you tap a tamed one, and in the wild a small thing it does *(proposal)*.
- Open: do the young inherit it? That is what would make breeding worth it.

## Looks

- **Size of the adult:** the owner's idea for the big arachnids is three sizes, most of them about like the game's spider, and an enormous one so rare that meeting it is an achievement. Open: from which size it can be ridden. Every size needs its own collision box and seat checked.
- **Colour:** as today, [colour variants](piece-variants.md).
- **Body:** one species may have different bodies (the owner and the designer agreed, 2026-12-28; before, a changed body was another animal). Two ways, and they mix:

| | **Pieces** | **Form** |
|---|---|---|
| What changes | a few places: an ear, a tail tip, a crest, a tuft of spines, a broken plate | the whole body: every plate broader or narrower |
| How | one model that carries every piece, and the game shows some of them (`part_visibility`, as the pelican folds its wings) | one model each, chosen by variant (as the Deinocheirus) |
| Looks | multiply: 3 places with 3 options are 27 | add: 3 forms are 3 |
| Textures | one per coat | one per coat **and** form |
| First case | the Whollydooleya's war wounds, 216 faces | the giant pangolin, 3 forms, in the [megafauna](megafauna-family.md) |

**Try pieces first** *(proposal)*; a form only when the change is everywhere. The game hides bones, not boxes, so **a piece needs a bone of its own**. Pieces from birth are looks and give nothing. Wounds are the Whollydooleya's own trait: earned in fights, each with its health. Not measured: what the hidden boxes cost a phone.

## Later, apart: the ones with too many names

A mode or an add-on of its own, off by default. Now and then a wild one is hostile for good, a small boss. Each quality it has is one adjective, and all of them go in the name, one after another: the longer and sillier the name, the worse the fight. Each adjective is one piece already solved (grab, poison, leap), so the name is also the warning.

## Parked

Roles such as tank or damage, and an inventory with runes to build your animal. Both think it is too much for now.

## For whoever builds it

- Tier, colour, body and size: one roll each, none tied to another.
- Health belongs to growth **and** tier. Two component groups that both set health do not multiply: the generator has to write one group per pair, 3 stages x 4 tiers.
- Start with one star and one helper, not with all.
