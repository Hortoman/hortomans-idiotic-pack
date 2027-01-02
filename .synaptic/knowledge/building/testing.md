---
description: "What can be checked from here, how to run it and what only he can prove"
type: knowledge
status: active
updated: "2027-01-02"
tags: [building, tests]
---

# Testing

Nothing from here sees the game. There are four levels, never mixed up:

| Word | Means | Who |
|---|---|---|
| mock-tested | the logic works against a fake game | me |
| tried on the official server | the real engine loads the files and runs the scripts; it draws nothing | me ([when and how](release-steps.md), step 7) |
| tested in game | he played it and said so | him |
| untested | neither | |

- **Health check:** `python3 QoL_BP/handoff_check.py`: versions, change log, module map, links of the brain, syntax, imports. The name is old; it no longer needs `HANDOFF.md`.
- **Finished files:** [tools/check](../../../tools/check/README.md): wrong names in the client's files (the health check runs this one), clips, view boxes, memory of the pictures, and the official server where there is Docker.
- **Mock tests:** from `QoL_BP`, pass the **basename only** (not `tests/<name>`): `PACK_ROOT=<folder that holds QoL_BP> sh tests/run_tests.sh <name>_test.mjs`. All: `for f in tests/*_test.mjs; do PACK_ROOT=<root> sh tests/run_tests.sh "$(basename "$f")"; done`. Each run deletes its temporary copy of the scripts; `KEEP=1` keeps it and prints where it is.
- **A test can print FAIL and still end well: count the FAIL lines.**
- `creatures_test` needs `PACK_ROOT=<folder that holds QoL_BP>`; `babel_test` needs the files written by `babel_gen.py` (needs numpy). How many tests there are: `ls QoL_BP/tests/*_test.mjs | wc -l`; what passed belongs in the task, not here. What each asks: `grep -m1 '^//' QoL_BP/tests/*_test.mjs`.
- **Boss tests throw the same dice every time, but not on every machine:** the last digits differ between a Mac with ARM and GitHub (x64), and a whole fight drifts apart. `nyar_test` fails on such a Mac and passes on x64 (2027-01-01). Before calling it broken: `docker run --rm --platform linux/amd64 -v "$PWD:/w" -w /w/QoL_BP -e PACK_ROOT=/w node:22-slim sh tests/run_tests.sh nyar_test.mjs`. Other dice: `SEED=2`. On 2027-01-01 it failed on an x64 computer too: the tower made one other move before it spat the skull. **A check on a boss must allow what he may choose;** it gives him 13 s now.
- `minimap_ux_test.mjs` checks PNG RGBA bounds (`glyph_E2.png`), 16 arrow/compass orientations, `server_form.json` & `hud_screen.json` invariants, mock read budgets, `2.5D Relief` / `Rei 2D Satellite` parity and zero-read swaps, plus dynamic Zoo mob grouping (`ZOO.mobs.length + 1`); real Android FPS, GC pressure and font pitch remain in-game checks.
- `handoff_check.py` only sees the first name of `export const A = 1, B = 2`: one export per line.
- Mojang's sample files: `git clone` of `Mojang/bedrock-samples` works; so did single files from `raw.githubusercontent.com` (2026-12-31).
- **Read on the official server without being fooled (2026-12-31):** a saved animal is not gone if its ground is not loaded: put a `tickingarea` there first, and restart once with the old pack to compare. A property that a script sets reads back only on a later tick.
- **A player on the official server, without a phone:** a small pack of its own beside ours that depends on `@minecraft/server-gametest` and calls `spawnSimulatedPlayer`; the world needs the Beta APIs experiment. Turn fall damage off and give it resistance and regeneration first, or it dies of its own arrival and answers nothing. **It wakes hardly any land by itself** (1 or 2 chunks where it appears, none after it moves): give it a ticking area that goes with it, or its animals and blocks stand still and the test lies (2027-01-01). It walks, stands, enters the zoo and plays the Automatic Test; it draws nothing. Copy the packs into the server's folders, no `.mcaddon` needed.
- **The official server sometimes dies while starting,** `free(): invalid next size`, before any script runs: about one start in ten on a Mac with ARM, where it runs translated (2027-01-01). It is not the pack: look for the line in the log, start again, and count it apart.
- Tests with a time budget (`rush_test`; `minimap_ux_test` in its line of the scanner, about one run in ten on a busy computer, counted 2026-12-31) may fail when all run at once on a busy computer: run them alone before believing it.
- He sends a narrated recording: [how to read it](video-feedback-playbook.md). A build or land, seen from here: [the tools that draw it](generation-handoff.md).
- What he has to try: [game tests](../../playgrounds/T3-game-tests/tasks.md). What he already confirmed is at the top of that page.

