# Tasks

What can be worked on. Everything that waits for the owner, and what is closed, stands in [waiting](waiting.md): open it when he tested something, answers, names a task, or asks what waits for him.

In order: `Continue` takes the first row under "Open". `[ ]` open, `[x]` done with proof, `[-]` dropped with a reason. `T2.3` is step 3 in the folder of T2. Ids are never reused: **the next new one is T62.**

## Open

| id | status | title | home | from | note | updated |
|---|---|---|---|---|---|---|
| T59 | [ ] | All three bosses overhauled: darkness for Humbaba 3 and 4, moves that lead into each other, hydra twins that jostle like carriage horses. Humbaba in 2.105.0, the twins in 2.106.0 (tests T3.143, T3.144); next hydra 1 to 4, then Nyarlathotep, then all three to the same odds | [tasks](../playgrounds/T59-boss-overhaul/tasks.md) | him, 2026-12-31 | [boss fights](../knowledge/building/boss-fights.md) | 2026-12-31 |

## Postponed by him

Marked `(later)`. Skip them until he speaks of them, then the row goes up to "Open" without its mark.

| id | status | title | home | from | note | updated |
|---|---|---|---|---|---|---|
| T29 | [ ] (later) | Two kings, design: Alfaromega took up the Baryonyx (2026-12-29); the pair stays Alfaromega's | [tasks](../playgrounds/T29-two-kings/tasks.md) | P28 | his last eye feedback saved there | 2026-12-29 |
| T10 | [ ] | `(later)` Mars overhaul: ground, sediments, ores, caves, then creatures (ordered 2026-12-28) | [tasks](../playgrounds/T10-mars/tasks.md) | — | | 2026-12-26 |

## How a row moves

- **A new task:** a row under "Open", at the top unless he chose another order.
- **What is left needs him:** mark it `(him)` and move the row, whole, to the top of [waiting](waiting.md).
- **He answers:** broken or changed, the row comes back here without the mark. Works: `[x]`, down to "Closed" there.
- How many wait, for the `Brain:` line: `grep -c "^| T.*(him)" .synaptic/tasks/waiting.md`.
