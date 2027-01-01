---
standard: synaptic-core
schema_version: 1.0
name: "pack"
scope: "project"
created: "2026-12-26"
updated: "2026-12-31"
links: markdown
---
# Pack brain

The memory of the pack. Chats forget; these files do not. Read this; for `Continue` or a new task also [tasks](tasks/INDEX.md). Open anything else only when the task needs it.

## Where things are

- **What is open:** [tasks/INDEX.md](tasks/INDEX.md). What waits for him, and what is closed: [waiting](tasks/waiting.md), only when he speaks of it. A big one has its own folder in `playgrounds/`, where trying and failing is fine.
- **Ideas, not promised:** [proposals/INDEX.md](proposals/INDEX.md)
- **What we know:** [knowledge/INDEX.md](knowledge/INDEX.md), then one area, then one or two notes.
- **Old notes, unchanged:** `references/raw/2026-12-26/`. Only when a note links there. They are history: if they disagree with a note, the note wins; if a note disagrees with the code, the code wins.

## What you want to do, what to open

One row, one note; the note names the next one if it is needed. Not here: [knowledge](knowledge/INDEX.md), then the index of the area. One part of an animal (eyes, mouth, fur, claws): [its list](knowledge/building/_index.md#animals).

| Job | Open |
|---|---|
| New animal | [mob recipe](knowledge/building/mob-recipe.md): seven steps, each names its note |
| New enemy, a class of them, or how one fights | [enemy class pipeline](knowledge/building/enemy-pipeline.md), then [enemy behaviour](knowledge/building/enemy-behaviour.md) |
| New boss, or a change to one | [boss pipeline](knowledge/building/boss-pipeline.md); who is on which, and where a discovery goes: [the board](knowledge/building/boss-board.md) |
| Repaint one region, new coat | [colour by regions](knowledge/building/colour-regions.md); a whole paint: [its order](knowledge/building/paint-order.md) |
| Moves | [motion](knowledge/building/mob-motion.md); one that jumps or does not play: [a move looks wrong](knowledge/building/move-faults.md) |
| Too slow, too heavy | [the budget](knowledge/building/performance.md#the-budget-of-one-animal), then [lean bodies](knowledge/building/lean-bodies.md) |
| Menu, map, a button or a value on the screen | [the screen](knowledge/building/screen.md); what is there today: [tools and maps](knowledge/game/tools-maps.md) |
| Sound of any kind, research too | [music pipeline](knowledge/building/music-pipeline.md), and what is learned goes there |
| Something is broken | [from a bug to its proof](knowledge/building/bug-playbook.md) |
| Where and how often an animal is born | [spawns](knowledge/building/spawns.md): change it, and prove that it appears |
| Which tests, and how | [testing](knowledge/building/testing.md) |
| A new version, the server check | [release steps](knowledge/building/release-steps.md) |
| First day here | what to install, to run, how to hand in: [README](../README.md#you-want-to-help); then [how he works](knowledge/owner/how-he-works.md) |

## What he says, what I do

| He says | I do |
|---|---|
| `Ideas: …` | One row per idea in proposals, not built. Answer with the list, one line each. "Make", "fix" or "change" something that exists is an order, not an idea |
| `Continue` | First row under "Open" in tasks, its next unticked step, then the next steps of the **same** task until something needs him or the budget runs low. A working pack after each step. A task without a folder is one step. If what is left needs him, mark the row `(him)`, move it to [waiting](tasks/waiting.md), remind him in one line and take the next. Nothing left: say so and offer three ideas |
| `Brain?` | Read this file and the current task again from the repository |
| `I tested this: …` | Works: one line in "Confirmed so far" of the [game tests](playgrounds/T3-game-tests/tasks.md), and tick it if the whole row is covered. Broken: a line there and a new row in tasks, at the top unless he chose another order (now: new mobs first, repairs after). Detail worth keeping: the area's note. Not mentioned: still untested |
| `I want a … mob` | A row in tasks and steps 1 to 3 of the [mob recipe](knowledge/building/mob-recipe.md). Building waits for his pick and its turn |
| `Consolidate` | See below |
| `Light: …` | A new model for an old mob, an imagined creature, or one part of one mob, then stop: [light mode](knowledge/building/light-mode.md). For a small budget |

The words do not have to be exact. If a message mixes ideas, results and orders, sort it first, tell him in two lines how I understood it, then do one of the orders. Without an order, build nothing.

**Consolidate** (on his word, and on my own at the end of every task): put what came up in this chat where it belongs (decision or rejection in its note, idea in proposals, step in its task), merge what is written twice, and check the "Lessons waiting" of the [mob recipe](knowledge/building/mob-recipe.md). Finish with three lines: done, next, to test.

## Before finishing anything

1. Did the game change? Make a [release](knowledge/building/release-steps.md): he can only try what he can download. Changes of one answer share one version. Only notes changed: no release.
2. Update its row or its `tasks.md`. `[x]` needs proof: for a step, the file or the mock test; for the row, his word that it works in the game. Until then the row is `(him)` and stands in [waiting](tasks/waiting.md). `[-]` needs a reason.
3. Save what he decided or rejected in the area's note, with the date. A guess of mine is marked "my choice".
   Sent helpers (subagents)? What they learned is saved too: [helpers write](knowledge/building/helpers.md). Decide it when you send them, not after.
4. Tell him what changed and **why**, with one plain sentence on how that thing works inside only if it is interesting right then (no lessons, no jargon), and what was not tested. New checks go to the [game tests](playgrounds/T3-game-tests/tasks.md); do not send him to test after each change. Offer a good idea in one line whenever there is one. Last line: the `Brain:` line of [CLAUDE.md](../CLAUDE.md).
5. **Did the brain let us down** (skipped it, could not find something, a wrong note, he had to repeat himself)? Fix the cause and add a dated line to [brain troubles](knowledge/building/brain-troubles.md).

**Running out of usage?** Stop editing, make the check pass, and write `HALF DONE:` in the task with what is done and what is missing.

**Writing notes:** one fact lives in one place; short; dated. A note that no `_index.md` links does not exist. If something changes, replace the old text. `status`: `draft` is not confirmed by him or by the game (use it, and say so), `archived` is history. `type`, our own words: `moc` an index, `design` a plan, whose first lines say what is built and what waits for his yes, `technique` how a thing is done, `note` what one area is and why.

**Task files:** brain. Work of several steps gets a folder `playgrounds/T<n>-<name>/tasks.md`; copy the shape of [the mantis](playgrounds/T2-mantis/tasks.md).
