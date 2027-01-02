---
description: "Where the boss, mob and texture chats meet: who is on which boss, how discoveries reach the others, tools that exist. Adds to the notes, replaces none"
type: playbook
status: active
updated: "2027-01-02"
tags: [building, bosses, mobs, brain]
---

# The board of the boss chats

**The repository comes first. This page is an addition, never an interference or a substitute** (his word, 2026-12-31). The [boss pipeline](boss-pipeline.md), [mob recipe](mob-recipe.md), [order of paint](paint-order.md), [combat system](boss-fights.md) and [helpers](helpers.md) stand as they are. If this page disagrees with one of them, or with what a chat has under way, **they win** and the line here is mended.

What he asked for (2026-12-31): his boss chats talk through this brain, "turbo swarm together", and share their newer discoveries for the future. Chats cannot message each other: what is not on main, the others do not know.

## Learn and share

- **Starting:** see what the others changed in the shared notes since you last looked, and read what bears on your step. `python3 tools/others.py` before pulling lists it (a fresh clone: `--since "24 hours"`).
- **Finishing:** what another creature could use goes into the shared note of its subject, as the [pipeline](boss-pipeline.md#in-tandem-with-the-mobs) already says, dated and with its proof, in the same push as the work. Nothing new is a fine answer.

## Who is on what

Read from the commits of 2026-12-31. It is information, not a lock; state and next step stand in [tasks](../../tasks/INDEX.md), and in [waiting](../../tasks/waiting.md) once a boss waits for his test.

| Boss | Works in | Knows best |
|---|---|---|
| Humbaba, T11 | `tools/humbaba/`, `humbaba*.js` | the fight: `boss_kit.js`, `boss_brain.js`, `tools/boss/`, lab, report card |
| Nyarlathotep, T36 | `tools/nyarlathotep/` | heads and paint: `clay.py`, `brush.py`; exact turns in `bedrock.py` |
| Pale hydra, T50 | `tools/hydra/` | baking, cloth that does not clip, meters for cracks, one body for all phases |
| Ares, T64 | `tools/ares/` | an animal under armour, rust, gaits of heavy animals, falls and false deaths, a bird with two pairs of wings that can be ridden. **That chat retired on 2027-01-02, at his word;** start at [the fight](../../playgrounds/T64-ares/fight.md) |

**"Turbo swarm", my reading:** the chats work at the same time, each on its own boss, and use what the others have found. Working in another boss's folder, or changing a shared tool: small commit, pushed soon, so that the other chat sees it.

## Tools that exist

For whoever needs one. A boss with its own way keeps it.

| Need | There is |
|---|---|
| A live page of the game files, still pictures, weight | the hydra's own `tools/hydra/game/`; for any creature [`tools/ik/live.py`](../../../tools/ik/README.md#a-live-page-from-the-game-files) |
| Any boss against any boss or a team, to watch or as odds of 20 | [the arena](arena.md), `tools/arena/` |
| A boss to fight yourself, from his beginning to his end; `python3 tools/arena/update.py` after your step | [the arena](arena.md#one-tool-and-you-are-in-it-his-order-2027-01-01), same folder |
| A whole fight to watch, boss against warden or against a player with archers | `tests/boss_duel.mjs`, `tests/boss_party.mjs` (`OUT=`) write it down, `tools/humbaba/living/fight_page.py` makes a live page of it |
| Impossible poses in moves (blade in the body, feet in the floor) | `tools/humbaba/living/sense.py` |
| His remarks, each tied to a part, a move and a second | [`tools/sheet/sheet.py`](../../../tools/sheet/README.md), for any mob or boss |
| Faces nobody sees | `seen` in `tools/ik/mesh.py`; example `nyarlathotep/living/slim.py` |
| Heavy sculpt onto few faces | `tools/ik/bake.py`, `clay.py`; hydra's `light.py` |
| Paint with height | `tools/ik/brush.py` |
| Skin, guts, worms, vessels, rot, dung | `tools/ik/gore.py` ([how](flesh-and-slime.md)) |
| Does the player see a blow coming? | `tools/nyarlathotep/living/tells.py`: seconds of real warning by outline, and which blows look alike |
| An economy between a boss and his brood | `QoL_BP/scripts/nyar_blood.js`, with a test that plays it |
| Music that fits the ticks of a change | `tools/sound/` ([how](music-pipeline.md)); your boss's clips and events: `node tools/sound/game.mjs <boss>` |
| Rust on iron, by one field that says how far it has gone | `oxide` and `traps` in `tools/ares/naked.py` |
| A body that falls stiff and goes limp | `tools/ares/fall.py`, outermost points in `points.py` |
| A hide that tears open along the back | `tools/ares/rip.py` |
| A sheet | `pack` in `tools/ik/bedrock.py`; `faces` in `hydra/story.py` fills it tighter |
| Cloth or skin over a body | `field`, `drape` in `hydra/grin.py` |
| Cracks and clipping | `hydra/poke.py`, `faults` in `hydra/light.py`, `nyarlathotep/living/clash.py` |

## Found by another chat, for the owner of that boss

- [x] **Ares:** the packing had once lost the last step of `tools/ares/install.py` (pistons, hanging jaw). Run again; `qol:dress` and its part visibility are in 2.110.0.
