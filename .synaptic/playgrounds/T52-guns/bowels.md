---
description: "Everybody poops: his words, what I chose, what is only believed"
type: design
status: active
updated: "2026-12-31"
tags: [game, poop]
---

# Everybody poops (T55)

**His words (2026-12-31).** Every mob has to poop, the player too. A poop meter "right beside the idiot meter"; at its maximum the character poops himself; over 60 % he can crouch and poop anywhere, with a fart. Mobs by their size: small poop, medium turd, giant shit, with variants. Broken they give 1, 3 and 10 small pieces. The turds can be crafted again; pieces make the bomb, are thrown like snowballs and feed the hose.

**My choice, he may change it.**
- **Under** the idiot meter, not on its line: one line of ten cells is already wider than the small map, two would leave the screen.
- Crouching alone would go off at every ledge and with every steady rifle: one must also stand still for 15 ticks, and stand up before the next.
- A day fills the meter, food sooner. An accident costs 10 idiot points and is always giant.
- Size by the room the body takes (`turdOf`, width x width x height): under 0.5 small, under 4 medium.
- A mob goes every 5 minutes on average, 12 turds around a player, 200 in the world, and they rot after a day: else the land fills with blocks that nobody removes. Not in the zoo, not Humbaba nor the hydra (their halls are put back block by block).
- The animals of 2.99.0 that dropped pieces are gone: turds took their place. Chocolate rain still brings pieces.

**Only believed, not seen:** a block wider than its place (giant, 25 x 19 x 22 of the 30 allowed) is drawn whole; `placement_filter` makes it pop off when the ground goes; one shape shows in the hand (`item_visual`); the farts are made by formula and nobody has heard them.

Files: `scripts/bowels.js`, `make_poop.py`, `tools/poop_view.py`, test `bowels_test`. The pieces: [odd guns](odd-guns.md).

## The poop worm (T57, 2.102.0)
His order, 2026-12-31: "a very small chance every medium poop and every large poop spawns and immediately turn into a nyaralanthotep poop worm or two, respectively that disappears underground after feeding". Read as: medium one, giant two.
- **His correction, 2026-12-31, 18:21:** "another worm, you have to use 'the turd'". It is the seventh species of `worms.py` on the branch `nyarlathotep-iterating`; only its folder `models/game/worm_turd` was brought to main (the same files, so a merge is clean). 2.102.0 had the plain worm.
- Its bite blinds 1.5 s and leaves a layer of stink, as `fight.md` there says of it.
- Body, both skins and moves copied at 0.6 by `QoL_BP/make_worm.py`. `sink` is `burst` backwards. Led wholly by `scripts/worm.js`, no game AI.
- **My choices, his to change:** chance 1 in 50; 12 health; 2 damage four times; bites animals and monsters too; spares tamed and massive ones; leaves hungry after 3 misses or 45 s; at most 6; no egg, only the button in Give Mod Items; not in the zoo.
- Only turds that are *left* can live (`leave()` in bowels.js), not placed ones. The rest of Nyarlathotep (T36) stays out of the pack until he says so.
