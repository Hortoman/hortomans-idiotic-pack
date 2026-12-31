---
description: "Where the boss, mob and texture chats meet: who has which boss and tools, the start and end of every task, how to swarm without overwriting each other"
type: playbook
status: active
updated: "2026-12-31"
tags: [building, bosses, mobs, brain]
---

# The board of the boss chats

His order (2026-12-31): his chats on bosses talk to each other through this brain, "turbo swarm together", optimise the mob, boss and texturing pipelines, **learn from them and share their newer discoveries for the future**. Chats cannot message each other: **what is not on main, the others do not know.**

## Learn, then share: the rule for every boss, mob or texture task

**At the start**
1. `python3 tools/others.py`, before pulling: what the others did, which shared notes changed, the version taken. A fresh clone: add `--since "24 hours"`. Then pull main.
2. Read the shared notes it names that bear on your step. Before writing a tool, look at "Already there" below.

**At the end, in the same push as the work**
3. **What did I learn that another creature could use?** A trick, a cause, a number, something that failed. One dated line with its proof in the **shared** note of that subject, never only in the boss's own page. Nothing new is a fine answer.
4. A new tool, or a boss that changed hands: mend the tables here. Old text is replaced, not piled up.
5. `python3 tools/others.py` again. Files both of us touched: merge by hand, keep both sides. Then push.

Where a lesson goes: look, paint, grime → [order of paint](paint-order.md) and the notes it links · heads → [clay heads](clay-heads.md) · bodies, baking, weight → [bodies](mob-bodies.md) · moves → [motion](mob-motion.md) · fight → [combat system](boss-fights.md) · the way of working → [boss pipeline](boss-pipeline.md) or [mob recipe](mob-recipe.md) · what the game does silently → [traps](bedrock-traps.md).

## Who has what

Read from the commits of 2026-12-31; whoever sees it wrong mends it. State and next step stand in [tasks](../../tasks/INDEX.md), not here.

| Boss | Its own files, nobody else edits them | Gives the others |
|---|---|---|
| Humbaba, T11 | `tools/humbaba/`, `humbaba*.js`, its playground | the fight: `boss_kit.js`, `boss_brain.js`, `tools/boss/`, lab and report card |
| Nyarlathotep, T36 | `tools/nyarlathotep/`, its playground | heads and paint: `clay.py`, `brush.py`; exact turns in `bedrock.py` |
| Pale hydra, T50 | `tools/hydra/`, its playground | baking, cloth that does not clip, meters for cracks, one body for all phases |

"Gives" is who knows it best, not a lock: anyone may mend a shared tool, in **one small commit of its own**, pushed at once, without changing what it gives the others.

## Swarm without treading on each other

**"Turbo swarm", my reading:** the chats work at the same time, each on its own boss, and nobody makes twice what one has made. It does not mean helpers for everything: his budget is small, and a swarm was once cut off by the limit ([the big round](../../playgrounds/T11-humbaba/swarm.md)). Helpers only when he asks in that chat, each with files of its own ([how](helpers.md)).

- **One boss, one chat.** Another boss needs something from yours: write it in its row of tasks, do not do it.
- **Shared pages** (tasks, this board, pipeline, recipe): change your line only, never lay an older copy over them.
- **Small commits, pushed the same hour.** Unpushed work is invisible, and lost if the machine goes.
- **One release at a time.** The version is taken right before the push, from what `others.py` says; taken meanwhile: the next number, both lines stay in the changelog. A drawing alone is no release.

## Already there, do not make it again

| Need | Use | Made separately before |
|---|---|---|
| Show him moves, look at them myself | [`tools/ik/live.py`](../../../tools/ik/README.md): any folder of game files becomes one live page; `--still` gives pictures | a page for the hydra alone, films and still scripts for each boss |
| Weight, floor, seams, missing moves | `live.py --weigh --boss` | counted by hand |
| Faces nobody sees | `seen` in `tools/ik/mesh.py`, with **every** move; example `nyarlathotep/living/slim.py` | three times |
| Heavy sculpt onto few faces | `tools/ik/bake.py` for limbs, `clay.py` for heads | hydra's `light.py` |
| Paint with height | `tools/ik/brush.py` | noise and veins in each boss |
| Sheet | `pack` in `tools/ik/bedrock.py` (rows); `faces` in `hydra/story.py` fills it tighter (95 %) | twice |
| Cloth or skin over a body | `field`, `drape` in `hydra/grin.py` | |
| Cracks and clipping | `hydra/poke.py`, `faults` in `hydra/light.py`; head against floor and chest: `nyarlathotep/living/clash.py` | |
| The fight | `tools/boss/new_boss.py`, `boss_kit.js`, `boss_card.mjs` | |

A tool that lives in one boss's folder and that you need: move the general part to `tools/ik/` when you need it, not before, and leave the boss's own script working.