## An old world under a new pack

Worth it whenever ground, an id or a saved shape changes: the mocks know only the worlds we wrote ourselves. Done for the islands of 2.111.0 (official server, 2027-01-02).

1. **Save the old world first.** Start the server with the last published `.mcaddon`, let a player made of script use what will change (build the zoo, put animals down, name one), `stop`, wait until it has ended, and keep the folder. Each try then starts from a copy.
2. **Open the copy with the new pack,** both packs in place and the two `world_*_packs.json` with the new version.
3. **Ask through the pack's own code** (`planIn`, `travel`), from a script of the laboratory that prints one JSON line an answer. What should stand there comes from the plan, never from a list written by hand.
4. **Stop, and open it a third time.** Some faults only show then: what was there twice, what wakes up late.

**Before you believe a fault, suspect the question.** Two of the things that looked wrong were: cacti that broke, and a trip that began before the last one had let its land go. The others were not:
- "Nobody there": the land was not loaded. Go there with `travel`, hold it with a ticking area, wait 50 ticks, then count.
- "A stranger": a place rounded to a grid, with the figure exactly on a half (51.1 x 5 = 255.5). Compare by distance, never by rounded numbers.
- "Light where there is no lamp": land that is not loaded answers 15 to `getLightLevel`, and `getBlock` nothing. Ticking areas of 128 x 128 never loaded whole, twice; 96 x 96 did every time. Count only once every block you ask about can be read (2027-01-02).
- "Animals gone": spawn rates and fights thin them out. One kind a run, each in its own pen.
- Land that did not load for minutes, twice, on a computer with all its cores busy; ten openings in a row were fine afterwards. Repeat before looking for a cause, and count it.

## A scene for the test hall

The hall on the zoo's [Tests island](../game/zoo-isles.md) has two kinds of tests on one list. **Performance** counts what a device can carry. **Mechanics** saves whoever tests the walk, the commands and the waiting: a scene sets itself up before him in 10 to 20 seconds, he looks, and presses Good, Odd or Skip. In the pack since 2.109.0, mock-tested and tried on the official server.

1. Add a row to `SCENES` in `lab_scenes.js`. Its head says what each field is; the menu, the marks, the board and the QR come by themselves.
2. **Run the code of the game, never a copy.** If it has no way in, give it a narrow one that takes an animal, a player or a place (`kingLab` in `claws.js`, `logStage` in `floor_log.js`, `graveStep` in `floor_grave.js`). Look for one that is there already: the Evil Fucking Skeletons needed no line of their own file changed, `notice(m, player)` and `mindOf(m)` were exported.
3. Use only what `c` offers. Animals and blocks go by themselves, and health, hunger, armour, game mode and difficulty come back, also after he walks out, dies or the game closes. **A scene that changes anything else must add it to `keep` and `giveBack` in `lab_stage.js`.**
   **`c.animal` gives an exhibit, `c.wild` a wild one.** Some minds (the skeletons) leave everybody alone while a tag begins with `qolzoo_`; `c.wild` uses another tag and the spawn event you name. What such animals throw goes into the row's `litter`. Blows add up: `bear` waits, lets the loss be seen for a second and then heals (at once where the next blow could kill), or a test kills its visitor. Healed on the next tick, as at first, a visitor thought the blows took nothing.
4. Let the script judge what it can measure, and return `ok: null` where only eyes can tell. Scripts cannot see how a move looks.
5. `lab_scene_test` plays every row, breaks it off at many moments and compares the hall block by block. *It worked when no line says FAIL and the length it prints fits `secs`.*
6. What the hall cannot show honestly goes into `OUTSIDE` with the reason, and is not faked.

What the pen has: 23 by 18 blocks, seven high under the lamps, a hard floor. Two traps: **lines of invisible light stand in it** (x 101, 107, 113, 119, 4 and 7 above the floor), so clear them where blocks must lie; and an animal of 4.3 blocks on a hill of 4 touches a lamp unless it keeps to the lane between two rows of them.

