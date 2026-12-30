---
description: "How a boss is made here from first idea to release: stations, tools, what must be true before the next one, and the traps. Built with Humbaba"
type: playbook
status: active
updated: "2026-12-30"
tags: [building, bosses, code, animation, testing]
---

# The boss pipeline

Ordered by the owner on 2026-12-30: "build it into a boss pipeline for future reference". Why a fight is made like this: [boss fights](boss-fights.md). This note says **what to do, in which order, with what**. **Proven only in mocks: no boss of this kind has been seen in the game yet.** What the game teaches goes here first.

## What is shared and what is the boss's own

| Shared, do not write again | |
|---|---|
| `QoL_BP/scripts/boss_brain.js` | choosing: weights by distance, side, cooldown, repetition. No game calls |
| `QoL_BP/scripts/boss_kit.js` | the fight: moving, aiming ahead, strings, true limbs both ways, catching, out of breath, fury, broken parts, harmless lightning, one tick. Its head lists every field and every hook |
| `tools/boss/pack_boss.py` | drawings to game files, and `scripts/<boss>_data.js` with every joint of every move |
| `tools/boss/template_boss.js` | the script to begin with |
| `QoL_BP/tests/boss_lab.mjs` | made-up world, five kinds of player, reach, fairness, recorder |
| `QoL_BP/tests/straw_boss_test.mjs` | the smallest whole boss, 60 lines, to copy from |

**Where:** all of this is on main, except Humbaba's own script, test and `boss_look.mjs`, which wait on the branch `hold/humbaba-fight` until he says publish.

| The boss's own | Humbaba's, as example |
|---|---|
| models and moves | `tools/humbaba/living/` (`flesh`, `engine`, `basics`, `attacks`, `gaits`, `chains`, `changes`, `game.py`) |
| his packing list: names, health, boxes | `tools/humbaba/living/install.py` |
| moves, temper, phases, place, reward | `QoL_BP/scripts/humbaba.js` |
| the test | `QoL_BP/tests/humbaba_test.mjs` |

## Stations

**A station is done when its gate is true, not when it looks good.** Each leaves something that works, saved.

| # | Station | Gate |
|---|---|---|
| 1 | **Ask him, once, all together:** how it begins, what each body is and feels like, what must be seen, what if you die or leave, once or again, cheap tricks, songs, what remains and what it is for, may it be published | answers in `playgrounds/T<n>-<boss>/fight.md` |
| 2 | **Bodies.** Several pictures to choose from, then one body to the end before the next. [From animals to a boss](boss-checks.md) | he likes it from the front, the side and below; up to 2500 faces and 135 bones each |
| 3 | **Moves.** One common stance at the start and end of every clip. For each body: idle, walk, stagger, roar, **pant**, two quick ones, one string, one heavy, one leap, one for his back, one signature; a late twin of one or two. Changes and death | weight over the feet (`balance.py`); every blow with its own silhouette; contact sheets looked at |
| 4 | **Export and pack.** Clips are cut where luck decides (hand closes, blade **arrives**), because the game cannot jump into the middle of a clip | read back from the game files and drawn again, same picture |
| 5 | **Reach.** `REACH=1 sh tests/run_tests.sh boss_look.mjs` | every `at` in the table of moves comes from it |
| 6 | **The script** from the template | runs in the lab from beginning to end with all five players |
| 7 | **Fairness** (`L.fairness()`) | standing: hit. Running from 11 ticks before: 2 of 12 ways out at least, 12 of 12 means harmless |
| 8 | **Rhythm** (`L.whole`) | open 30 to 45 % of the time; never more than some 12 s without an opening; no move more than 3 times running; every move used |
| 9 | **Look at a fight:** `SEED=3 OUT=/tmp/f.json sh tests/run_tests.sh boss_look.mjs`, then `tools/humbaba/living/replay.py /tmp/f.json out.mp4` | sent to him; sliding, dead time, jumps, wrong distances written down and mended |
| 10 | **Senses.** One voice for each kind of move, limb whoosh, steps, wounds, breath; a song for each body, silence before the first | sound names checked against the game's own list |
| 11 | **Edges:** you die, you leave, the world is closed in the middle, two players, a rebuilt place, creative mode | each has a line in the test |
| 12 | **Cheats:** any body, here, and away again; give the reward | he can test phase 3 without playing 1 and 2 |
| 13 | **Release** on his word only | [release steps](release-steps.md) |

A big boss is worked on a branch `hold/<boss>`, with tools and notes on main at once.

## Numbers to begin with (guesses that worked in mocks)

| | slow first body | wild | strange | last |
|---|---|---|---|---|
| thinks, ticks | 22 to 54 | 8 to 30 | 16 to 44 | 6 to 26 |
| turns per tick, degrees | 4.5 | 7 | 5.5 | 8 |
| aims ahead, share | .55 | .75 | .7 | .95 |
| a string goes on | .55 | .72 | .6 | .8 |
| out of breath, ticks | 76 | 60 | 70 | 58 |

Blows stop turning 5 ticks before they land. Health: 40 to 55 s of a diamond sword that never misses, for each body. Below 45 % he roars once; the less is left, the less he thinks (`fury`).

## Traps, each paid for once

- **Lightning hurts and burns**, also the reward on the floor. Use `bolt()` of the kit and lay things down `CLEAR` (12) ticks later.
- **"Caught" must mean touched.** The first chain decided when it left the hand; the blade was still flying overhead.
- **A pose that is not there cannot be read.** Being out of breath was only a number in the script until `pant` was drawn.
- A blow drawn "for behind" may pass over everybody's head. Reach shows it.
- One move alone at a distance becomes the whole fight.
- Two things in one place: he walked into his own post (`post` in `K.start`), and began inside it.
- A comment at the end of a long line swallowed the code after it. The lab caught it, `node --check` did not.
- **Count the FAIL lines, not the exit code.** Two tests outside the boss (sheets, zoo list) had been failing in silence after new textures and items. After packing: `python3 QoL_BP/make_zoo.py`, then all tests.
- A test with real chance fails once in twenty for nothing. The lab is seeded: `SEED=n`.
- Splitting code out of a finished boss: record fights before, compare after. It must be the same to the last tick.

Related: [boss fights](boss-fights.md) · [from animals to a boss](boss-checks.md) · [motion](mob-motion.md) · [testing](testing.md)
