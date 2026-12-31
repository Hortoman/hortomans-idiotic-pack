---
description: "Something is broken: from his words to a cause, a test that fails first, the mending, and the proof that closes it"
type: playbook
status: active
updated: "2026-12-31"
tags: [building, tests, bugs]
---

# From a bug to its proof

**One rule above all: no mending before the cause is known.** The button of the wheel did nothing through several versions, until the reason was found: the tap fell through to the world.

| Step | With what | Done when |
|---|---|---|
| 1. **Understand what he saw** | his words, a picture, a recording ([how to read one](video-feedback-playbook.md)) | one sentence: where, doing what, what came, what should have come. Which version he played |
| 2. **Is it known?** | [game tests](../../playgrounds/T3-game-tests/tasks.md), [tasks](../../tasks/INDEX.md), the note of the area, [traps](bedrock-traps.md) | found, or known to be new |
| 3. **Find the place** | the row of the script in the [module map](module-map.md); `git log -S"<name>"` for when it changed | file and line, and why it does what he saw |
| 4. **Which kind?** | the table below | you know which tool can show it |
| 5. **Make it fail here** | a line in the mock test of that script, or the official server | the test says `FAIL` **before** the mending. If it cannot fail from here, say so and go on with care |
| 6. **Mend** | the smallest change; a generated file in its generator | the same test passes, and the whole set as before ([testing](testing.md)) |
| 7. **Try the mending** | put the fault back once | the test fails again. A test that never failed proves nothing |
| 8. **Tell** | [release steps](release-steps.md); a line in the game tests with what to do and what he should see | he can download it and knows what to look at |
| 9. **Close** | his word | it is ticked. Until then "mock-tested", never "fixed" |

## Which kind it is

| Sign | Look at |
|---|---|
| Nothing happens, no message | a name that does not exist: `python3 tools/check/client_lint.py` for looks, the official server's log for entities, items, recipes |
| It looks or moves wrong | [a move looks wrong](move-faults.md) · holes, colours: "Check" in [bodies](mob-bodies.md#check) |
| An animal never comes | [where an animal is born](spawns.md) |
| A menu or a button | [the screen](screen.md) |
| It works in the mock test and not in his game | the mock is kinder than the game: [traps](bedrock-traps.md). Try it on the official server ([step 7](release-steps.md)) |
| Only sometimes | luck or order: fix the random numbers in the test, or repeat until it has failed often enough to count |
| Slow | [performance](performance.md): measure first |

## When the cause does not show

1. **The Content Log,** once: Settings > Creator > Content Log, and one screenshot. It names files the game refused.
2. **`/qol:diag`,** then its two QR pictures: the state of map, spawns and zoo, without him typing anything.
3. **A claim from the server needs its opposite:** the same run without the supposed cause. "It moved 0" was once true without it too.
4. **Two suspects, both gone in one version,** and you will never know which it was. Take them out one at a time when he can bear another round.

**What it taught** goes to [traps](bedrock-traps.md) if the game was to blame, to the note of the area if we were, and to [brain troubles](brain-troubles.md) if a note sent me the wrong way.
