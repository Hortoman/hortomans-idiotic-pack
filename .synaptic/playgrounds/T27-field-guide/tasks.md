# Field guide

**Goal:** a book that fills in each animal once met, with its food and how to tame it. · **Row:** T27 · **What he said:** "Go planning 1 and 2" (2026-12-28). Planning only; building waits for his word.

## His answers (2026-12-28)

Seen gives name and look, taming reveals the rest. "Give ideas on how to find out the taming method other than seeing it." Animals only.

Rejected (2026-12-28): clues by watching, loot pages, food reactions, a trader. His words: "None of those ideas are too practical, as some mobs have complex methods and obtaining pages won't cut it when there's hundreds of mobs."

Offered instead: look at the animal through a spyglass for a few seconds and its whole page fills in, with the taming steps written out. My recommendation; waiting for his answer.

## Plan (my proposal)

- An item that opens a menu (the pack already uses menu forms): a list of animals, unmet ones shown as "???", a count at the top.
- A page per animal: size, where it lives, food, how to tame and ride, one line about it.
- "Met" is noticed by script when you are near one; kept per player.
- The facts are generated from the pack's own files (like `make_zoo.py`), so new animals appear by themselves; a test fails when a text is missing.

## Tasks

- [ ] T27.1 His answers: unlocking and contents given; how the taming method is found still to pick
- [ ] T27.2 Generator of the facts, and the written lines
- [ ] T27.3 Book item, menu, "met" tracking, mock test
- [ ] T27.4 He tests it
