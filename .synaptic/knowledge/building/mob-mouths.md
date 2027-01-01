---
description: "Mouths as machines: shape of the teeth, what is behind them, where the hinge sits, and the timing of six kinds of bite"
type: playbook
status: draft
updated: "2026-12-31"
tags: [building, mobs, looks]
---

# Mouths and teeth

A mouth is a machine: teeth of one shape, a hinge, an order in which things meet, and a head that does half of the work. **Drawn on two animals, not seen in the game.** Ready pieces (`fang`, `blade`, `bite`): [pieces](../../../tools/remodel/pieces/README.md). The solifuge's chewing jaws are another thing: [jaws](piece-jaws.md).

## Teeth

1. **A pattern first, a little disorder after.** Each lower tooth stands between two upper ones; the longest at the tip, a gap for the great lower one. Disorder lives in length, lean and age, plus one rebel each side.
2. **No tooth ends in a straight cut.** Thick at the root, thin at the point, bent back, two or three pieces each. A front end bows forward and closes in a small hook, a back end is round. A square end looks like a tile stuck on, most of all with the mouth shut.
   **Except the cheek teeth of who grinds:** those are meant to be broad and low. See [a grinding tooth](#a-grinding-tooth).
3. **Stained at the root, clean at the point,** with one clean lit line at a cutting edge. Never red points: from afar they look like matches. Start from warm ivory; grey-white is plaster in the shade. A long blade has one bow of gum and faint ridges: scallops or a row of bumps make false teeth.
4. **Dark gum behind and between them.** Look from the front, from the side and from below with a bright ground: if the sky shows through the mouth, the teeth float.
5. A cutting tooth has a **hollow edge**, higher at both ends. Look at it from the side before drawing it. A straight one reads as a ruler and lets the food slip out of the front.
6. Redraw a tooth and it must still be as large as before at 5 blocks. One hunter lost five sixths of its teeth under fine new lips and nobody noticed at once.

7. **Long bared teeth painted as stripes on one round snout read as a pumpkin.** Give each a plate of its own, cut out by its paint, curved from socket to bite, two faces wide with a ridge, and a darker second row behind (pale hydra, 2026-12-30, drawn only).

### A grinding tooth

A block, wider than high, with **low ridges on its crown**, never one flat face: the ridges are what says "tooth" and not "tile". They stand behind the corner of the mouth, close together, upper against lower.

| Who | Crown |
|---|---|
| deer, cattle, camels | crescents |
| rhinos, horses, elephants, rodents | ridges |
| pigs, bears | low round bumps: they crush, they do not grind |

(Read in the [Berkeley textbook on teeth](https://berkeley.pressbooks.pub/morphology/chapter/teeth/), through a summary.)

**Drawn so far:** the row of Diprotodon, Megatherium and Palorchestes (`T` in [their sources](../../../tools/megafauna/README.md)): a block some 3 units long and 2.5 high, two ridges .6 to .8 high and .8 long across it, a gap of .4 to the next. Stain between the ridges, the ridges lighter. There is no ready piece for it in `mouth.py`: `blade` cuts, `fang` stabs. Seldom seen: only with the mouth open or on the bare skull, so spend little. The front teeth of such an animal are something else (chisels, or none).

## Lips

- Dark outside, pink only behind them: with a pink outer lip the mouth reads as open when it is shut.
- **Two states:** at rest the mouth is a little ajar, front points in sight, the rest tucked away; bared only just before it opens. The height of the lip's bone does it, no new bone: at rest the hollow edge runs back under the lip, so half a blade reads as a hook. One slow curve for a whole meal, never a snap at each chew. Likely for extinct animals, not known. The red throat waits for its moment.
- What hangs on a lip that lifts must be short. The corner of the mouth belongs to the cheek, which stays.

## The bite

- **Slow to open, very fast to shut:** about 9 pictures against 2 or 3 (20 a second), then a wait on what it holds.
- **Food stops the jaw.** A mouth that shuts through a bone as if it were air looks false.
- Order: eye, whiskers, jaw; the body sets off between whiskers and jaw. Lids narrow only at the strike. The neck pulls **after** the bite, never during it.
- The jaw never slides forward while the teeth touch. With .5 units of slide at rest, 4.9 % of the lower teeth sat inside the upper ones; without it, .9 %.
- **Hinge:** measure it in lengths of the tooth. Close and high, it shuts from the back forwards like scissors; far behind, both ends meet first and it traps. Try heights with `holds` before moving a bone.

| Kind | For | Gape | Meets first | Open · shut · whole, pictures |
|---|---|---|---|---|
| **shear** | cheek blades | 34 to 42° | the back, then forwards | 9 · 3, holds 5, 2 to cut · 52 |
| **prong and hold** | long front fangs: bite, hold, shake | 30° | the points pass each other | 8 · 3, holds 25 · 56 |
| **snap** | long narrow jaw, many cones | 38° | the front, as the head arrives | 6 · 2 · 44 |
| **grind** | flat cheek teeth | 9° | one side, crosswise | 26 a chew, 78 for three and a swallow |
| **tongue** | ant eaters | 5° | nothing | 8 a flick, 32 for four |
| **beak** | pecking | 16° | the two tips | 4 · 2 · 40 |

Shear, prong and grind were drawn on an animal; the other three are numbers to start from. Timing is by eye.

## Each kind closer, with what stands behind it

**[F]** a fossil or its paper was read, **[L]** a living animal, read, **[2]** second-hand, **[E]** by eye, **[C]** worked out by us on the model.

- **Shear** (Thylacoleo; living likeness: the cheek bite of cats).
  - Edge: a tall point in front, a hollow, a lower rise at the back. Hollow as a share of the blade: above 9.5 to 17 %, deepest at 52 to 58 % from the front; below 8 to 12 %, at 60 to 70 % [F: Owen 1866 and 1871, plates measured by eye]. Seen from above the upper blade is broadest in front; the lower one bulges outwards [F].
  - Why hollow: so the edges "meet at successive parts" [F: Owen]; a V traps hard food [2: Wells 1982, in Gillespie and others 2016]. From a straight blade a bone is lost, in the hollow it stays [C].
  - Hinge in the skull: 2.2 blades behind, .3 to .45 above the edge [F]; in our model .5 and .57. The window is narrow: 2 units lower and the middle shut last. That was a true trap: the ends met at 28 and 32 degrees, the middle at 15. With the hinge of the skull our edges meet in front at 11.5, at the back at 9.5, in the middle at 5.2. With the model's own hinge there is no closed trap, yet a bone with no grip still stays in the hollow [C].
  - Head: the nose turns away and the working cheek goes **down** to the food (roll 24), the neck lifts after the cut [E]. Cheek up instead, and a strip that hangs from the hands slides along the blade uncut.
  - Avoid: a straight edge, both ends equally high, food in the middle of the mouth, both lips lifted the same. Our sliding faces are flat: licence.
- **Prong and hold** (its front teeth; the crocodile as a cousin). The upper points lean forward and curve back; the lower ones rise 33 to 57 degrees, meet them near the tip, slightly to one side, and pass [F: plates]. Down with the strike, then roll and yaw one way and back twice, smaller each time, while the neck lifts [E]. Never open while it pulls. In the model the points pass at 24 degrees, between the first and last touch of the blades (28 and 8) [C]; in life probably nearer the end.
- **Snap** (crocodile, *Baryonyx*). Alligators open to about 60 degrees at most [L: in Lautenschlager 2015]; a snap needs far less. Strike sideways, yaw 26 [E]; one or two short bites more move the food back. No lips, no chewing. No source found for the time it takes to close.
- **Grind** (cow, horse, sheep; drawn on Diprotodon, though its [sheet](../science/diprotodon.md) says it mostly bit down and crushed: for it keep the sideways part small). Down, across under load, back, on one side at a time. Chews a second: between 1.2 x M^-1/6 and 22 x M^-1/3, M in kilograms [L: Virot and others 2017]; for 2,700 kg .32 to 1.58, ours .77. From 4 degrees sideways the lower teeth came through the lip. A heavy lip hides most of the chew, so the lip must carry the movement. The head is almost still, and the lip gathers before the swallow [E].
- **Tongue** (anteater, pangolin). Up to 150 flicks a minute [L: a zoo's page, search summary]; the jaw hardly opens, its halves roll [L: Ferreira-Cardoso 2020]. Out for half a second and well past the lip, or no film shows it. Never a gape, nor an open mouth between flicks.
- **Beak**. The gape is set before the touch and is a little wider than the seed [L: pigeon papers, summaries only]. Then two tosses of the head bring the food back [E]. Never open after the touch.

## Trying a bite in numbers: `closing` and `food`

Both are in [`mouth.py`](../../../tools/remodel/pieces/README.md), before anything is drawn. `up` and `dn` are the two edges **with the mouth shut**: rows of (z, y), front is -z. `hinge` is (z, y). All in the units of the animal. In the folder `tools/remodel/pieces`, with numpy, scipy and pillow:

```python
import numpy as np, mouth
z = np.linspace(-14, -4, 41); bow = np.sin(np.pi * (z + 14) / 10)      # hollow in the middle of both edges
up = np.stack([z, .8 * bow], 1); dn = np.stack([z, 2 - .8 * bow], 1); hinge = (8, 4)
at, gape = mouth.closing(up, dn, hinge)                # for each place, how far open the jaw is when the edges meet there
mouth.holds(up, dn, hinge)                             # {'front': 4.9, 'back': 8.7, 'last': 1.3, 'where': .45, 'shut_in': 3.6}
f = mouth.food(up, dn, hinge, at=.5, size=2)           # a round piece in the middle: {'caught': 7.8, 'nip': 5.4, 'ends': .48, 'lost': False}
mouth.bite("shear", u=18, stop=f["caught"])            # the clip's numbers, the jaw waiting on the food
```

| Look at | It passes when |
|---|---|
| `closing` | no `nan` where teeth should meet: `nan` means that they never do |
| `holds`, for shear | `back` larger than `front`: it meets behind first. For a trap: `shut_in` above 0, both ends shut before the middle |
| `food` | `caught` is a number and `lost` is `False`. With straight edges in the same places it is `True`: the bone slides out in front |

There is no measured limit beyond that, and the functions say no "good" or "bad" themselves. `stop` does nothing for `grind` and `tongue`. **Into a clip:** `import mouth`, never `*` (`quad.py` has a `wear` of its own); a bite counts pictures and a clip seconds, `u = seconds * 20`; `wear(P, q, how)` lays it on the pose, and `how` is all that each animal writes: which bone takes which number. `moments(kind)` gives the keys. Tried in numbers on two animals, never seen in the game.

**With nothing between the teeth in the game,** stop the bite 2 units inside where the food would be: stopped at its surface, the jaw stands open on air.
