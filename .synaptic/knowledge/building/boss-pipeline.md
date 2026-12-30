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

**Strings** (between moves and wiring): draw them in `strings.py` with stances `a` and `b`; in `MOVES` say `from`, `to`, `link`, `ender`, `stop`; how long they get is `strings` and `lets` in `TEMPER`. The kit chooses the end by where you stand.
**A body that does not fight itself** (a puppet, a rider, a machine) gets the same names and stances, so the fight treats it alike, but its own drawing: `marionette.py`.
**A move from a film of him** (`fling.py`): he plays it in front of the phone, best from two sides. Take the **order and the beat**, never the poses. 1. Contact sheet at 6 pictures a second, the fast part again at 15. 2. Write a table: what starts when (hand, hips, shoulder, arm, trunk). 3. Stretch it: a giant takes a third longer, a quick body hardly. 4. Draw it from his own stance with that table. 5. Compare the two sheets side by side. His films and pictures of him never go into the repository.
**What flies** is `K.toss` (kit): place, speed, fall, whom it meets, where it lands. Aim at a spot on the floor and give it a flight time; a fixed speed from a high hand sails over everybody. What lies in the hand before is a bone (`dung`), hidden in every other clip.
**A blow that opens for another** (`fling` then `grab_now`): an event in the clip asks at the end of the swing whether somebody was hit. The second blow needs a short beginning of its own (cut the clip later), or the effect has run out before it lands. Then measure the way out: `boss_combo.mjs`. Here 5 to 9 of 12 directions, and who waits for the hand gets out best.
**Bends** (`curve.py`): each run is drawn bending both ways; the game gets half the difference as a small layer of turns and places (`lean`, weight `qol:lean`, -1.3 to 1.3) over the run. Never put a size into such a layer: hidden parts would flash up. Sliding in a bend went from 2.4 to 3.3 down to 1.4 to 1.7.
**How far a walker can bend:** a foot cannot stay under a body that turns more than about 45 degrees over it. So `W0` in degrees a tick is at most 45 / (seconds a foot stands × 20): a slow walk 1.1 to 2.4, a run 2.2 to 4. For more he stops, turns on the spot and walks on; out of a run he brakes first (`pivot` in `stroll`). My first try bent the walk by 139 degrees a step and the joints went wild.
**Old moves beside new ones:** when a set has grown over days, draw all of it again side by side. Three questions to each blow: do the hips move before the hand, does the weight change legs, does the body go on after the blow is over? What fails gets redrawn. A thing that flies round him pulls at him: he hangs against it.
**Things from outside that move him** (the Boogie Bomb): `on.busy` in the kit. While it is true his will waits, his end too. A clip played from outside replaces all of his, so it must itself hide what his own clips hide (`HIDDEN` in `tools/dance/make_dances.py`).
**Between two bodies:** nothing may lie or crouch still for more than a second. The crouch before the burst now jolts with every crack; the bones are fetched into the shadow, a jerk, a halt, a jerk.
**Turning on the spot** (`turns.py`): one foot stays nailed while the body goes round it, head first, then chest, then hips. `turns` = degrees a tick at which the clip is true. Slide went from 3 to under 0.5 blocks/s.
**Gaits** (the same station): `walk` (near) and, if he has one, `run` (far). The packer makes `back` out of `walk` and ties all three to `qol:pace`, tenths of the drawn speed. `heft` = speed gained per tick, `prowl` = how often he circles in the far gait.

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

- **Legs that run while the body stands.** At the edge of his ground the speed was set to nothing and the clip went on, for up to a fifth of all walking. No picture showed it, because the camera goes with him. `slide.py <fight.json>` does: planted feet, in blocks per second. Straight ahead it must be near 0; a turn with its own clip under 0.5, a running bend 1 to 2. The lab now fails when legs go for 12 ticks while he stands.
- **Left and right:** what the drawings call right (-x) is the game's left, in all files alike, so nothing is wrong with blows or hands. It only bites where a drawing must agree with the way the game *turns*: `turn_r` (yaw grows) is drawn towards +x.
- **A longer blade needs its own table.** Body 3 took over the distances of body 4 and stood there cutting the air behind you. `REACH=1` first, then `at`.
- **One turn, two writings:** (x, y, z) and (x + 180, 180 - y, z + 180) are the same turn. Whoever subtracts two clips must take the nearer one, or a shoulder differs by 178 degrees from itself.
- **A new set of moves crowds out the old.** After the strings came, the sweep was not seen once in six fights. Count uses over ten fights, not only whether somebody somewhere uses it.
- **Angles count on.** Yaw is never wrapped, and in JavaScript the rest of a negative number is negative: `(b - a + 540) % 360 - 180` breaks after two turns. Use `angle` of boss_brain.js, and test it with 720, -1080 and 3600.
- **Look at the picture for sense, not only for beauty:** the leap in the wrong direction passed all tests and was seen in one preview.
- **Every rule needs a way out.** "Never the same move three times" left him without an answer for somebody at his back. Play one bot who does nothing but the most annoying thing and count what the boss does all that time.
- **Two chats, one main:** before a held branch gives its files to main, list what others changed in them since (`git diff --name-only`) and **stop** if the list is not empty: merge those three ways. I once read the list and pushed anyway; `make_dances.py` lost an afternoon's change for five minutes.
- **State that outlives a body:** `runs` leaked into a body that has no run clip and the fight crashed. `ready()` forgets everything.
- **A sweep that looks for FAIL misses a crash.** `sh tests/sweep.sh humbaba_test.mjs 1 10` counts only runs that reach the last line.
- **A long stab whose window shuts before the arm is out** never hits. Its window runs until the arm is straight.
- **A leap that aims all the way ahead** cannot be escaped; one that aims at where you are never catches a shooter. Humbaba: 45 % ahead (`leapLead`).
- **Preview blends joint by joint.** Blending finished places tore the hand off the arm for a picture; the game does not.

Related: [boss fights](boss-fights.md) · [from animals to a boss](boss-checks.md) · [motion](mob-motion.md) · [testing](testing.md)

## The place, the summoning, the showdown (eighth round)

- **The boss stands on the edge, not in the middle.** A post in the middle is in the way of every fight. `standing(dim, middle, opts)`: his ground is measured from the middle, `pole` is where he hangs, `posts` is what he walks round, `box` a court with corners.
- **The script lays the place** as pure lists of cells (`humbaba_summit.js`) and writes down what stood there: the same star works in old worlds, in the zoo and as a cheat, and `undo` gives the ground back. Lines last, or the frames of the fires cut into them.
- **A summoning is one function per gift** (`strike`), called by the player's hand or by the clock (`ceremony`). Then the cheat, the zoo and the video show exactly the real thing.
- **Altars:** let the frame, the stone and the fire mean the same. Take the gift only when it has really left the hand.
- **Against beasts:** `opts.foes` names whom he strikes (`prey` in boss_kit.js), players are then left alone; `opts.tags` marks every body. Beasts take `S.beasts` times the harm, or a golem under his belly wins.
- **Looking at it:** `SUMMON=1 OUT=x.json sh tests/run_tests.sh boss_look.mjs`, then `replay.py`: star, altars, bolts and health bar are drawn.
- **One body into the next:** the new body begins in the very pile the old one left (give it the last frame of the fall), overlaps it for some five ticks, and nothing on the ground moves by itself: whatever takes it must be seen. Let the preview draw both bodies.
- **Loot under a bolt:** `spill(f, [[place, id], ...])`, in the same tick.
