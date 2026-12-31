# T48: overlays on the screen

**Goal:** two hand clips over the screen while you stand idle, and a face for a moment when a deadly fall did not kill you. · **Row:** T48 · **Idea:** P4

## His order (2026-12-30, 19:05), tidied

- Take the green out of his video, divide it into smoking and drinking, lay them over the screen when idle, for example when standing still for land to load.
- When a player jumps from a height and the fall damage is negated for any reason (into a mount, a cushion, a vehicle, water, also bed, hay and so on, if it saved him from death): flash his picture for 0.3 s with a short fade at the end.
- **Tell him how first; he gives the green light before anything is pushed.** Ask where the text was unclear.

## What I found

- Video: 640x360, 30 pictures a second, 25 s, silent. Three parts: drink 0.87 to 7.64 s, smoke 8.58 to 17.08, breath of smoke 17.98 to 24.26. Green is (39, 219, 0); `tools/overlay/make.py` cuts it, smoke stays half clear.
- At 320x180 and 10 a second: 213 pictures, 2.7 MB in the pack, 49 MB of memory if all is loaded, less once cropped.
- Pieces that exist: stillness for each player in `rush.js`; full-screen picture by a token in the subtitle (`screenfx.js`, `hud_gen.py`, `qol_flash`).
- The game's own files play picture strips with `flip_book`. Not used in the pack yet: try that first.
- The film, the picture and their frames are not in this repository until he says yes: it is public.

## His answers (2026-12-30, 19:15)

Green light: build and release, clip and picture may be in the public repository. Face: **any total negation, and any partial one that would otherwise be lethal.** Hands: any time he stands still for 8 s; which clip is random.

## Built, 2.89.0

- [x] T48.1 Pictures · `tools/overlay/make.py` (source in `source/`), 213 frames, 10 a second, three sheets under 2048, 2.3 MB. **Not a `flip_book`:** every frame is a control of its own with a code in the subtitle, as the compass does, which is proved on his phone
- [x] T48.2 Hands · `scripts/overlays.js` (`idleStep`), stillness from `rush.js`
- [x] T48.3 Falls · `overlays.js` (`fallTick`): only what goes down faster than .35 a tick counts; damage expected = blocks - 3; what the fall really took comes from `entityHurt`
- [x] T48.4 Switches `idleHands`, `fallFace`; `overlays_test.mjs`; `tools/overlay/screen.py` draws the screen from the HUD file
- [ ] T48.5 (him) T3.111

**2.89.2, his word (19:26):** at least 2 hearts of damage avoided (`LEAST`, 7 blocks), also for a fall that would have killed.
**Same version:** the chain counts only in the last block of a fall, not at every swing. At high speed that is the last tick before the ground, up to 4 blocks (`lastMoment`).

My choice: 30 s of rest between clips, the face at most once in 3 s, nothing over menus, the big map or event banners.

**2.91.1, his test (2026-12-30, 21:09):** the clips work great. Two orders: the face came with **any** fall, only saves should show it; and his own hand should be hidden while a clip runs.
- Face: "no damage was heard of" is no proof in the game (a stutter in the air ended the fall early, the damage can be told late; which of the two it was is my guess). Now `cushion()` must name what caught him, a fall ends only on ground, water, a mount or a cushion, and his hearts are a second witness. Armour is no save (my choice). A mace blow or a wind charge that cancels a fall shows nothing: no block to see.
- Hand: the earlier word "the game does not let a pack hide it" was wrong. An animation played on the player reaches the first person arms and can ask `variable.is_first_person`: `qol_idle_hand.animation.json`. A `stopExpression` brings the hand back on his own device at the first step.
