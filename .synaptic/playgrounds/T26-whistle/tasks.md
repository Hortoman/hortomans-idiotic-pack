# Mount whistle

**Goal:** an item that brings your tamed mounts to you. · **Row:** T26 · **What he said:** "Go planning 1 and 2" (2026-12-28). Planning only; building waits for his word.

## His answers (2026-12-28, typos tidied)

"A simple whistle calls the last used; crouch and whistle opens the mount menu. Only name-tagged mounts, to associate to a single player." Recipe: "bone and nugget, copper and gold, two variants, one for each tier (Alfaro is working on animal tiers; both work for all as placeholder)."

So: use = call the last one ridden; crouch + use = menu; only mounts with a name tag, each belonging to one player. Two whistles, bone + copper nugget and bone + gold nugget, both calling every mount until the tiers exist.

## Plan (my proposal, to be read with his answers above)

- A tamed mount is written down when tamed or ridden: its id, kind, place and dimension (a player property).
- Blowing the whistle: a loaded mount is moved beside you. A far one is not loaded, and a script cannot fetch it: keep a small ticking area on its last place, wait for it to appear, move it, remove the area.
- A mount that is gone (dead) drops off the list. Water mounts come only to water; big ones need room.
- Across dimensions: no.

## Tasks

- [x] T26.1 His answers (above)
- [x] T26.2 Remember tamed mounts (`scripts/whistle.js`)
- [x] T26.3 Whistle items, recipes, calling near and far (2.49.0, `make_whistle.py`, `tests/whistle_test.mjs`). "Go then", 2026-12-28
- [ ] T26.4 He tests it: the far call is the risky part
