# The Jawbone

**Goal:** the skeleton of his picture as an ordinary enemy that thinks. · **Owner:** him (looks, feel), me (building) · **Row:** T63 · **Recipe:** [mob recipe](../../knowledge/building/mob-recipe.md)

## Specs

- S1, his words (2027-01-01): "Use our gross texturing tools to create a skeleton enemy that looks like this. Wont be a boss but will have a basic enemy ai where he will not just at you but calculate how and when to do one of its two moves, a light and a heavy one. Hed carry a donkeys jaw and the most important part is getting the gaze right then building the rest".
- S2, what the picture shows: a skull in black and white, half burnt black, a tall cracked forehead, hung forward; the eyes look up from under a brow that falls to the nose, one eye wider open than the other; a crooked grin. Only head and shoulders: everything below the collarbones is my guess.

## Tasks

- [x] T63.1 (S1, S2) The gaze first, then the body and the jaw · `tools/jawbone/`, [picture](../../../tools/jawbone/pictures/jawbone.jpg). [Live page](https://claude.ai/artifact/Xdb7yjrUBzesY4Bev2rWVT), his own
- [x] T63.2 Eight clips · `tools/jawbone/jawmoves.py`
- [x] T63.3 (S1) Two blows and a mind that weighs them, in the pack's files: entity, script, spawn, egg, dance, portrait · on the branch **`hold/jawbone`**, `jawbone_test` (29 ok, mock only)
- [ ] T63.4 He looks at the gaze and says go; then `hold/jawbone` goes into a version
- [ ] T63.5 The official server: not tried, this session could not reach it
- [ ] T63.6 He tests it in the game. Look at: do the eyes shine at night and reach you before the skull does; is the lunge as far as it looks; does he slide while he circles; is 12 for the heavy one right

## How he thinks

`judge()` in `scripts/jawbone.js`, pure: chance to land (where you will be when the blow arrives, sidestep, whether you look at him) x harm, less the price of a miss. Best under his patience: he circles on; the patience shrinks with each tick. The heavy one is two clips: up, where he holds it until you are in reach (at most 1.3 s, then it was a feint), and down.

## Log

- L1 [2027-01-01] My choices, not his: the name, 36 health, 5 and 12 damage, deserts, badlands and savannas in the dark, drops, blood on the jaw as the only colour he has, one version and not three, because his picture is one exact face.
- L2 [2027-01-01] No version and not on main: the last word on releases was to wait for Alfaro's sign.
- L3 [2027-01-01] 2,771 faces (the phone was tried up to 2,550), 31 bones, sheet 1024 x 352. Files read back within .23 units.
- L4 [2027-01-01] The eyes were perfect close up and gone at ten blocks: a wider ring, lower in the socket, and they shine (`glow`). Judge a gaze at 4 pixels a unit too.
- L5 [2027-01-01] First numbers hit at 3.4 blocks, the jaw reaches some 1.3: shorter reach, longer lunge.
- L6 [2027-01-01] Idea, not built: the jaw as a rare drop, a light and a heavy swing for the player. He has not asked.
