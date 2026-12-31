---
description: "Evidence gates for preview, export and editing tools; no implementation commitment"
type: playbook
status: archived
updated: "2026-12-31"
tags: [building, tools, mobs]
---

# What to automate next

**Archived 2026-12-31, kept for its gates.** Overtaken: whole walk cycles exist ([motion](mob-motion.md)), and `tools/ik/live.py` shows any body from the files of the game. A new idea for a tool is a row in [proposals](../../proposals/INDEX.md).

**Study, not a build order.** The pack has generators and a [separate editor](mob-forge.md). Five external preview animals taught us that changing parts and judging rounds cost more attention than drawing a frame. Do not choose a language or another editor on that evidence alone.

| Step | Small experiment | Advance only if |
|---|---|---|
| 0 · preserve | Save a baseline from the existing generator and list what the editor can reopen. Time one wrist correction, from request to judgement | We know where the minutes went and can restore the old animal |
| 1 · compare | Use the [giant's board](therizinosaurus-study.md) twice with recorded poses, cameras and lighting | Identical inputs make a comparable sheet. If manual setup is cheap, keep it manual |
| 2 · share parts | Try the same finger, sheath and claw parameters on the giant and river hunter | Both keep different silhouettes; a length edit changes one input, not two models |
| 3 · check | Sweep the motion for crossed hands, tongue through jaw, sliding planted feet and coincident faces. Include a known bad pose | Each check catches its bad example and clears the good one. Leave taste to people |
| 4 · round trip | Preview and export from one source. Reopen independently; compare bones, UVs, handedness, bounds, poses and texture. Try an edit and re-export | The edit survives reopening. Rendering a mesh is not proof the editable model survived |
| 5 · play | Test one animal, then a group on the target phone. Record frame timing, visible tells and owner verdict | The animal reads and moves correctly within the measured device budget. Profile before rewriting |

## What has actually been tried

- External study: five local previews and exports, matching heads, separate skulls and sole prints. The revised marsupial lion was read back in five poses at three angles. Differences ranged from 1.13 to 2.14 percent of animal pixels under that comparison. **Not a pass threshold**, not a phone test and not proof for the other four.
- The example tongue sweep reported zero jaw penetration for the sampled motion. A static skull fit estimate is a report, not a veto: a deep fossil jaw may need a documented exception.
- No complete walk cycle or editable round trip was established by that study. The export lacked the editable model section expected by the editor. Verify current import support before proposing a format change.
- Keep a baseline, one controlled change, the image pair and a one-line verdict. Automate the first repeated bottleneck. If a sheet and existing tools suffice, stop there.
