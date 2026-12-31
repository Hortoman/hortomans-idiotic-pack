---
description: "T59.3, the hydra's blows that run into each other: finished on the branch nyarlathotep-iterating, held back from main while the brain is audited"
type: playbook
status: active
updated: "2026-12-31"
tags: [bosses, hydra]
---

# T59.3, held back

**His word (2026-12-31, 21:44):** "Do not push to live yet because we are auditing the brain and we don't want conflicts." So: only on the branch `nyarlathotep-iterating`; main, the version number, FEATURES, CHANGELOG and the public arena page are untouched. No other note was changed, on purpose.

## What is finished

- 44 new clips: a blow that begins where the last one ended (`hammer_from_reap_r`). Drawn by `FLOWS` and `flowing` in `tools/hydra/attacks.py`, then `rig.py` (if `/tmp/hydra_rig.pkl` is gone) and `install.py`.
- `flow` in `hydra.js`: after a hit nearly always, after a miss sometimes, never after a great blow that missed (that is the player's turn). At most 2, 2, 3, 3 in a row for bodies 1 to 4, one more after a hit.
- What runs into what: sweep back into sweep, hammer, mouth or scissors; hammer into snap or mouth; scissors into hammers or herding; hand, hand, teeth; peck into snap, mouth or sweep.
- `harm` 2.3 to 2.5, `beasts` 2.15 to 2, chewing in body 4 5 to 3.6 a bite.
- Made-up fights: with a good player 1.5, with an average one 2.2 joined blows a minute. Odds alone in the best netherite: good 12, average 5 of 24; two good 18, four good 20.
- `hydra_test.mjs` (joins within 4 blocks, 9 for one after `pecks`; each warns more than half a second), `boss_chain_test.mjs`. Never seen in the game.

## When he gives the word

1. Fetch and merge main. 2. Version 2.107.0, changelog, FEATURES (hydra: blows run into each other; damage), T59.3 ticked in `tasks.md`, the odds in the arena note, a game test, this file folded into `tasks.md`. 3. Release, then the arena page (`tools/arena/build.py`).
