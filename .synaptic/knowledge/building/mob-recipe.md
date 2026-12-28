---
description: "How a mob is reasoned into existence: steps, what he is asked, when it is done, how the recipe improves"
type: playbook
status: active
updated: "2026-12-28"
tags: [building, mobs]
---

# Mob recipe

His idea: each mob is **reasoned into existence** from a name, a description, a drawing or a picture. I develop one, he gives ideas; a few versions; he points at the best direction. He has not approved the steps as final: they improve with each mob.

**One mob, one folder** `playgrounds/T<n>-<mob>/tasks.md`. [The mantis](../../playgrounds/T2-mantis/tasks.md) is the example to copy.

1. **Collect.** Say if it is small, medium or large and what it eats, for `SIZES` in `make_growth.py` (his rule, 2026-12-27: [growth](../game/growth.md)). His words into the specs, his pictures, and what the real animal or legend is like (real animal: its sheet in [science](../science/_index.md) first). Do not ask what can be decided.
2. **Reason.** Size, silhouette, what each part of the body does, and **one feature nobody forgets**. Choose the pieces that already exist; mark what is new. If something new may be impossible in Bedrock, check it now.
3. **Three versions, all realistic** unless he says otherwise (his rule, 2026-12-27): real models, moving and attacking, in one picture (`design/<mob>.py` to `images/`). Nothing goes into the pack yet.
4. **He points.** Mixing is allowed. One question: which one. Write the pick and the date.
5. **Build** in small steps, each one playable: model and walk; wild behaviour; attacks; taming or riding. Then spawn place, spawn button, `FEATURES.md`, one mock test.
6. **He plays,** on a day he chooses. What to look at goes to the [game tests](../../playgrounds/T3-game-tests/tasks.md). The row waits as `(him)` and work goes on with the next one.
7. **Learn.** Below.

**Done when** he has played it and says so. Until then it is "mock-tested".

## Learn: how this recipe gets better

When a mob is done, propose **at most one** change, in one line: what cost time or what he corrected, and what we would do instead.

- If he says it himself, it is a rule at once.
- If it is my guess, it waits below until a second mob confirms it.
- A change **replaces** text here or in a piece. This page stays under 400 words.

**Lessons waiting:**
- none yet
