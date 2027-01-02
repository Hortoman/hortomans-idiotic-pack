---
description: "Index of how things are made: animals, bosses, engine and code, work and releases. Each line says when to open the note"
type: moc
status: active
updated: "2027-01-01"
tags: [building]
---

# Building

Four parts. Each has one note to start with, in bold; the others are opened when their line fits what you are doing.

## Animals

**Start: [mob recipe](mob-recipe.md)**, from an idea to a living mob, for any animal.

**An enemy, or a class of them: [enemy class pipeline](enemy-pipeline.md)**, one body in several kinds, an elite, a home; **[enemy behaviour](enemy-behaviour.md)**, how one thinks and how several fight as a group.

*Before drawing*
- [state of each animal's body](mob-status.md): is this one done, and which comes next
- [designs kept, and designs that left](kept-designs.md): Condor, Cassowary and Crane as ideas; the old bodies and their last commit; how to retire one
- [real animals and upgrades](mob-study.md): a real animal to study, or an old mob to improve without losing what is good
- [mechanic glossary](mob-mechanics.md): you need a verb, a signal or a missing partner
- [animals that live together](mob-families.md): a design of several, who does what for whom
- [names, and the family in the roster](animal-names.md): what to write in the files of a new animal
- [light mode](light-mode.md): he says `Light`. Tool: [remodel](../../../tools/remodel/README.md)
- [model from picture](model-from-picture.md): he sends a photo or a drawing to build from · [whose bone is this](../science/name-from-a-bone.md): he asks what animal a skull or a bone is
- [Mob Forge](mob-forge.md): a file from his own editor (parked)

*Body*
- **[the bar](creature-standard.md): what an animal must pass, and in which order it is drawn**
- [mob looks](mob-looks.md): what makes it recognised: signature part, faces, coat, claws
- [components](components.md): **take a part from here before drawing one**; each with its cost
- [bodies](mob-bodies.md): how trunk, feet and claws are built, how a finished body is checked · [faces](mob-faces.md) · [eyes](mob-eyes.md) · [mouths and teeth](mob-mouths.md) · [ready pieces](../../../tools/remodel/pieces/README.md)
- [more detail for less](lean-bodies.md): before exporting any body, or when one is too heavy
- [flat first, then fat, and movement first](flat-first.md): a compact animal on few leaning boxes; **how a gallop is made**; a trial, with what it saves
- [heads in clay](clay-heads.md): a head that must look round, on few faces

*Paint*
- [order of paint](paint-order.md): any texture, first
- [colour by regions](colour-regions.md): change one part and prove the rest is untouched; many coats from one drawing
- [coats and skin](coats-and-skin.md): fur, feathers, scales, lips, folds
- [flesh and slime](flesh-and-slime.md): wet, raw or see-through things · [dirt and gore](mob-grime.md): it looks too clean or too cute
- [colour variants](piece-variants.md): one body, several coats

*Moves and behaviour*
- [motion](mob-motion.md): any clip, and why one looks rough · [a move looks wrong](move-faults.md): it does not play, jumps, spins, slides
- [where an animal is born](spawns.md): its land, how common, and what proves that it appears; who is still there when you come back
- [dances](../../../tools/dance/README.md): every new body needs one; also how to put one move on many bodies
- Solved in the game, ready to reuse: [grab and sting](piece-grab-sting.md) · [jaws](piece-jaws.md) · [wings](piece-wings.md) · [shooting and flying](piece-shoot-fly.md) · [mount](piece-mount.md) · [taming](piece-taming.md)

*Designs, not built*
- [class, tier, looks](mob-ranks.md) and [rank, alpha, cousin](species-ranks.md): how much work a species deserves, how good one individual is. Two drafts that disagree; the top of each says which to read
- [the megafauna's behaviour](megafauna-family.md): their bodies are in the pack, this is what they would do

*Showing one, and hearing what he thinks*
- [comments that point](mob-sheet.md): a mob is ready to be judged, or is to change: he touches a part and leaves a note
- [page for a group](family-page.md): a finished design of several · [creature page](creature-page.md): one animal, front and back

## Bosses

**Start: [boss pipeline](boss-pipeline.md)**, from first idea to release, station by station.

- [the board](boss-board.md): who has which boss, where a discovery goes
- [combat system](boss-fights.md): a fight, or a mob with several attacks, feels unfair or dull
- [motion of bosses](boss-motion.md): weapons that let go, three limbs, tentacles
- [boss checks](boss-checks.md): an imagined body stands, to pick what to test on it
- [the arena](arena.md): numbers of a boss changed: any against any, with the odds
- **[Music pipeline](music-pipeline.md): any sound: music, voices, ambience, effects.** From his songs to music that fits the ticks of the game, the tools tried, mistakes; with [the tool](../../../tools/sound/README.md)
- [voices of the bosses](boss-voices.md): a boss screams or speaks: who plays whom, how a script asks for a cry
- [limbs that find their target, cut faces, the live page](../../../tools/ik/README.md): hands that hold, feet that do not slide, and any body, animals too, on his phone

## Engine and code

**Start: [module map](module-map.md)**, the row of a script before touching it.

- [Bedrock traps](bedrock-traps.md): something fails without a word, or you use a part of the game for the first time
- [performance](performance.md): what one animal may weigh, what the pack costs, how to count real frames
- [large scale](large-scale.md): herds and crowds (prototypes, off by default)
- [the world that remembers](ecosystem.md): traces, records by region (off by default)
- **[the screen](screen.md)**: a menu page, the wheel, a value on the game screen; what Android does to them
- [HUD buttons](hud-buttons.md): how a button there reaches a script
- [signs over the map](map-signs.md): pictures the script moves over the HUD: how, what each letter means, who gives way
- [a picture made of letters](map-letters.md): how a phone lays the letters of our maps, how sharp they can be, where block colours come from, limits measured and only read
- [the sharp land](sharp-map.md): how both map engines draw the land in sharp letters, what that costs, its switch, adding a colour or a letter, the one-photo check
- [ideas for the screen](screen-ideas.md): a new page, wheel or value: who solved it well, what Bedrock allows, the newer forms

## Work and releases

**Start: [release steps](release-steps.md)**, whenever the game changed.

- [how a big release is told](release-text.md): the order of its text, with a template; also for a pull request
- **[from a bug to its proof](bug-playbook.md)**: he says something is broken
- [testing](testing.md): what can be proved from here, what cannot, and how to run it · [checks on the finished files](../../../tools/check/README.md)
- [his narrated videos](video-feedback-playbook.md): he sends a recording of a test
- [how to look at a place before he does](generation-handoff.md): builds, islands, land: method and tools
- **[tools by job](tools-map.md)**: before writing a tool, or when you do not know which one
- [open research](open-research.md): what nobody here knows yet, and where to look
- [helpers write](helpers.md): before sending a subagent
- [brain troubles](brain-troubles.md): a note was wrong or not found

**Archived:** [tool roadmap](mob-tool-roadmap.md) · [Therizinosaurus rehearsal](therizinosaurus-study.md)
