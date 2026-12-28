# Field guide

**Goal:** a book that fills in each animal once met, with its food and how to tame it. · **Row:** T27 · **What he said:** "Go planning 1 and 2" (2026-12-28). Planning only; building waits for his word.

## Plan (my proposal)

- An item that opens a menu (the pack already uses menu forms): a list of animals, unmet ones shown as "???", a count at the top.
- A page per animal: size, where it lives, food, how to tame and ride, one line about it.
- "Met" is noticed by script when you are near one; kept per player.
- The facts are generated from the pack's own files (like `make_zoo.py`), so new animals appear by themselves; a test fails when a text is missing.

## Tasks

- [ ] T27.1 His answers (below)
- [ ] T27.2 Generator of the facts, and the written lines
- [ ] T27.3 Book item, menu, "met" tracking, mock test
- [ ] T27.4 He tests it
