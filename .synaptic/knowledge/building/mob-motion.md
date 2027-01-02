---
description: "Moves with weight: feet first, trunk driven by the stride, a head with its own beat, strikes, and the faults of legs"
type: playbook
status: draft
updated: "2027-01-01"
tags: [building, mobs, animation]
---

# Motion

Built in this order: **feet, trunk, head, gesture, loose parts.** Learned on two dinosaurs and four-legged animals. **Drawn and read back from files, not seen in the game.** Films and hit boxes: [mob looks](mob-looks.md), "Moves". To watch any clip turn on a phone, out of the files of the game: `tools/ik/live.py` ([how](../../../tools/ik/README.md)).

## How much, in numbers

| *Baryonyx*, end to end | It surfed | It runs |
|---|---|---|
| Pitch of the trunk | 29° | 11° |
| Roll | 24° | 3° |
| Swerve, units | 111 | 22 |
| Turn of the head in one picture (20 a second) | 7° | 1° |

| Hinges of the neck, base to head, over two strides | A rod | A spring |
|---|---|---|
| *Baryonyx* | 13, 11, 17, 7, 17° | 12, 13, 11, 4, 3° |
| Therizinosaurus | 6, 18, 5, 15, 12, 11° | 7, 4, 3, 5, 5, 8° |

The numbers should fall towards the head. How much of it, by animal: almost none for a big head on a short neck, in a charge or a swim; a little in a run; most for a long neck that walks, stalks or feeds.

## The body

- **Everything takes its beat from the feet;** neck, arms and tail follow, each stretch a little later than the one before.
- **A trunk that rolls and swerves surfs, it does not run.**
- **The thigh drives:** with a heavy tail it sweeps some 44° a step, without one a hen sweeps 15. Ours swept 18 and looked weak; now 38 to 48, the ankle 139° on landing and 152 on leaving. The foot of the first walk never went behind the hip (1 unit); now 20. The foot stays down until it is far behind, the heel peels off, the toes leave last.
- **The weight goes over the leg that carries before the other one lifts.** In a blow the feet step, brace or leave the ground; the hand is last.
- An animal with great claws walks on its knuckles, claws folded in. Licence for a theropod; anteaters do it.
- Toes stay level with the ground when the trunk leans, or the claws sink. They are two halves: spread and flat on landing, bent as the heel rises, last to leave, close and curled in the air, never under the ground. The hind toe is rigid with the foot.
- Despair is heaves, stumbles and turns of the whole body, not a shaken head. The head looks into a turn before the body goes.
- A film where only one part moves is not understood.

## The head is the soul

- It keeps its aim in the world: nothing in its pitch, turn or lean comes from the step. The neck takes the bounce: the head goes up and down less than the body, and a little later.
- **It has its own beat,** not the feet's: every second or two it darts to a new look in about 4 pictures, goes a little past, and **holds**.
- Each look says something: it looks ahead; it finds you and the pupil shuts to a needle; it leans to see you better; it comes closer with the mouth ajar.
- The neck carries and does not lead: it gives from its base like a spring, each hinge above gives less, and the head arrives last and only corrects its aim. The curve closes and opens a little at every step; if only the base turns, it is a stick on a hinge. If one watches the neck and not the eye, take movement out of the neck. It slows, catches up, passes its place a little and settles: no dead stop. The idea comes from hens, whose head keeps its place while the body walks on under it: a hint of it, never the literal hen. One more hinge inside the chest helps: in the game one more bone, or a small shift of the first neck bone; not tried. A **folded** neck needs the beat played further out, or the head sinks into the throat. Blend the beat in and out at the ends of a clip.
- **Do not solve the neck from the head backwards:** it bends at the top. `spring` and `flex` in `cadence.py` bend it from the chest up.
- **Side eyes look with the side:** turned to face you, the head hides them. Work out the turn that puts the eye square to you (.9 or more of its face while it stares). Eyes first, 3 pictures; the head after, 10.

## Blows and gestures

- Out in 2 or 3 pictures, back in about 7. Wind-up, blow, a hold, recovery.
- **One gesture at a time, with rests.** A twitch that comes at the same second of every loop is a clock: put it in a clip of its own, or in a length that does not divide into the idle (11 and 13 seconds).
- **Life is a clip of its own:** breath, blink, gaze, one ear.
- What dangles moves by sines, each piece later than the one above, and comes to rest late.
- Keep the showy part for its moment: white eyes, red throat, raised arms. Carry the mouth clear of the arms. Loose gestures for a runner: a side bite with a leaning head, a feint that stretches and does not bite, a gulp, two snaps at the air.
- **Before drawing moves, turn each joint once by itself** and look which way it goes: one sign the other way round, and the wings of one animal drooped in every clip.
- **Wings that open: the legs draw in after,** not at once; snapped together they read as a machine.
- A shake at 9 Hz blurs away at 20 pictures a second; 5 Hz reads.

