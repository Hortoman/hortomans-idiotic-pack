# Field guide

**Goal:** a book that fills in each animal once met, with its food and how to tame it. · **Row:** T27 · **What he said:** "Go planning 1 and 2" (2026-12-28). Planning only; building waits for his word.

## His answers (2026-12-28)

Seen gives name and look, taming reveals the rest. "Give ideas on how to find out the taming method other than seeing it." Animals only.

Rejected (2026-12-28): clues by watching, loot pages, food reactions, a trader. His words: "None of those ideas are too practical, as some mobs have complex methods and obtaining pages won't cut it when there's hundreds of mobs."

**His pick (2026-12-28), instead of the spyglass and of "seen, then taming":** "Surviving crouched next to the animal with tome in hand for a period of time should suffice, maybe a progress bar to indicate it is working." The full page, taming steps included, then fills in.

My choices, unless he says otherwise: within 4 blocks, about 10 seconds, progress bar on the action bar; getting hit does not reset it, standing up or walking off does.

## Plan (my proposal)

- An item that opens a menu (the pack already uses menu forms): a list of animals, unmet ones shown as "???", a count at the top.
- A page per animal: size, where it lives, food, how to tame and ride, one line about it.
- "Met" is noticed by script when you are near one; kept per player.
- The facts are generated from the pack's own files (like `make_zoo.py`), so new animals appear by themselves; a test fails when a text is missing.

## Tasks

- [x] T27.1 His answers: unlocking, contents and how a page is earned
- [ ] T27.2 Generator of the facts, and the written lines
- [ ] T27.3 Book item, menu, "met" tracking, mock test
- [ ] T27.4 He tests it
