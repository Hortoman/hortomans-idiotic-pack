---
description: "How a class of ordinary enemies is made, from his picture to the release: one body, several kinds, an elite, a place to live, a raid. Stations with gates, the order that saved work, and the mistakes not to repeat"
type: playbook
status: draft
updated: "2027-01-02"
tags: [building, mobs, enemies]
---

# Enemy class pipeline

His order (2027-01-01): "consolidate our findings in enemy class creation and basic enemy behaviour for later as pipelines". Learned on the [Evil Fucking Skeletons](../../playgrounds/T63-jawbone/tasks.md). How they think and fight: [enemy behaviour](enemy-behaviour.md). A single animal: [mob recipe](mob-recipe.md). A boss: [boss pipeline](boss-pipeline.md).

**[P]** proved here, by a picture, a measurement or a mock. **[T]** general knowledge of mine, not looked up and not yet tried here. Nothing below is confirmed in the game yet.

**A class is not a species.** It is one body, bent into kinds that each ask the player another question. He remembers the kind ("the one with his own arm"), so a kind is a handicap or a weapon, never only a number.

## Stations

Done when the gate is true. Each leaves something that works, saved.

| # | Station | Gate |
|---|---|---|
| 1 | **The one thing.** Ask what must be right above all (here: the gaze). Draw only that, until he nods | seen at 4 pixels a unit, as from ten blocks, not only close up [P] |
| 2 | **Body round it.** Proportions in heads (his: 7 to 9), one palette for body and weapon | front, side, back; faces read back from the game files |
| 3 | **Role sheet** (below), one line a kind, before any kind is drawn | no two kinds have the same answer |
| 4 | **Moves of the first kind**, all of them, until he stops correcting | the strip of every second picture looked at from three sides, then the measures: `clip`, `through_him`, `seams.py` |
| 5 | **Kinds out of parts:** same bones, same names; swap the weapon, take a limb away | every clip that does not touch the swapped part is shared |
| 6 | **States of the body:** born as a pile, rider and carrier, disarmed (`qol:arms`) | each is a property, not a new mob |
| 7 | **Bake** (`tools/jawbone/plates.py`): after the last move, never before | old and new side by side at 3 and 10 blocks, and the face close up |
| 8 | **Install** as ONE entity ([below](#one-entity-many-kinds)) | `client_lint` 0, `seams.py` on the installed files |
| 9 | **Mind:** [enemy behaviour](enemy-behaviour.md), alone first, then the group | its measures |
| 10 | **Elite by paint:** the same mob burnt, x1.5, one new verb, one weakness of the others gone | his own file holds only what differs |
| 11 | **A home, not a spawn rule** (his rule for this class): set places, set spots, once each | `bone_homes_test`: none in six hundred tries elsewhere |
| 12 | **Stages:** an event, the zoo's court, the endless waves (a line in `CROWD` of `zoo_waves.js`) | he can meet every kind without searching |
| 13 | **Hold, show, release.** Branch `hold/<name>`, a page with the living models, his go | [release steps](release-steps.md) |

## The role sheet

Fill it before drawing. If two rows have the same last column, one of them goes.

| Kind | In the group he | Asks the player | Reach | Light / heavy | Answer |
|---|---|---|---|---|---|
| Jawbone | keeps your eyes | do you watch the raised arm | wide, near | 5 / 12 | step aside |
| Thighbone | stabs past the others | do you judge distance | narrow, far | 6 / 13 | one step sideways |
| Spare Arm | opens you for the next | where do you stand | very wide | 3 / 9 | away from edges |
| Legless | holds you | do you look down | low | 4 / 10 | jump |
| Legs | nothing | (rest, a joke) | | | |

- **Start of numbers** [P, mock]: health 22 to 36, light a quarter of a bare player's health, heavy a bit over half; the heavy one is paid for with 1.5 s on the floor.
- **One of them must be harmless.** It makes the others worse and the place alive. [T]
- **Four fighting kinds are enough.** More are told apart by nobody in a fight [T]; go on with an elite or a state.

## One entity, many kinds

- Properties with `client_sync`: `kind`, `act` (the number of the clip being played), and one for what he holds. The render controller picks body and sheet by `kind`, `part_visibility` shows weapon or ribs by `arms`. [P]
- Birth by weighted `randomize` events; the script can ask for one by name (`spawnEvent: "qol:kind_2"`). Raid, homes and waves all use that.
- The files only give him legs (`roam`, `hold`, `chase`, `lie`); which blow and when is the script's. A timer in the files calms one whose script is gone: longer than his longest clip, or it cuts the clip. [P]
- A thing that leaves his hand is an entity of its own, drawn from the same sheet, moved by the script.
- A group that the script places needs `minecraft:persistent`, or the place is used up and empty.

## What it cost, and what we would do sooner

- **Sequence:** one kind to the end, then the rest. Every correction to the light blow was made once, not five times.
- **Looking before measuring.** "The arm is not in the ribs: 0" was true, and the blow was still bad. Strip first, numbers after.
- **Measuring after looking.** Feet that pedal backwards and a forearm that twists 88 degrees between two clips are on no strip: `seams.py`.
- **A weapon is a limb:** write a swing as angles round the shoulder. What hangs on a rope is turned again after the rope.
- **Glow is alpha.** `entity_emissive_alpha`, lower alpha shines more; the whole elite is a coat of paint over finished sheets, cut out of space so that the cracks run on from face to face.
- **The bake comes last and the face is the exception:** skull at .16 units and 11 texels a unit, the rest at .5 and 4. 2,559 faces to 1,057. Frames won: unknown; on his phone faces cost little, [bones and material do](performance.md).
- **Ask in one test, several answers.** His best ideas (the kicking prisoner, the blowpipe) came as "other" to my four options: so give him four strange ones, not four safe ones.

Related: [behaviour](enemy-behaviour.md) · [motion](mob-motion.md) · [where an animal is born](spawns.md)

**From Ares (2027-01-01), for a class as well:** sort the moves by what they ask of the player before drawing them; measure jerk on every clip ([how](boss-motion.md#an-animal-under-iron-and-what-came-out-of-it-ares-2027-01-01)); and a creature that hurts itself by its own habit (ramming walls) needs no weak spot.
