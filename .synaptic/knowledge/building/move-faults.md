---
description: "A clip does not play, jumps, spins, slides or hangs: what it looks like, what causes it, which tool shows it, how to tell it is gone"
type: playbook
status: active
updated: "2026-12-31"
tags: [building, mobs, motion]
---

# A move looks wrong

How a move is made: [motion](mob-motion.md). This page is for the one that is made and fails. **First ask where:** in the files (the tools below see it) or only in the game (then a script, a state or a name).

## What you see, what it is

| Seen | Usual cause | Shown by |
|---|---|---|
| It does not play at all | a name that does not exist: clip, state, bone. The game says nothing | `client_lint` |
| It plays in the page and not in the game | the controller never enters its state, or a script asks for another name | the states in `QoL_RP/animation_controllers`, then the script's row in the [module map](module-map.md) |
| It jumps at the end of each turn | first and last key differ, or keys lie after the end | `live.py --weigh` (loops that jump), `clip_lint` |
| It is cut short and jumps | keys written as shares of a turn, not as seconds | `clips_test` |
| A limb spins once, fast | 179 to -179 between two keys | the written keys of that bone, one after the other. No check here asks it of every animal |
| The knee flips | a leg nearly straight, two answers for the solver | `quad_check.py`, same kit; stand a little lower |
| Feet slide | pace of the clip and speed of the animal differ; or `scale`, `box`, `step` changed one without the others | `quad_check.py` for bodies on the four-legged kit, `kings_test` for the two kings; else the eye |
| It hangs in a pose for ever | a state waits for a clip to end, beside a longer one, with no way out by time | the controller |
| Eyes stay shut or open | the lid is moved by scale and another clip writes the same bone, or none writes it back | the lid's bone in every clip |
| A broken picture between two postures | a blend where a clip is needed | the film, picture by picture |
| **A hole or a crack at a joint** when it turns (neck, tail, elbow), whole at rest | the end of one piece is cut flat and does not reach into its neighbour; or all the turn is on one hinge; or two tubes with different numbers of sides | the eye, on the **widest** turn of each clip, from both sides, from below and from behind, on a loud ground such as magenta ([check](mob-bodies.md#check)). No check here asks it of every animal; `tools/hydra/poke.py` counts it for the hydra only |
| A part is left behind or flies | its bone was renamed or folded; a script still calls the old name | `client_lint`, then look for the name in `QoL_BP/scripts` |
| The animal vanishes at the edge of the screen | view box smaller than the body | `draw_audit` |

`client_lint`, `clip_lint` and `draw_audit` are in [tools/check](../../../tools/check/README.md), `quad_check.py` with the [ready pieces](../../../tools/remodel/pieces/README.md), `live.py` in [tools/ik](../../../tools/ik/README.md#a-live-page-from-the-game-files). Tests ending in `_test`: [testing](testing.md).

**Closing a hole at a joint.** Close the end of the inner piece round (a dome, or a roller a little wider than the limb: [joints](mob-bodies.md#joints-that-look-alive)), let it reach into its neighbour, and paint it like the skin round it, so that what opens shows skin and not sky. Thin plates overlap by .3 units. Share a big turn among several bones. How deep the piece must reach nobody has measured: try the widest turn, and look that nothing comes out on the inner side of the bend. Mend it in the model; making the move smaller is the last way.

## The order of work

1. **See it turn from the files:** `python3 tools/ik/live.py FOLDER --out page.html`, with model, clips and sheet of the animal in one folder. Wrong there too: it is in the clip. Right there: it is a name, a state or a script. *The page plays keys at an even pace.* Most walks take theirs from the ground the animal covers (`anim_time_update` in the clip), and when a clip starts is written in the client file: both can only be judged in the game.
2. **Names:** `python3 tools/check/client_lint.py`. It must say 0 faults.
3. **Keys:** `python3 tools/check/clip_lint.py`. Three known false alarms are written in its README; a fourth line is yours.
4. **Mend it where it is written.** A clip made by a generator is mended in the generator, or the fault comes back.
5. **Look again at the worst picture, not the average,** and at the change from and to every neighbour, not only at the clip.
6. **Put the fault back on purpose** and see that the check you rely on catches it. Then the test stays, the fault goes.

**It worked when** the checks are silent, the page shows it right from the side and from the front, and he has seen it in the game. The first two are mine to say, the third is his.
