---
description: "Worked revision: let a player read the giant's warning without changing the combat rules"
type: playbook
status: archived
updated: "2026-12-31"
tags: [building, mobs, storyboard]
---

# Therizinosaurus: give the warning a silhouette

**Archived 2026-12-31, kept as the worked example of the [study card](mob-study.md).** It studies the first body; [a new one](../../../tools/therizinosaurus/README.md) took its place in the wild. The shooting board at the end still serves for any animal that warns.

**Study only. No replacement model, behaviour change or owner approval.** [Reusable card](mob-study.md) · [Evidence](../science/claw-evidence.md) · [Current family](../game/claw-mobs.md).

## What is already good

At pack revision 96a8c6c the deep belly, rising neck and three long claws already identify the giant. Keep all three approved palettes, including black claws on grey. In the [existing attack sheet](../../references/images/therizinosaurus_options_still.png) the raised hands overlap the neck from some angles. This is a reason to compare poses, **not** proof that players miss the warning. The still is labelled attacking, not a recording of the warning.

**Pinned baseline** (paths relative to QoL_BP):

- `design/claws.py`: arm (30, 26, 9), claws (36, 33, 28), width 3, spread 5. Generator inputs, not fossil measurements. Keep the claw tips as siblings; nested tips previously doubled the rotation.
- `make_claws.py`: preserve ID `qol:therizinosaurus`, 90 health, 14 damage, existing collision, speed and forest/taiga placement. `make_growth.py`: apple and wheat. Do not edit generated files by hand.
- `scripts/claws.js`: the giant faces an eligible player within 14 blocks. Watch begins with a 50-tick strike pose; escalation is checked after 60 ticks, on a five-tick loop. **The last ten ticks deserve their own shot.** Once attacking, crossing 14 alone does not reset it. Damage by a player can provoke it immediately. Stage zero skips the normal scan.
- Compare Gigantoraptor and Deinocheirus before accepting any shared change. Keep the existing attack, damage and response window. The scientific question informs staging, not balance.

## Three realistic directions, one variable per pass

First compare the original with each option on one palette, then verify the winner on the other two. Preserve the same player, camera, scale, ground marks and timing.

| Pass | Only change | Reject if |
|---|---|---|
| A · open hands | Fan the forearms outward, leaving sky between wrist and throat. Keep claw lengths | Tips cross, the hands hide the eye, or the pose implies a wider hit |
| B · turn the wrists | Keep the arm path; turn the claw plane enough to separate finger bases from tips | It takes a close-up to count the main shapes, or the wrist twists implausibly |
| C · quiet chest | Keep the motion; reduce local chest contrast behind the hands within each palette | Dark claws vanish in shade or an approved colour identity is lost |

**Try A first.** More length would amplify overlap. Do not combine passes until you can name what each fixed. The proposed display is artistic licence, not fossil evidence.

## Shoot the fork, not just the hit

| Board | Front / three-quarter / side | Expected observation |
|---|---|---|
| 1 · approach | Single survival player at 16, then 14 blocks; muted | Calm outline changes when noticed |
| 2 · rise | Watch ticks 0, 25 and 45, player at 10 blocks | Both hands read against sky or chest; face stays visible |
| 3 · hold | Ticks 50 and 55 | Does the pose drop early and tell a false “safe”? Record it; do not change the timer to hide it |
| 4A · leave | Back beyond 14 before the next escalation check | Calm again. No slash for leaving in time |
| 4B · stay | Remain inside through tick 60; film actual contact separately | Escalation is not an instant guaranteed hit. Watch feet, claw paths and recovery |
| 5 · reset | Move beyond 28 with no other target, then re-enter | Fresh warning; test early player damage separately |
| 6 · quiet detail | Proposed idle: settle feathers, shift weight, inspect a claw | No raised paired hands in idle; never confuse rest with a threat |

Run the existing claws and growth tests by the [testing guide](testing.md). Inspect both sides of the fork on a phone, including a young animal and two nearby players. **Decision question:** “With sound off, which frame tells you to step back?” If the baseline wins, keep it. A correct answer from one viewer is not a universal result.

## Transfer check: Baryonyx

The [river hunter sheet](../../references/images/baryonyx_options_still.png) already separates its long jaws; in side view the hand can disappear into the chest. Keep the river green, mud brown and heron blue-grey variants, hunter role, fish and meat diet. Its generator uses claws (24, 10, 9), not three equal sickles.

Try a **low head pause by water** outside combat. Compare dry bank → water edge → stalk → leap. Keep the leading hand visible below the jaw. No water means the original idle. No fish spawning, pathfinding or damage change. Check the hunter's 24-block stalk and 9-block pounce threshold, including the vertical condition and no leap within three blocks. A giant's warning would teach the wrong response here.
