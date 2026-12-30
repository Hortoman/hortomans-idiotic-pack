---
description: "More detail for fewer faces: the recipe for a new body of single plates, the tool that lightens a finished one, what each step saves and what did not work"
type: playbook
status: draft
updated: "2026-12-30"
tags: [building, mobs, performance, looks]
---

# More detail for less

Two trials and four proofs, **counted on the files, not seen in the game**. What a face, a box, a bone, a hole or a big sheet costs on a phone is not known: the button *What Costs* of the performance hall asks exactly that ([measuring](performance.md)). Until it is answered, treat the savings as counts, not frames.

| Animal | Faces | Bones | Sheets, MB | Outline off, mean / worst |
|---|---|---|---|---|
| Solifuge, **drawn anew** | 2,550 to 590 | 61 to 17 | 1.28 to 1.52, with 3 texels a unit on the head in place of 1 | another body |
| Baryonyx concept, **lightened** | 1,791 to 1,100 | 70 | 7.47 to 3.92 | .25 / .71 % |
| Therizinosaurus canon, lightened | 2,187 to 1,300 | 66 | 8.85 to 6.28 | .04 / .09 % |
| Scorpion, lightened | 1,422 to 900 | 60 to 21 | 1.28 to .38 | .00 / .01 % |
| Anomalocaris, lightened | 2,256 to 1,100 | 59 to 39 | .39 to .07 | .16 / .33 % |

The first two are kept in [`tools/light/models`](../../../tools/light/models), beside the accepted ones and not wired into the game. `lean_test` holds them to the joints of the originals.

## Which way

- **The look is good and the body heavy** (Baryonyx, Therizinosaurus): lighten it, minutes. `python3 tools/light/lean.py <animal> --faces 1300 --hold jaw,mouth,eye --care head,jaw,claw=4 --out DIR`. The accepted files are not touched.
- **The look is old** (one texel a unit, bristles of boxes): draw it anew. Lightening alone saves as much but leaves the old look.
- **Neither now:** only pack the sheet (same command, without `--faces`). Of 57 animals, 56 shrink, 67 MB to 46, and not one pixel changes; the Thylacoleo is already tight and would grow by .08.

## A new body of single plates

Example to copy: [`solifuge.py`](../../../tools/remodel/mobs/solifuge.py). Export: `python3 tools/remodel/lean_export.py <mob> --out DIR`.

1. **Rings joined by plates** (`tube`): 8 sides for trunk, head and jaw, 4 for a limb. One painted face a side; nothing inside.
2. **Hair, bristles, teeth, claws and fringes are cut plates** (`sheet_`, `bristles`): one plate through the axis carries a whole row on both edges. 335 boxes with 2,010 faces became 84 plates with 84. The material must be `entity_alphatest`, which draws both sides.
3. **The plate goes through the corners of the limb,** not through the middle of its sides: there the roots show as slits. Thick at the root, dark to pale, fewer and unbroken: thin ones become dotted lines.
4. **No plate may cross what names the animal.** Bristles of the feeler lay over the jaws like stitches; the renderer said whose they were. Measure the trait: jaws 18 % of the front view before, 24 % after.
5. **Only the joints that a clip or a script names are bones.** Everything else is a turned box in its parent (`fold`): no corner moved by .001 units in any clip, and nothing in the pack names the 44 that went. Bones with a locator stay; those named by a script, a look-at or `part_visibility` go in `--keep`.
6. **Ramps stretch the colour:** compare the finished animal with today's coat, not the hex values.
7. Look at it after every round, front, side, above and in the walk. A limb wider than the old one gets pierced by its neighbour's knee.

## What the tool does, and its limits

- **It weighs a face by what appears behind it,** not by whether it is seen. `unseen.py` found 1 to 3 % to cut; this way 40 % go for under 1 % of outline.
- **Hold the mouth and the eyes.** Without it a sliver of sky opened in the throat at 1,000 faces. Go down in steps and look at the open mouth each time.
- **Fewer texels only on neck, trunk, tail and upper limbs,** never where there are holes (the edge is the outline) nor on head, hands and feet. The mean of texels is dull: the tool gives the contrast back, or scales turn into fog.
- A face seen from behind is a little more common (1.9 to about 2.5 % of the pixels). How the game lights it is not known: look for dark or pale patches the first time.

## Tried, and not worth it

- **Shadow baked into the paint** by rays: 2 steps of 255, hardly seen, at any distance. Shade painted by hand on the part does more. Off by default in `lean_export.py`; the kept solifuge was made with `--shade .55`.
- **Coats by tint** in place of a sheet each: one multiplier a coat leaves the solifuge 12 to 17 steps of 255 off, because jaws and body change differently. Only for coats that differ by one hue. Whether the game multiplies at all was only read, not tried.
- **Several animals in one sheet:** .38 MB against .39 when each is packed. Packing gives it all, sharing nothing.
- **Left and right with the same paint** saves 35 % on a body drawn so from the start, 9 to 12 % on a finished one.

Related: [bodies](mob-bodies.md) · [performance](performance.md) · [coats and skin](coats-and-skin.md)
