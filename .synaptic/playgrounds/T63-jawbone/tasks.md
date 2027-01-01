# The Evil Fucking Skeleton

**Goal:** the skeleton of his picture as an ordinary enemy that thinks: one mob in several kinds. First called the Jawbone, which is now the name of the first kind. · **Owner:** him (looks, feel), me (building) · **Row:** T63 · **Recipe:** [mob recipe](../../knowledge/building/mob-recipe.md)

## Specs

- S1, his words (2027-01-01): "Use our gross texturing tools to create a skeleton enemy that looks like this. Wont be a boss but will have a basic enemy ai where he will not just at you but calculate how and when to do one of its two moves, a light and a heavy one. Hed carry a donkeys jaw and the most important part is getting the gaze right then building the rest".
- S3, his words on round 1 (2027-01-01): "His eyes should be half covered by his brows at any angle you look, and his proportions should be 7-9 heads tall, not 4. His animations are quite human but he doesnt feel pain nor the need to raise his guard. Make him drag his weapon around and attack out of instinct. Also make his color palette match his weapon, it makes no sense for him to be monocrome, it was just the refference i had".
- S4, his words on round 2 (2027-01-01): "Make the chest a bit narrower and the elbows move to the sides more when doing movements as they clip the body a bit awkwardly. Add an animation for when youre getting too ganged up by other enemies so he points, laughs and does pushups until youre free to target him".
- S5 (2027-01-01): "now make a broken femur spear version, one using his own missing arm and one that crawls without legs".
- S6 (2027-01-01): "Add an animation for when you one hit kill a mob in front of them where they go \"pfff fuck this\" throw away their weapon and leave, when they leave the players view they despawn, only happens sometimes".
- S7 (2027-01-01): "Theyll ship as one mob with variants and it will be named \"evil fucking skeleton\" and populate babel and more places". He asked for ideas for more variants: P56.
- S8 (2027-01-01), with a clip of himself, 1.5 s: "This movement for the give up animation". What he does in it: the hand is up beside the face, elbow out, wrist loose, face screwed up; a touch back; the whole arm slapped down and out in two pictures; the head goes round with it, then the shoulders, then the feet, and he walks off without looking back. The clip itself is not kept here.
- S9 (2027-01-01): "Make piggyback as just a composite of the two earlier versions. The heap as another version just a way to spawn. Ribs is a stronger enemy and separate species and marrow is so too. Add one that is just a head on some legs and it skids around without actually doing anything but its fast as fuckkk and has a cartoony animation where his nonexistent eyes appear and bulge out of his head when caught unaware by you from the back or while hes asleep".
- S10 (2027-01-01): "Carefully adjust the animations and ai".
- S11 (2027-01-01): "Make all skeletons capable of throwing their weapon and then do the rib thing, using them as daggers. Make the spare arm skeleton mock animation have him attempt to point while doing the pushups and after a wile coyote short second he realizes he has no grip and falls flat then gets up embarrassed, make the legs skeleton grasp its head with its feet as if it were hands when hes shocked. Build the marrow skeletons that are calcinated and visibly still enkindled like an ember through glowing cracks but not before listing me some ideas for another set of weapons (there would be the same behaviours and variants as regular evil fucking skeletons, theyd just be stronger and immune to fire, crumbling into embers on death)".
- S12 (2027-01-01): a second mockery for all but the Legs: point, laugh, the weapon held in front of the hips, or with ribs the hands on the chest, while the hips weave from side to side; "make it so the hand follows the hip placement"; "also one where they moon the player while bending their knees".
- S2, what the picture shows: a skull in black and white, half burnt black, a tall cracked forehead, hung forward; the eyes look up from under a brow that falls to the nose, one eye wider open than the other; a crooked grin. Only head and shoulders: everything below the collarbones is my guess.

## Tasks

