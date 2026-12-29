# T32: zoo fighting arena

**Goal:** an arena where chosen animals fight. · **Owner:** him (design), me (building) · **Row:** T32 · after T31

## His words (2026-12-29)

"A new fighting arena will be built in the shape of a basketball court/pokemon battle field and another simmilar block will allow to choose the battlers, and will spawn the chosen mobs in a state where they will fight each other regardless of temperament."

His answers (2026-12-29): two teams of up to 2; fighters only go for each other, never players.

- 2026-12-29, he tested 2.60.0 and rejected the scripted fight: two gun aliens did not shoot, chat reported damage, their health bars stayed full. **The game's own AI does the fighting** (2.62.0, `make_arena.py`, run after `make_growth.py`). Never fake it again. He says the race is broken too; how is not known yet.

- 2026-12-29, he: the fight is **simply mobs aggroing each other, no workarounds** (2.63.0).

## Tasks

- [x] T32.1 His answers (2026-12-29)
- [x] T32.2 Court in the zoo (2.59.0, `tests/arena_test.mjs`)
- [x] T32.3 Arena block: choose battlers, spawn them hostile to each other, clear and rematch (2.59.0, mock test)
- [ ] T32.4 He tests it in the game

My choices (2026-12-29): the script runs the whole fight (own health, hits, movement), so animals keep resistance and weakness; damage = the attack value, or a tenth of health if it never bites; queen and larva left out.
