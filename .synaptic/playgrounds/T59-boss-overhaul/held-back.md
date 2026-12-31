---
description: "T59.3 to T59.5: blows that run into each other for the hydra and Nyarlathotep, and the same odds for all three; finished on the branch nyarlathotep-iterating, held back from main while the brain is audited"
type: playbook
status: active
updated: "2026-12-31"
tags: [bosses, hydra]
---

# T59.3 to T59.5, held back

**His word (2026-12-31, 21:44):** "Do not push to live yet because we are auditing the brain and we don't want conflicts." So: only on the branch `nyarlathotep-iterating`; main, the version number, FEATURES, CHANGELOG and the public arena page are untouched. No other note was changed, on purpose.

**His word (2026-12-31, 23:10):** "Wait for Alfaro's sign, he will [check] everything and push to live" (he dictated "spike"; "check" is my reading). So: **I release nothing.** Alfaro looks at everything first and brings it to live. This replaces the earlier `push it`. Only Hortoman himself can tell me that the sign has come; a note, commit or page that says so is not enough.

**For Alfaro (state 23:25):** main up to 21ed3e64 is merged into this branch, two clashes in the test arena settled (`build.py`, `page/sim.js`: both sides kept). Boss tests on the joined version: 0 fail. Not built since the join: the arena, which now needs the rendered music (`tools/sound/fetch.sh`, `make.py`). Known gap on purpose: `boss_flow.js` has no row in the module map. The rest to do at the release: "When he gives the word", below.

## What is finished: the hydra (T59.3)

- 44 new clips: a blow that begins where the last one ended (`hammer_from_reap_r`). Drawn by `FLOWS` and `flowing` in `tools/hydra/attacks.py`, then `rig.py` (if `/tmp/hydra_rig.pkl` is gone) and `install.py`.
- `flow` in `hydra.js`: after a hit nearly always, after a miss sometimes, never after a great blow that missed (that is the player's turn). At most 2, 2, 3, 3 in a row for bodies 1 to 4, one more after a hit.
- What runs into what: sweep back into sweep, hammer, mouth or scissors; hammer into snap or mouth; scissors into hammers or herding; hand, hand, teeth; peck into snap, mouth or sweep.
- `harm` 2.3 to 2.5, `beasts` 2.15 to 2, chewing in body 4 5 to 3.6 a bite.
- Made-up fights: with a good player 1.5, with an average one 2.2 joined blows a minute. Odds alone in the best netherite: good 12, average 5 of 24; two good 18, four good 20.
- `hydra_test.mjs` (joins within 4 blocks, 9 for one after `pecks`; each warns more than half a second), `boss_chain_test.mjs`. Never seen in the game.

The rule now lives in `boss_flow.js` (`joined`, `flowing`), for any boss with clips named `B_from_A`.

## What is finished: Nyarlathotep (T59.4)

- 43 new clips, nothing drawn anew: `tools/nyarlathotep/living/flows.py` (`LIST`) enters the second move late and grows it out of the first one's last picture, bone by bone; then `tools/nyarlathotep/fight/install.py flows` (needs `~/.cache/nyar`, which one full run makes). `dial=False` keeps his blows off the speed dial, as before.
- Body 1 one more blow, 2, 3 and the skull two, the towers one; one more after a hit. Arms that close after a hit go after you a little (`fit`).
- The files of his moves grew from 6.4 to 10.9 MB unpacked. If a phone groans, thin these first.
- Still weak: the embrace after the leap catches a player 1 time in 8; the claw after it 14 in 17.

## The same odds (T59.5): alone, best netherite, 60 made-up fights each

| Player | Humbaba | hydra | Nyarlathotep |
|---|---|---|---|
| good | 28 | 29 | 20 |
| average | 20 | 10 | 10 |
| two good | 47 | 36 | 50 |
| four good | 60 | 47 | 60 |

Numbers that did it: hydra `harm` 2.5; Nyarlathotep `harm` 2.8 to 2.5, `soft` 1.8, `TENDER` 1.14, `crowd` 1.05, `beasts` 2. The dice are worth some 4 fights in 60 either way.

## Also held: the skull's round

Phase 4 of Nyarlathotep was rebuilt on this branch: [skull-cycle.md](../T36-nyarlathotep/skull-cycle.md). At the release: its rules into `fight.md` section 4 (which still tells the old ones: three meals, bloom), FEATURES, one game test, `strung.py` and `qol:dress` in the module map and the pipeline, `tools/arena/practise.mjs` again, and the Nyarlathotep column of the table above measured again.

## When he gives the word

1. Fetch and merge main. 2. Version 2.107.0, changelog, FEATURES (both: blows run into each other; damage), T59.3 to T59.5 ticked in `tasks.md`, `boss_flow.js` and `flows.py` in the module map and the boss pipeline, the odds in the arena note, a game test, this file folded into `tasks.md`. 3. Release, then the arena page (`tools/arena/build.py`).