- [x] T63.1 (S1, S2) The gaze first, then the body and the jaw · `tools/jawbone/`, [picture](../../../tools/jawbone/pictures/jawbone.jpg). [Live page](https://claude.ai/artifact/Xdb7yjrUBzesY4Bev2rWVT), his own
- [x] T63.2 The clips · `tools/jawbone/jawmoves.py`
- [x] T63.3 (S1) Two blows and a mind that weighs them, in the pack's files: entity, script, spawn, egg, dance, portrait · on the branch **`hold/jawbone`**, `jawbone_test` (mock only, now `evil_skeleton_test`)
- [x] T63.7 (S3) Round 2: lid over half the iris, 7.7 heads, the jaw's colours, every move and the script done again · `tools/jawbone/`, `jawbone_test`
- [x] T63.8 (S4) Round 3: ribs a fifth narrower, elbows out, mockery · `jawmoves.py` (`mock`, `rise`, `clip`), `gang` in the script, `jawbone_test`
- [x] T63.9 His word (2027-01-01): "The light attack is fucked still". Done again from nothing, as a sweep with a long arm · `sweep`, `through_him` in `jawmoves.py`
- [x] T63.10 (S5, S7) Three more kinds and one mob of four: `qol:evil_skeleton`, `qol:kind` 0 to 3 · `cousins.py`, `cousinmoves.py`, `scripts/evil_skeleton.js` (`KINDS`), `evil_skeleton_test`
- [x] T63.11 (S6) The sulk · clips `quit`, `leave`; `impressed`, `watched` in the script
- [x] T63.12 (S7) Babel, every floor; caves of every land; dry lands at night
- [x] T63.14 (S8) The sulk done again after his clip · `quit` in `jawmoves.py` and `cousinmoves.py`; the clip turns skull and shoulders ahead, the script turns the feet (`QUIT.turn`, `away`)
- [x] T63.15 (S9) The pile, the pair, the head on legs · `tools/jawbone/extras.py`; `HEAP`, `RIDE`, `mate`, `leggy` in the script, all in `evil_skeleton_test`
- [x] T63.17 (S10) Every join between two clips and every pace measured, the mind watched in long mock fights · `seams.py`; `learn`, `fellows`, `keep`, `LOST`, `free` in the script
- [x] T63.18 (S11) The throw, the ribs as daggers, the fall of the Spare Arm, the feet on the head · `ribs.py`, `mocks.py` (`oops`), `extras.py` (`boo`); `hurl`, `flyStep`, `RIBS` in the script; entity `qol:evil_thrown`
- [x] T63.19 (S12) The dance and the moon, each in turn with the push-ups · `mocks.py`, `MOCKS`
- [ ] T63.16 (S11) Marrow: he picks the weapons first (P56)
- [ ] T63.13 (S7) "more places": he says which (monster rooms, the hell under Mars, the cenote, a raid)
- [ ] T63.4 He looks at the four and says go; then `hold/jawbone` goes into a version
- [ ] T63.5 The official server: not tried, this session could not reach it
- [ ] T63.6 He tests it in the game. Look at: do the eyes shine at night and reach you before the skull does; is the lunge as far as it looks; do his feet slide while he hauls himself; is 12 for the heavy one right; does the rider of a pair sit on the shoulders and not in the air; does the sulk turn without a jerk; do the eyes of the Legs grow; does the Legs stay on the floor at that speed

## How he thinks

`judge()` in `scripts/evil_skeleton.js`, pure: chance to land (where you will be when the blow arrives, sidestep, whether you look at him) x harm, a miss hardly counts, he fears nothing. Nothing good enough: he hauls himself on, stops dead, stares; his hunger grows with each tick. The heavy one is two clips: up, where he holds it until you are in reach (at most 1.3 s, then it falls anyway), and down.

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
- L13 [2027-01-01] My choices: 3 in 10 for the sulk, only for a victim of 8 health or more, seen within 14 blocks and in front of him; the thrown weapon becomes a plain bone on the ground; "pfff, fuck this" stands over his head, the sound is a villager's "no" an octave down; health 36, 30, 30, 22; the Legless trips, the Spare Arm throws, the Thighbone reaches.
- L14 [2027-01-01] **His own arm as a club** is the same paint and the same bones, hung on the other hand; forearm and hand are a rope (`Strands`). Whatever hangs on a rope must be turned again AFTER the rope: the fingers floated in the air until then. The same for a weapon that is thrown.
- L15 [2027-01-01] **The clock in the files** (a timer that calms one whose script is gone) was 12 s and would have broken off the push-ups. Now 120 s, and the script looks every second whether he still does what it meant. No mock had asked.
- L16 [2027-01-01] A thrown weapon leaves by scale 0 in the clip, no second model, no part switched off.
- L17 [2027-01-01] **A turn in two halves:** a clip that turns him right round would snap back at its end, and a script that turns him cannot send the head first. So the clip holds only what runs AHEAD of the feet (`ahead_`) and is straight again at the end; the script turns the entity. `whole_sulk` puts the two together, only to look at.
- L18 [2027-01-01] A thing that is thrown low goes through the floor: seen by `live.py --weigh`, not by eye. Now it is lifted by what its lowest corner lacks.
- L19 [2027-01-01] The gaze (`look`) is turned down by `v.lw` in clips that own the skull, or he would stare at you over his shoulder while he leaves.
- L20 [2027-01-01] My choices: the lower one of a pair does not strike, mock or sulk, because the upper one sits on a fixed seat and would hang in the air when he lunges; the Legs have 14 health, no damage, wake from a blow too; the pile also gets up when you turn your back. Eyes: the bones have size 0 in every clip but `boo`, and are switched off outside it.
- L21 [2027-01-01] **Strips hide what happens between clips.** `seams.py` found: the forearm twisted 88 degrees in and out of the light blow (the elbow's direction was not blended with the hand's), the rope of the torn-off arm began anew in the second half of the heavy blow (137 degrees), and the Legs pedalled BACKWARDS, which no single picture shows. Now 4, 0, and forwards at 11.7 blocks a second, the script makes 11.
- L22 [2027-01-01] Pace after the law measured on the Therizinosaurus (43 x movement squared): walk .80 and chase 3.37 fit what was drawn; the Legless crawled 1.9 and was chasing at 3.4: now .25 (2.7) and the clip 1.4 times as fast; leaving 1.24 against .86: now .83 of it. Calculated, not measured on him.
- L23 [2027-01-01] **The mind, seen in the mock log:** against one who stands still he struck every 48 ticks like a clock and used the heavy one once, then never. Now: light ones in a row make him want the heavy one (at most 4 in a row), a breather of random length, a blow that misses is used less and comes back after ten seconds a step (forgotten on the clock of its own misses, not of every blow).
- L24 [2027-01-01] My choices: several of them do not strike in the same moment and spread sideways, never back; the spear stops 2.6 blocks away; running away from him makes him chase again instead of staring; twelve seconds of walls and he gives up; a second player who hits him from close by becomes his target; no step into lava, fire, magma or cactus. The Legs pick an open way, nod off and wake in clips of their own, rest and sleep less.
- L25 [2027-01-01] **The rib is in the files twice,** in the chest and in the fist; the property `qol:arms` (0 weapon, 1 nothing, 2 one rib, 3 two) says which is drawn. So every clip there was works with ribs too; only what looks different has a second clip (`d_`).
- L26 [2027-01-01] **A hand that belongs to the hips** is set from the pelvis after the pelvis is set (`on` in `mocks.py`), not by keys of its own: it cannot lag.
- L27 [2027-01-01] What a fist holds besides the weapon must be kept out of `unseen`, or it is cut away as hidden behind the weapon.
- L28 [2027-01-01] My choices: one throw each; damage 7, 9, 5, 6; the thrown weapon cannot be picked up; the rider of a pair does not throw. The limp arm in the dance of the Spare Arm came out by itself and stayed. The moon of the Legless is the weakest: he has little to show. The clips of this mob are now 2.2 MB, the hydra has 7.4.