## Which tests for which area

The first ones to run; the names lack their `_test.mjs`. Not here, or in doubt: `grep -l <script or animal> QoL_BP/tests/*_test.mjs`. Before a release GitHub runs them all.

| I touched | Run |
|---|---|
| any script | `load`, and `handoff_check.py` |
| menu, wheel, buttons, forms | `menu_homes`, `hud_buttons`, `forms` |
| the game screen, the map | `minimap_ux`, `hud_buttons`, `map_buttons` (what shows and where, read by `ui_reader.mjs`); its dungeons `dungeon`; diagnosis `diag` |
| a new animal, its row, its files | `roster`, `creatures`, `growth`, `zoo` |
| a body, a sheet, a clip | `sheets`, `solid`, `clips`, `lean`, `far`; the kings `kings`; a look of the zoo `looks` |
| where animals are born | `spawns`, `places`, `roster`, `growth`; lurkers `lurkerspawn`; the options that are off by default `director`, `ecosystem`, `herds` |
| mounts, taming, attacks of animals | `mounts`, `whistle`, and the animal's own (`mantis`, `scorpion`, `whips`, `claws`, `critters`, `birds`, `lizards`, `gliders`, `pouch`) |
| bosses | `boss_engine`, the boss's own (`humbaba`, `hydra`, `nyar`, `nyar_blood`, `straw_boss`); the court `arena`, `court`, `court_hydra` |
| guns and tools | `guns`, `gun_rules`, `lasers`, `nailgun`, `chainsword` |
| events | `events2`, `leap_events`, `days`, and its own (`arack`, `ufo`, `banner`) |
| religion | `faith`, and its own (`communion`, `kippa`, `mecca`, `satanist`, `diet`, `daybuff`, `shear`) |
| ants | `nest`, `nests`, `colony`, `queen`, `larder` |
| zoo and its grounds | `zoo`, `zoo_diag`, `zoo_terrain`, `zoo_mars`, `island`, `zoo_upgrade`, `visit`; the museum `museum`, `living_museum`, `mural`, and `tools/museum_check.py` for who faces whom; Games `games`, `race`; its Tests island `zoo_isle`, `pantheon`, `lab`, `lab_photo`, `lab_scene`; every way into it `zoo_ways`; how light it is where one walks and where a figure stands, on all four `light` |
| Mars, the tower, the cenote | `mars`, `marsgeo`, `aliens`; `babel`; `cenote` |
| the floor of the woods | `floor`, `floor_grave`, `floor_fire`, `floor_together` |
| speed | `cost`, `fewer_searches`, `ruler`, `rush` |
| pictures, clips, sounds: how much they weigh | `weight` |

**A prover needs a spoiler (2026-12-31).** Before trusting a script that says "0 failures", break good plans on purpose, many ways, and count how many it catches. A first prover for dug plans had two blind spots that only this and a second reader showed: "they touch" is not "one can walk it". Walk every joint with a body of the real size. Where it comes from: the [super nests](../game/hortoark-nests.md).

**What an animal does is not only in its `components` (2026-12-31).** Read `component_groups` and the events that add them too, `minecraft:entity_spawned` first. Read the short way, the termites seemed to stand still; they stroll.

**A rule without its own fault is not tested (2026-12-31).** For the floor of the woods 28 faults were put in on purpose, one for each rule: three went by unseen, and the test was mended. A check that leans on luck (random spots) must count exactly, or it fails one time in many.

**Two pieces built side by side need a test of both (2026-12-31).** The grave and the quiet fire each passed their own, and together the small body stopped the fire like a house, and a log could be laid in its stretch. Whoever joins asks of every block one piece leaves: how do the others read it? (`floor_together_test.mjs`). In such a wood a test also hangs on luck sooner: switch the other pieces off, or repeat until enough has happened. A lab animal more than 54 blocks from the player vanishes at once.

**Run all of them like GitHub does (2027-01-02):** with `PACK_ROOT` set, four at a time, under ten minutes. Without it `creatures` and `living_museum` die with "no such file", and that is no fault of the pack.
- **The release tries a test up to three times, each time with other dice (`SEED`, since 2.114.1).** With the same dice a second try was worth nothing. Measured on `nyar_test`, "he can be beaten" within 900 s by the simple bot: 10 of 18 dice before 2.113.3, 14 of 18 after. A test that fails with all three is really broken.
