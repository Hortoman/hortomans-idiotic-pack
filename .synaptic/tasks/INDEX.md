# Tasks

What can be worked on. Everything that waits for the owner, and what is closed, stands in [waiting](waiting.md): open it when he tested something, answers, names a task, or asks what waits for him.

In order: `Continue` takes the first row under "Open". `[ ]` open, `[x]` done with proof, `[-]` dropped with a reason. `T2.3` is step 3 in the folder of T2. Ids are never reused: **the next new one is T65.**

## Open

Everything else that is built waits for his test: [waiting](waiting.md).

| id | status | title | home | from | note | updated |
|---|---|---|---|---|---|---|
| T64 | [ ] | Ares, the war engine, last of the four bosses before the Demiurge: naked body, round 11, the iron hull of phase 1 with working pistons (his choice), the living species, and the whole fight as he told it, on the branch `hold/ares`, nothing on main until he says so; **phases 1 to 3 can be fought** (mocks, a private page, the boss arena) and he is tuned to the other three; **twice as big, with the gaits of rhino, hippo and bull, and he falls and slides**; **one bar for the iron, hollow fluted steel, all moves new: hinged scythe, sauropod stamps, tongue and chewing (11:04)**; **black keeled steel with real rust, his choice (16:33)**; **the factory on Mars with the molten ring, his chains and the lid stands (17:10), and iron that rusts**; moved to the cliff of Argyre (17:53) with a slime mould's trails over all Mars, footpaths to the caves, camps, huts and gibberish signs; folded up in a cocoon on three chains, new death, three relics (21:00); hangs from the walls and falls like a stone, his back splits, the Black Phoenix and its whole ending, Tantalum Upgrade with armour, weapons and guns (22:20, mocks and private page); **next: his look, then Pavonis Mons (nest, grown bird, egg, chick, mount)**, then the ending with the Black Phoenix and its polish, trimming the faces, songs | [fight](../playgrounds/T64-ares/fight.md) | him, 2027-01-01 | [boss pipeline](../knowledge/building/boss-pipeline.md) | 2027-01-01 |

## Postponed by him

Marked `(later)`. Skip them until he speaks of them, then the row goes up to "Open" without its mark.

| id | status | title | home | from | note | updated |
|---|---|---|---|---|---|---|
| T29 | [ ] (later) | Two kings, design: Alfaromega took up the Baryonyx (2026-12-29); the pair stays Alfaromega's | [tasks](../playgrounds/T29-two-kings/tasks.md) | P28 | his last eye feedback saved there | 2026-12-29 |
| T10 | [ ] | `(later)` Mars overhaul: ground, sediments, ores, caves, then creatures (ordered 2026-12-28) | [tasks](../playgrounds/T10-mars/tasks.md) | — | | 2026-12-26 |

## Whose task it is

These lists are the owner's: what he ordered, and what he is asked. The column `from` says who ordered it.

- **Work that a contributor brings** (a branch, a pull request, a joined release) comes without rows here. Its tests, repairs and next steps stay on the contributor's own list; the pack gets the changelog and the notes.
- **It enters only** if he asks for it, or as a question for his opinion, in [questions](../playgrounds/T4-questions/tasks.md) or [proposals](../proposals/INDEX.md), with who asks.
- **When joining a branch:** look at the new rows in `tasks/`, the game tests and the questions. One that he did not order goes back to whoever brought it.
- He finds a fault in a contributor's work: his report is a row like any other.

## How a row moves

- **A new task:** a row under "Open", at the top unless he chose another order.
- **What is left needs him:** mark it `(him)` and move the row, whole, to the top of [waiting](waiting.md).
- **He answers:** broken or changed, the row comes back here without the mark. Works: `[x]`, down to "Closed" there.
- How many wait, for the `Brain:` line: `grep -c "^| T.*(him)" .synaptic/tasks/waiting.md`.
