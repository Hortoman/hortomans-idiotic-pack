---
description: "Which tool for which job: what each reads and gives, which one leads where two overlap, what is tied to one animal or one place, and what I would propose to tidy"
type: technique
status: active
updated: "2026-12-31"
tags: [building, tools]
---

# Tools by job

One row, one tool to start with. **Everything here reads the files of the pack; nothing sees the game.** Most need `numpy` and `pillow`: with `uv`, `uv run --with numpy --with pillow python TOOL`; without it, `pip install` first. Those with a README are linked, the others say at their head what they do:

```sh
head -5 tools/<name>.py                          # what a tool does and how it is called
grep -m1 '^//' QoL_BP/tests/*_test.mjs           # what each test asks, one line a file
```

| Job | Start with | Gives |
|---|---|---|
| **Look at an animal** as the game would move it | [`tools/ik/live.py`](../../../tools/ik/README.md#a-live-page-from-the-game-files) | one page: turn, zoom, slow down, coats; `--weigh` the numbers, `--still` a picture |
| **Hear what he thinks** of it, to the part and the second | [`tools/sheet`](../../../tools/sheet/README.md) | one page he touches and writes on; his notes come back as text ([how a round goes](mob-sheet.md)) |
| **Is it well made** | [`tools/check`](../../../tools/check/README.md) | names, clips, view boxes, memory, what a repaint touched, the official server |
| **A new body for an old mob,** or a new one of boxes | [`tools/remodel`](../../../tools/remodel/README.md) with its [ready pieces](../../../tools/remodel/pieces/README.md) | model and sheet from one file of code |
| **Limbs that find their target,** bodies of cut faces, heads in clay | [`tools/ik`](../../../tools/ik/README.md) | the same, for bosses |
| **A boss from nothing** | `tools/boss/new_boss.py`, `pack_boss.py` ([pipeline](boss-pipeline.md)) | its folder, then its files in the pack |
| **A model from a picture** | [`tools/img2mob`](../../../tools/img2mob/README.md) | a `mobspec1` file with a measured error |
| **Try an animal on few boxes, paint first** | [`tools/remodel/flat_first.py`](../../../tools/remodel/flat_first.py) | a flat and a fattened body, measured beside today's: [flat first](flat-first.md) |
| **Lighter,** nothing seen | `tools/light` ([the order](lean-bodies.md#the-order-for-an-animal-of-the-pack)) | bones, material, sheet, faces, each with its proof |
| **A dance** | [`tools/dance`](../../../tools/dance/README.md) | the clip for that body |
| **Where poop, water or lava sticks** | `tools/coat/make_points.py` | five places on each body. Not about fur, whatever the name says |
| **Is a fight fair** | `tools/arena` ([how](arena.md)) | any against any, and the odds |
| **Its sound** | [`tools/sound`](../../../tools/sound/README.md) | music, air, blows, voices. Which tool for which sound, others' tools too: [tools tried](music-pipeline.md#tools-we-have-tried-and-where-each-fits) |
| **A picture** for the book, for `FEATURES.md`, of a place | `render_mob_portraits.py`, `feature_pictures.py`, the `*_view.py` ([places](generation-handoff.md)) | pictures from the files of today |
| **What a phone really does** | `tools/phone_ruler.py`, the hall of the zoo ([performance](performance.md)) | frames, time, memory |
| **Which animal is next** | `tools/roster.py` | [the table](mob-status.md) |
| **Does the game know this block** | `tools/check_blocks.py` | names and states it does not know |
| **A new version** | [release steps](release-steps.md): text in `tools/NEXT.md` (a big one: [how it is told](release-text.md)), then `tools/raise_version.py`; `tools/release.py` is run by GitHub | the number everywhere, the changelog, the text of the release page, the `.mcaddon` |
| **The weight of the package** | `tools/light/squeeze.py` (pictures and clips written shorter, `--prove`) and `tools/light/one_sheet.py` (one sheet for all the coats of an animal, `--out DIR`); `tools/release.py` calls both on its copy | nothing in the repository: only the package. Why: [performance](performance.md) |

The generators in `QoL_BP` are not here: [what to run after what](release-steps.md#what-to-run-after-what).

## Where two do nearly the same

| Two | Which leads |
|---|---|
| `live.py` and `tools/sheet` | **`live.py` watches and weighs, the sheet comments.** Each reads the files with a reader of its own, on purpose: `tools/sheet/check.py` compares the two, corner by corner, and that is a proof neither could give alone. A fault in one is mended there, and the check run again |
| `tools/remodel/pieces` and `tools/ik` | boxes for animals, cut faces for bosses. Not mixed in one body |
| `mob_raster.py` and `live.py --still` | the raster for pictures made in bulk or standing among blocks; the page's picture for one look. **They add a move to the resting turn in two ways** ([traps](bedrock-traps.md)): if they disagree, believe the page |
| `quad.py` in the pieces and `megafauna/source/legs.py` | `quad.py` for new animals; the other made those seven and stays as their source |
| `lean.py` and `unseen.py` | `lean.py`; the other finds only 1 to 3 % |
| `tools/check/clip_lint.py` and `clips_test` | the test guards every release; the linter asks more, when you look for a fault |

## Tied to one animal or one place

- **One animal, kept as its source:** `tools/baryonyx`, `therizinosaurus`, `megafauna`, `small`, `chupacabra`, `humbaba`, `hydra`, `nyarlathotep`; `tools/light/solifuge_look.py`. To copy an idea from, not to run on another.
- **One place on the disk:** the scripts of `tools/arena` write to a fixed folder unless you name one: always give them `OUT`. Many of the bosses' scripts write to `/tmp`, which Windows does not have.
- **Locked** because they would bring old things back: 21 generators, [`guard.py`](../../../QoL_BP/guard.py).

## What I would tidy (proposals, his decision)

Nothing is taken away here, and nothing stops working if he says no.

1. `tools/arena`: a default folder from the system instead of a fixed one.
2. The folders of single animals under one roof, `tools/animals/`: some sixty files name them and would have to follow, so only when somebody is there anyway.
3. `coat` renamed to what it does.
4. A first line of purpose in the two tests that have none (`nest_test`, `tome_test`).

**A new tool** gets a row here, or a line in the README of its folder, in the same commit. One that nobody can find is written a second time.
