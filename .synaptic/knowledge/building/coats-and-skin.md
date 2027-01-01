---
description: "How to give a mob fur, feathers and scaly skin that read as such: which kind to choose, rules, weight on a phone"
type: playbook
status: draft
updated: "2027-01-01"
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
| Broad stiff filaments | single bands, over two of those skins. **Never in even rows or with a clear midline: then they read as feathers** | tails, where there are few corners |
| Real feathers | a closed plate with a thin shaft, a round end and a dark tip | birds, show tails |

Mixing works well: short fur on the body, broad filaments on the tail.

**A long shaggy coat, light:** each plate wears three layers of broad pointed locks, closed from root to point, about 6.5 units wide, each with a shadow on the one below. A comb of threads on a square plate is a thatched roof. On the flanks the plates turn down, up to 36°, or the hair looks blown. Paint the skin below with the same hair. One dark bar across the locks, near the end; two are camouflage.

## Fur and feathers

1. **Direction first.** Painted hair and glued hair run the same way: backwards on body, neck and tail, towards the hand on the arms.
2. **It lies back,** 3 to 5 degrees over the slope of the body. It stands up only for a reason: the end of the tail, a crest, a warning.
3. **No strip one texel wide from root to end.** It reads as spaghetti. Closed near the root, open only at the tip.
4. **Hide the root** in the layers. A dark root on pale skin looks stuck on.
5. **Three tones, not one:** lock by lock, the back darker than the sides.
6. **Let it thin out until skin shows** at hip, flank, thigh and inside of the arm, then **stop cleanly**, with a shadow on the skin below the edge. Loose hairs past the edge look as if they came through the body. In code the cover goes clearly **below zero** where there is no hair; clipped at zero, later noise paints loose hairs there.
7. **Fine curved strokes are for bare skin only** (whiskers). In a coat they turn into drips and stitches. To make it finer, raise the density first. Compare at that same density. End a long coat in broad closed locks, and a tail in a taper of them.
8. **Short fur on few texels:** lanes one hair wide, dark root to light tip, within some 20° of the length of the box. On dark fur the light goes into the tone, not over it. Stripes follow the angle round the body, not x and y, or the steps cut them into a chessboard.
9. **A flat feather seen edge-on is a needle.** In a fan, turn each about its own length by 1.7 times its opening to the side. **Three things make a coat read as feathers by mistake:** even rows, a pale midline, ends that stand up.

## Scales and skin

- Five or six texels for each scale. Smaller is noise; larger with dark seams is a stone wall.
- Each scale a low dome with a soft seam, neighbours almost the same tone.
- **Folds do more than scales:** knee, elbow, wrist, ankle, flank. They are painted on the ends of the boxes too.
- **Paint light and shade on top,** or it looks flat: kneecap and shin light; behind the knee, ankle, inner side and line of the belly dark.
- Broad scales on top of fingers and toes, small ones elsewhere.
- Soft wide shades need ramps without steps, or they are camouflage. The ends of slices are painted as folds, in the shade, or a lit throat turns into a ladder.
- A throat pouch: few broad folds, uneven and wavy, two tones that melt. Straight and narrow they are corduroy.
- **Shade where two masses meet,** painted once for the whole animal at rest, does more than contrast on each plate.

## Lips, folds and light on a face

Drawn on the skin, no extra box. Same head, same frown, much more depth. In use: [`canon`](../../../tools/therizinosaurus/README.md). For any mouth of flesh: reptiles, mammals, big cats.

- **Lip:** a band along both jaws that follows the line of the mouth, 1.5 units wide at the ends and 2.6 in the middle, climbing a little round each root; a thin fold over it, pits along the snout. Its colour lies **between the skin and raw flesh**. Lightest near the mouth, darker outwards, almost black just where the jaws meet. Break it into blocks of about 1.3 units with small changes of tone, and let its edge tremble a third of a unit: a straight edge looks like a sticker.
- **One thin dark line outside the lip,** along the skin. That line makes it stand out.
- **Hard tip, soft rest:** horn over the front third only, low and round, paler at the worn edge. The lip starts where the horn ends.
- **Teeth tiny and inside,** seen when it opens.
- **Crease:** a dark line, deepest in its middle and gone at both ends, **with a lit edge just below**. The lit edge does the work: without it, it is a scratch. From the corner of the eye to the nostril, two under the eye, short ones across the nose, three at the corner of the jaw.
- **Light by areas, not by scale:** cheekbone lit; dark stripe between eye and nose; dark under the brow, behind the ear and under the jaw. A little of the colour round the eye spreads into the cheek.
- **On the whole body, light is one multiplied layer** over all coats, the head left out. Keep a floor (.56 on the Baryonyx, one animal, not seen in the game): below it knees and armpits turn to blotches.
- Leave horn, lip and eye out of it, and compare before and after with the same camera: the expression must not change.

