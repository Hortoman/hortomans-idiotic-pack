# Mount whistle

**Goal:** an item that brings your tamed mounts to you. · **Row:** T26 · **What he said:** "Go planning 1 and 2" (2026-12-28). Planning only; building waits for his word.

## Plan (my proposal)

- A tamed mount is written down when tamed or ridden: its id, kind, place and dimension (a player property).
- Blowing the whistle: a loaded mount is moved beside you. A far one is not loaded, and a script cannot fetch it: keep a small ticking area on its last place, wait for it to appear, move it, remove the area.
- A mount that is gone (dead) drops off the list. Water mounts come only to water; big ones need room.
- Across dimensions: no.

## Tasks

- [ ] T26.1 His answers (below)
- [ ] T26.2 Remember tamed mounts (`scripts/mounts.js`)
- [ ] T26.3 Whistle item, recipe, calling near and far, mock test
- [ ] T26.4 He tests it: the far call is the risky part
