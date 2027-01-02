---
description: "Flat first, then fat: paint the animal as a picture, then give it a few leaning boxes that read it. Measured on three animals: what it saves, what it does not, for which animals, and how the first gallops were made"
type: technique
status: draft
updated: "2027-01-02"
tags: [building, mobs, performance, looks, animation]
---

# Flat first, then fat

His idea (2027-01-02), from a reel of a ground sloth and two of a wild horse and a cat: draw a very detailed, completely flat animal, then make it fat with the fewest boxes and bones, so that the paint carries the look. And put what is saved into moves of that quality. **First question: is it worth it? Measured on files, never seen in the game or on a phone.**

**Answer: yes for new animals, no for converting finished ones.** A draft beside the [recipe](mob-recipe.md), not a step of it, until a pilot made this way has his yes.

![Today, flat, fattened](../../../tools/remodel/pictures/flat-first.webp)

| | Boxes | Faces | Bones | Faces with holes | Sheet, MB | Outline off, mean |
|---|---|---|---|---|---|---|
| Megatherium today | 292 | 954 | 45 | 253 | .97 | |
| flat only | 21 | 21 | 21 | 21 | .26 | 30 %: gone from the front |
| **fattened, leaning boxes** | **32** | **185** | **21** | **0** | 1.05 | 13.7 % |
| fattened, level boxes | 107 | 609 | 21 | not counted | .85 | 6.7 % |
| `lean.py`, 428 faces | 236 | 428 | 45 | not counted | .63 | .1 % |
| Komodo today | 93 | 490 | 23 | 217 | .07 | |
| **fattened** | **26** | **154** | 23 | **0** | .03 | 13.7 % |
| `lean.py`, 215 faces | 80 | 215 | 23 | not counted | .02 | .5 % |
| Trilobite, level boxes | 30 | 180 | 15 | not counted | .07 | 27 %: another animal |

## What it means

- **Where it wins:** closed boxes without a hole can wear the plain material, two thirds of the test body on the phone, and few bones (.001 ms each): [the budget](performance.md#the-budget-of-one-animal). An estimate from a made-up body, not weighed on these. `plain.py` still has to say yes to each.
- **Where it wins nothing:** fewer boxes and faces alone did not show on the phone, and the sheet stays the same size. So 32 boxes are a style and less work, not the saving; 60 to 120 are fine where the shape asks for them.
- **The work:** one paint that runs over every seam, in place of 954 pieces each with its own edge.
- **A finished animal loses:** [`lean.py`](lean-bodies.md) keeps its look at .1 to .5 % of outline.
- **Not "rigid" but compact.** Trunks, necks, tails and legs fatten well. Thin shells with stalks and spines do not; a flat animal must be drawn from above, not from the side.
- **The flat one alone is a step, never a mob:** from the front there is nothing.

## How, if the pilot is made

1. Three pictures of each moving part: side, top, front. The side one leads.
2. One box a stretch, **leaning with the back or the belly**, a little overlap at the joint. Level boxes need three times as many and show steps.
3. Every texel of a box looks straight in at the pictures (`tilted` in [`flat_first.py`](../../../tools/remodel/flat_first.py)). Left paint serves the right.
4. By hand afterwards: claws, ears, muzzle, eyes. The tool puts a second eye on top of the head, squares the claws and cuts the tail off blunt.
5. No cards for the outline: they brought holes back and the outline got no better (7.0 against 6.7 %).

## Movement first (his word, 2027-01-02)

**"Forget about textures but stay on the pipeline, I think this is much better for movement."** So: plain clay, no paint, all effort in the gait. **And trials only on bosses or the megafauna:** the other mobs "were very bad to begin with"; the Komodo and the trilobite above say nothing about him liking them.

![Clay lion, today's lion, clay Diprotodon, clay ground sloth](../../../tools/remodel/pictures/clay-gaits.webp)

[`clay_gaits.py`](../../../tools/remodel/clay_gaits.py) draws the three by hand (26 to 33 boxes, 22 to 27 bones) **on the joints of their finished bodies**, so each new clip plays on today's body as it is. Seen in drawings and on [his page](https://claude.ai/artifact/MRvvZrRaTHB5KVbkYUHaUm), **not in the pack and not in the game.** None of the seven had a run before.

| | Stride | Blocks a second, in the game's size | Foot slides, units (limit 1) | Still wrong |
|---|---|---|---|---|
| Thylacoleo, gallop | .5 s, 3.8 blocks | 7.6 | .58 | feet turn up to 74 degrees in one picture of 20 a second |
| Diprotodon, gallop | .7 s, 3.0 | 4.3 | .54 | folded feet enter the belly |
| Megatherium, heavy walk | 2.1 s, 2.1 | 1.0 | 1.28 | slides a little; on today's body the long claws go into the ground |

All in blocks of the game (32 units of these models, drawn at double size); a player sprints at 5.6. The speed of the animal has to be set to these, or the feet slide.

### What he sent, measured where the picture repeats

| Clip | One stride | Look at |
|---|---|---|
| wild horse, big cat, camel | .5 s | see below |
| lesser anteater, trot-like walk | .83 s | head low and still, arms turned in |
| crocodile, walk | 1.25 s | the trunk snakes, belly just clear |
| ground sloth, walk | 2.12 s | the forearm is thrown out level, then set down far ahead; the back hardly moves |
| bison, pronghorn, maned wolf, grey whale, orca, seal-like hauler | not measured | swimmers: the wave runs from chest to fluke and grows |

The numbers are of the steady part of each clip. Look at them for the idea; body and moves are ours.

### A gallop, in the order it was learned

1. **Order of feet:** hind, hind, a leap stretched out, front, front, a leap gathered. Each foot is down a fifth of the stride (the heavy one: under a third). `gallop()` takes it as numbers.
2. **A lifted foot swings from the body, not from the ground.** From the ground it was left behind in the leap and the engine sank the hips to reach it: the animal ran on its belly. `ride` in `quad.py`: it trails, comes through, reaches past its mark and is drawn back before it lands. And the body does not stoop for a foot in the air.
3. **The back does half the work:** loins tuck most when the feet gather, open when they stretch. Needs chest and loins as two bones: the lion has them, the Diprotodon does not and only rocks.
4. Nose up as the hind feet push, down as the front ones land; neck and head give nearly all of it back.
5. **The tail answers late** and its root undoes what the hips turn, or it goes through the floor.
6. `quad_check` was made for walks: `air`, `step` and `kink` always fail a gallop. Trust `slide`, `under`, `twist`, `inbelly`, and the strip of ten pictures.
7. **Let the floor go by** when you look (`run.json`, in `live.py`): on a still floor every run looks like sliding.

**Next, after his word:** a walk, a trot and a gallop that change into each other by speed, then into the pack. Not done: set-off and stop for the gallop, turning, water.

Related: [lean bodies](lean-bodies.md) · [motion](mob-motion.md) · [bodies](mob-bodies.md)
