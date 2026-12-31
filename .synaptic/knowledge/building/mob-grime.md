---
description: "Dirt, blood and gore that do not look clean: how Half-Life got it, the recipe, the traps"
type: playbook
status: draft
updated: "2026-12-31"
tags: [building, mobs, looks]
---

# Dirt and gore that do not look clean

Read when a mob looks too tidy or too cute. Used first on Humbaba: `filth`, `fractal`, `overlay` in [flesh.py](../../../tools/humbaba/living/flesh.py), `few` in [mesh.py](../../../tools/ik/mesh.py). Researched 2026-12-30.

## What the sources say

- **Half-Life:** Karen Laur made nearly all its textures. She began painting by hand and went over to photographs of rusty industrial places round Seattle, "much much better" in her words ([Rock Paper Shotgun](https://wwwrockpapershotgos.pages.dev/posts/all-of-half-lifes-textures-were-created-by-a-single-person-new-making-of-documentary-explains), read on a copy). Mappers add: contrast raised, painted over ([TWHL](https://twhl.info/thread/view/20043)).
- Its engine allowed 256 colours a texture ([the303](https://www.the303.org/tutorials/gold_texture.htm)).
- **How dirt is added:** dark layers multiplied, grunge laid over as "overlay", several faint ones instead of one strong ([TWHL](https://twhl.info/thread/view/20794?page=1)).
- **Postal 2:** no account by its makers found. Players take its textures, the gore too, for reworked photographs, and notice an orange tint ([Steam](https://steamcommunity.com/app/223470/discussions/0/601890424901076669)). That is their guess.

## The recipe (mine, from the above; no photograph and none of their files are used)

1. A photograph is uneven at every size at once: noise of four sizes, laid on as overlay.
2. Dirt multiplied into the hollows first (the baked shadow says where), then in runs downwards.
3. Blood comes **from** somewhere: name the wounds, all red near them, only runs further off. Fresh red, a dry brown rim, black where it clots.
4. Small hard orange glints, not a soft shine.
5. At the end few colours: 160 for the whole body.

## Traps

- Blood everywhere hides teeth, tongue and shape. Teeth and bone get less than half (`soil`).
- Cutting colours by how common they are turns the small bright things (gold, eyes) into meat. Use `MAXCOVERAGE`, and leave the eyes out.
- Even swellings, clean pink and a bright round eye with a shine make it cute. Vary each swelling, mute the pink, dull the shine.

## Rot instead of health (his order, 2026-12-30: guts "sickly pale and yellow, like bile and rot have begun, and not so rosy pink")

- **Base:** dull waxy yellow, never bright. Too bright reads as gold or bone, too dark as wood: both happened.
- **Bile** pools in every hollow and runs down thin. **Rot** in grey-green patches with a brown ring in front. **Marbling:** the vessels gone dark.
- **Fine wrinkles round the tube** tell a gut from a bone, above all when the shape has few faces.
- Less blood on the guts than on the meat, or the yellow is lost.
- **Dung:** dark reddish brown, in clumps and runs. Mustard with bright specks reads as moss or gold. It needs clean gut and skin beside it: three colours (yellow, brown, red) must each keep their own place.

Related: [order of paint](paint-order.md), step by step · [flesh and slime](flesh-and-slime.md): what is wet or lets light through
