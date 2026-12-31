---
description: "Repaint one region of an animal and prove that the rest is untouched; and how one drawing gives many coats"
type: playbook
status: draft
updated: "2026-12-31"
tags: [building, mobs, looks]
---

# Colour by regions

**When:** the belly paler, another mane, a new coat; not a new body. The order of a whole paint: [here](paint-order.md).

| Word | Is |
|---|---|
| **Design** | where each colour lies and how it fades: the pattern |
| **Region** | one part of the animal with a ramp of its own: mane, back, belly, bare skin, throat |
| **Ramp** | 5 to 8 colours from dark to light. Light and relief choose the tone, the ramp says the colour |
| **Slot** | what a person chooses: one region or several that go together |
| **Palette** | one ramp for each slot |

**Horn, claws, teeth and eyes belong to no region.** A coat is a palette. Another pattern is another design, and other boxes are another [look](mob-looks.md).

## Repaint one region

| | Step | Tool | It worked when |
|---|---|---|---|
| 1 | **Name the region** in words, and the bones that carry it. Ask him if the edge is not clear | `python3 tools/ik/live.py FOLDER`, `tools/sheet` to point | one sentence: "the throat, bones `neck1` to `neck3`, not the lip" |
| 2 | **Find where the paint is made.** Never repaint a sheet by hand if a script writes it: the next run undoes it | below | you know the script and the name of the ramp |
| 3 | **Change that ramp, and no other.** The region shares its ramp with another part? Give it a name of its own first, with the same colours, and check that nothing changes | the script's own palette | |
| 4 | **Write the files again**, only this animal | its script; for those of `tools/looks_to_zoo.py`, with the name | no other animal in `git status` |
| 5 | **Prove the rest is untouched** | `uv run --with numpy --with pillow python tools/check/repainted.py NAME --only neck1,neck2` | it ends with "only there". Region inside one bone: `--out FILE`, and look |
| 6 | **Look:** same camera before and after, at 5 blocks, in the attack too | `live.py --still` | what names the animal still leads |
| 7 | `python3 QoL_BP/handoff_check.py`, then the [release](release-steps.md) | | |

Step 5 needs the sheet at the same size and the same boxes, so **repaint first and [pack the sheet](lean-bodies.md) after**; then `tools/light/same_paint.py HEAD~1` proves the packing.

**Where the paint is made**

| Animal | Its ramps |
|---|---|
| Pangolin, echidna, and the first drawings of the other megafauna | names in capitals in `tools/megafauna/source/<animal>_v*.py`; the coats, ramp by ramp, in `COATS` of `colours.py` beside them |
| River, mud and heron Baryonyx | `COATS` in `tools/baryonyx/source/baryonyx.py` |
| Bosses | their folder in `tools/` |
| Drawn with [remodel](../../../tools/remodel/README.md) | `LOOKS` of `tools/remodel/mobs/<mob>.py`: one set of ramps for each look |
| Older ones | a `QoL_BP/make_*.py`: search them for the name of the sheet |
| **Finished megafauna, Therizinosaurus, the other Baryonyx, small ones** | their drawing is not in this repository, only the finished files: **the sheet is the source.** Take the texels of the region's bones (`uv` in the model), give each the new ramp at the tone it had, in every coat, both in `tools/<animal>/` and in the pack. Not tried yet; step 5 is the guard |

## Many coats from one drawing

- **The one condition: every region is painted through a ramp of its own.** Then a coat costs a list of ramps.
- **One coat, one real animal,** colours and pattern together: bearded vulture, guineafowl, cassowary chick. Mixed freely, it turns into a parrot. Body in earths and greys, one strong colour at most; face and throat may have a pair.
- **Shade by turning the pattern round the body** (place along it, angle from the back), or steps cut stripes into a chessboard. Measure across in length, not in degrees, or dots become dashes on a thin neck.
- A back with a new colour keeps its lights low, or a black back shows every lit hair.
- **To find the regions of a finished animal:** paint it again with ramps of pure red, green and blue, three regions at a time. What comes back says how much of each lies on each point. New ramps at the tone read from the old ones then came within 1 to 2.6 of 255 of the animal really painted. Done once, on the Therizinosaurus, outside this repository. **For an animal painted by hand: not tried.**
- **In the game each coat is a whole sheet in memory,** made cheaply or not: 2.5 MB for that animal ([budget](performance.md#the-budget-of-one-animal)). Dyeing one sheet inside the game would save it, and is not proved: [open questions](open-research.md).

**An idea, not ordered:** the bare skin of a wild turkey changes with its mood. A throat with a region of its own could go red when the animal warns.
