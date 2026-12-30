# The pale hydra, the fight

**The plan and the state of this boss.** **Row:** T50 · **Status:** idea and viability only, nothing drawn or built; waits for his answers. How a boss is made: [pipeline](../../knowledge/building/boss-pipeline.md). Why so: [combat system](../../knowledge/building/boss-fights.md). When station 6 comes, `tools/boss/new_boss.py` makes the script; this page stays.

## His words (2026-12-30), tidied

- S1: a pale hydra, a Frankenstein, Cenobyte-like creature. Horselike head, whited-out eyes, skin peeled back from the face and tied, showing teeth that go far up the face. Uncanny realism with grotesque exaggeration.
- S2: the teeth go **higher still than in his drawing**, preferably only drawn in the texture, so that the solid face works better.
- S3: hydra because the entire head and long neck are cut in half lengthwise, all bones and pipes visible inside, held together by staples, stitches or stakes.
- S4: huge, solid to walk on. Baited into attacking stalactites it is staggered, and must be walked on to burst its stitches.
- S5: phase 2: two heads, each half a head.
- S6: phase 3 begins after the player gets in from the back or along one of the necks and bursts more stakes on its back. The entire chest opens as a huge maw, cut upright in the same plane as the neck; the two necks are tendrils that bring you into it.
- S7: it dies when the stakes at the back are destroyed in this phase: sliced entirely in half, the two halves fight each other, tangle and turn to muck.
- S8: only the head is equine. Neck like Baryonyx or Lagiacrus, able to snap, curved over a flattish body with splayed legs.
- S9: order of work: first whether a Shadow of the Colossus style fight can occur at all, then the look, with every feature the fight needs in mind.

**His drawing, described** (side view, looks left): long low head; upper and lower front teeth very tall, the upper ones to the height of the nose, set apart by a bare toothless bar; lips gone; a small oval in the middle of the face, a large oval far back inside a panel of cheek whose skin is pulled to knots at its upper front and lower back corner; thin lower jaw; the neck leaves from the back of the skull. Not settled: which oval is the eye.

**Mine, not his:** Lagiacrus and the Cenobites belong to others. We take posture and mood, our own design.

## Can it occur? Yes, standing still; not while it moves

| Part | Verdict | How, and why |
|---|---|---|
| Walk on it while staggered | **yes** | `minecraft:is_collidable`. Microsoft: unreliable on a moving mob, use it on a still one. Our server test of 2026-12-27/28 says the same. The happy ghast obeys the same rule: it stops when somebody stands on it |
| Walk on it while it walks | **no** | whoever stands on a moving back is left behind (our test) |
| Hold on while it thrashes | yes, by a trick | crouch at a stake and you **sit** on it; the seat moves with the body, not with a bone: a seat on a wildly drawn neck will float |
| A long, bent body | yes, in pieces | a collision box is one upright box and does not turn. So the collapsed body lays down a row of invisible solid plates that follow back and neck, taken away again before it rises. Slopes are steps of half a block |
| If plates feel bad | plan B | invisible barrier blocks for the length of the stagger: surely solid, but only whole blocks |
| Stakes to break | yes | each one a small target of its own with health |
| Dripstone bait | yes | the script follows the head in its lunge; if it meets dripstone, that falls and staggers him |
| Phase 2, half heads | yes | two necks in one model, each choosing its blows |
| Phase 3, grabbed into the maw | yes | our grab piece; the player's body goes where the script says |
| Halves fighting, then muck | yes | two bodies, a drawn duel. The most animation of all |

**Never tried:** how plates feel under a player's feet (stepping up from one to the next, jitter on a phone), and several plates side by side. The official server could not be reached from this chat. So the first thing to build is a grey dummy to walk on, before any animation depends on it.

**What this asks of the look:** it falls the same way each time, belly down with the neck laid out as a **ramp**; a broad flat back at least 3 wide; stakes big enough to be read from above on a phone; the seam visible from the first minute; the inside drawn (bones, pipes) for both halves and the chest; teeth painted, only their tips in the outline.

## To ask him, all at once

Asked 2026-12-30: grey dummy now or later; which oval is the eye; size; sewn from one animal or several; where it lives; holding on while it thrashes. Still to ask before the fight: songs, death and leaving, loot, what wakes it.

## Stations

- [ ] 0. Grey dummy: plates laid out like a collapsed body, to walk on in the game
- [ ] 1. Ask him
- [ ] 2. Bodies: head first, three versions
- [ ] 3 to 14: see the [pipeline](../../knowledge/building/boss-pipeline.md)
