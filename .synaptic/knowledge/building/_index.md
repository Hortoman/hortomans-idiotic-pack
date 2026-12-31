---
description: "Index of how things are made: mobs, releases, traps, tests, code"
type: moc
status: active
updated: "2026-12-30"
tags: [building]
---

# Building

**Mobs, the heart of the pack**
- [mob recipe](mob-recipe.md): from an idea to a living mob, step by step, and how the recipe improves. **Start here for any mob**
- [light mode](light-mode.md): new models for old mobs and imagined creatures, one per session, for a small budget. Starts with his word `Light`. Tool: [remodel](../../../tools/remodel/README.md)
- [Real animals and upgrades](mob-study.md): evidence to storyboard, with a [Therizinosaurus rehearsal](therizinosaurus-study.md)
- [Mechanic glossary](mob-mechanics.md): look up a verb, a signal or a missing partner · [Tool roadmap](mob-tool-roadmap.md): what to measure before building
- Pieces already solved, to combine: [grab and sting](piece-grab-sting.md) · [jaws](piece-jaws.md) · [wings](piece-wings.md) · [shooting and flying](piece-shoot-fly.md) · [mount](piece-mount.md) · [taming](piece-taming.md) · [colour variants](piece-variants.md)
- [mob families](mob-families.md): several animals that live together: one trait each, cycles, signals
- [family page](family-page.md): showing a finished design, light in the brain or as a showpiece. Example: [megafauna](megafauna-family.md), whose models and order of work are in [tools/megafauna](../../../tools/megafauna/README.md)
- [class, tier, looks](mob-ranks.md): how much work a species gets, how good one individual is, what it looks like (first design with numbers, waits for his yes)
- [rank, alpha, cousin, and the door](species-ranks.md): a newer design of the same, for [Hortoark](../game/hortoark.md): five ranks, the alpha, what makes one unique, six questions and one sheet before any drawing (draft, waits for his yes)
- [state of each animal's body](mob-status.md): what is done, what waits for the new way, in which order
- [mob looks](mob-looks.md): signature part, faces, coat, claws, skull, footprints, moves
- [coats and skin](coats-and-skin.md): fur, feathers, scales, lips and folds: which kind, rules, weight
- **[components](components.md): the library of ready parts with their cost and class, and the recipe for a new family from nothing**
- [eyes](mob-eyes.md) · [mouths and teeth](mob-mouths.md) · [bodies and what they cost](mob-bodies.md) · [motion](mob-motion.md): how each part is drawn and moved, with [ready pieces](../../../tools/remodel/pieces/README.md)
- [flesh and slime](flesh-and-slime.md): how skin, guts, worms, vessels and slime get their colour, and the ready paints in `tools/ik/gore.py`
- **[more detail for less](lean-bodies.md): bodies of single plates and the tool that lightens a finished one.** Read it before drawing or exporting any body
- **[order of paint](paint-order.md): ten steps from base to glow, for mobs and bosses alike, and coats that change in play. Start here for any texture**
- **[heads sculpted in clay](clay-heads.md)**: sockets, brows, jaws in the round, photographed onto few faces; brushes with height; the mistakes already made
- [mob-grime.md](mob-grime.md): dirt, blood and gore that do not look clean: how Half-Life got it, the recipe, the traps
- [boss checks](boss-checks.md): what of all this may serve an imagined boss, to pick from
- **[The board of the boss chats](boss-board.md): who has which boss, what is already made, where a discovery goes.** An addition to the notes here, never in place of them
- **[The boss test arena](arena.md): any boss against any boss or a team, on the real scripts, with the odds.** Rebuild it after a change to a boss
- **[Boss pipeline](boss-pipeline.md): from first idea to release, station by station, with the shared kit, lab, report card and starter, and what it trades with the mob recipe. Start here for any boss**
- [Combat system](boss-fights.md): FromSoftware's principles and the switch for each in our kit: windows, choice, strings, breath, places, phases. For any boss, and for a mob with several attacks
- **[Music pipeline](music-pipeline.md): from his songs to music for a boss or a place that fits the ticks of the game: stations, the real guitar and amps, mistakes. Start here for any sound**, with [the tool](../../../tools/sound/README.md)
- **[Voices of the bosses](boss-voices.md): real screams nearly untouched, who plays whom, how a script asks for a cry**
- [inverse kinematics and cut faces](../../../tools/ik/README.md): limbs that find their target, hands that close on things, walks whose feet do not slide, round bodies, and the files for the game
- [dances for any body](../../../tools/dance/README.md): tell it the hands and the feet of a mob and it dances; also the way to put one move on many bodies
- [creature page](creature-page.md): an illustrated page for one animal, front and back
- [model from picture](model-from-picture.md): turning his photo or drawing into boxes
- [Mob Forge](mob-forge.md): his mob editor, a separate project, and the file both share

**Code and releases**
- [release steps](release-steps.md): everything a new version needs
- [module map](module-map.md): what each script does. Read the row before touching the file
- [Bedrock traps](bedrock-traps.md): what fails silently in the game
- [HUD buttons](hud-buttons.md): how a button on the game screen reaches a script, what is proved and what is not
- [testing](testing.md): what can be checked from here and what cannot
- [measuring performance](performance.md): what the pack costs, who can see it, and how to count real frames
- [the world that remembers](ecosystem.md): records by region, traces on arrival, the budget of animals near a player (off by default)
- [large scale](large-scale.md): what an animal really costs, travelling herds, groups drawn as one thing, a director (prototypes, off by default)
- [helpers write](helpers.md): sending subagents: who writes down what they learn, and the line for their brief
- [video feedback playbook](video-feedback-playbook.md): audio-first, <0.1%-frame pipeline for narrated phone playtest recordings & in-video QR diagnostics
- [brain troubles](brain-troubles.md): when the brain failed, and the fix
- [generation hand-over](generation-handoff.md): where the builds of 2.72.0 to 2.84.0 stand, the tools to look at them, his taste, what is left
