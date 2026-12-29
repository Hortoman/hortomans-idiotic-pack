# T34: tome-style choosing for race and arena, chronometer and boxing bell

**Goal:** better race and arena menus and posts. · **Owner:** him (design), me (building) · **Row:** T34 · changes T31 (race, 2.58.0) and T32 (arena, 2.59.0)

Ordered 2026-12-29. He asked for it to be saved **without building**, for another instance to continue.

## His words

"Make the fight and race menu so: every mob is listed like in the tome, they each have one option: choose, clicking it changes to "pick n" n= up to 4, if only one is chosen for the arena, a fight begins when a player enters the other side of the field. Make the race block a chronometer and the fight block a boxing bell."

His addition (2026-12-29): "Idea: give up to four buttons per animal to fix the mirror match issue. Add the other recent steps not done yet that have been mentioned in this chat t34 (baryonyx not included)"

## What it means (my reading)

- Both menus: a list with one button per mob, with its picture, as in the tome (`openTome` in `QoL_BP/scripts/tome.js`), replacing the four dropdowns (`chooseForm` in `zoo_race.js` and `zoo_arena.js`). Every mob is listed and can be read at once: the tome's blank unseen pages do not apply.
- Each mob starts with one button, "choose". Tapped, it reads "pick n" (1 to 4, in the order picked) and another "choose" button for the same mob appears under it, up to four buttons for one mob, so the same animal can be picked again. Four picks in all. (Showing four buttons for every mob at once would make a list of some 170: my pick is to add them as picked.)
- **One fighter picked:** it waits on its side; the fight starts when a player steps into the other half of the court, and it fights that player. This is an exception to "fighters never go for players" (his answer of the same day, still true with 2 to 4). Today fighters have weakness and the script only hits script fighters, so hitting a player and taking the player's hits both need building.
- Race post looks like a stopwatch, arena post like a boxing ring bell (blocks `qol:race_post`, `qol:arena_post`; keep the identifiers, change model and texture).

## If the racers do not walk (his note, 2026-12-29)

If racers slide without moving their legs (not tested yet), just turn on their walk animation: the script already moves each at its own speed, so it will not look janky. The same should go for arena fighters, which are moved the same way (my addition). Mover: `place` in `zoo_race.js`.

## Open, with my picks (ask only if needed)

- Sides with 2 to 4 picks: picks 1 and 3 red, 2 and 4 blue (gives 1v1, 2v1, 2v2).
- Tapping a "pick n" button takes that pick off and the later picks move up.
- "Every mob": the arena leaves out the ant queen and larva, both lists leave out the look previews, and animals with no speed cannot race. Include them if they work, else say which are missing.

## Tasks

- [x] T34.1 Picture per mob for the list (the tome has icons for its own animals only: check which mobs lack one)
- [x] T34.2 The list menu with "choose" / "pick n", both posts
- [x] T34.3 Arena with one fighter: starts when a player enters the other half, fights the player
- [x] T34.4 Chronometer and boxing bell models
- [x] T34.5 Radio block and portable radio: same menu in both, horto fm and alfaro fm, tantalum recipes, the portable one plays from anywhere on you and can sit in the offhand ([his words and answers](../T33-radio/tasks.md))
- [ ] T34.6 The songs, when he and Alfaro send them (a separate music pack was my suggestion, not decided)
- [ ] T34.7 He tests all of it in the game

2.60.0 (2026-12-29, mock tests): pictures for all but the two astronauts; `tests/race_test.mjs`, `arena_test.mjs`, `radio_test.mjs`. My choices: the lone fighter resets when you leave the court; swords, axes and arrows hurt it, other things 1; a radio reaches 24 blocks. Silent until T34.6.

**Later, his "possibly":** the portable radio becomes a phone with scrolling memes he provides. Not part of this task until he asks.

- [2026-12-29] He sent four songs. 2.65.0: listed on horto fm and Neurosis as Babel's theme. **Never commit the audio**: commercial recordings, public repo. It is in a private `Hortomans_Music_Pack.mcpack` given to him in chat (uuid5 of "hortomans-music-pack/header"), sound ids in `radio_data.js`. To add a song he must send all of them again, or add it to his pack.
