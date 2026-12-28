---
description: "How to give a mob fur, feathers and scaly skin that read as such: which kind to choose, rules, weight on a phone"
type: playbook
status: draft
updated: "2026-12-29"
tags: [building, mobs, looks]
---

# Coats and skin

Learned drawing one Therizinosaurus with several coats and comparing three of them on the whole animal. **Seen in drawings only, never in the game or on a phone.** Faces, claws, plates: [mob looks](mob-looks.md).

## Choose the kind first

They are different kinds of hair, not better and worse. Look at the real animal, or its nearest relative, before choosing.

| It looks like | How it is made | Good for |
|---|---|---|
| Short dense fur | three thin skins with holes, each a little further out than the one below | bodies, short-haired animals, down |
| Long shaggy locks | wide flat plates that end in pointed tufts, plus fins along the back | manes, beards, sloths |
| Broad stiff filaments | single bands with a pale midline, over two of those skins | tails, where there are few corners |
| Real feathers | a closed plate with a thin shaft, a round end and a dark tip | birds, show tails |

Mixing works well: short fur on the body, broad filaments on the tail.

## Fur and feathers

1. **Direction first.** Painted hair and glued hair run the same way: backwards on body, neck and tail, towards the hand on the arms.
2. **It lies back,** 3 to 5 degrees over the slope of the body. It stands up only for a reason: the end of the tail, a crest, a warning.
3. **No strip one texel wide from root to end.** It reads as spaghetti. Closed near the root, open only at the tip.
4. **Hide the root** in the layers. A dark root on pale skin looks stuck on.
5. **Three tones, not one:** lock by lock, the back darker than the sides.
6. **Let it thin out until skin shows** at hip, flank, thigh and inside of the arm, then **stop cleanly**, with a shadow on the skin below the edge. Loose hairs past the edge look as if they came through the body.

## Scales and skin

- Five or six texels for each scale. Smaller is noise; larger with dark seams is a stone wall.
- Each scale a low dome with a soft seam, neighbours almost the same tone.
- **Folds do more than scales:** knee, elbow, wrist, ankle, flank.
- **Paint light and shade on top,** or it looks flat: kneecap and shin light; behind the knee, ankle, inner side and line of the belly dark.
- Broad scales on top of fingers and toes, small ones elsewhere.

## Check

From the front, below, behind and the side; whole, close, and small as in play; then moving. Small, the kinds of hair look alike: outline and colour do the work.

## Weight

- No separate texture pack is needed: the add-on carries its own.
- Microsoft's [budget](https://learn.microsoft.com/en-us/minecraft/creator/documents/texturebudgets) for the weakest devices is 150 MB of texture per add-on, four bytes a texel. This Therizinosaurus takes about 5 MB: texture is not the problem, boxes are.
- **It has 951 boxes, 203 of them turned plates; the look before it, with a simpler coat, 625.** The limit of the [remodel guide](../../../tools/remodel/README.md) is 430. So this one is a study of how it should look, not a model to build: cut it to the limit first, then try one on a phone before any other animal gets a coat.
- Edges are cut hard (`entity_alphatest`), no half transparency: the drawing of the edge does the work.
- The way with skins and fins is [known from games in general](https://hhoppe.com/proj/fur/). We found no Bedrock add-on that explains its own.

## What fossils say

Fibres and broad filaments are known in a relative, fibres and scales on one body in dinosaurs further away: skin and feathers in the [Therizinosaurus sheet](../science/therizinosaurus.md). Bare patches and colours are ours.
