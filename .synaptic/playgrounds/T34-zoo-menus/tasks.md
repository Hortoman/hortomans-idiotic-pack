# T34: tome-style choosing for race and arena, chronometer and boxing bell

**Goal:** better race and arena menus and posts. · **Owner:** him (design), me (building) · **Row:** T34 · changes T31 (race, 2.58.0) and T32 (arena, 2.59.0)

Ordered 2026-12-29. He asked for it to be saved **without building**, for another instance to continue.

## His words

"Make the fight and race menu so: every mob is listed like in the tome, they each have one option: choose, clicking it changes to "pick n" n= up to 4, if only one is chosen for the arena, a fight begins when a player enters the other side of the field. Make the race block a chronometer and the fight block a boxing bell."

## What it means (my reading)

- Both menus: a list with one button per mob, with its picture, as in the tome (`openTome` in `QoL_BP/scripts/tome.js`), replacing the four dropdowns (`chooseForm` in `zoo_race.js` and `zoo_arena.js`). Every mob is listed and can be read at once: the tome's blank unseen pages do not apply.
- Each mob has one option, "choose". Tapped, it reads "pick 1" to "pick 4", in the order picked.
- **One fighter picked:** it waits on its side; the fight starts when a player steps into the other half of the court, and it fights that player. This is an exception to "fighters never go for players" (his answer of the same day, still true with 2 to 4). Today fighters have weakness and the script only hits script fighters, so hitting a player and taking the player's hits both need building.
- Race post looks like a stopwatch, arena post like a boxing ring bell (blocks `qol:race_post`, `qol:arena_post`; keep the identifiers, change model and texture).

## Open, with my picks (ask only if needed)

- Sides with 2 to 4 picks: picks 1 and 3 red, 2 and 4 blue (gives 1v1, 2v1, 2v2).
- Tapping a picked mob again takes it off and the later picks move up.
- "Every mob": the arena leaves out the ant queen and larva, both lists leave out the look previews, and animals with no speed cannot race. Include them if they work, else say which are missing.
- One mob picked twice (a mirror match) was possible with dropdowns and is not with one button per mob: accept it, or let him know.

## Tasks

- [ ] T34.1 Picture per mob for the list (the tome has icons for its own animals only: check which mobs lack one)
- [ ] T34.2 The list menu with "choose" / "pick n", both posts
- [ ] T34.3 Arena with one fighter: starts when a player enters the other half, fights the player
- [ ] T34.4 Chronometer and boxing bell models
- [ ] T34.5 He tests it in the game
