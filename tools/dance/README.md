# Dances for any body

One dance, written once; any mob dances it. First use: the boogie bomb ([T45](../../.synaptic/playgrounds/T45-boogie-bomb/tasks.md)). Needs `numpy`, `scipy`, `pillow`. **Read back from the clips, never seen in the game.**

![the three dances on the base rig](dances.webp)

| File | What it gives |
|---|---|
| `steps.py` | the dances: where hips, chest, head, hands, feet, elbows and knees are, measured in arms and legs, not in units |
| `fit.py` | `Body(geometry, hands, feet).dance(...)`: the clip for that body, by [inverse kinematics](../ik/README.md) |
| `bodies.py` | who can dance. **A new dancer is one line: its hands and its feet** |
| `check.py` | sinks into the ground, floats, joints that snap, loops that jump |
| `film.py` | pictures and films, with a plain drum beat |

## A new dancer

1. In `bodies.py`: `hands=[[right, left]]`, `feet=[right, left]`: the **last** bone of each limb. No arms: the last pair of legs are the feet, every other pair is a pair of hands, front pair first. It stands up by itself.
2. `python3 check.py name`, then look at a `film.py sheet`.
3. Only if it looks wrong: `tilt` (how far it stands up, degrees), `rise` (stand taller than at rest), `loose` (bones that hang), `tail`, `knee`.

## What the rig decides alone

- **Left and right are seen, not read:** our models name them in two ways (Humbaba's `R` is where the game's zombie has its left).
- A limb is cut at its best joint, however many bones it has; a short collar bone goes with the chest; a foot of its own stays flat.
- Legs made of pieces side by side under one bone (whip spider) get a hinge bone: **the clip then needs the geometry in `Body.geo`**, same look, one bone more a leg.
- The game's humanoids have no elbows: the arm points half way between elbow and hand.
- Extra pairs of hands repeat the first pair .055 s later and a little lower: a wave down the body.
- A joint whose limb points almost where it should bend keeps the side it had. Without that, elbows turned over in one picture (up to 180°).

## Good to know

- Watched on public clips, picture by picture (41 for the default dance), and written by hand. No motion file of a game is copied and no song is here.
- `mob_raster.py` draws a **mirror image** (left and right changed). Harmless for its other pictures; `film.py` turns it back.
- The zombie's model and skin are Mojang's and stay out of the repository: `VANILLA=<bedrock-samples>/resource_pack` (cloning it works).
- 4 to 21 KB a dance on a zombie, 20 to 78 KB on Humbaba.
