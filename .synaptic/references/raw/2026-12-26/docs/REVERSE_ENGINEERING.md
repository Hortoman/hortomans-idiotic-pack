# Reverse engineering a mob model from pictures (how I do it, and how any other Claude instance must do it)

Written by Claude (2026-12-21). The owner asked me to "get very good at reverse engineering models from drawings or photos and/or make a tool that very reliably does it".
The first two models I made by eye were "not too good looking" (his words, fair). Eyeballing proportions does not scale, so this is the replacement: **a measured loop with numbers
that say when a model is good enough**, and a kit that does the heavy lifting. Kit: `tools/img2mob/` in the add-on repo. Everything below is tested headless only; nothing here was ever looked at in the real game.

## 1. What the kit does (and how well, measured)
Pictures -> cut-out silhouettes -> a 3D "visual hull" (the voxels that lie inside every silhouette) -> a small set of boxes (the budget = how many sub-boxes) -> silhouette-IoU refinement
-> colours projected onto the boxes WITH occlusion (a box hidden behind another does not steal its colour) -> Bedrock box-UV texture sheet -> a `mobspec1` file Mob Forge opens and `mob_import.py` imports.
Every build prints a verdict and writes a comparison sheet (reference | red = missing, blue = extra | model, for every view).

`python3 tools/img2mob/img2mob.py selftest` rebuilds the add-on's own models from pictures of themselves (the truth is known, so the accuracy is a real number). Last run:

| views given | silhouette IoU | 3D volume IoU vs truth | notes |
|---|---|---|---|
| front + side + top | 0.96 - 1.00 | 0.77 - 0.90 (mean 0.83) | the loss is the 1 px grid (the truth has 0.5 px plates and 2.5 px boxes) |
| front + side | 0.96 - 1.00 | 0.62 - 0.86 | a front and a side silhouette cannot tell a diagonal from a cross: legs at different depths get filled in |
| front only (extruded) | front 0.95 - 1.00 | 0.14 - 0.52 | depth is a GUESS (`--depth`, `--profile`): fine for a flat-ish thing, wrong for anything with real depth |

Takeaway I must not forget: **the number of good views decides the accuracy, not the cleverness.** Ask for a top view or a side view before polishing a front-only model.

## 2. Conventions (the part that goes silently wrong)
Bedrock model space: y up, **the front of a mob is -z**, the mob's right is **+x**, feet at y = 0, 16 px = 1 block.
* front picture (mob faces the camera): image LEFT = +x. side picture: tell the tool which way the mob faces (`--side-facing left|right`; a mob facing image-right has its front, -z, on the right).
  top picture: front at the TOP of the image (`--top-facing down` if it is at the bottom).
* Box UV: top (u+d,v), bottom (u+d+w,v), east/+x (u,v+d), north/-z (u+d,v+d), west/-x (u+d+w,v+d), south/+z (u+2d+w,v+d). `tools/img2mob/test_kit.py` pins these with a one-box test and a lopsided-model round trip.
* The bottom face's orientation is an assumption (it is almost never seen); bone rest rotations are ignored by the kit's renderer (the sign of Bedrock rotation is still UNVERIFIED in game, the kit builds models without rotations, staircases instead of slanted limbs).

## 3. The procedure (do these in order, do not skip the numbers)
1. **Inventory the pictures.** Write down for each: orthographic (flat, no perspective) or not; which view; background plain or not; is the mob complete in frame; does it have a watermark / caption.
   Ideal: three flat views (front, side, top) of the same pose on a plain background. Perspective photos and 3/4 drawings are allowed but only as colour/proportion references, see 5.
2. **Cut-out check.** `python3 tools/img2mob/img2mob.py prep pic1.png pic2.png --out /tmp/prep` and LOOK at every `*.mask.png` (magenta = background). Fix problems before building:
   dark subject on dark background -> `--seg-tol auto` or lower; light caption/watermark strips -> already dropped when they touch the picture edge (`--keep-border` to disable); still wrong ->
   `--seg-mode grabcut`, or draw the mask by hand (`--mask hand.png`, white = mob; a ten-line PIL polygon from measured points is enough).
