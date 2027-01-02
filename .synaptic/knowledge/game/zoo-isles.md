---
description: "The zoo in islands: what an island is, how to add one, the Tests island with its hall and the Pantheon, how one travels and how the menus follow"
type: note
status: active
updated: "2027-01-01"
tags: [zoo, island, pantheon, menu]
---

# The zoo in islands

First read [the spirit of the zoo](zoo-spirit.md). In the pack since 2.111.0, mock-tested and tried on the official server in a world that had the old zoo (figures below), not seen in the game. **He has not judged it yet.** Four of them:

| Island | Dimension | What it holds |
|---|---|---|
| **Museum** | `qol:museum` | the best bodies in scenes, the supply chests, the map. Go to the Zoo leads here ([museum](museum-v2.md)) |
| **Nature** | `qol:zoo` | the living: safari, and plaza, mountain, cliffs and falls, lake, woods, residence, sewer, four gates and their endless lands ([zoo island](zoo-island.md)) |
| **Games** | `qol:games` | race track, arena, ruins to jump |
| **Tests** | `qol:tests` | test hall and Pantheon |

## What an island is
**One row of `ISLES` in `zoo_isles.js`:** its dimension, the land it clears, its list of fills, where one arrives, its places for Zoo Map, and `ask` if it lies apart. Everything else reads that row: who builds and enters (`zoo_isle.js`), Zoo Map, the line under the minimap, the wheel, and every rule that holds "in the zoo" (`isZoo`).
- **To add one:** the row, a file in `QoL_BP/dimensions/`, its ground in the table of the spirit page. `zoo_isle_test` and `zoo_ways_test` then walk it by themselves.
- **Built on the first visit,** floor first, the piece somebody waits for before the others; he stays where he is until he can stand there. Built anew when its list of blocks is another one. With nobody on it nothing is held in memory, so never two islands at once for one player.
- **Each trip loads the land at its own end** (`tripHold` in `zoo.js`, three slots over all islands, let go five seconds after that trip). One name for all of them failed on the official server: the next trip within five seconds never arrived. Every new way to travel takes its land there.
- **What a player built on an island is cleared when it is built anew,** on the main island too (it always was). Nobody is told beforehand, only the button Rebuild This Island says so.

## Why Tests is a dimension of its own (`qol:tests`)
Round the zoo four endless lands are laid as people walk; a far place in `qol:zoo` would be buried by them and they hold people back while they work. In a dimension of its own nothing steps aside, and the hall keeps its coordinates. A world that exists must be closed and opened once after the update: until then the menu says so and nobody is moved.

## Why Nature is the one that stayed, and the museum moved
- **The lands cannot move.** The four endless lands, the towns of Mars and what people built there are saved in `qol:zoo` by place; elsewhere they would be made again, and the old ones would stay in every world as dead weight.
- **The museum can.** It is 15,417 fills that the pack lays by itself; Nature is 139,852.
- **So an old world loses nothing:** the old museum is cleared while Nature is laid anew, in the background and only if somebody goes there; the new museum lets him in after 12 seconds on the clock of the mock.

Safari and sewer belong to Nature: living animals, and water that hangs on its lake and river. Both stayed where they were.

## An old zoo becomes the new one
`zoo_upgrade_test` takes zoos of layouts 22 to 25 through the real rebuild: every block is the one of a fresh Nature; no figure, map, wave or fighter is left, not even one that wakes up later; whoever stood upstairs, in the basement, a cellar or the cavern stands on firm ground afterwards (`lift` and `settle` in `zoo.js`), and so does one who comes back later. Records, marks, home and way back are kept by person and survive. **When the ground changes again:** raise `LAYOUT`, add the layout before to `tests/old_zoos.json`.

