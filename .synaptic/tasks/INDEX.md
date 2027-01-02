# Tasks

What can be worked on. Everything that waits for the owner, and what is closed, stands in [waiting](waiting.md): open it when he tested something, answers, names a task, or asks what waits for him.

In order: `Continue` takes the first row under "Open". `[ ]` open, `[x]` done with proof, `[-]` dropped with a reason. `T2.3` is step 3 in the folder of T2. Ids are never reused: **the next new one is T67.**

## Open

Everything that is built waits for his test: [waiting](waiting.md). New rows: `| id | status | title | home | from | note | updated |`.

| id | status | title | home | from | note | updated |
|---|---|---|---|---|---|---|
| T65 | [ ] | **Release what is held back.** It is finished, on `main`, and in no version yet: the muted mouth of the exo helmet, diamond's toughness, exo from diamond only, pets that hurt the great bosses, enchantments for guns and chainsword, Boss kit fully enchanted | [the text for the changelog](../../tools/NEXT.md) | him, 2027-01-02, 06:28: "give the publish task to the next person to update the pack" | **No release of its own and no further question: it goes out with the next version anybody makes,** under that number. Add your own text to `NEXT.md`, keep what stands there, then the [release steps](../knowledge/building/release-steps.md). All 139 test files passed with it. Afterwards: in T3.165 and T3.166 of the [game tests](../playgrounds/T3-game-tests/tasks.md) put the real number for "next version", and close this row | 2027-01-02 |

**Asked, not answered, so not done:** the tantalum sword and axe in Ares' rusted steel (they are still clean blue).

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
