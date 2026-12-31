---
description: "Moves with weight: feet first, trunk driven by the stride, a head with its own beat, strikes, and the faults of legs"
type: playbook
status: draft
updated: "2026-12-31"
tags: [building, mobs, animation]
---

# Motion

Built in this order: **feet, trunk, head, gesture, loose parts.** Learned on two dinosaurs and four-legged animals. **Drawn and read back from files, not seen in the game.** Films and hit boxes: [mob looks](mob-looks.md), "Moves". To watch any clip turn on a phone, out of the files of the game: `tools/ik/live.py` ([how](../../../tools/ik/README.md)).

## The body

- **Everything takes its beat from the feet;** neck, arms and tail follow, each stretch a little later than the one before.
- **A trunk that rolls and swerves surfs, it does not run.** On the Baryonyx, end to end: roll 24° down to 3, swerve 111 units down to 22.
- The thigh drives. The foot stays down until it is far behind, the heel peels off, the toes leave last.
- **The weight goes over the leg that carries before the other one lifts.** In a blow the feet step, brace or leave the ground; the hand is last.
- An animal with great claws walks on its knuckles, claws folded in.
- A film where only one part moves is not understood.

## The head is the soul

- It keeps its aim in the world: nothing in its tilt comes from the step.
- **It has its own beat,** not the feet's: every second or two it darts to a new look in about 4 pictures, goes a little past, and **holds**.
- Each look says something: it looks ahead; it finds you and the pupil shuts to a needle; it leans to see you better; it comes closer with the mouth ajar.
- The neck carries and does not lead: it gives from its base like a spring, each hinge above gives less. If one watches the neck and not the eye, take movement out of the neck.

## Blows and gestures

- Out in 2 or 3 pictures, back in about 7. Wind-up, blow, a hold, recovery.
- **One gesture at a time, with rests.** A twitch that comes at the same second of every loop is a clock: put it in a clip of its own, or in a length that does not divide into the idle (11 and 13 seconds).
- **Life is a clip of its own:** breath, blink, gaze, one ear.
- What dangles moves by sines, each piece later than the one above, and comes to rest late.
- Keep the showy part for its moment: white eyes, red throat, raised arms.

## Legs: the faults that make a move look rough

- **A knee bends one way only.** A solver that works from the foot back has two answers for a leg nearly straight and jumps between them: up to 150° from one key to the next in six of our seven animals.
- **Turns of 179 to -179 between two keys** are a full spin in the game. Look for jumps in the written file, not in the drawing.
- Knee, ankle and toes are hinges: a bone that turns about its own length more than 15 to 25° looks broken.
- A planted foot stays (under 1 unit of slide). A clip on the spot brings its feet home by steps, never by sliding.
- **Between two postures** (standing, crouched, lying) put a clip, not a blend. Inside one posture a blend of .1 to .15 s is enough.
- A state that waits for a clip to end needs a way out by time, and never waits beside a longer clip.

Ready: the whole engine in [`quad.py`](../../../tools/remodel/pieces/README.md) (footholds first, legs worked out from them), with its check; the older legs in `tools/megafauna/source/legs.py`; the head's beat, `look` and `spring` in [`cadence.py`](../../../tools/remodel/pieces/README.md).

## Small and low animals

Learned on the giant echidna. **Tried on the stand-in only.**

- With legs this short, height of the step is what reads: a foot that lifts 1.8 units and peels off by 10° is enough; the roll of the body does the rest.
- A foot turned backwards at rest bends the other way: in sleep it stood up like a paddle until the sign was changed. Look at the soles.
- What the animal is known by should move too, a little and late: here the spines rise in a wave from nape to rump with each breath.
- Digging in: the hands work first, the body sinks in steps and not evenly, the spines close last.

## Rearing, closing, stopping

Learned on the Megatherium and the giant pangolin. **Tried on the stand-in only.**

