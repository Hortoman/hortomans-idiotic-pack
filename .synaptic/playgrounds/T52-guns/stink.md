---
description: "The stink: poop's own effect, what sticks to bodies and how it is programmed; his picks, my choices"
type: design
status: active
updated: "2026-12-31"
tags: [game, poop, particles]
---

# The stink, and what sticks to bodies (T56)

**His picks (2026-12-31).** Of four effects the one that stacks and ends in throwing up. Brown drips, water washes it off, pooping yourself gives it, small splashes on random places at the rim of the view "to not be too distracting". **No flies.** Humbaba's fling gives the same. Full nail charge 400 (I had offered 250). And: make it stick visually, "not as a change in the model but do use ik to set spaces on every mob determined to get particles on if they get wet, lavad, pooped or other effects, not to hard on the loading".

**Why not poison:** the undead ignore it. **Why no real effect:** add-ons still cannot register one (looked up 2026-12-31).

**How it sticks.** The heavy part is done here, once: `tools/coat/make_points.py` puts every skeleton at rest, leaves out limbs (names, and the hands and feet the dance tool finds for its inverse kinematics), keeps only skin nothing covers, and picks five places as far apart as can be. The game only turns five points by the mob's yaw. A blob lives .2 s, flies with the mob's speed, and is drawn again every 3 ticks. At most 60 particles a drawing for everybody together, none beyond 24 blocks, two places beyond 12.
- Inverse kinematics **in the game** was not built: a script would have to work out every leg of every mob in every tick, and it cannot even read where a bone is.
- A new kind of stuff: one line in `KINDS` of `coat.js` and `coat(mob, "kind", ticks)`.
- Mobs whose model is in pieces until a clip of the game joins them (creeper, cat, polar bear, strider...) and new ones get the places of their box.
- The game's models are Mojang's and are not kept here: `git clone --filter=blob:none --sparse https://github.com/Mojang/bedrock-samples`, then `VANILLA=... python3 tools/coat/make_points.py`. **A new mob of ours, or a new body: run it.** Without `VANILLA` the game's mobs keep what they have.
- Old models of the game: `bind_pose_rotation` turns only the boxes of its own bone, not its children; a box with a turn but no pivot turns round its own middle.

**My choice, he may change it.** Numbers in `design/gun_specs.json`, `muck`. One layer in half a second at most, or the hose would make everybody throw up without end; 5 s of peace after it. Bosses and massive mobs do not stop. Damage goes through a player's armour, as poison did.

**Only believed, not seen:** the blobs keep up with a running mob; the turn of the head is not followed.

Files: `scripts/stink.js`, `coat.js`, `coat_data.js` (generated), `make_coat.py`, `SPLATS` in `hud_gen.py`; test `stink_test`.
