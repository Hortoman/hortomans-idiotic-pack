# Humbaba

**Goal:** the boss on top of Babel. · **Row:** T11 · **Status:** phase 1 rebuilt on a skeleton with inverse kinematics 2026-12-30, waits for his word; design only · **Recipe:** [mob recipe](../../knowledge/building/mob-recipe.md)

## Specs

His request of 2026-12-23, tidied:

- S1: arena on top of Babel. Starts as a statue; an offering gets it struck by lightning and it wakes.
- S2: three phases: **Immortal Humbaba**, **Flayed Humbaba**, **Demon Humbaba**.
- S3: phase 1: big green giant; the head is two tilted cubes turning in opposite directions, like moving viscera.
- S4: phase 2: freezes, takes another bolt, completely skinned, enraged.
- S5: phase 3: another bolt; white and red like a fresh corpse; the head is the flat, horrifying skull of his picture. **No limbs** (2026-12-24; it replaces the earlier "wither's body").
- S6: fight: from melee to wither-like. Four netherite-sword projectiles follow it; once the four exist, he and the swords swoop at the player like phantoms. Swords have little health and killing them hurts the boss.
- S7: drops a broken hilt: hilt + chain + netherite ingot = [chainsword](../../knowledge/game/chainsword.md).
- S8: music: phase 1 "Raining Blood" (song, lightning and spawn together); phase 2 "Blood and Thunder" from its 1:30; phase 3 "Repulsive in Its Splendid Beauty" (Crowbar). He has to attach the audio.

## His new brief (2026-12-29), replaces S3 to S5 where they differ

The green giant was dropped. Use his model sheet (`images/refs_humbaba_phase1_2.jpg`) and the remodel tools. Behaviour comes later.

- Phase 1: a humanoid but demonic beast, entrails for a face, twisted antelope horns. In brutality and bleakness like Saturn Devouring His Son: hunched, pale, famished, dehumanized.
- Phase 2: flayed; arms and legs stripped of flesh, eviscerated.
- Phase 3: unrecognizable, a mangled jumble of bone and flesh animated by hatred and malice.
- Phases 2 and 3 fit inside phase 1, for consistency and for a damage mechanic: attacking moves one body part to the next phase and shows the damaged interior.

## The fight as it stands (2026-12-29; replaces S2, S3 to S6 where they differ)

- Arena on top of Babel; statue, offering, lightning (S1). About 6 blocks tall.
- Phase 1 starved; phase 2 flayed; phase 3 bones held up by stilts from a ground shadow, broken hilt in its one hand, chains the player like Roadhog; phase 4 the true demon, symmetric and whole, phase 1 agility, chainsword, unbridled anger.
- Damage: a hit moves the aimed body part on to the next phase's look.
- Scrapped: green giant, cube head, flying skull, netherite swords.
- Kept from before, not reconfirmed: the drop (broken hilt, S7) and the music (S8, three songs).
- The sword (phases 3 and 4): the broken hilt, with energy filling the missing blade.
- Moves: phases 1 and 2 share a set inspired by the Blood-starved Beast; phase 3 tries to chain you so the grab of phases 1 and 2 lands more often; phase 4 returns to the first set plus the chain grab, with less hesitation between moves. He picks from `tools/humbaba/pictures/moves_1.png`, `moves_2.png` (A swipes, B lunge, C grab and bite, D frenzy, E skitter back, F gore burst).
- Before the fight: Babel's ambience is a song he links, until the offering is made. Then each phase start brings the next song (S8).
- Offering: four item frames already waiting; he fills them in any order with one of each: Dark Pact (his "dead pact"), kippah, Mecca block, Communion. All four exist in the pack. Scripts are not known to read a frame's contents: count the item when he puts it in by clicking.
- Not decided: phase changes, health, the phase 4 song. The ambience link did not arrive (2026-12-29).

## Tasks

