# Tasks

What can be worked on. Everything that waits for the owner, and what is closed, stands in [waiting](waiting.md): open it when he tested something, answers, names a task, or asks what waits for him.

In order: `Continue` takes the first row under "Open". `[ ]` open, `[x]` done with proof, `[-]` dropped with a reason. `T2.3` is step 3 in the folder of T2. Ids are never reused: **the next new one is T63.**

## Open

Everything else that is built waits for his test: [waiting](waiting.md).

| id | status | title | home | from | note | updated |
|---|---|---|---|---|---|---|
| T62 | [ ] | Ares, the war engine, last of the four bosses before the Demiurge: naked body, round 11, the iron hull of phase 1 with working pistons (his choice), the living species, and the whole fight as he told it, on the branch `hold/ares`, nothing on main until he says so; **next: polish the Black Phoenix model**, trim the hull to 2500 faces, then the break of the jaw pistons | [fight](../playgrounds/T62-ares/fight.md) | him, 2027-01-01 | [boss pipeline](../knowledge/building/boss-pipeline.md) | 2027-01-01 |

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
