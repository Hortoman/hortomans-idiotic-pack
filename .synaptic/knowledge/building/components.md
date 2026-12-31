---
description: "Library of components for a new animal: which file and call gives an eye, a tusk, a paw, a trunk or a walk, what it costs, which class may use it, and the recipe for a family from nothing"
type: playbook
status: draft
updated: "2026-12-31"
tags: [building, mobs, looks, animation, performance]
---

# Components

**Take a piece before drawing one.** Files in [`tools/remodel/pieces/`](../../../tools/remodel/pieces/README.md), all without measures of any animal. Boxes counted by calling each piece with middle numbers. **Proved on drawings and on the files read back, not in the game.**

![All the pieces](../../../tools/remodel/pieces/pictures/components.webp)

| Component | File and call | Boxes · bones | Texels a unit | Class from | Needs | What went wrong before |
|---|---|---|---|---|---|---|
| **Living eye** | `live_eye.add` | 24 · 20 the pair | 5 to 6 | mount | a socket of skin round it, a clip `life` that moves it | a plate too large shows as a red crescent; a third lid on all of them is a habit, not a wonder |
| Painted eye | `flesh.eyeball`, `flesh.ball` | 0: paint on a face | 3 to 4 | filler | a dark rim, one light | the same tone as the skin: it sleeps |
| **Whiskers** | `live_eye.whiskers` | 4 · 6 a side | 7 | mount | faces with holes: count them | loose strips that stand off the lip |
| **Fang, tusk** | `mouth.fang` | 4 · 4 (short: 2) | 5 to 7 | any | dark gum behind | square ends; red tips look like matches |
| **Shearing tooth** | `mouth.blade` | 3 · 3 | 6 | mount | a hollow edge | a straight edge reads as a ruler |
| **A bite** | `mouth.bite("shear", picture)`, `mouth.closing` | 0 | | any that bites | where the hinge is | jaws that close through the food |
| **Claw** | `paws.claw`, `parts=2` when long | 2 · 2, long 4 · 4 | 3 to 5 | any | plates .3 thick or more | solid bars: piano keys |
| **Hand and foot** | `paws.toe`, `spread`, `arch`, `muscle` | paint on one box | 2 to 3 | any | a tendon box with a hollow before the shin | a flat slab under a thin shin floats |
| **Trunk** | `trunk.ring8` + `loft` + `lid` + `core` | 8 a length, 1 bone each | 1.25 to 2 | helper | 4 to 7 rings with like slopes | gaps where two rings lean differently |
| **Haunch, shoulder** | `trunk.haunch` | 4 | 1.5 to 2 | helper | its upper edge inside the flank | a board stuck on the side |
| **Hair** | `flesh.pelt`, `nap`, `fleece`; `trunk.lock` for a mane | 0; a lock 2 | 1.5 to 2 | any | the direction it lies in | strips on end; hair that hides the shape |
| **Bare skin** | `flesh.leather`, `crease`, `fold`; scales `hair.pebbles` | 0 | 2 | any | light by areas (`flesh.light`) | the same grain all over: carpet |
| **Head with its own beat** | `cadence.look`, `spring` | 0 | | mount | neck and head as two bones | a neck that leads the eye |
| **Gaits and postures** | `quad.py`: `run`, `move`, `standing`, `set_off`, `halt` | 0 · 20 to 70 moved | | any on four legs | a `Rig`: which bones are thigh, shin, foot | knees that flip; feet that slide |
| **States without jumps** | `quad_controller.py` | 0 | | any with a way of lying | one row in its `TABLE` | a blend between standing and lying |
| **Proof of a clip** | `quad_check.py` | | | all | the same `Rig` | trusting the mean and not the worst picture |
| **Wounds** | no call yet: draw each as a bone of its own over whole skin (Whollydooleya; `WOUNDS` in [`join.py`](../../../tools/megafauna/join.py)) | 1 to 3 each | as the skin | helper | hidden by default | painted into the coat, they cannot be told apart nor heal |
| **Far body** | [`tools/light/far.py`](../../../tools/light/far.py) | 330 to 180, 95 to 60 | same sheet | herds only: [too small a gain to see on a phone](performance.md#the-budget-of-one-animal) | names of what to keep | a feeler or sting that floats: its holder was dropped |

A filler gets paint and boxes; a helper adds one real part; mount and star may have all of it; an icon gets a piece nobody else has. Classes: [here](mob-ranks.md).

## A new family from nothing

One pilot first, whole, then the others by the same table.

| | Step | Done when | [Budget](performance.md#the-budget-of-one-animal) for one animal |
|---|---|---|---|
| 1 | **Facts and trait.** One thing nobody forgets, something real behind it | one sentence, two sources | |
| 2 | **Black shape** at 5 blocks beside the others of the family | named without colour | |
| 3 | **Bones.** Thigh, shin, foot, root, chest, loins, neck, head, tail. They never move again | `quad.Rig` takes them | 70 bones |
| 4 | **Walk and rest with plain boxes:** copy [`quad_blocks.py`](../../../tools/remodel/pieces/quad_blocks.py) | `quad_check` passes | 70 moved, 1,000 keys a clip |
| 5 | **Body:** trunk, haunches, hands | no holes on magenta, from below too | boxes as the shape needs |
| 6 | **Head:** real skull first, then eye and mouth | front, side, three quarters | 3 texels a unit, 5 in the eye |
| 7 | **Paint:** light by areas, creases; the trait still leads | old against new at 5 blocks | no hole where a painted edge will do: then the plain material |
| 8 | **Export, today,** and read it back | same picture from the files | 2.5 MB with all coats and forms |
| 9 | **Moves:** life, stops, lying down and up, its own two or three | films looked at, arrows pass | no search for a stroller |
| 10 | **Fold and lighten:** `tools/light/bones.py`, `tools/light/plain.py`, bandwidth component | both tools say that nothing one sees has changed | bones nobody moves: 0 |
| 11 | **Seen on a phone,** and one lesson written here | his word | |

Steps 3 and 4 come before the body on purpose: seven bodies were finished here first, and their legs had to be learnt afterwards. Never open two new bodies while one waits at step 9.