3. **Scale.** Decide the real height of the mob in model px (`--height`). Anchors: player 32 px (2 blocks), zombie 32, spider 18, enderman 48, iron golem 50, ghast 64+, owner-specified sizes in his words ("5 blocks" = 80 px).
   The side picture is scaled by the same height; a top picture is stretched to the grid and a warning appears if the three pictures disagree.
4. **Build.** `python3 tools/img2mob/img2mob.py build --name X --front f.png --side s.png --top t.png --height H --boxes 30 --out /tmp/X` (add `--symmetric or|and` for symmetric mobs: the budget is then split between the halves;
   `or` keeps one-sided details such as a gun, `and` removes them).
5. **Read the sheet** (`X.compare.png`) and `X.report.json`. Gates: every silhouette IoU >= 0.90, uncovered hull <= 4 %, no warnings. Red = the model misses a piece the picture has, blue = the model has too much.
   Below the gate: raise `--boxes` (that IS the "more sub-boxes" dial: 12 blocky, 30 - 60 detailed), re-check the mask, then look for the hull limit (legs filled in = ask for a top view).
6. **Name the parts.** `X.boxes.png` shows every box with its index. Write `parts.json` (format in `spec.py`: regions or box lists -> bone name, pivot, walk / attack animation from Mob Forge's list) and build again.
   Without it everything is one `body` bone and the mob does not animate.
7. **Look at it in the REAL Mob Forge** (`preview.py` = headless Chromium on the repo's `index.html`, 3 angles) and put the reference next to it. If it does not look like the picture, the numbers lied (mask, scale or facing wrong): fix the cause, do not hand-wave.
8. **Texture polish by hand** only after the geometry passes (eyes, teeth, logos: paint into the texture with PIL like `make_mobs.py` does; the kit's colours are projected, so fine details below 1 px are lost).
9. **Import and publish.** Add a profile to `PROFILES` in `QoL_BP/mob_import.py` (kind, stats, `ground` / `center` / `always_animate`), run it, `python3 QoL_BP/publish_models.py <Mob-forge-1.x clone>`, commit that repo, update `FEATURES.md` (picture) and `TODO.md`.
10. **Say plainly what was tested** (rule 4): the kit is tested headless; no model has been seen in the game.

## 4. When there are no flat views (one drawing, one photo)
I look at it and measure instead of guessing: crop to the silhouette, overlay a 16 or 32 step grid (any picture library), read widths per row, and **draw the front and side silhouettes myself as masks** (polygons from the measured points),
then feed those masks to `build --mask`. The kit then does the box fitting, the budget and the texture. A single photo gives one view's colours only; the rest follows the "unknown faces" rules in `texture.py`
(-x copies +x, tops copy the front colour, the rest is the box mean). If the subject is lit from one side, mirror the lit half (hand mask + `--symmetric or`) and say so.
Always tell the owner which parts are a guess (depth of anything not visible from the side he showed).

## 4b. ONE perspective picture (v2, `tools/img2mob/fitmob.py`) - the owner's "crack it" tool, with honest limits
Written 2026-12-22. For a single photo or render (the rock troll, the frilled lizard, the aliens) the silhouette hull of section 1 does not apply (there is no side view). v2 is analysis-by-synthesis:
1. **Cut out** the mob with `segment_scribble` (GrabCut + a few fg/bg strokes I place after looking at the picture; the "sharpness" automatic method FAILED on the lizard because its background is sharp pixel art).
2. **Sketch** the mob as boxes (`parts` in the job file, with bones, mirror twins, and `lock_axes`). The sketch is my reading of the picture: this is where the 3D comes from.
3. **Fit**: a real perspective camera (`persp.py`, exact ray caster) and a coordinate-descent loop (`fit.py`) move/grow each box until the rendered silhouette matches the cut-out (loss = 1-IoU + chamfer + edges).
4. **Texture**: projective texturing from the picture with a depth test (`ptex.py`); texels the picture cannot see are copied from the mirror twin, then neighbours, then the box mean.
5. **Check** the written `overlay_*.png` (picture | render | outline) and the 4-view render in Mob Forge's own preview. Never trust the IoU alone.
Command: `python3 tools/img2mob/fitmob.py job.json OUTDIR` (job format in the file header).

What I measured (synthetic pictures of the add-on's own models with noisy sketches, so the truth is known):
* source-view silhouette IoU 0.93 - 0.97 (the troll: 0.91 full resolution, colour error 11/255). That part is reliable.
* real 3D shape from ONE view: 0.58 - 0.71 volume IoU depending on how bad the sketch is. **A single picture cannot give depth. Depth comes from my sketch and from symmetry, not from the picture.** Coordinate descent on a silhouette is blind along the view axis: without `lock_axes: "z"` boxes silently grew to 17 px deep (the troll's arms did exactly that, found by looking at the side view).
* front + side pictures: 0.73 volume IoU, 0.83 on a third unseen view. **Two views remain the only reliable route to real 3D. Ask the owner for a side view when he has one.**
* texture: 20-25% of texels are seen directly; the rest is inferred. The troll's back and sides are the same stone colour by symmetry, not by observation.
* NOT possible yet: rotated boxes (lizard crest, curved tail, slats), because the rotation sign in Bedrock bones is unverified. The frilled lizard is therefore NOT buildable with this tool and I did not wire it in.
* The troll in the pack was built this way (job: front view, pitch 4, fov 25, six boxes, thumbs, feet) and checked from 4 sides in the Mob Forge preview. Proportions in game are untested.

## 4c. Flat sprite mobs: picture -> entity -> behaviour (2.8.0)
For things that are MEANT to be flat (the idiots, the painting, the war-of-the-worlds saucer) there is no 3D to recover: `tools/img2mob/img2sprite.py picture.png qol_x.png` removes the background (it also removes a checkerboard that is baked into the pixels, as on clip-art sites) and crops; a generator like `QoL_BP/make_ufo.py` then writes the plane geometry, the client entity and the behaviour entity from the texture's size; a script (`ufo.js`, `idiots.js`) turns it to face the player and gives it its behaviour. New flat mob = copy `make_ufo.py`, change names and numbers.
Tilted limbs for 3D mobs: the format has bone rotations and Mob Forge exports them, but the SIGN convention in the game is unverified (test mobs "Ant probe A" and "B" in the Beta menu exist for exactly that). Until the owner says which probe matches Mob Forge, the fitting tool does not emit rotations.

## 5. Failure modes I have already hit (symptoms -> cause)
* green or magenta fringes on the model -> the background colour bled into the edge pixels. Fixed (colours are averaged from the eroded foreground only, thin parts copy the nearest clean colour); if it returns, the mask is wrong.
* a white bar or text becomes part of the mob -> caption touching the picture edge. Dropped automatically; check `prep`.
* the model is mirrored -> wrong `--side-facing`; the front picture of a mob that is not centred is still centred on its bounding box (asymmetric mobs are shifted by half the asymmetry; the owner's gun alien is the example).
* IoU 0.68 on a symmetric build -> the reference is lopsided; the report judges symmetric builds against the symmetrised silhouette.
* "needs a texture bigger than 512" -> too many tiny boxes: lower `--boxes` or raise `--min-vol`.

## 6. Not built (ideas, in order of value)
0.5 px grid (the biggest accuracy win for the 3D number); automatic part detection (legs / head by shape); several photos of one object at odd angles (real photogrammetry); rotated boxes (after the rotation sign is verified in game); an alpha-aware "cutout" material for wings.
