# The Jawbone

**Goal:** the skeleton of his picture as an ordinary enemy that thinks. · **Owner:** him (looks, feel), me (building) · **Row:** T63 · **Recipe:** [mob recipe](../../knowledge/building/mob-recipe.md)

## Specs

- S1, his words (2027-01-01): "Use our gross texturing tools to create a skeleton enemy that looks like this. Wont be a boss but will have a basic enemy ai where he will not just at you but calculate how and when to do one of its two moves, a light and a heavy one. Hed carry a donkeys jaw and the most important part is getting the gaze right then building the rest".
- S3, his words on round 1 (2027-01-01): "His eyes should be half covered by his brows at any angle you look, and his proportions should be 7-9 heads tall, not 4. His animations are quite human but he doesnt feel pain nor the need to raise his guard. Make him drag his weapon around and attack out of instinct. Also make his color palette match his weapon, it makes no sense for him to be monocrome, it was just the refference i had".
- S4, his words on round 2 (2027-01-01): "Make the chest a bit narrower and the elbows move to the sides more when doing movements as they clip the body a bit awkwardly. Add an animation for when youre getting too ganged up by other enemies so he points, laughs and does pushups until youre free to target him".
- S2, what the picture shows: a skull in black and white, half burnt black, a tall cracked forehead, hung forward; the eyes look up from under a brow that falls to the nose, one eye wider open than the other; a crooked grin. Only head and shoulders: everything below the collarbones is my guess.

## Tasks

- [x] T63.1 (S1, S2) The gaze first, then the body and the jaw · `tools/jawbone/`, [picture](../../../tools/jawbone/pictures/jawbone.jpg). [Live page](https://claude.ai/artifact/Xdb7yjrUBzesY4Bev2rWVT), his own
- [x] T63.2 The clips · `tools/jawbone/jawmoves.py`
- [x] T63.3 (S1) Two blows and a mind that weighs them, in the pack's files: entity, script, spawn, egg, dance, portrait · on the branch **`hold/jawbone`**, `jawbone_test` (29 ok, mock only)
- [x] T63.7 (S3) Round 2: lid over half the iris, 7.7 heads, the jaw's colours, every move and the script done again · `tools/jawbone/`, `jawbone_test`
- [x] T63.8 (S4) Round 3: ribs a fifth narrower, elbows out, mockery · `jawmoves.py` (`mock`, `rise`, `clip`), `gang` in the script, `jawbone_test`
- [x] T63.9 His word (2027-01-01): "The light attack is fucked still". Done again from nothing, as a sweep with a long arm · `sweep`, `through_him` in `jawmoves.py`
- [ ] T63.4 He looks at round 4 and says go; then `hold/jawbone` goes into a version
- [ ] T63.5 The official server: not tried, this session could not reach it
- [ ] T63.6 He tests it in the game. Look at: do the eyes shine at night and reach you before the skull does; is the lunge as far as it looks; do his feet slide while he hauls himself; is 12 for the heavy one right

## How he thinks

`judge()` in `scripts/jawbone.js`, pure: chance to land (where you will be when the blow arrives, sidestep, whether you look at him) x harm, a miss hardly counts, he fears nothing. Nothing good enough: he hauls himself on, stops dead, stares; his hunger grows with each tick. The heavy one is two clips: up, where he holds it until you are in reach (at most 1.3 s, then it falls anyway), and down.

## Log

- L1 [2027-01-01] My choices, not his: the name, 36 health, 5 and 12 damage, deserts, badlands and savannas in the dark, drops, one version and not three, because his picture is one exact face.
- L2 [2027-01-01] No version and not on main: the last word on releases was to wait for Alfaro's sign.
- L3 [2027-01-01] Round 1: 2,771 faces (the phone was tried up to 2,550), 31 bones, sheet 1024 x 352. Files read back within .23 units.
- L4 [2027-01-01] The eyes were perfect close up and gone at ten blocks: a wider ring, lower in the socket, and they shine (`glow`). Judge a gaze at 4 pixels a unit too.
- L5 [2027-01-01] First numbers hit at 3.4 blocks, the jaw reaches some 1.3: shorter reach, longer lunge.
- L6 [2027-01-01] Idea, not built: the jaw as a rare drop, a light and a heavy swing for the player. He has not asked.
- L7 [2027-01-01] **Half covered from every side:** a brow in front of the eye cannot do it, whoever looks from below sees past it. The lid is a shell with the same middle as the eyeball, and its edge runs through the middle of the iris. So the eye may turn sideways under it, never up or down: that the skull does.
- L8 [2027-01-01] **Not human:** out went breathing, guard, flinch, wind-up, circling, springing back. In came: the skull steady while the body is hauled, stillness and then a jerk, one arm a rope, and the end of the jaw on the ground in every picture where he does not strike.
- L9 [2027-01-01] 2,510 faces, 31 bones, sheet 512 x 512 (1 MB): the smaller head made him lighter. 2.3 blocks tall upright, he stoops to about 2.1. Reach measured in the clips: 1.4 and 1.8 blocks.
- L10 [2027-01-01] **Arms in the ribs, measured:** `clip` sees the ribs as an egg in the frame of the chest. Round 2 stood 2.6 units deep in the light blow, a little in walk, run and stalk; round 3 in none. The shoulders stayed where they were.
- L11 [2027-01-01] My choices for the mockery: three others within 6 blocks start it, one or none ends it, he watches from up to 12 blocks, eight seconds of earnest before the next time; who hits him ends it at once. A laughing Jawbone does not count as one of the gang, so of four at least one laughs and the rest work. His laugh is the witch's, an octave down. In the game to look at: does `target` tell who the others are after.
- L12 [2027-01-01] **What was wrong with the light blow,** seen only when every second picture was laid side by side from three sides: the arm folded like a wing at hip height, the left hand on the hip, the jaw through his own thigh on the way back. The check of the arms said "0" and was right, and the blow was still bad. So: **look at the whole strip of a blow before showing it,** numbers only after. Now the path is written as angles round the shoulder (arm, and the jaw trailing behind it), not as points for the wrist; the jaw goes back the way it came, round the front.
