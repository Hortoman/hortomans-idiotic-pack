---
description: "More detail for fewer faces: the recipe for a new body of single plates, the tool that lightens a finished one, what each step saves and what did not work"
type: playbook
status: draft
updated: "2027-01-01"
tags: [building, mobs, performance, looks]
---

# More detail for less

Two trials and four proofs, **counted on the files, not seen in the game**. **What a phone answered (2026-12-31, [measuring](performance.md)): bones and the material for holes cost; faces, boxes and holes drown in the noise.** So fold bones first and lighten faces only for memory or for a scene with hundreds. For the rest, treat the savings as counts, not frames.

## The order, for an animal of the pack

Only when its moves are final, and only if it is over [the budget](performance.md#the-budget-of-one-animal). **Weigh before each step and after it:** what a step did not lighten is taken back.

| # | Do | It worked when |
|---|---|---|
| 1 | Weigh: its model, clips and sheets in one folder, `python3 tools/ik/live.py FOLDER --weigh` | bones, faces and sheet stand in the task, beside the budget |
| 2 | **Bones:** `python3 tools/light/bones.py`, then `--cut <animal>` for those nobody names | it did not stop: no corner moved |
| 3 | **Material:** `python3 tools/light/plain.py <animal>`; both answers 0: a line in `QoL_BP/solid.py` | `solid_test` |
| 4 | **Sheet:** `uv run --with pillow --with numpy python tools/light/repack.py <animal>` | `same_paint.py HEAD`: every face reads what it read, no pixel differs |
| 5 | Still over, or a scene with hundreds: **faces,** `lean.py`, the rules below | outline and `fine` in every zone, and the open mouth looked at |
| 6 | Weigh again, look at it in `live.py`, then [what to run after what](release-steps.md#what-to-run-after-what) | the numbers are smaller and he sees no difference |

## What each way gave

| Animal | Faces | Bones | Sheets, MB | Outline off, mean / worst |
|---|---|---|---|---|
| Solifuge, **drawn anew** | 2,550 to 585 | 61 to 17 | .44 (packed) to 1.67, with 3 texels a unit on the head in place of 1 | another body |
| Baryonyx concept, **lightened** | 1,791 to 1,300 | 70 | 7.47 to 4.92 | .23 / .49 % |
| Therizinosaurus canon, lightened | 2,187 to 1,300 | 66 | 8.85 to 6.73 | .06 / .13 % |
| Scorpion, lightened | 1,422 to 900 | 60 | 1.28 to .37 | .01 / .09 % |
| Anomalocaris, lightened | 2,256 to 1,100 | 59 | .39 to .07 | .16 / .41 % |

The first two are kept in [`tools/light/models`](../../../tools/light/models), beside the accepted ones. The solifuge wears its body in the pack (`python3 tools/light/solifuge_look.py` puts it there); the light Baryonyx is not wired into the game. `lean_test` holds them to the joints of the originals.

## The skin comes first

The first lighter Baryonyx (1,100 faces, 3.92 MB) was turned down: the rings of its neck and the scales of its tail had gone to fog, and its throat had a hole. Outline (.25 %) and mean colour had said it was fine. Two causes, tried apart: **the texels of neck and tail had been lowered, and faces of the neck had been taken.** The rules since:

- **Never resample painted skin.** Copy its texels as they are. That holds for any animal whose skin has a pattern: Baryonyx, Therizinosaurus, the megafauna.
- **What may be lowered:** paint of one plain colour, and what nobody looks at (inside, under the belly, soles).
- **Win memory without touching what shows:** `pack`, then `--nest`: paint that no pose shows gives its place on the sheet to other pieces. The neck was 45 % of the Baryonyx's paint and only a fifth of it ever shows, the rims of its discs. 6.29 to 4.92 MB, 0 pixels in 56 views. Not for an animal that a script also turns in ways its clips do not: with every joint 15 degrees further, .02 % of the pixels were foreign paint.
- **Count what is lost:** `fine` in `lean.py` says, by zone, how much fine contrast is left and how much of it is the same drawing. The tool prints it. Under 98 in any zone: do not accept, look close up.
- **Look at neck, flank and tail at 3 blocks, from the exact side too.** The hole in the throat was only seen at 90 degrees, and the check never looked from there.
- **The look wins over the target.** The price of each step:

| Baryonyx | Faces | MB | Same drawing: neck, tail |
|---|---|---|---|
| texels lowered | 1,100 | 3.92 | 16 %, 34 % |
| texels untouched | 1,100 | 4.55 | 81 %, 98 % |
| neck and tail weighed eight times | 1,250 | 6.08 | 99 %, 100 % |
| and the neck held | 1,300 | 6.29 | 100 %, 100 % |
| **and nested** | **1,300** | **4.92** | **100 %, 100 %** |

By the same rule (measured, not kept): Therizinosaurus canon 1,300 faces and Scorpion 900, 94 to 100 % the same drawing in every zone; Anomalocaris at 1,100 keeps 88 % on the tail: take fewer.

## Which way

- **The look is good and the body heavy** (Baryonyx, Therizinosaurus): lighten it, minutes. `python3 tools/light/lean.py <animal> --faces 1300 --hold jaw,mouth,eyes,neck,nape --care head,jaw,mouth,eyes,claw,neck,nape,tail=8 --nest --out DIR`. The accepted files are not touched.
- **The look is old** (one texel a unit, bristles of boxes): draw it anew. Lightening alone saves as much but leaves the old look.
- **Many small loose plates** (the skeletons): `tools/jawbone/plates.py` lays those that lie nearly in one plane onto one painted plate, bone by bone; joints and clips stay. 2,559 to 1,057.
- **Neither now:** only pack the sheet, in the pack itself: `tools/light/repack.py`. Done for 45 animals, 53.1 to 36.4 MB; [performance](performance.md).

## A new body of single plates

Example to copy: [`solifuge.py`](../../../tools/remodel/mobs/solifuge.py). Export: `python3 tools/remodel/lean_export.py <mob> --out DIR`.

1. **Rings joined by plates** (`tube`): 8 sides for trunk, head and jaw, 4 for a limb. One painted face a side; nothing inside.
2. **Hair, bristles, teeth, claws and fringes are cut plates** (`sheet_`, `bristles`): one plate through the axis carries a whole row on both edges. 335 boxes with 2,010 faces became 84 plates with 84. A slanted line one texel thin falls apart into loose squares, because its texels only touch at the corners: make a bristle two texels or more along the limb, start it inside the limb with the colour of the limb, and use half as many. A level plate on a belly shows its edge to whoever stands beside it, as pale strokes: slant it. The material must be `entity_alphatest`, which draws both sides.
3. **The plate goes through the corners of the limb,** not through the middle of its sides: there the roots show as slits. Thick at the root, dark to pale, fewer and unbroken: thin ones become dotted lines.
4. **No plate may cross what names the animal.** Bristles of the feeler lay over the jaws like stitches; the renderer said whose they were. Measure the trait: jaws 18 % of the front view before, 24 % after.
5. **Only the joints that a clip or a script names are bones.** On a finished animal: `tools/light/bones.py`. Everything else is a turned box in its parent (`fold`): no corner moved by .001 units in any clip, and nothing in the pack names the 44 that went. Bones with a locator stay; those named by a script, a look-at or `part_visibility` go in `--keep`.
6. **Ramps stretch the colour:** compare the finished animal with today's coat part by part, not the hex values. The solifuge first came out 27 steps of 255 lighter than today's without anybody meaning it; now 5.
7. Look at it after every round, front, side, above and in the walk. A limb wider than the old one gets pierced by its neighbour's knee.

## What the tool does, and its limits

- **It weighs a face by what appears behind it,** not by whether it is seen. `unseen.py` found 1 to 3 % to cut; this way 40 % go for under 1 % of outline.
- **Hold the mouth and the eyes.** Without it a sliver of sky opened in the throat at 1,000 faces. Go down in steps and look at the open mouth each time.
- **`--density` is only for plain paint** (see above), never where there are holes: the edge is the outline. The tool gives the contrast back after shrinking, but not the drawing.
- A face seen from behind is a little more common (1.9 to about 2.5 % of the pixels). How the game lights it is not known: look for dark or pale patches the first time.

## Several forms of one being: one sheet, a body a form

Counted texel by texel on our animals and on nine invented forms (2027-01-01); **not seen on a phone.**
- **How** (`tools/light/one_sheet.py` does it for the coats of seven animals at every release: [packed tighter](performance.md#packed-tighter-on-its-way-out-2027-01-01)): cut every sheet into the pieces its faces show, keep each different piece once (all four channels equal) in one common sheet, and give each form a body file that only differs in `uv`. The render controller picks the body: `"arrays": {"geometries": {"Array.forms": [...]}}`, as the test bodies of the hall already do on a phone.
- **What it gives:** memory falls to about (shared + forms x changed) / forms. Nine forms that each change 15 % of the skin: 6.49 to 1.74 MB, file 3.27 to 1.04; 50 %: 3.78 and 2.56. Coats of five over a whole animal: 19 to 41 % of memory. Coats of three: 1 to 27 % beyond plain packing, and sometimes a bigger file.
- **Nothing more is drawn.** A body file a form is small in the zip (five of 84 KB: 66 KB).
- **One texel off makes the whole face another piece:** paint forms from the same base, without new noise where nothing should change. Do it when the forms are final.
- **See-through layers over a base save download, not memory:** a layer of full size weighs as much as a skin. Two sheets in one drawing is what the game does for horse and villager; a further render controller draws the whole body again (the warden: six times). A coarse layer (16 x 16 over 128 x 128, as the horse's empty one) is cheap: stains, dirt, glow.

## Tried, and not worth it

- **Shadow baked into the paint** by rays: 2 steps of 255, hardly seen, at any distance. Shade painted by hand on the part does more. Off by default in `lean_export.py`; the kept solifuge was made with `--shade .55`.
- **Coats by tint** in place of a sheet each: one multiplier a coat leaves the solifuge 12 to 17 steps of 255 off, because jaws and body change differently. Only for coats that differ by one hue. Which way of tinting the game honours is asked in the next picture of the performance hall: [five samples](performance.md).
- **Several animals in one sheet:** .38 MB against .39 when each is packed. Packing gives it all, sharing nothing.
- **Left and right with the same paint** saves 35 % on a body drawn so from the start, 9 to 12 % on a finished one.
- **Count a scene before making megafauna lighter:** in the museum five small animals made of many bristles (solifuge, whip spider, scorpion, trilobite, whip scorpion) are 41 % of all the faces.

- **After `tools/looks_to_zoo.py`, lighten again or put the other files back:** run alone, it undid the lightening of some 70 files (2026-12-31). Look at `git status` before you commit.

Related: [bodies](mob-bodies.md) · [performance](performance.md) · [coats and skin](coats-and-skin.md)
