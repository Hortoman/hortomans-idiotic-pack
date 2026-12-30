# T48: overlays on the screen

**Goal:** two hand clips over the screen while you stand idle, and a face for a moment when a deadly fall did not kill you. · **Row:** T48 · **Idea:** P4

## His order (2026-12-30, 19:05), tidied

- Take the green out of his video, divide it into smoking and drinking, lay them over the screen when idle, for example when standing still for land to load.
- When a player jumps from a height and the fall damage is negated for any reason (into a mount, a cushion, a vehicle, water, also bed, hay and so on, if it saved him from death): flash his picture for 0.3 s with a short fade at the end.
- **Tell him how first; he gives the green light before anything is pushed.** Ask where the text was unclear.

## What I found

- Video: 640x360, 30 pictures a second, 25 s, silent. Three parts: drink 0.87 to 7.64 s, smoke 8.58 to 17.08, breath of smoke 17.98 to 24.26. Green is (39, 219, 0); `tools/overlay/key.py` cuts it, smoke stays half clear.
- At 320x180 and 10 a second: 213 pictures, 2.7 MB in the pack, 49 MB of memory if all is loaded, less once cropped.
- Pieces that exist: stillness for each player in `rush.js`; full-screen picture by a token in the subtitle (`screenfx.js`, `hud_gen.py`, `qol_flash`).
- The game's own files play picture strips with `flip_book`. Not used in the pack yet: try that first.
- The film, the picture and their frames are not in this repository until he says yes: it is public.

## Plan

- [ ] T48.1 One strip as `flip_book` in the HUD, started by a token
- [ ] T48.2 Idle: counts stillness, plays, any move ends it at once
- [ ] T48.3 Fall: highest point since the feet left the ground, minus 3, against the health at landing; alive two ticks later means saved, whatever saved him
- [ ] T48.4 A switch for each in the menu, mock tests, release
- [ ] T48.5 (him) game test