## Two legs and a long neck: walk, run, turn

Learned on the Therizinosaurus, 2026-12-31. **Judged on drawings and films, not seen in the game.** By eye: nobody measured how far shoulders, hips and tail should swing.

- **Feet first, the hips hung from them;** trunk and thigh then move by themselves. Count every plate of the foot against the floor, toes too.
- **A walk comes alive** with the shoulders against the hips and the tail late behind, without touching the stride.
- **A run has weight** when the trunk drops and levels, the neck reaches, and the head floats at half of what the trunk moves. Hanging fringe lies back with the air, or it looks glued on.
- **Turning on the spot:** head, trunk, tail last; the chest twists over the hips, the feet planted. The speed of the clip matches the ground it covers.
- **A gesture is a function with a side:** mirrored, it gives a second beat for nothing. Each eye has its own lids: one open eye turned to you says more than the whole body.
- **A plate over a hinge of a long neck** needs a bone that turns half of it, or a deep look back shows steps. Each new stretch opens some slit: look from near, at three quarters.

### A trunk that bends, and a turn on the spot

Learned on one animal, the Baryonyx, 2027-01-01. **Measured on its files and films, not seen in the game.**

- **A rigid trunk shows as equal turns of hips and chest:** measure both. Three stretches are enough for sway: two more bones.
- **When the trunk bends, the root of the neck is stiff.** If its first stretches give freely, the chest opens in the turn.
- **The turn:** head, chest, hips, tail. The hips drop a little first; each foot lifts, peels and lands. Never turn on a foot that bears weight. The Therizinosaurus above was drawn with its feet planted; the two were not compared.
- **Hips that sway splay the thighs,** because the feet stay. Hold the thigh in line with the hips and let the knee give. If its top plates still stand off, sink the thigh into the flank; leaning it bows the legs. Too deep, and the plate of the hip cuts the thigh.
- **Measure a foot by the beat of the step, not by how low it is,** and count slide only while it bears weight. Counting the push-off gives false alarms; a toe that floats by mistake stops counting, and its slide looks like a gain. Give the mean and the whole step beside the worst picture.
- **Thin the keys from parent to child:** work out each bone over the keys already written for the one above, or the errors add up at the toes. Same number of keys, a third of the slide.