## Check

From the front, below, behind and the side; whole, close, and small as in play; then moving. Small, the kinds of hair look alike: outline and colour do the work.

## Weight

- No separate texture pack is needed: the add-on carries its own.
- Microsoft's [budget](https://learn.microsoft.com/en-us/minecraft/creator/documents/texturebudgets) for the weakest devices is 150 MB of texture per add-on, four bytes a texel. This Therizinosaurus takes about 5 MB, the most one animal should: the sheets are what counts here, not the boxes ([the budget](performance.md#the-budget-of-one-animal)).
- Drawn without counting it had 951 boxes, and was cut to 430, our limit then: next part. A phone has since shown no cost for boxes up to 1,020, so the cut is a way to a smaller file, no longer a duty. This coat itself was never weighed on a phone.
- Edges are cut hard (`entity_alphatest`), no half transparency: the drawing of the edge does the work.
- The way with skins and fins is [known from games in general](https://hhoppe.com/proj/fur/). We found no Bedrock add-on that explains its own.

## From 951 boxes to 430, almost the same look

Without any hair 556 were left: **the coat was not the whole weight.** What worked:

| Part | Before | Now |
|---|---|---|
| Fur | three skins | two, a little denser, in long pieces (the cheaper form of the three above); none where there is no hair |
| Filaments of the tail | one box each | about ten painted on one plate of short fur; each with its own place, length, width, tone and slant. Plates overlap like tiles, each a little askew |
| Trunk | many thin slices | short slices only where it narrows, one turned plate to smooth the breast |
| Claws, toes | two or three boxes for each piece | one |
| Teeth | one box each | one plate on each side, cut out |
| Left limbs | drawn apart | the right ones in a mirror, sharing their texture |

- **Compare close and at playing size.** What is lost is the ragged edge of the back; small, nobody sees it.
- Texture: one 1024 x 1024 sheet, about half full. The other looks of this animal use 512 x 512.
- **Trap when exporting:** `tools/megafauna/source/export.py` takes a skin with holes for a solid box and leaves out the faces under it, 357 here: one would see through the animal. Count as cover only boxes without holes. The looks of the Therizinosaurus already in the zoo were checked: none lost a face.
- Moves made for the first round's body were put on the new ones and hold; what needed a new target was the resting hand, which went through a larger beak.
- Mirrored texture is hardly used in the pack: look at it first when it reaches the game.

## What fossils say

Fibres and broad filaments are known in a relative, fibres and scales on one body in dinosaurs further away: skin and feathers in the [Therizinosaurus sheet](../science/therizinosaurus.md). Bare patches and colours are ours.

| Drawn | Leans on |
|---|---|
| Round scales that do not overlap on hands, feet and shins | [*Kulindadromeus*](https://library.naturalsciences.be/pdfs-open-access/2020/Godefroit%20et%20al.-%202020%20-%20Integumentary%20structures%20in%20Kulindadromeus.pdf): the same on hands, ankles and feet. No close relative: inferred |
| Scales under the tail, hair above | [*Juravenator*](https://en.wikipedia.org/wiki/Juravenator): scales on the tail, faint filaments on top. Disputed |
| Short fur on the body, broad filaments on the tail | [*Beipiaosaurus*](https://link.springer.com/10.1038/s41467-018-04443-x): down over most of the body, broad filaments on head, neck and tail |
| Bare flank, web of skin to the knee, colours | licence |

## Loose skin and strings that must not cut through the body

Measure first how far out the body reaches at every place of the side view, lay the sheet there with a small gap, smooth it, push out again, a dozen times (`field`, `drape` in [`tools/hydra/grin.py`](../../../tools/hydra/grin.py)). Strings afterwards, over the sheet. Edges between two ties are drawn **in**, never out. Pale hydra, 2026-12-30, drawn only.
