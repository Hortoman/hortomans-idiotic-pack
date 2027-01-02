---
description: "Moves of bosses and imagined bodies: reach, falling apart, weapons that let go, three limbs, carried bodies, tentacles that are no spider"
type: technique
status: draft
updated: "2027-01-02"
tags: [building, bosses, animation]
---

# Motion of bosses

What Humbaba and Nyarlathotep taught beyond [motion](mob-motion.md), which comes first and holds for them too. **Drawings and files, not reported from the game** unless a line says so. Station by station: [boss pipeline](boss-pipeline.md).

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

## An animal under iron, and what came out of it (Ares, 2027-01-01)

Drawings and the page, not the game.

- **Weight is a gait, not a speed.** He became heavy when he took the walk of a rhino, the trot of a hippo and the run of a bull (`gaits.BULL`), with the head on its own beat. Twice as big alone did nothing.
- **A blade is a hinge.** It only folds up and down against the forearm; the swing comes out of shoulder and elbow. A blade that turns by itself reads as a toy.
- **Rearing:** slowly up, tail as third leg, elbows behind, then down on two pillars.
- **Measure jerk** (joint acceleration) over every move. It found an elbow that jumped over, and a jaw that swung through the skull because a curve ran on past its last key. Hold the last key; blend bones the short way round.
- **Chains** that run aslant cannot be blocks: one body of their own. A straight one may be blocks above and bones below; break them one after the other, never at once.
- **Opening a body:** part the hide along the spine in flaps with a raw inside and a hollow beneath. The thing inside is a second entity, folded to fit, taking over in the tick of the split.
- **One species, two sizes:** same joints, same numbers. The bird could not walk until its hind legs had his joints; then his gaits fitted without a new drawing.