- **Never stand on a nearly straight knee.** Lifting a foot by 5° folded it by 36, and every blend out of standing jumped. Stand a little lower: .75 of a unit was enough.
- **Rearing has an order:** weight back, tail down as a prop, then the hands leave. Work the tail out again in every moment, or its tip dives into the ground.
- **Long claws need a lift of their own,** at the root, before the hand leaves. To graze, the hands step back and apart, or they hide the mouth.
- **A plated animal closes into a ball with its own body** if its joints turn about the plates of the back, not about the spine. No second model.
- **A tail that passes under goes first and tightly rolled,** hips tipped forward. Loose, it lifted the whole animal 16 units, and no number said so: only the film did.
- Stops (about 20 clips for each animal) take nearly half of all keys. Give them wider tolerances first when a file is too large.
- A check planted with the same fault for every animal misses it on short legs. Scale the fault to the animal.

## Prove the check itself

Put a fault in on purpose and see it caught. Numbers do not replace the eye: look at the film picture by picture once.

## From Humbaba (2026-12-30, mock drawings)

- **Reach comes from a low, leaning chest and a turning shoulder,** not from a longer arm. Draw a man at the distance of the blow: wrong hit pictures show at once.
- Unnaturally smooth: keys melted into one another, narrower only at the blow; speed never jumps. Carry a swinging foot over the ground, not along with the body.
- **Falling apart, not crumbling:** let go from the hands inwards, drop the trunk as one piece, cap the speed bones inherit from a blow.
- **As game files** (`tools/humbaba/living/game.py`): one picture is one tick; loose tolerance for ropes and fingers cuts the keys; a thing that stretches takes a scale key on a bone of its own; flesh that leaves is cut into strips with their own bones.

## Weapons and things that let go (Humbaba, 2026-12-30)

- **What may ever leave the hand is a bone of its own from the start**, child of the hand, with its rope or chain hanging on it and not on the hand.
- A long chain: 14 short lengths, each two crossed sheets with holes, shrunk to nothing until they are paid out. One parent bone (`away`) hides them all with one key in every move that does not need them.
- **Size is inherited in the game**: shrink a bone and its children shrink too. So shrink only the first link, and hide a whole body under the floor, not by size.
- A victim on a blade hangs from the point where it went in; the hand is worked out from him, not he from the hand.
- Coming out of the ground costs nothing: draw the body lower, the blocks hide the rest.
- Draw every move again from the finished files before showing it (`tools/humbaba/living/seegame.py`).

## Going on three limbs (Humbaba, 2026-12-30)

- One hand stays planted while **both legs swing past it, one after the other**. Never more than three on the ground. Trunk forward and low, weight on the knuckles; the free arm trails what it holds.
- Last body: 1.3 s a cycle, 5.2 blocks/s, sword dragged behind. First body: 1.6 s, 3.9 blocks/s, on the right arm. Hips up and the hand closer in, or thighs and elbows flip over.
- Tie the clip to the real speed (`anim_time_update` with a property the script sets). A clip at fixed speed slides whenever he starts, stops or turns.

## A thing carried by legs that are not his (Humbaba 3, 2026-12-30)

- Six stilts walk in two sets of three (front and back of one side with the middle of the other), each down for 60 % of the time. They do all the work; the body swings underneath, a beat late, and the head later still.
- What makes a puppet: the carrier goes first (5 ticks), every blow is **jerk, dead stop, then it breaks loose**, and no two beats are equal (one link 8 ticks of warning, the other 17).

## Tentacles that carry a body, and do not make a spider (Nyarlathotep 3 and 4, 2026-12-31)

Seen in our own drawings, not in the game. Code: `arch` in `tools/nyarlathotep/living/thrall.py`, small arms in `heir.py`.

- **Six equal bows with their top above the body are a spider,** whatever the skin. A tentacle leaves the body outwards, goes down and runs away **over the ground**: its last two bones lie flat and curl. No two the same length, thickness or bend.
- **What is left of its length goes into sideways bends,** never into a higher knee.
- **Lifted for a blow it rises in one S and the end curls up and back.** A tip that hangs down makes it a leg again.
- **Small arms in a row bend along the ground, not upwards;** the same three bones with a knee on top were a crayfish.
- **The end needs a floor of its own:** every step pushed it 20 units under before the last two bones slid out flat instead.
- **When it is spent, look where the weak place points.** The first giant fell on its face and hid the mouth the player should hit.
- **Two drawings at once seem to hang:** each painter takes all cores and they fight. Give each one core (`NUMBA_NUM_THREADS=1`) or draw one after the other.
