# Dances for any body

One dance, written once; any mob dances it. First use: the boogie bomb ([T45](../../.synaptic/playgrounds/T45-boogie-bomb/tasks.md)). Needs `numpy`, `scipy`, `pillow`. **Read back from the clips, never seen in the game.**

![the three dances on the base rig](dances.webp)

| File | What it gives |
|---|---|
| `steps.py` | the dances: where hips, chest, head, hands, feet, elbows and knees are, measured in arms and legs, not in units |
| `fit.py` | `Body(geometry, hands, feet).dance(...)`: the clip for that body, by [inverse kinematics](../ik/README.md) |
| `bodies.py` | who can dance. **A new dancer is one line: its hands, its feet and its hip** |
| `guess.py` | finds the hands, the feet and the hip by itself |
| `make_dances.py` | **writes the clips of the pack** and `dance_data.js`; `look OUT.png` draws every dancer |
| `beats.py` | the music, out of sums |
| `check.py` | sinks into the ground, floats, joints that snap, loops that jump |
| `film.py` | pictures and films |

## A new dancer

1. In `bodies.py`: `hands=[[right, left]]`, `feet=[right, left]`: the **last** bone of each limb. No arms: the last pair of legs are the feet, every other pair is a pair of hands, front pair first. It stands up by itself.
   `hip=`: the bone the legs hang from; or a point `(x, y, z)` when there is none; or an abdomen, which then swings. Left out, it is guessed: the bone both legs share, `waist` in the game's humanoids.
2. `python3 check.py name`, then look at a `film.py sheet`.
   Only one new mob: `python3 make_dances.py add NAME` (its entity file's name) writes its clip and leaves all others.
   Bodies whose idle bones were folded are read from `whole/`, as they were before. If a new step then names a bone the model no longer has, `handoff_check.py` says so: put the whole model back, or leave that bone out.
3. Only if it looks wrong: `tilt` (how far it stands up, degrees), `rise` (stand taller than at rest), `loose` (bones that hang), `tail`, `knee`, `sway` (0: the trunk goes wherever the hip goes; 1: the shoulders stay where they are).

## The hip (2026-12-30, his idea)

It is found in the order of a dancer: feet, hip, trunk, hands, head.

- It goes a little over the foot that carries, and comes as near as both feet need, sideways too.
- It rises on the side of the leg that is lifted and turns with the foot that goes ahead. The chest does not.
- The shoulders follow only part of its way: the trunk bends between the two. That is what makes it look like dancing and not like a plank on legs.
- The game's humanoids carry their legs on the trunk. With `hip="waist"` the legs hang from the waist and the trunk leans apart: the clip moves the legs with position keys.

## What the rig decides alone

- **Left and right are seen, not read:** our models name them in two ways (Humbaba's `R` is where the game's zombie has its left).
- A limb is cut at its best joint, however many bones it has; a short collar bone goes with the chest; a foot of its own stays flat.
- Legs made of pieces side by side under one bone (whip spider) get a hinge, only for the sums: the clip moves the real bones, and no model changes.
- A move is **added** to the turn a bone has at rest, channel by channel (Mojang's Animations page). So bodies turned at rest are fine; `mob_raster.ADDED` draws them that way.
- `pose=`: a body whose bare model is a T-pose starts from its idle. A two-legged beast leans up 42°; a crawler stands as upright as its tail and its legs allow.
- The game's humanoids have no elbows: the arm points half way between elbow and hand.
- Extra pairs of hands repeat the first pair .055 s later and a little lower: a wave down the body.
- A joint whose limb points almost where it should bend keeps the side it had. Without that, elbows turned over in one picture (up to 180°).

## Good to know

- Watched on public clips, picture by picture (41 for the default dance), and written by hand. No motion file of a game is copied and no song is here.
- `mob_raster.py` draws a **mirror image** (left and right changed). Harmless for its other pictures; `film.py` turns it back.
- The zombie's model and skin are Mojang's and stay out of the repository: `VANILLA=<bedrock-samples>/resource_pack` (cloning it works).
- All clips of the pack: 5 MB, 1 MB in the download. Worked out here, not in the game: there it is a clip like any other.
- **One clip can serve many mobs:** the clip only knows names of bones. Player, zombie, husk, drowned, zombified piglin, skeleton, stray, bogged, wither skeleton and zombie villager have the same names and the same joints within .1 units (Mojang's files, 2026-12-30). Not tried on each.