**On the official server** (2027-01-02, a world saved with 2.109.0, opened with the new pack, two players made of script): museum reached after 1 second, Games after 11 to 23; both whole in 34. All 71 figures of the museum and 106 bodies of the Pantheon in place, turned and posed as planned. Nature laid anew in 3 to 4 minutes with nothing of the old museum left. Five quick trips in a row arrived. What it cannot say: how any of it looks, and how long a phone takes. How it was asked: [an old world under a new pack](../building/testing.md#an-old-world-under-a-new-pack).

## The Games island (`qol:games`, `zoo_games.js`)
Race track, court and stands kept their coordinates, so lanes, gaps and everything measured on them are the same; only the ruins moved off (`RUINS`). A walk goes right round, outside the stands. Records, marks and borrowed things are kept by person and by world, never by place, so nothing was lost by the move. `tests/games_test.mjs` holds the free lanes, the free sky over the court, the gaps and the way on foot.

## Nobody is left in the air or in a wall
`settle` in `zoo_isle.js`: who comes back to an island that was built anew meanwhile, and stands in a block or over nothing, is set down at the arrival; so is who falls beside one. Who stands well, or flies, is left alone. What a broken-off fight of Humbaba still wanted to put back is forgotten when its ground is laid anew (`forgetStones`).

## The test hall
Moved whole, with its marks (they are kept by person, not by place). Its old ground is meadow again since layout 25. How to add a scene: [testing](../building/testing.md#a-scene-for-the-test-hall).

## The Pantheon
Every body of the pack once, standing still, facing its walk: to compare and to choose, not to admire. **No scenery, glass, walls, moves or sounds.** Two halls, Active and Archive, by kind as in the museum; the designs or stages of one animal side by side, oldest first, the one in use on green.
- **All from `tools/roster.json`.** `show`: museum, active or archive (none: active). **Every old body (`state: redo`) stands in the Archive** (decided; a test holds it). It is a place, not a removal: nothing in the wild changes, and its plate then says "still wild". `bodies`: stages and kinds of one row. `plate`, `lives`, `rest`: words where the rule does not fit. A new animal comes by `make_zoo.py`, which runs `make_pantheon.py`. `pantheon_test` fails on a row without a body.
- **After a change to a model, a sheet or a clip** run `python3 QoL_BP/make_pantheon.py` too: size, feet and pose are measured from them.
- **A figure** is `qol:pan_<body>`: the animal's own model, coat and resting pose, frozen. It has no mind, cannot be hurt and is not in Spawn Mobs. They appear within 22 blocks and leave beyond 28, 8 a second, by one loop for all. Cost: [performance](../building/performance.md#the-pantheon).
- **Not in it, on purpose:** the older Humbaba files that look like the ones shown, the same stage without an arm, remains, projectiles, props.
- **The plate's button** asks Museum, Active or Archive. It changes nothing in the game: it keeps a mark for that person, and **My Choices** shows what differs from the roster with one QR code. `python3 tools/read_choices.py "<text of the code>"` reads it.
- Look: `python3 tools/pantheon_view.py OUT.png` (every body from the walk), `python3 tools/isle_map.py` (from above), `python3 tools/isle_view.py OUTDIR KEY` (any island, from the air and from the arrival).

## The menus
- **Zoo Map opens with its doors:** Museum, Pantheon, Archive, Nature, Games, Test Hall, the one you are behind marked. A door is an island, or a place people look for without knowing on which island it lies: the Pantheon's two halls and the Test Hall are on Tests, and nobody looks for the creatures under that name.
- **One list, `doors()` in `zoo_isles.js`:** name, line and picture of each, for the wheel, the menu and the wall. The pictures: `make_zoo_icons.py`, one outline each, 64 x 64. A new door is one line there, one picture, and a key in `ZOO_KEYS` (`menu.js`) if the wheel is to have it.
- **The wheel has a Zoo Map of its own** (the best way in): the doors round it, the three houses of the museum in the middle, one page nearer than in the menu, and `More`, the same page as in the menu. Every key keeps its place; only the Test Hall gives way to `Way Back` while there is one. `Museum` sets you on its square. Back from any page comes back to the wheel. Leave Zoo stays in World & Cheats: nothing is in two wheels.
- **Going somewhere is not repairing:** the page Zoo has the ways in, round and out; rebuild, diagnostics, probe and the stuck build are behind Repair & Diagnostics.
- **One home for each thing.** `zoo_ways_test` presses every button in every menu from outside, inside and Tests, in survival and creative: none may lead nowhere, two of one menu to one place, or leave a place out. The keys of the wheel's Zoo Map are shortcuts: each has to end where its `More` also leads. `zoo_doors_test` reads the forms as a stranger does, in every state of the wheel (outside or in, survival or creative, riding, armed, with a way back). `WAYS=1` prints the list.
- **Going to Tests asks first,** says where the way back is, and Zoo Map then has Back to Where You Were. Leave the Zoo goes home from any island.
- A page of the Creaturepedia leads to the animal's scene; without one, to its figure in the Pantheon.
- Who may travel: everybody inside the zoo, creative from anywhere, as before.
