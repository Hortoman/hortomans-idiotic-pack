---
description: "Nyarlathotep's last phase, new order: one skull that goes round (tower with skull, thrown worm, tendril bodies 2 and 3, tower again), and the skeleton the first tower drops"
type: playbook
status: active
updated: "2026-12-31"
tags: [bosses, nyarlathotep]
---

# The skull goes round

**His order (2026-12-31, 22:18), tidied (he dictated "scroll" for skull):**

- **What he saw wrong:** the first tower has no skull in it, and when a skull becomes a tower there are two skulls at once: one in that tower, one crawling.
- **There is always exactly one skull.** Until a skull worm comes out, the tower has the skull inside.
- **Order:** 1, 2, 3 as now. Body 3 turns into **a tower with the skull in it**. It cooks the skull out, possibly throwing it at a player, and stays behind as a regular tower without one.
- **The skull comes out as a worm.** Each fed worm that reaches it takes it one step further: a body 2 **without skeleton, only tendrils**; then a body 3 **without skeleton, only tendrils**; then a tower, which throws the skull out again, and so on without end. They move as 2 and 3 do, but only tendrils move them.
- **The first tower drops the skeleton when it dies.** A desperate skull worm can jump into it and skip that growing.
- He asked for questions if anything is unclear.

**His answers (2026-12-31, 22:25):**

- Skeleton: whoever jumps into it is **body 3 with skeleton**.
- A tendril body is beaten: the skull lies there helpless, **but every living worm and every tower goes to help it**, as fast as they can, which is not fast. A worm feeds it (one step up). A tower takes it into itself and spits it out again, a worm once more.
- The throw: the skull **bites and hangs on**, which counts as its first meal.
- The tower begins **at once**: swallowing and spitting takes some **2.5 s**.

It replaces "three meals, then a bloom" of [the fight, 4](fight.md).

## Why he saw it

Body 4 (`phase4`) is drawn without a skull, body 6 (`grown`) with one, and nine seconds after a tower has grown the script lets the next small skull out (`RULE.next` in `nyar_blood.js`), while the grown one keeps its own.

## How (mine)

- The first tower becomes `grown` (with skull) until it throws; then it is `phase4` (without). Models for both exist.
- New: two bodies out of tendrils only, `phase2` and `phase3` without their skeleton.
- New: the throw of the tower, the skeleton as a thing that lies there, the jump into it.

## Steps

- [x] his answers
- [ ] the two tendril bodies: pictures for him first
- [ ] the account (`nyar_blood.js`): one skull, four steps
- [ ] throw, skeleton, jump
- [ ] odds again, then with the rest of T59 after the audit