- [x] T11.1 Three directions · `design/humbaba_sheet.py`, `images/humbaba_round1.png`
- [x] T11.2 He picks · A, his own sheet (`images/refs_humbaba_phase1_2.jpg`), 2026-12-24
- [ ] T11.3 Draw the phase 3 skull. His picture stays out of the repository
- [ ] T11.4 Models of the three phases from one skeleton
- [ ] T11.5 Talk the fight through with him
- [ ] T11.6 Build, one phase at a time
- [ ] T11.7 He tests it

## Log

- L1 [2026-12-24] What the sources say: guardian of the Cedar Forest appointed by Enlil; clay masks draw his face as coiled entrails; seven radiances protect him and are taken before he dies; "his voice is flood, his speech fire, his breath death".
- L2 [2026-12-24] Not chosen, reusable: B the cedar giant (hunched, cedar boughs); C the mask (seven radiances as seven pieces of armour to break).
- L3 [2026-12-24] Until he exists, the hilt comes from Cheats > Give items.
- [2026-12-29] Phase 1 drawn, waits for his word: `tools/humbaba/humbaba.py` (bone, flesh and skin on the same joints), pictures beside it. Not in the pack. Boxes: skin 350, flesh 177, bone 151; all three together pass the 430 the remodel guide allows, so trim before building. Phase 3 as drawn in `inside.png` is only the bare bones, not the jumble. Scripts are not known to get the hit place: which part breaks would have to come from the attacker's aim.
- [2026-12-29] His answers: the first drawing was a good idea but must reach the Therizinosaurus standard (`tools/therizinosaurus`); about 6 blocks tall; a part breaks where the player aims.
- [2026-12-29] Redrawn to that bar (denser, painted skin, round joints, new face, two poses): skin 745 boxes. Too heavy to build: cut to about 430 first (the Therizinosaurus has 440). Waits for his word on the look.
- [2026-12-29] His words on the second drawing: "pretty good"; wants it truly demonic, uncanny and unnatural (the slump was biomechanical, it should all look wrong); a fish-like jaw, like the viperwolves of Avatar or gelada macaques, gummy, prominent teeth poking out from under the facial tendrils; the face not flat like a mask; keep the penetrating eyes and the emaciated look.
- [2026-12-29] Third drawing: wrung spine, one shoulder high, cocked head, mismatched arms (one with an elbow too many), mismatched legs, deep underslung jaw. Skin 804 boxes (must come down to about 430 before building; the cocked, wrung shape must survive it). Waits for his word.
- [2026-12-29] His words: "Posture is cool"; optimize a bit; take the mane out and make it shaggy with tendrils like the Blood-starved Beast of Bloodborne. Done as his own thing: peeled strips, sheets and cords off the back, arms and hips. Skin 572 boxes (from 804); 430 is still the mark before building. Waits for his word.
- [2026-12-29] His words: "A bit more obvious as entrails so you can make them thicker and less detailed". Done: fat loops and loose ends of gut in place of the strips; face coils thicker. Skin 496 boxes (mark: about 430). Waits for his word.
- [2026-12-29] "Continue": phase 2 drawn inside phase 1 (same calls replayed in `humbaba.py`): flayed muscle, arms and legs to the bone, belly opened and spilling. 274 boxes. `pictures/phase2_beside.png` and `phase2.png`. Waits for his word on both; phase 3 next, the unrecognizable jumble.
- [2026-12-29] His words on phase 2: "Very good"; bones wet and bloody "like the gmod skeleton"; make phase 3: empty eye sockets, missing limbs, the rest broken and dangling, slumped and slack-jawed, one horn snapped, kept afloat by dark energy that moves it and the swords that follow; Gilgamesh's chainsword hilt with a dangling chain stuck in its back, seen the whole fight.
- [2026-12-29] Drawn: wet bone, hilt in all three phases, phase 3 (339 boxes, four netherite swords, left arm and right leg gone). `pictures/all_phases.png`, `phase3.png`. Waits for his word.
- [2026-12-29] His words: iterate for legibility; in the last of the three phases it takes the sword off its back into its remaining hand and can chain the player like Roadhog (Overwatch); **the flying swords are scrapped**; the dark energy visibly puppets the body. Thinking of a fourth phase: the dark energy is Humbaba's demonic self fully out of its mortal coil, phase 1 agility again, now with the chainsword and a lot of unbridled anger. Asked to see the three phases and ideas for the fourth.
- [2026-12-29] Drawn: phase 3 as a marionette (a dark self above, seven strings, broken hilt in hand, chain to a hook); phase 4 ideas in `pictures/phase4_ideas.png`: A shadow of phase 1, B shadow wearing its own broken skull and ribs, C shadow standing straight and crowned. My advice: C's straight stance with B's skull. Waits for his pick.
- [2026-12-29] His words: change the puppet to a ground shadow, just a dark circle from which stilts of darkness come perpendicular out of the ground and hold the skeleton's joints like bindings, vaguer and more mysterious. Phase 4: what phase 1 would look like unstarved and untortured, the true demon: still twisted and wrong but not emaciated or deformed, primal violence, finally symmetric, its strongest parts in full splendor; not really dark but a mass of gore and viscera. This replaces the three shadow ideas.
- [2026-12-29] Drawn: phase 3 shadow and stilts, phase 4 (381 boxes, khopesh and chain). `pictures/all_phases.png`, `phase3.png`, `phase4.png`. Waits for his word.
- [2026-12-29] His words: clean up a bit, it is good; the perfect Humbaba should be more the Greek and Babylonian athletic ideal and less red hulk, like an ascended sarkic (sarkicism) Lucifer.
- [2026-12-29] Phase 4 redrawn: upright athlete, pale skin with red seams, gold bands and girdle, coiled Babylonian beard, matched horns, bone-and-gold halo, flesh wings (wings and halo are my additions), khopesh and chain. 326 boxes. `pictures/phase4.png`. Waits for his word.
- [2026-12-29] His words on the ascended phase 4: completely out of left field, do not use it, he likes the earlier one; polish the 4 versions; make sure the phase 3 tethers hold sensible places.
- [2026-12-29] Done: phase 4 is the red symmetric demon again (calmer grain); six tethers on the wrist, elbow, nape, upper back, hips and knee, each with a cuff round the bone; phase 2 shreds lie on the bone. Waits for his word.
- [2026-12-29] Energy blade drawn on phases 3 and 4; six moves previewed (`moves.py`). Waits for his picks.
- [2026-12-29] "Sword is okay" (the energy blade). Asked for an animated preview: `tools/humbaba/animate.py`, `pictures/moves.gif` (rigid arms, a preview only). Waits for his move picks.
- [2026-12-29] His words: he likes the moves; polish, make the creature snappier, add idle breathing and walking, involve the whole body; it looked like Lego stop motion. Done in the preview: `tools/humbaba/rig.py` (spine, neck, jaw, elbows, knees, planted feet, swinging guts; wind-up, snap, overshoot). Use its timings when building the game animations. Waits for his word.
- [2026-12-29] Songs received: Raining Blood, Blood and Thunder, Repulsive in Its Splendid Beauty (the fight) and Neurosis, Through Silver in Blood (the theme of the whole tower, done). He will describe their use in the fight later.
- [2026-12-29] His words on the jointed preview: idle and burst are okay (he strongly likes the twitch); widen the swipes; the lunge gets a top-to-bottom arm swing landing as he arrives; redo the rest with naturalistic movement. Redone in `rig.py` (curved paths, hips lead and hands follow, walk on all fours, two-stage swipes, overhead chop, stride-clasp-bite-throw, four rakes, a kick-off hop). Waits for his word.
- [2026-12-29] His words: animations much better; swipes, lunge and grab much better, but the grab should be many bites; frenzy a bit weird but okay; skitter back could be better; the gore burst is the transition from phase 1 to phase 2, with lightning at the same moment, though he may use it at other times too. Done in `rig.py`: three bites and a shake, two bounds on all fours, lightning into the hilt with the flesh swapping to phase 2. Waits for his word.
- [2026-12-29] New brief, a proof-of-concept animation of the whole fight (the models in the pack get updated separately): 1) Only the inner skeleton, no flesh or entrails (not the phase 2 form), empty sockets, crucified in the old way (hands over the head) to a post of log blocks. 2) Lightning behind him lights four campfires, one per offering. 3) After the fourth a single eye appears in the skull; no movement, it stares at the player. 4) Lightning strikes him; in the blinding light he is phase 1 at once and breaks violently off the post. 5) Idles a little; then the phase 2 change (crouch and burst, as before). 6) Runs: a better, more asymmetric knuckle-walk, sometimes both arms, sometimes one. 7) Phase 3: the body breaks and falls; a shadow pools round him, grips the tether points, raises and controls him, tethers coming out of the pool; an idle. 8) After a while the skeleton crumbles fully; the shadow takes volume, rises, takes form, and when it sinks back phase 4 stands there. Questions asked before building.
- [2026-12-29] His answers: seen as the player on top of Babel would see it (no forced cutscene, he fears); the broken hilt pins his hands to the post; one yellow eye, left socket.
- [2026-12-29] Filmed: `tools/humbaba/film.py` -> `pictures/fight.mp4` (46 s, silent; a perspective renderer of its own, so light and camera are only an approximation of the game). The run uses his arms in turn, both, left or right. Waits for his word.
- [2026-12-30] His order: take the model and animation up again; use what we know now about making mobs for a more detailed and maybe lighter body; several versions so he can point; phase 1 first, then down the path. Drawn on the same joints and pose, in `tools/humbaba/phase1/` (`body.py` shapes and paint, `model.py` the three, `sheet.py`, `move.py`): **A the hide** (closest to today, 398 boxes), **B the mask** (one line of bowel makes the whole face, like the clay mask; heaviest guts, 418), **C the famine** (longer arms, huge hands and jaw, bare spine, loose hide, 396). Today's was 508; the mark is 430. `pictures/compare_ABC.png`, `A.png`, `B.png`, `C.png`, `moving_ABC.mp4` (idle and lunge from `rig.py`; the other six moves not tried on them). My advice: A's body with C's arms, hands and jaw. Waits for his pick; mixing allowed. Phases 2 to 4 still wear the old body.
- [2026-12-30] What made it lighter and clearer: tendons, ribs and folds are painted, not built; shadow is worked out from the whole body and baked into the paint; paint follows the limb. **Trap:** baked shadow stays where it was painted when an arm moves. Not exported, not seen in the game.
- [2026-12-30] **His pick from A, B, C: a mix.** B's use of entrails, A's eyes, C's skeletal build; improve those three and offer new models. Drawn, same `model.py`: all share C's body made thinner, the bowel mask wound round both eyes but parted so the fangs show, and A's eyes under a slanting lid of bowel. They differ in what the bowels do: **D the mantle** (heaped on the shoulders like a stole, 416 boxes), **E the cage** (open ribs, the bowels packed inside and pushing out between them, 412), **F the binding** (wound round arms, thighs and ribs as if they were his muscles, 426). `pictures/compare_DEF.png`, `D.png`, `E.png`, `F.png`, `moving_DEF.mp4` (idle and lunge only). My advice: E. If E: phase 2 can no longer be told by an opened belly, it needs another sign. Waits for his pick.
- [2026-12-30] **His pick: F, the binding.** He is happy with the design; wants it less boxy, polished to the level of the megafauna. Redrawn as `G` in `model.py`: round sections, boxes only where a limb bends or swells, ball joints, bowels that close at their ends, calm paint (no veins), hands dark towards the fingers, hip plates gone. `pictures/compare_G.png` (F against G), `G.png`, `moves_G.mp4` (idle, walk, swipes, lunge, frenzy, skitter; grab and burst not run). **771 boxes** against the 430 of the remodel guide: my choice, because he comes alone and the guide thinks of animals in groups. `build("G", 2)` or more gives a lighter, coarser one. Not tried on a phone: do that before drawing phases 2 to 4 at this finish. Waits for his word.
- [2026-12-30] What made it round: three thin slabs turned 60 degrees make a six-sided limb; two make a middling one do. The cost is boxes, about three for one.
- [2026-12-30] His order: develop inverse kinematics for the mob pipeline; a better Humbaba with the full scope of Alfaro's texturing; hands that grasp and express, not boxy and stiff; his broken knuckle-walk on four and on three. Done: [the tool](../../../tools/ik/README.md) for any mob, and the binding built again in `tools/humbaba/living/` (`flesh.py` body and paint, `moves.py` moves). 88 bones: three joints in each finger and thumb, eyes and lids that move, bowels, tongue and chain that hang by themselves. `pictures/sheet.png`, `walks.mp4`, `grab.mp4`; game files in `living/models/`.
- [2026-12-30] The walks (my reading of "broken"): on four, the long right arm is the crutch, the left one comes late, stays short and gives way every second stride; on three, he vaults over the right arm, one leg dragged, the left hand held to the breast with its fingers never still. Planted limbs slip 0.012 units at most. In the grab each finger closes by itself until it touches the man.
- [2026-12-30] **Weight:** 6,723 faces, as much as 1,120 full boxes (G was 771). Files read back with corners off by half a unit at most. Never in the game, never on a phone: try it there before drawing phases 2 to 4 like this. The other moves (swipes, lunge, frenzy, skitter, burst) are still on the old rig.
- [2026-12-30] His words: "Great"; the walk itself should alternate between four limbs and three, skipping at times as apes do; a grab that closely resembles the Blood-starved Beast's; the bottom and back of the jaw were a bit cartoony, he wants gore and fright. Done in `tools/humbaba/living/`, waits for his word:
  - **Walk** (`walk()`, 7.3 s, a loop): two strides on four, the left arm giving way once; three skips on three with the left hand held up; back to four. Planted limbs slip 0.014 units at most.
  - **Grab** (`maul()`, 6.9 s): stops, rears up with the arms wide, lunges, claps both hands shut, bites, shakes, throws. The guides describe the pause, the rearing, the wide arms, the lunge and the bite. **They do not describe the hold or count the bites**: four bites come from his own earlier order ("many bites"), the shake and the throw from the older grab. I have not seen the original move itself. The older one-handed `seize()` stays in the file as a study.
  - **Jaw**: two bare half-jaws that never meet at the chin and part when he opens wide, torn chewing muscle, open throat behind, crooked stained teeth, drool. `pictures/jaw.png`.
- [2026-12-30] **Weight went up again:** 7,692 faces (as much as 1,280 full boxes), 96 bones. The mob notes ask for 1,800 faces and a phone test above 2,200. Mock-tested only: the files read back with corners off by 0.4 units at most. My advice: a statue in the zoo first, so that he can see what it does to his phone, then slim it, then the other moves.
- [2026-12-30] His words: make the lower jaw really separate in two (the tusks and the grab gave him the idea), the tongue hanging mutilated underneath; study the grime of Postal 2 and Half-Life; more uncanny and repulsive, he was "too clean and cute even". Done, waits for his word:
  - **Jaw:** two halves with their own hinges, apart even at rest, each with its half of the mouth floor in rags. The left one hangs lower and swings later than the right; in a bite they close like pincers.
  - **Tongue:** through the gap and down, ripped open, forked at the end, a strip hanging by a thread; seven or more joints, it swings and drags on the ground.
  - **Filth:** [the recipe](../../knowledge/building/mob-grime.md). Bowels uneven, bruised, some burst, thin skins hanging from them.
  - **My choice:** one eye is clouded and strays, the other stays on you. Easy to undo.
  - Weight: 7,897 faces, 103 bones, texture 1024 x 512 (was 512 x 512). Still only mock-tested.
