---
description: "What can be checked from here, how to run it and what only he can prove"
type: knowledge
status: active
updated: "2026-12-27"
tags: [building, tests]
---

# Testing

Nothing from here sees the game. There are three levels, never mixed up:

| Word | Means | Who |
|---|---|---|
| mock-tested | the logic works against a fake game | me |
| tested in game | he played it and said so | him |
| untested | neither | |

- **Health check:** `python3 QoL_BP/handoff_check.py`: versions, change log, module map, links of the brain, syntax, imports. The name is old; it no longer needs `HANDOFF.md`.
- **Mock tests:** from `QoL_BP`: `sh tests/run_tests.sh <name>_test.mjs`. All: `for t in tests/*_test.mjs; do sh tests/run_tests.sh $(basename $t); done`.
- **A test can print FAIL and still end well: count the FAIL lines.**
- `creatures_test` also needs `PACK_ROOT=<folder that holds QoL_BP>`; `babel_test` needs the files written by `babel_gen.py` (needs numpy). With both, all 32 pass (2026-12-26).
- `handoff_check.py` only sees the first name of `export const A = 1, B = 2`: one export per line.
- Mojang's sample files: `git clone` of `Mojang/bedrock-samples` works; downloading single files from the web does not.
- What he has to try: [game tests](../../playgrounds/T3-game-tests/tasks.md). What he already confirmed is at the top of that page.
