---
description: "Overhaul of the three bosses: darkness for Humbaba 3 and 4, combos and minds for all, and hydra twins that jostle like two excited horses"
type: playbook
status: active
updated: "2026-12-31"
tags: [bosses, humbaba, hydra, nyarlathotep]
---

# T59: the bosses overhauled

**His order (2026-12-31, 20:47), tidied.** He wants to be asked before anything is built.

- **Humbaba, body 3:** no dung. He throws **darkness out of his chest**.
- **Humbaba, body 4:** he takes nothing into his hand. The arm makes a throwing move and **throws the hand straight at you**. It **freezes you completely for a small moment** instead of slowing.
- **The darkness has an effect of its own,** built like the stink but dark magic: more like Wither than Poison, and it slows too.
- **All three bosses** get this kind of mind and combos. Where a move does not allow it, change the move.
- **The hydra is limited:** make its moves better, above all with the twins (he dictated "tuning phase"; read as the twins).
- **The twins:** when they cross paths they collide and bicker "in the way two horses on a carriage, when they're really excited, will bash heads but still run in the same direction". Now they stop and fight each other. That must wait for the real end, when they have collided too often or snapped at each other by accident while trying to get the player. "A sort of chaotic coordination that doesn't really work because they're both stupid."

## His answers (2026-12-31, evening)

- **Body 4, arm healthy:** the arm throws a **worm of veins, muscle and flesh**. It bites and feeds, crawls back and heals the arm unless it is killed. **It does not freeze:** "distracting enough with its regular behaviour for the player to forget he is going to be speared by a sword next."
- **Body 4, that arm nearly gone:** he tears the **real hand** off and throws it; the arm is lost. **It freezes** for about 0.8 s, then the sword comes, and whoever is quick can just get away.
- **The darkness:** layers, slows, eats like Wither; the **sight closes in**, **it can kill**, **only milk takes it off** (it still wears off by itself: mine).
- **Twins:** pair, split, pair again.
- **How hard:** "All of these core bosses lead up to a **Demiurge**, the final boss. So they must be almost equally as hard as each other." The three are tuned to the same odds.
- **Public arena page:** update now and after every step.

## Why they fight today

`jostle` in `hydra.js`: any touch of the bodies calls `stun` on **both**, with a whole-body clip (`butt`, `slam_*`, `bicker_*`), and a hard one throws them apart. So each bump ends the hunt. Seven bites into each other (`ENOUGH`) end the phase; bumps count nothing.

## Plan (mine, waits for his answers)

1. **Humbaba:** poop stays with bodies 1 and 2. Body 3: chest arches, the dark comes out between the ribs. Body 4: thrown hand, freeze, then the sword. New effect in a file like `stink.js`; skin marks through `coat.js`.
2. **Hydra twins:** they run on through a bump. Head, neck and shoulder knocks and side snaps are laid over the run (a second controller; never tried in the game). The bump turns them a little and costs aim, never the run. Bumps count towards the end as well as bites.
3. **Hydra, bodies 1 to 4:** moves that lead into each other without standing up between.
4. **Nyarlathotep:** leap to mace and fall to pillars often miss: new or changed moves.

One boss at a time, a release after each. 

## Built: 2.105.0

- Clips `well` (3), `cast` (4), `fly_b` (the hand in flight, body `torn`): `tools/humbaba/living/dark.py`. **`python3 dark.py add`, then `install.py`: one more clip for a finished body without drawing it again** (the way for all new moves of Humbaba).
- `gloom.js`: 4 layers, 6 s, bite 1 1 2 3 every 2 s, only milk. Screen: `make_gloom.py`, `hud_gen.py` (signs f to i behind n).
- Worm: Nyarlathotep's own (`nyar_worms.js`, species vein and arm) with a small account of its own (`nest` in `humbaba.js`); at most two at a time.
- The hand: when the left arm has more than 40 % of what tears it off (`hangs`). Freeze 16 ticks; the next blow lands some 11 ticks after it: of made-up players who move 0 to 8 ticks late, 9 of 24 get away.
- Only the whole body 4 throws; the crippled ones do not.
- In made-up fights: 0.6 to 0.7 throws a minute. In 4 the sword follows 10 of 14 times against the good player, who then dodged it every time; the average one lost his head to it 3 times in 30 fights.

## Built: 2.106.0, the twins

- `plan` (once a tick, for both) and `team` (each half) in `hydra.js`, through the kit's new hook `on.own`: true means it moves itself in this tick. Order: form up, team, past you, round again; now and then split (each for itself) or cross (from two sides).
- The knocks: `jolt` in `tools/hydra/install.py`, six clips (bash, bump, nip; left, right) laid over the gallop by a second controller, property `qol:jolt`. Legs never stop. Never seen in the game.
- Anger: bash, shove 0.25 · hard 0.5 · head on 1 · bite 1. `QUARREL` 8, `ENOUGH` 10 (was 7, and bumps counted nothing). The bite into the other's back with the teeth there: from 5 on.
- In made-up fights: 14 knocks a minute each, 4.8 blows a minute on a player who runs in a ring (was 2.6), the phase as long as before.
- `rig.py`, then `install.py` give the same files again, but `install.py` also rewrites the egg and the names by an older hand: `git checkout` of `entities/hydra.json`, `hydra_egg.entity.json` and `en_US.lang` afterwards.

## Odds now, good player alone, best netherite (24 fights): Humbaba 9, hydra 19, Nyarlathotep 7. T59.5 makes them alike.

## Steps

- [x] T59.0 his answers
- [x] T59.1 Humbaba 3 and 4, the dark effect: 2.105.0, `gloom_test.mjs`
- [x] T59.2 the twins: 2.106.0, `hydra_test.mjs`
- [ ] T59.3 hydra 1 to 4
- [ ] T59.4 Nyarlathotep
- [ ] T59.5 all three to the same odds, solo and in groups
