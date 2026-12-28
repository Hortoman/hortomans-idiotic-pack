# Field guide

**Goal:** a book that fills in each animal once met, with its food and how to tame it. · **Row:** T27 · **What he said:** "Go planning 1 and 2" (2026-12-28). Planning only; building waits for his word.

## His answers (2026-12-28)

Seen gives name and look, taming reveals the rest. "Give ideas on how to find out the taming method other than seeing it." Animals only.

Rejected (2026-12-28): clues by watching, loot pages, food reactions, a trader. His words: "None of those ideas are too practical, as some mobs have complex methods and obtaining pages won't cut it when there's hundreds of mobs."

**His pick (2026-12-28), instead of the spyglass and of "seen, then taming":** "Surviving crouched next to the animal with tome in hand for a period of time should suffice, maybe a progress bar to indicate it is working." The full page, taming steps included, then fills in.

**His study rules (2026-12-28, 08:40, tidied), replacing my starting numbers:** "Make it a direct relation of distance: slow progress at 20, medium at 10 and max at 3, changing gradually. Taking damage from the animal punishes by halting for a little while; not fulfilling the requirements (not holding the book or leaving the range) makes it drop gradually. The book has to be on that species' page, to prevent investigation on every nearby animal. Already unlocked methods bypass it so no redundancy happens."

My numbers for it: full page in about 10 s at 3 blocks or closer, 20 s at 10, 60 s at 20, smooth in between; a hit halts 3 s; progress drains over about 20 s; standing up counts as not fulfilling. My reading of the last sentence: a species already unlocked is never studied again.

**His order to build (2026-12-28):** a page per animal, undiscovered ones blank; seen ones that cannot be tamed show a complete page; tameable ones show only name and picture and an Investigate button, which starts the investigation on a boss bar; all info after it. (My reading: his first "can be tamed" meant "cannot".)

My choices when building: the item is called Tome, book + feather; 35 animals (no aliens, probes, astronauts or idiots); male mantis shares the female's page; seen = within 24 blocks and in front of you.

## Plan (my proposal)

- An item that opens a menu (the pack already uses menu forms): a list of animals, unmet ones shown as "???", a count at the top.
- A page per animal: size, where it lives, food, how to tame and ride, one line about it.
- "Met" is noticed by script when you are near one; kept per player.
- The facts are generated from the pack's own files (like `make_zoo.py`), so new animals appear by themselves; a test fails when a text is missing.

## Tasks

- [x] T27.1 His answers: unlocking, contents and how a page is earned
- [x] T27.2 Generator of the facts and written lines: `make_tome.py` (also draws the pictures from the models)
- [x] T27.3 Tome item, pages, seen tracking, investigation: `tome_test` passes (2.50.0)
- [ ] T27.4 He tests it
- [ ] T27.5 Pictures with loose feet, crossed wings or hidden legs: `matrix()` in `make_tome.py` turns boxes the wrong way sideways, because the model files mirror x and the drawer does not. It should be `(-rx, ry, -rz)`; then draw all the pictures again. Tried outside this repository, 2026-12-28; goes with the next release
