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

It replaced "three meals, then a bloom"; [the fight, 4](fight.md) tells the new rules in short.

## Why he saw it (the state before 2.107.0)

Body 4 (`phase4`) is drawn without a skull, body 6 (`grown`) with one, and nine seconds after a tower has grown the script lets the next small skull out (`RULE.next` in `nyar_blood.js`), while the grown one keeps its own.

## How (mine)

- The first tower becomes `grown` (with skull) until it throws; then it is `phase4` (without). Models for both exist.
- New: two bodies out of tendrils only, `phase2` and `phase3` without their skeleton.
- New: the throw of the tower, the skeleton as a thing that lies there, the jump into it.

## Steps

- [x] his answers
- [x] the two tendril bodies: pictures for him first
- [x] the account (`nyar_blood.js`): one skull, four steps
- [x] throw, skeleton, jump
- [x] odds again, then with the rest of T59 after the audit

## Built (2026-12-31, 23:00; mock-tested, never seen in the game; in the pack since 2.107.0)

There is one skull and it is always in exactly one place (`nyar_blood.js`, `A.skull`; 300 wild fights and 6300 ticks of the fight looked at: never two, never none).

| Where it is | What happens | Number (`RULE`) |
|---|---|---|
| in a tower | swallows three times, bends back, spits: clip `spit` of bodies 4 and 6 | 2.5 s |
| in the air | flies at a player for 0.7 s; whoever steps aside is not bitten | |
| on a player | hangs on for 2.3 s, three bites = the first meal. Some 5 of its 34 health struck off in that time and it lets go | |
| worm (step 1) | every fed worm is one step; between two steps at least 3.4 s | 34 |
| body 2, tendrils only | moves and strikes as body 2 | 40 |
| body 3, tendrils only | moves and strikes as body 3 | 50 |
| new tower | the skull is in it, and it begins at once. The tower stays | 54 |
| beaten as 2 or 3 | lies there as a worm, takes 1.6 times the damage; all living worms and towers come. A worm (even an empty one) feeds it, a tower swallows it | 7 s |
| the first tower falls | his skeleton lies there (entity `qol:nyarlathotep_7`). A skull that has fallen out before, is half dead, or has no tower left runs to it and is body 3 with bones | 62 |
| killed as a worm | gone; as long as a tower stands another grows in it. The first time ever it grows instead (his word of 13:00) | 25 s |

- **Looks:** a body can wear a second model on the same bones: property `qol:dress` (`dress` in `tools/boss/pack_boss.py`, `DRESS` in the installer). 2 and 3 without skeleton (`tools/nyarlathotep/living/strung.py`), 4 with the skull, 6 without. The script sets it (`clothe`). No new moves were needed for the tendril bodies.
- **To draw them again:** `slim.py strung2` (3, bones), `game.py strung2`, then `install.py 4:spit 6:spit`.
- **Odds** (40 made-up fights, best netherite): good alone 17, average 10, two good 39, four good 40. That is nearer to Humbaba and the hydra than before ([the table](../T59-boss-overhaul/tasks.md)); nothing was turned.
- **Tests:** `nyar_blood_test`, `nyar_test` (the part "the skull's round").
- Open: only the game can say whether the throw is fair, and whether six towers with a skull body are too much for his telephone.

## After this (his word, 2026-12-31, 22:31)

An artifact for **the other developer**: the three bosses as they are now, how the pipeline for making a boss works, how the dynamics of a fight and the change of phase work, and the idea behind each boss and its fight (his examples: Nyarlathotep is a crowd boss that can go on for ever; the Pale Hydra is a Shadow of the Colossus fight, you jump on it).

**Done (23:01):** "Three bosses, one engine", private until he shares it: https://claude.ai/artifact/M76NC2peZzm8CZVWwYpyTL (slug a2d08ad6-57a6-42a7-908f-096546321d1f). Source: `tools/boss/handover/`. After a release: change its "State" paragraph, the odds and the row of `boss_flow.js`.
