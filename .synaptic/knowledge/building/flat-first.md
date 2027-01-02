---
description: "Flat first, then fat: paint the animal as a picture, then give it a few leaning boxes that read it. Measured on three animals: what it saves, what it does not, for which animals, and the gallop he wants"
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

## The moves he means

Seen in his clips of the horse, frame by frame. Look at them for the idea; body, paint and moves of ours are drawn by us, not copied.
- **One stride is half a second** (measured). The feet gather under the belly with all four off the ground, then reach out far.
- The trunk keeps its shape and only tips; the neck and the head answer it. **The tail is late:** level when the body is stretched, hanging when it gathers.
- Few parts, big arcs. By eye: trunk of two or three boxes, neck, mane, head, a tail of three, three or four to a leg.
- We have the engine, [`quad.py`](../../../tools/remodel/pieces/README.md), with planted feet; its only order of feet today is a walk. A gallop needs a new order, a moment in the air and a trunk that tips. On the phone a bone cost the same moving or still, so better moves on few bones should come nearly free; what a clip full of keys costs is not measured yet (HEAVY CLIPS in the hall).

Related: [lean bodies](lean-bodies.md) · [motion](mob-motion.md) · [bodies](mob-bodies.md)
