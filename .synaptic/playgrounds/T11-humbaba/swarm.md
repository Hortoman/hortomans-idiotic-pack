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
