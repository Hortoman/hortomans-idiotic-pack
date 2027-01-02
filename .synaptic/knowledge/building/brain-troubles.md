---
description: "Times the brain let us down, what should have happened and what was changed"
type: lesson
status: active
updated: "2027-01-01"
tags: [building, brain]
---

# Brain troubles

- 2026-12-27: the brain was written while another chat still held news (the T4.9 answer, five new beasts, a finished ship). It listed an answered question as open and lacked the orders. Should: nothing lives only in a chat. Changed: saved them; consolidating at the end of every task is now a rule.
- 2026-12-27: an open chat kept working from the old notes until told about the brain. Should: reread at every new task. Changed: that rule is in `CLAUDE.md`.
- 2026-12-28: three bodies for one animal were drawn outside this repo before reading his rule of one body. He agreed afterwards, but two notes still said no. Should: read the rules first, and when one changes, change it everywhere. Changed: a line in [mob families](mob-families.md); both notes put right.
- 2026-12-28: an older copy of `knowledge/` was laid over the new one and would have undone three notes from another chat. Seen before the commit. Should: bring only your own notes. Changed: same line.
- 2026-12-28: 2.50.0 was published without the nine Babel structures; he noticed the smaller file. The release steps said to include them and the step was skipped. Should: a check, not memory. Changed: `handoff_check.py` fails without them; fixed in 2.50.1.
- [2026-12-30] 2.89.1 was pushed with a failing test of my own: tests and push stood in one command and nothing stopped it. GitHub refused the release. Tests first, read them, push in a second command.
- [2026-12-30] The branch `lab/one-visit` (test build 2.88.101: map of the zoo, automatic test) was finished and written down nowhere on main; three releases went out without it. Found by comparing every branch with main. Should: a branch with work for the pack has a row in tasks until it is merged. Changed: this line; `git branch -r --no-merged origin/main` is part of joining things.
- [2026-12-30] Old generators (21) would have written older bodies and icons over today's. Changed: `QoL_BP/guard.py`; they run only with `AGAIN=1`, after looking at what they would change.
- [2027-01-01] The hydra's line in `waiting.md` vanished when another chat pushed an older copy of that file (03a09c3). Found only because the next edit failed. Should: two chats at once, so fetch and change single lines, never write a whole shared file back. Restored.
- [2026-12-31] He offered two ways for the rifle ("a clip closer to the front or a bullpup shape"), I built the second, he had to ask again. Should: of two he names, the first counts, or ask. Changed: this line, and L6 of T52.
- [2027-01-02] 2.110.0 went out with 32 blocks and 64 recipes that the game refuses; only the official server says so, and step 7 of the [release](release-steps.md) had not been run on it. Should: a new block or recipe never goes out without that step, or its changelog line says so. Changed: `iron_test` asks the format of every block with `minecraft:tags`; mended in 2.111.0.
- [2027-01-02] Joining two branches, both had added starters to the list in `main.js`; the joined list lacked one of them (`aliens`). Should: after a join, every line that either side added is looked for in the result. Seen before it went out. Changed: this line.
