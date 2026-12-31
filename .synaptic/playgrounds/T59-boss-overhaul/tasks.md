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

## Why they fight today

`jostle` in `hydra.js`: any touch of the bodies calls `stun` on **both**, with a whole-body clip (`butt`, `slam_*`, `bicker_*`), and a hard one throws them apart. So each bump ends the hunt. Seven bites into each other (`ENOUGH`) end the phase; bumps count nothing.

## Plan (mine, waits for his answers)

1. **Humbaba:** poop stays with bodies 1 and 2. Body 3: chest arches, the dark comes out between the ribs. Body 4: thrown hand, freeze, then the sword. New effect in a file like `stink.js`; skin marks through `coat.js`.
2. **Hydra twins:** they run on through a bump. Head, neck and shoulder knocks and side snaps are laid over the run (a second controller; never tried in the game). The bump turns them a little and costs aim, never the run. Bumps count towards the end as well as bites.
3. **Hydra, bodies 1 to 4:** moves that lead into each other without standing up between.
4. **Nyarlathotep:** leap to mace and fall to pillars often miss: new or changed moves.

One boss at a time, a release after each. Old questions still open: the public arena, how hard Nyarlathotep is alone.

## Steps

- [ ] T59.0 `(him)` his answers
- [ ] T59.1 Humbaba 3 and 4, the dark effect
- [ ] T59.2 the twins
- [ ] T59.3 hydra 1 to 4
- [ ] T59.4 Nyarlathotep