**A gallop or a leap on four legs:** [how the first ones were made](flat-first.md#a-gallop-in-the-order-it-was-learned).

## Legs: the faults that make a move look rough

- **A knee bends one way only.** A solver that works from the foot back has two answers for a leg nearly straight and jumps between them: up to 150° from one key to the next in six of our seven animals.
- **Turns of 179 to -179 between two keys** are a full spin in the game. Look for jumps in the written file, not in the drawing.
- **On the ground the foot commands, in the air the joints do,** on one smooth curve. Each bone takes its front from the plane of the leg, never from a fixed "forward": a shin that points forward has none left and spins.
- Knee, ankle and toes are hinges: a bone that turns about its own length more than 15 to 25° looks broken.
- A planted foot stays (under 1 unit of slide). Ours went from 15.6 to .6. A clip on the spot brings its feet home by steps, never by sliding.
- A quick stride (.5 s) lifts its first foot sooner, or it slides while the blend is still going. A finer or coarser `idle` moves the feet of every change: run the check of the arrows again (`quad_controller.py`: it walks every change from one move to the next).
- **Between two postures** (standing, crouched, lying) put a clip, not a blend. Inside one posture a blend of .1 to .15 s is enough. A walk stops by halts made for each part of the stride; a blend drags the feet.
- A state that waits for a clip to end needs a way out by time, and never waits beside a longer clip.

Ready: the whole engine in [`quad.py`](../../../tools/remodel/pieces/README.md) (footholds first, legs worked out from them), with its check; the older legs in `tools/megafauna/source/legs.py`; the head's beat, `look` and `spring` in [`cadence.py`](../../../tools/remodel/pieces/README.md).

- **Pace of a stroll against the pace drawn:** the speed grows with the square of `minecraft:movement`: .12 gives .40 blocks a second, .16 .71, .20 1.11, .24 1.59 (official server, Therizinosaurus, 2026-12-31). Measure your own, then set it to the pace the walk was drawn for, or the feet slide.
- **A chase** (official server, Therizinosaurus, 2026-12-31): `move_towards_target` picks points on the way and runs past you when you are close; `melee_box_attack` goes straight. It needs `follow_range` as far as the chase, and `attack` 0 leaves the blow to the script. Movement .34 gives 4.95 blocks a second, .42 gives 7.4.

## Small and low animals

Learned on the giant echidna. **Tried on a stand-in for the game only,** not in the game.

- With legs this short, height of the step is what reads: a foot that lifts 1.8 units and peels off by 10° is enough; the roll of the body does the rest.
- A foot turned backwards at rest bends the other way: in sleep it stood up like a paddle until the sign was changed. Look at the soles.
- What the animal is known by should move too, a little and late: here the spines rise in a wave from nape to rump with each breath.
- Digging in: the hands work first, the body sinks in steps and not evenly, the spines close last.

## Rearing, closing, stopping

Learned on the Megatherium and the giant pangolin. **Tried on a stand-in for the game only,** not in the game.

- **Never stand on a nearly straight knee.** Lifting a foot by 5° folded it by 36, and every blend out of standing jumped. Stand a little lower: .75 of a unit was enough.
- **Rearing has an order:** weight back, tail down as a prop, then the hands leave. Work the tail out again in every moment, or its tip dives into the ground.
- **Long claws need a lift of their own,** at the root, before the hand leaves. To graze, the hands step back and apart, or they hide the mouth.
- **A plated animal closes into a ball with its own body** if its joints turn about the plates of the back, not about the spine. No second model.
- **A tail that passes under goes first and tightly rolled,** hips tipped forward. Loose, it lifted the whole animal 16 units, and no number said so: only the film did.
- Stops (about 20 clips for each animal) take nearly half of all keys (6,802 of 14,076 on the Megatherium); another count of ours says a third of an animal's file. Give them wider tolerances first when a file is too large.
- A check planted with the same fault for every animal misses it on short legs. Scale the fault to the animal.

## Lying, eating, digging: four legs

Learned on the seven megafauna. In their files; one of them has been reported from a phone.

- A heavy animal folds its front legs back under the chest; stretched forward they go through a low head. A hunter rests its chin on its hands. Soles down. Eating can start from there: hands flat, raise the neck, lean the head, cut with the side teeth.
- In a walk: the hind foot, then the front one of the same side (bear, read; marsupials, from a summary only). Each end of the trunk rides on its own legs; feet first, trunk second, ears and tail last.
- **Short accents belong to head and neck.** Planted hands pay for every sway of the chest: one scream went from 1,458 keys to 1,193.
- A held bone reads when the paw keeps one end down and the teeth lever up the other. Hanging from the mouth it floats.
- A long tail goes down with a little turn at every joint; one joint alone opens a notch, and no check sees it.
- Tongue: the head clear of the ground first, the tongue after, or it lifts the head.
- The face is the dearest part of a dig: keep one blink, spend the keys on claws and tongue.
- **A hand that walks on its edge is solved once** (rolled 32°, heel up 18, each claw folded until its tip clears) and kept: it costs no keys.
- Find the ground by paint, not by box: the empty corner of a cut plate reaches lower.
- **Ask where it will be played.** In a museum a charge that covers ground is a mock charge on the spot.
- When a part gets longer or shorter, tune its angles again; the old ones tear it.

## A sac that swells

Pleats at rest and a ball in a bone of its own, tiny inside them, that grows by scale; scaled alone, the pleats are a bib. Four crossed boxes, two turned 45°, read as round. The neck unfolds first, or the ball goes into it. Every clip writes the scale.

**Sources:** hens with a wooden tail, [Grossi and others 2014](https://doi.org/10.1371/journal.pone.0088458), read; toes of guineafowl, Turner, Falkingham and Gatesy 2020 (Biology Letters 16:20200309), extracts only; quail that bob their heads, [here](https://pmc.ncbi.nlm.nih.gov/articles/PMC3987125), a search summary. For extinct animals the bob is licence, and the numbers are by eye.

**One that is made and looks wrong:** [symptom, cause, tool](move-faults.md).

## Prove the check itself

Put a fault in on purpose and see it caught. Numbers do not replace the eye: look at the film picture by picture once.

**Things that let go, three limbs, carried bodies, tentacles:** [motion of bosses](boss-motion.md).

## A swing is written as angles, not as points

Jawbone, 2027-01-01, after he called the same blow bad twice. Keys for the wrist in the world fold the arm between them. Give the angle of the arm round the shoulder, its height, and the angle of the weapon, which **trails** in the swing and overtakes at the end (`sweep` in `tools/jawbone/jawmoves.py`); the arm stays long by itself. The weapon goes home round the body, never the short way through it: `through_him` measures that. And lay every second picture of a blow side by side, from three sides, before showing it: a check finds only the fault it was made for.

## The dead do not move like people

Learned on the Jawbone (2027-01-01), after his word that the first moves were "quite human". Drawn and read back, not seen in the game.

- **Take out first:** breath, guard, flinch, a wind-up one could name, stepping back. What is left needs no care for itself.
- **The skull steady, the body hauled under it.** Surge and stall in each step, long stillness, then a jerk that is there at once and goes slowly.
- **A blow is a fall:** the body tips, the weapon is thrown round by it, and he lies or hangs for a while where it took him. The tell stays as long as before.
- **What he drags touches the ground in every picture:** work out its turn from the height of the hand (`scrape` in `tools/jawbone/jawmoves.py`).
