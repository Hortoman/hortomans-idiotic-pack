# 2.107.1
**Fewer wild Therizinosaurus, and the whole of 2.107 told properly.** Bosses with voices and music, a home for the big bugs, a giant insect that glides. Not tried in the game yet: tell us what looks wrong.

## New since 2.107.0
- **Fewer Therizinosaurus** · Alfaro. Only in forests and taigas, a third as often. *Try:* a plain, then a taiga.

## The big things of 2.107
- **Bosses with voices and music** · Hortoman. Real screams, Humbaba talks, and the music follows the fight. *Try:* the Tower of Babel.
- **Bosses that chain their blows** · Hortoman. The hydra and Nyarlathotep no longer pause between two; his last body is a skull that bites and grows. *Try:* World & Cheats > Zoo & Worlds > Boss Tests.
- **A Therizinosaurus that defends itself** · Alfaro. New body and voice. It warns for three seconds: step back. *Try:* survival, within 14 blocks.
- **Gigatitan** · Alfaro. A giant insect to tame, ride and glide on. *Try:* its spawn egg.
- **Bugs with a home** · Alfaro. Big arachnids leave the meadows, guard monster rooms, raid at night. *Try:* World & Cheats > Trigger Events > Arack Attack.

## Smaller things
- **New anthills** · Alfaro. Coloured crumbs show which room comes next, workers carry meat to the larvae, and a larder keeps the iron in a chest.
- **Insect house** · Alfaro. Nine rooms beside the zoo's museum. The zoo builds itself again on your next visit.
- **Map of dungeons** · Alfaro. Inside an anthill the map shows its storeys, with a page of signs.
- **Floor of the redwoods** · Alfaro. Off by default: `/scriptevent qol:floor on` in a giant taiga. Logs turn into earth, small animals into rings of ferns, and a quiet fire burns low.
- **Music switch** · Hortoman. Settings > Controls & HUD > Music of Babel & Humbaba: ours, the four old songs (with the separate music pack), or none.
- **Names** · Alfaro. Eleven spawn eggs show a name instead of a code.
- **Lighter animals** · Alfaro. Fewer moving bones and a cheaper skin material, same looks.

## Good to know
- In creative the Therizinosaurus ignores you. Its cassowary, condor and crane looks come only from Spawn Mobs and stay peaceful.
- Anthills that already stand do not change.
- Nyarlathotep is still in beta: only from Boss Tests, not on Mars.
- The download is about 109 MB, 25 more than 2.106.1, for the music and voices.

## Technical details
**Tested, and how**
- Fewer Therizinosaurus: in 30,000 simulated picks of the pack's own helper, 695 in the woods by day where there were 1,995, and none in plains, savanna, swamp, jungle or meadow. The game's spawn rule went from weight 6 to 2. How many you really meet is not measured. On the official server this version loads, 205 of 205 creatures appear, and it does not complain about the new rule. 106 of 107 mock tests pass on a Mac; the other is `nyar_test`, below.
- 2.107.0: 105 of 106 mock tests passed on x64; the last needed a Python that machine lacked and passed on a Mac. On the official server 205 of 205 creatures appeared. For the bosses that only says that they load.
- In the game: nothing.

**If you work on the pack, you may run into this**
- *Spawns:* `spawns.js`, `make_spawns.py` and the Therizinosaurus's spawn rule changed. It left the green pool for `NARROW`, which now knows `green` and `share`. Its neighbours gain a little: from about 6.7 to 7.0 % of the picks each.
- *Animals:* portrait, radar, crowd and food come from `tools/roster.json`. A new animal needs its row there, and `roster_test` names the file that lacks one.
- *Therizinosaurus:* its defence is in `claws.js`. Its five calls stand beside the bosses' in `sound_definitions.json`.
- *Bosses:* `make_arena.py` run today adds fighting groups to the hydra's egg. Look at the diff before you keep it.
- *Tests:* `nyar_test` fails on a Mac with ARM and passes on x64. That is the processor, not your change.
