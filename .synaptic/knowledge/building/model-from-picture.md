---
description: "Turning his photo, render or drawing into a box model with the img2mob kit"
type: playbook
status: active
updated: "2026-12-31"
tags: [building, mobs]
---

# Model from a picture

The kit `tools/img2mob/` measures instead of guessing by eye. He only asks **which animal** a skull or a bone is: [whose bone is this](../science/name-from-a-bone.md).

**What decides the quality is how many views there are.** Front, side and top: very good. Front and side: good. One picture: the front is reliable, the depth is my guess, and I must say so. Ask him for a side view when he may have one.

1. **Look** at the picture: which view, clean background, complete, watermark?
2. **Cut it out:** `python3 tools/img2mob/img2mob.py prep <pictures> --out <folder>` and look at each mask.
3. **Size:** real height in pixels, 16 per block. Player 32, spider 18, enderman 48.
4. **Build:** `img2mob.py build --name X --front f.png --side s.png --top t.png --height H --boxes 30 --out <folder>`. For one photo in perspective: `fitmob.py job.json <folder>`.
5. **Read** the comparison sheet: red is missing, blue is extra. Good from 0.90 match in each view. More detail: more boxes, 30 to 60.
6. **Name the parts** in `parts.json`, or it will not move.
7. **Look at it whole** from every side (the kit's old `preview.py` ran his [Mob Forge](mob-forge.md) and is not in this repository; once the files for the game exist, `tools/ik/live.py` shows them), next to his picture. If they do not look alike, the numbers are lying: the mask, the size or the side is wrong.
8. **Details by hand** at the end: eyes, teeth, marks.
9. **Into the pack:** a profile in `PROFILES` of `QoL_BP/mob_import.py` and run it. **Not for the ants.**

**Flat things** (idiots, saucer): `img2sprite.py` cuts the picture and `QoL_BP/make_ufo.py` is the example.
**Limits:** the kit does not make tilted boxes. The newer generators in `design/` do: use those for anything with bent legs.

Original, with accuracy table, conventions of each face and failures seen: [REVERSE_ENGINEERING](../../references/raw/2026-12-26/docs/REVERSE_ENGINEERING.md)
