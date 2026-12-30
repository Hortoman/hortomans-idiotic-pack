---
description: "How a mob is reasoned into existence: steps, what he is asked, when it is done, how the recipe improves"
type: playbook
status: active
updated: "2026-12-29"
tags: [building, mobs]
---

# Mob recipe

His idea: each mob is **reasoned into existence** from a name, a description, a drawing or a picture. I develop one, he gives ideas; a few versions; he points at the best direction. The steps improve with each mob.

**One mob, one folder** `playgrounds/T<n>-<mob>/tasks.md`. [The mantis](../../playgrounds/T2-mantis/tasks.md) is the example to copy. New animals and upgrades follow the **same seven steps** below — open only the linked note each step needs.

1. **Collect.** Size (small, medium, large) and food, for `SIZES` in `make_growth.py` (his rule, 2026-12-27: [growth](../game/growth.md)). His words and pictures. Real animal: check [science](../science/_index.md) first. Upgrade: pin the current mob and what to keep ([study card](mob-study.md)). 
2. **Reason.** Silhouette, **one signature feature nobody forgets**, and one playable verb with a clear tell. Check the [mechanic glossary](mob-mechanics.md) and existing pieces before inventing anything new; check Bedrock limits now.
3. **Three versions, all realistic** unless he says otherwise (his rule, 2026-12-27), or three passes (`A/B/C`) for an upgrade. Apply [mob looks](mob-looks.md), for a boss also [boss checks](boss-checks.md) (definition before detail, eye/tooth contrast) and shoot the same camera and scale (`design/<mob>.py` to `images/`). Nothing enters the pack yet.
4. **He points.** Mixing is allowed. One question: which one. Write the pick and the date.
5. **Build** in small steps, each one playable: model and walk; wild behaviour; attacks; taming or riding. **Its dance** (his rule, 2026-12-30): [one line](../../../tools/dance/README.md#a-new-dancer), or a reason in `hops.json`; the check fails without. Then spawn place, spawn button, `FEATURES.md`, one mock test.
6. **He plays,** on a day he chooses. What to look at goes to the [game tests](../../playgrounds/T3-game-tests/tasks.md). The row waits as `(him)` and work goes on with the next one.
7. **Learn.** Below.

**Done when** he has played it and says so. Until then it is "mock-tested".

## Learn: how this recipe gets better

When a mob is done, propose **at most one** change, in one line: what cost time or what he corrected, and what we would do instead.

- If he says it himself, it is a rule at once.
- If it is my guess, it waits below until a second mob confirms it.
- A change **replaces** text here or in a piece. This page stays under 400 words.

**Lessons waiting:**
- Step 5: export the first drawing the same day and read it back (megafauna, 2026-12-30).
- Step 3: compare versions of a part (fur, claw) on the whole animal, never on a loose piece (Therizinosaurus, 2026-12-29).
- Step 5: sculpt heavy, then bake onto a simple body: half the faces went with little to be seen. Joint rollers and kneecaps stay separate pieces; look for unseen faces with every attack (Humbaba, 2026-12-30). Tool: `tools/ik/bake.py`.
