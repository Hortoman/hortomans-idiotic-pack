# Inverse kinematics and skin of cut faces, for any mob

Say where a hand or a foot must be; the limb finds its way. The game cannot do this, so moves are worked out here and written as ordinary keys. Needs `numpy`, `scipy`, `pillow`. First user and example: [the living Humbaba](../humbaba/living/moves.py).

| File | What it gives |
|---|---|
| `ik.py` | `Skeleton`, `Pose` (`limb` two bones, `chain` three or more, `aim`, `blend` for a neck), `Hand` with `curl` and `grip` (closes until it touches), `Gait` (feet command, so they do not slide), `Steps` (the same, but each footfall is written down: for skips and changes of rhythm), `Strands` (what hangs) |
| `mesh.py` | `Body.loft`: closed limbs of flat faces that share corners and really taper, after Alfaromega's `facet`. Shadow baked in, buried faces left out, `last` for a coat of dirt over everything and `few` for a small palette ([why](../../.synaptic/knowledge/building/mob-grime.md)), a camera with ground and shadow |
| `brush.py` | paints that have **height**: old bone, slick hide, muscle, gold, teeth, torn skin, tentacle. Lit when baked, wet where they are wet ([order of paint](../../.synaptic/knowledge/building/paint-order.md)) |
| `clay.py` | sculpting a head in the round and photographing it onto few faces ([clay heads](../../.synaptic/knowledge/building/clay-heads.md)) |
| `bedrock.py` | `write`: geometry, texture, animations. `check`: reads the files back and measures how far each corner is from the drawing |

## A live page from the game files

`python3 tools/ik/live.py FOLDER [FOLDER ...] --title "Name" --out page.html`: any mob or boss, one folder a body (`*.geo.json`, `*.animation.json`, `*.png`). One file that opens on his phone: turn, zoom, slow, every move, body and coat on a button, a player for size (`--scale` as in the pack). It is **not a film**: it plays the files themselves. Publish it as his private page and update the same one.

- `--weigh`: only the numbers: faces, bones, sheet, loops that jump, what goes under the floor, bones a move names and the model lacks. `--boss` adds the moves every boss body needs. Faces hidden by a move still count as under the floor.
- `--still idle:0,bite:1.2 --yaw 35`: pictures of 1200 x 800. An addition: a boss that has its own page or stills keeps them.
- Tried on Nyarlathotep, the hydra, the Thylacoleo and the beetle (2026-12-31). It does not work out Molang (no file of ours has any in its keys), sounds, particles or the script. The game itself was never beside it.

## A mob in five steps

1. `S.add(bone, parent, from, to, front)` for each bone, at rest, front of the mob to -z.
2. `B.loft(bone, points, widths, paint)` for each piece. A limb closes like a ball at both ends (`dome`), so a joint can bend without a gap. Nothing winds across a joint: cut it there.
3. A `Gait`: for each foot its mark, when it lands (`phase`), how long it stays (`duty`). **A limp is a short stay.** Then the body: it leans to whoever carries weight (`load`), and the head follows late.
4. `limb` or `chain` to the foot; hands with `grip` or a named pose; last, `Strands.run`.
5. `write`, then `check`. Look at the slip and at `Pose.miss`: over 1 unit the limb is too short for what was asked; bring the body nearer.

## Weight

What counts is in [the budget](../../.synaptic/knowledge/building/performance.md#the-budget-of-one-animal): bones, material and sheets before faces. A phone showed no cost up to 2,550 faces; Humbaba has 4,639 in phase 1 (it was 7,747: fewer sides and rings, and `seen` in `mesh.py` finds the faces nobody ever sees), so he is beyond what was tried. **Never opened in the game or on a phone.** Fewer faces: fewer `sides`, fewer rings, `one` ring on hidden bowels. The files are checked only by our own reader.

## Flesh, skin and slime

`gore.py` holds ready paints for `Body.loft`: `parchment`, `jerky`, `resin`, `oldbone`, `hung` (dry); `nightcrawler`, `deepworm`, `gut`, `artery`, `veinblue`, `sinew`, `wetmeat` (wet). `python3 gore.py` draws one of each to `/tmp/gore.png` in five seconds: judge there, not on the boss. `GRIME[0]` is how much earth sticks to what is wet. Why it works: [flesh and slime](../../.synaptic/knowledge/building/flesh-and-slime.md).

Also here: `Pose.bow` (ik.py) is the arm without joints, one soft curve; `chain` leaves its slack in the last joint and the tip folds over. `Clay.dress(even=)` paints against the flat light of each plate, so a face of many plates reads as one skin.

`slim_keys.py FOLDER ...`: half the keys and fewer in finished animations, each bone by how much hangs on it; nothing moves more than some hundredths of a block.
