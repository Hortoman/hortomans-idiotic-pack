---
description: "Light mode: making models and imagining creatures on a small budget; one mob per session, nothing else touched, the rest written down for later"
type: playbook
status: draft
updated: "2026-12-31"
tags: [building, mobs, budget]
---

# Light mode

**State: proposed by the megafauna's designer, 2026-12-28.** It starts only when the owner says so; without the word, everything works as before.

It is for the creative part: **giving mobs a much better body and imagining new ones.** Behaviour, lore, research and mechanics wait. One session, one mob, and it ends with something he can see.

He says `Light: …`. Nothing after it: offer three things, one line each, and wait.

## The main ones

| He says | Do | Leave |
|---|---|---|
| **`Light: model mantis`** | A whole new body for a mob that exists, in one go, with [remodel](../../../tools/remodel/README.md). Same joints, moves, size and behaviour | the picture, before and after. His yes: `apply` and a release |
| **`Light: models`** | `remodel.py list`; propose the three that would gain the most, and why | his pick |
| **`Light: imagine …`** | A creature that does not exist, or the missing one of a family, drawn on the joints of the nearest mob (`start <new> --from <mob>`) | a picture and five lines: what it is, its one signature part, where it lives, what it does to its neighbours, what it would need |
| **`Light: fix the head of …`** | One part or one colour of a model | before and after |

## The small ones

| He says | Do | Leave |
|---|---|---|
| `Light: ideas …` | sort what he dictated, in his words | one test, five questions at most |
| `Light: place …` | what it does in the world: [animals that live together](mob-families.md) | its job, its limit, a signal it leaves, one it reads |
| `Light: gap …` | the empty job in a place or a family | one animal, as an idea |
| `Light: relation … and …` | who leaves what, who reads it, what the player sees | five lines |
| `Light: move …` | one animation | five frames |
| `Light: review …` | look at one mob or note and say what is weak | three points, the best first |

## Rules

1. **Only the body.** Anything else that comes up (a new attack, sounds, taming, the item) becomes a line `LATER:` in the mob's task. Do not start it, do not ask about it.
2. **Read little:** the brain, the README of the tool, `mobs/mantis.py` as the example, and the mob's own file. Not the area, not the old generator.
3. **No research.** The [science](../science/_index.md) sheets there are, and what everybody knows of the animal. A doubt that matters: `RESEARCH:` in the task, never a guess written as fact.
4. **Look, correct, look again:** three pictures at most before he sees it. Correct the worst thing, not all of them.
5. **Be brave with the shape, faithful with the animal.** One part larger than life, all the rest believable. He chose the colours there are: keep them, better painted.
6. **Never apply without his yes.** Applied: a release, and he looks at it in the zoo. Not good: `undo`.
7. **End:** the picture, one line on what is new, the `LATER:` lines, the next mob to propose. Stop.

## Not for light mode

Behaviour, a new skeleton or new joints, a mechanic that touches several mobs, shared files such as `kit.py`. Say so and leave them as `HEAVY:` in the task.
