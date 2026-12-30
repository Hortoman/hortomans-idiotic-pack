# Humbaba, the big round of 2026-12-30

**His order, tidied:** swarm it. Retexture to look better with fewer boxes. Make the hung skeleton and improve all phases by the megafauna process: fewer boxes, amazing visuals. Animate the proof of concept and the other attacks. Make a version, then improve it myself. What he said on the way:

- The skeleton must **fall apart**, not crumble to pieces: whole bones that let go of each other and drop.
- He must use his **range**: he fights too close up now.
- Moves **more gangly and unnaturally smooth**; he is too compact.
- The **grab looks at the victim's health**: low enough, he rips the head off instead.
- **Final death:** all his flesh flays off, then the skeleton erodes away as if psychically erased from existence.
- Standing before this: the paint of phase 1 is "perfect" (its look must survive any slimming); sick yellow guts; no brows, sunken eyes; true digitigrade legs; walk that goes from four limbs to three.

## Who does what (nobody edits another's file; only the main chat commits)

| Helper | Files | Result |
|---|---|---|
| Bake | `living/bake.py`, `../../ik/bake.py`, `living/models/low_*` | simple bodies that wear the paint and shadow of the heavy ones |
| Gibbet | `living/flesh.py` (only it), `living/gibbet.py` | phase 0: the whole skeleton pinned to its post, and waking |
| Moves | `living/attacks.py`, `living/moves.py` (only it) | attacks at range, gangly walk, both grabs |
| Film | `living/engine.py`, `living/fight.py`, `living/ends.py` | camera, light, falling apart, final death, the whole film |

Order of play for the film: skeleton on the post, bolts light four campfires, one eye opens, bolt, phase 1 tears free, idle, attacks at range, burst to phase 2, uneven run, falls apart into whole bones, shadow gathers them into phase 3, falls apart again, shadow rises as phase 4, attack, death.

## State

- [2026-12-30] Phase 0 (skeleton, post, eye) done. `HALF DONE:` lighter bodies (`living/bake.py`, `tools/ik/bake.py`), attacks (`attacks.py`, `moves.py`) and film (`engine.py`, `ends.py`, `fight.py`) were cut off by the usage limit and saved as they stood. To go on: finish those three, join them in `fight.py`, look at the film, then a second round of improvements.

## Second part (his words, 2026-12-30)

- "Excellent." He reviews this first round. The film is a proof of concept and no more: **do not spend on cinematics again** ("a squander of resources, we can't use it for anything"). Work **directly on the game animations**.
- Second part: a new iteration on the models, and the animations as game files.
- [2026-12-30] **Moves as game files: done** (`living/game.py` -> `living/models/game/`): five phases, `dying` (flesh in strips, 244 bones, 7 s) and `erased` (bones, eight sheets). Read back within about 2 units at every tick. Beside each: `.moves.json` with warning, blows (tick, place, size, power), the way he travels and where a held victim is at each tick, for the script of the fight. **Not in the game yet.** Next: second round of the models, export again, the zoo (`tools/looks_to_zoo.py`, entry `humbaba` ready, rows in `tools/roster.json` missing), release. After that the fight itself: entity, script, hits, grab by health, phases.
- [2026-12-30] **2.81.0:** second round of the models in; all bodies and moves in the zoo and in Spawn Mobs, to look at only (my choice, so that he can judge the moves in the game itself). Out again: `python3 tools/looks_to_zoo.py humbaba --out` and the rows of `tools/roster.json`. Next: his look at them, then the fight.

## Third part (his words, 2026-12-30, 09:48): the full set of moves. HELD

- **No new version of the pack until he says so.** The work is on main under `tools/humbaba/living` only; nothing in `QoL_BP` or `QoL_RP` has changed, and the version number stays. Nobody runs `looks_to_zoo.py humbaba` before his word. (10:24: "I meant held back from updating the pack, you must always collude with brain.")
- **Waiting for:** his result on the models and the animations (he has the video of all new moves, made from the game files), and which two items the eye and the hilt make (my proposal: hilt = his chainsword, eye = a charm that shows mobs through walls).
- What he saw wrong: the sword never left the hand and only a chain took the victim; the sword seemed to be in the wrong hand. Cause: a hook was thrown by the empty left hand, and the sword was modelled as a part of the right one. Now `sword` is a bone of its own (`flesh.py`) with its chain on it.
- His order: the sword sticks in the player, then Humbaba pulls on the chain; a walk for every phase; attacks and grabs; the grabs of phases 3 and 4 go by the chain; polish the deaths and the changes of phase. **After the fight only the eye and the hilt remain: they will make two different items.** Which two he has not said.
- [2026-12-30] **Drawn and written as game files** (`living/chains.py`, `gaits.py`, `changes.py`, exporter `game.py`):

| Body | Moves |
|---|---|
| 0 | idle, wake (the yellow eye is in the file now) |
| 1 | idle, walk, 7 attacks (two of them the grabs), stagger, roar, break_free, burst |
| 2 | idle, walk (a gallop of its own), the same 7 attacks, stagger, roar, opened, fall_apart, sink |
| 3 | idle, walk (hauled by the shadow), chain_grab, chain_grab_low, chain_miss, flail, drop, stagger, roar, gather, fall_apart, sink |
| 4 | idle, walk, chain_grab, chain_grab_low, chain_miss, blade_sweep, cleave, whirl, stagger, roar, rise (six coats of tar) |
| end | `dying` 9.8 s, `erased` (ten sheets; hilt falls, then the eye), `remains` (hilt and eye, loops), `skin` (the rags of phase 1) |

- `.moves.json` also says when a coat changes, when the sword leaves, strikes and comes back, and for a miss from when to when he is open to be hit (2 seconds).
- Looked at from the files alone with `living/seegame.py`, which passes size on from bone to bone as the game does. **Never opened in the game.**
- Not done: the zoo still shows the bodies of 2.81.0 (`looks_to_zoo.py` must be run again for the new files); the chain is as long as drawn (11 blocks in phase 4, 9.5 in phase 3), so the fight must either fire only near that range or stretch it; blood and dust are particles still to be made.

