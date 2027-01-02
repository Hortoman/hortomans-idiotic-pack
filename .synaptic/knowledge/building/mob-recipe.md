---
description: "How a mob is reasoned into existence: steps, what he is asked, when it is done, how the recipe improves"
type: playbook
status: active
updated: "2027-01-02"
tags: [building, mobs]
---

# Mob recipe

His idea: each mob is **reasoned into existence** from a name, a description or a picture; a few versions, he points, and the steps improve with each mob.

**One mob, one folder** `playgrounds/T<n>-<mob>/tasks.md`. [The mantis](../../playgrounds/T2-mantis/tasks.md) is the example to copy. New animals and upgrades follow the **same seven steps**; open only the note a step needs: one part at a time ([list](_index.md#animals)). **Cheaper, for an old mob or one part:** [light mode](light-mode.md). **An enemy, or several kinds of one:** [enemy class pipeline](enemy-pipeline.md). **A boss:** steps 1 to 4 here, the rest in the [boss pipeline](boss-pipeline.md); each writes what it learns into the notes both share.

1. **Collect.** The [bar](creature-standard.md) it must pass. Size (small, medium, large) and food, for `SIZES` in `make_growth.py` (his rule, 2026-12-27: [growth](../game/growth.md)). His words and pictures. Real animal: check [science](../science/_index.md) first. Upgrade: pin the current mob and what to keep ([study card](mob-study.md)). 
2. **Reason.** Silhouette, **one signature feature nobody forgets**, and one playable verb with a clear tell. Check the [mechanic glossary](mob-mechanics.md) and the [ready parts](components.md) before inventing anything new; check Bedrock limits now.
3. **Three versions, all realistic** unless he says otherwise (his rule, 2026-12-27), or three passes (`A/B/C`) for an upgrade. Apply [mob looks](mob-looks.md) and the [order of paint](paint-order.md), and shoot the same camera and scale (`design/<mob>.py` to `images/`). Nothing enters the pack yet.
4. **He points.** Mixing is allowed. One question: which one. Write the pick and the date.
5. **Build** in small steps, each one playable, the first drawing exported and read back the same day (confirmed by the megafauna and Humbaba) and looked at from every side with `tools/ik/live.py`, which weighs it too ([budget](performance.md#the-budget-of-one-animal)): model and walk; wild behaviour; attacks (two or more: let `boss_brain.js` choose, and stand made-up players round it to see who is hit); taming or riding. **Its dance** (his rule, 2026-12-30): [one line](../../../tools/dance/README.md#a-new-dancer), or a reason in `hops.json`; the check fails without. Then spawn place, spawn button, `FEATURES.md`, one mock test.
6. **He plays,** on a day he chooses. What to look at goes to the [game tests](../../playgrounds/T3-game-tests/tasks.md). The row waits as `(him)` and work goes on with the next one.
7. **Learn.** Below.

**Done when** he has played it and says so. Until then it is "mock-tested".

## The rows a new animal needs

| # | File | What catches it when it is missing |
|---|---|---|
| 1 | Behaviour: `QoL_BP/entities/<name>.json` | the official server; `creatures_test` for the shapes that failed before |
| 2 | Looks: `QoL_RP/entity/<name>.entity.json`, its render controller, `models/entity`, `textures/entity`, `animations`, `animation_controllers` | `client_lint`, inside `handoff_check.py` |
| 3 | Its name and the name of its egg in `QoL_RP/texts/en_US.lang`: [form, and which names must agree](animal-names.md) | nothing: look at the egg |
| 4 | Size and food in `SIZES` of `make_growth.py`, if it grows or breeds | `growth_test`, only for those listed |
| 5 | Where it is born: [spawns](spawns.md). Not wild: `nospawn` says why | `roster_test`; the pools only `places_test`, for the big arachnids and mantises |
| 6 | `tools/roster.json`: `hall`, `family` ([the eight](animal-names.md#family-eight-values-in-toolsrosterjson)), `state`, `radar`, `crowd`, `food`; then `tools/roster.py` and `make_zoo.py` | `roster_test`, `zoo_test` |
| 7 | A portrait in `QoL_RP/textures/ui/tome/`, or `noicon` says why | `roster_test` |
| 8 | Its dance, or a reason in `hops.json` | `handoff_check.py` |
| 9 | Its script, if it has one: a line in the [module map](module-map.md), a mock test | `handoff_check.py` |
| 10 | `FEATURES.md` with a picture | `handoff_check.py` for an entry without a picture; a missing entry nobody |

In which order the generators run: [what to run after what](release-steps.md#what-to-run-after-what).

## Learn: how this recipe gets better

When a mob is done, propose **at most one** change, in one line: what cost time or what he corrected, and what we would do instead.

- If he says it himself, it is a rule at once.
- If it is my guess, it waits below until a second mob confirms it.
- A change **replaces** text here or in a piece. This page stays under 800 words.

**Lessons waiting:**
- Step 3: compare versions of a part (fur, claw) on the whole animal, never on a loose piece (Therizinosaurus, 2026-12-29).
- Step 5: sculpt heavy, then bake onto a simple body: half the faces went with little to be seen. Joint rollers and kneecaps stay separate pieces; look for unseen faces with every attack (Humbaba, 2026-12-30). Tool: `tools/ik/bake.py`.
- Step 5: a young one is the same body with other measures, by one property, not a second mob (the Black Phoenix, 2027-01-01).
