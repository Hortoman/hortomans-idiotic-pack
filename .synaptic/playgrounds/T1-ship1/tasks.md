# Ship 1: sting fix, whip animals, trilobite, dead astronauts

HALF DONE: built and mock-tested on 2026-12-27, not released, not in the game files of main.

**Row:** T1 (also T5, T7, T8) · The work is in [ship1-source.patch](ship1-source.patch): scripts, tests and generators only. Everything else is generated.

## To finish it

1. From the repository root: `git apply .synaptic/playgrounds/T1-ship1/ship1-source.patch`
2. Clone `Mojang/bedrock-samples` (public). In `QoL_BP` run `make_scorpion.py`, `make_whips.py`, `make_trilobite.py`, `make_spawns.py`, then `make_mars_undead.py <path to the samples>`. This rebuilt every file exactly on 2026-12-27.
3. Run the mock tests, count the `FAIL` lines.
4. Module map: add `whips.js` (poison spray of the whip scorpion) and `astronauts.js` (places dead astronauts on Mars); `scorpion.js` now serves three grabbers, `mounts.js` also climbs walls.
5. [Release](../../knowledge/building/release-steps.md) as 2.29.0, delete the patch and this folder's `HALF DONE:` line.

## Tasks

- [x] T1.1 Sting: the tail now draws back and stabs in front (before, it curled tighter into itself), hits 9 ticks later with sound and sparks, swings even at nothing and says when it is recharging · mock test `whips_test.mjs`
- [x] T1.2 Amblypygid and uropygid, with climbing under a rider (my way: floated up the wall) · mock test
- [x] T1.3 Trilobite · built
- [x] T1.4 Dead astronauts: vanilla husk and parched with our suit as a second layer, placed on Mars by script · mock test
- [ ] T1.5 Release
- [ ] T1.6 He tests: does the sting land? Does the whip spider climb with a rider? Do the suits move with the vanilla mob?

## Log

- L1 [2026-12-27] Built in a chat that had not read the brain yet; parked here because his order was brain only.
