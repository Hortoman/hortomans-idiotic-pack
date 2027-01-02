---
description: "The zoo's museum as an island of its own: three houses, 24 scenes of the best bodies. Who hangs there, how a scene is made, measured and added"
type: note
status: active
updated: "2027-01-02"
tags: [zoo, museum, island]
---

# The museum

First read [the spirit of the zoo](zoo-spirit.md), then [the islands](zoo-isles.md). In the pack since 2.111.0, mock-tested and [tried on the official server](zoo-isles.md#an-old-zoo-becomes-the-new-one), not seen in the game. **He has not judged it yet.**

It was one large building with 51 rooms, one for each species, on the same ground as everything else. Seen in the game: too many old bodies, rooms too small, animals with their backs to the visitor or sunk in the ground, and every ant under one name. So it is small now, and every scene is worth stopping for. Two floors, four wings, the basement and the sea rooms last stood in commit `1804cfa9`.

## What it is
The island `qol:museum` (`zoo_museum.js`): three houses on one lawn, all doors on one line. One arrives before them and looks at all three.

| House | Who | File |
|---|---|---|
| Museum Hall | 9 large animals: the seven megafauna, Baryonyx, Therizinosaurus at the end, in the largest room | `zoo_museum.js` |
| Insect House | Mantis, Gigatitan, rhinoceros and dung beetles, leafcutter ants, termites | `zoo_bugs.js` |
| Gods and Monsters | six monsters on the way in, and below, in one cavern, Nyarlathotep, Humbaba, the Pale Hydra | `zoo_gods.js` |

- **Only the newest body of a species, one body a species.** No old design beside the new, no old animal as a guest or as prey. Everybody else stands in the [Pantheon](zoo-isles.md#the-pantheon), and every row of `tools/roster.json` with `show: museum` has a scene (`tests/museum_test.mjs`).
- **Plates:** each figure that is another kind (queen, soldier, worker, larva) has its own name; the pedestal has the name of the scene.
- **The nests in miniature:** beside the ants half an anthill, beside the termites half a mound, cut open so that the chambers show. Blocks only, to look at, after the shapes of the pack's own nests; nothing in them works.
- **Bosses are figures only** (`figure: true` in the roster): nothing there can be called to life, and no fight or music starts. The test presses every button of that house.

## The rules of a scene, and what measures them
`python3 tools/museum_check.py [title ...]` (numpy, pillow, scipy; half a minute) builds every scene out of the blocks the game lays and the pack's own models, and goes through every pose and every move:

| Rule | Limit |
|---|---|
| The star looks at the visitor | within 45 degrees, from the way he comes and from the middle of the scene, the worse counts |
| Nobody in the room turns his back | 90 degrees at most |
| Feet on the ground, in the pose and in the moves | 0.1 block |
| Light on each animal and its sign, by day and by night | 12 of 15, signs 10 (`tests/light_test.mjs`; [how it is lit](zoo-isles.md#the-light)) |
| Air round each animal in all its moves | no wall, lid or neighbour touched; 2 blocks on every side for the largest |

- **The room is made for the animal, not the animal for the room.** What does not fit gets a longer room or a calmer pose.
- **Feet come from the maker:** `make_stills.py` measures the lowest point of every pose, at rest and breathing, and writes it as `foot` in `zoo_stills.js`; the scene sets the figure down by it. Before, the Therizinosaurus stood 0.18 deep. What digs or is buried on purpose is listed (`SUNK`, `DIGS`).
- **To trust a measure of facing,** turn one figure round by 180 degrees: the number and the picture must both turn. The measure itself had mirrored the animals once.
- **Look:** `python3 tools/diorama_view.py OUTDIR [title ...]` one scene, `python3 tools/museum_sheet.py` all of them with their names (`images/zoo_museum.jpg`), `python3 tools/isle_view.py OUTDIR museum` the island.

## To add one, or take one out
1. Its poses in `STILLS` of `make_stills.py`, its scene in `zoo_dioramas.js` (left to right, steps in from the edge, as the visitor sees it).
2. Its place in `ROWS` of `zoo_museum.js`, or in its house; `show: museum` in `tools/roster.json`.
3. `make_stills.py`, `make_zoo.py`, `museum_check.py`, `museum_test`, then the map (`tools/zoo_mural.py`).

`make_stills.py` builds only who stands in a scene and deletes the files of who does not: 73 figures became 35. Their poses stay written in `STILLS`, so bringing one back is a scene and one run. A free place is lawn: no empty room, no closed door. A house grows at its far end.

## The scenes
- **His design:** still models in action poses like the American Museum of Natural History, "a small scene and every age, mixed. A humanoid or another animal may join". A guest must be a body of today as well.
- **Open fronts:** a low edge shows where the room begins; one may step in and out. Nothing in there can be hurt, pushed or let out.
- **Plants** come with the biome: `GROWS` and `garden()` in `zoo_dioramas.js`, low ones in front, tall ones at the sides and the back, never before a figure.
- Scenes are my choice: he can swap any. The Idiot is a flat card: turn him to the visitor.

## They live, without a mind (2.109.0, tried on the official server, not seen in the game)
Seen on a phone: the animals were hard to tell from their rooms, and standing frozen they looked like dolls.
- **At rest** a figure breathes, looks round, sways or works: the motion of its own clip laid over its pose, only on bones that are not legs and carry none, so no foot slides. `LIFE` in `make_stills.py` says which clip; each figure runs on its own clock.
- **Still cheap:** the device plays the clips, the script does nothing at rest (`setStill` only reads, every 40 ticks for who is near, and writes on a change). Beyond 18 blocks the weight of the motion is 0, it fades in from there to 12 (`NEAR`). Figures are drawn only within 40 blocks as before. Worst view today: 8 figures, 231 bones in motion (288 in 13 before the museum moved). **Not proved:** that the game saves the work at weight 0, and that a figure behind your back costs nothing. The phone test decides.
- **See It Move:** the star's best one to three moves (`SHOW`), then back to rest by itself. The property `qol:show` starts a move, `seeMove` in `zoo.js` counts the seconds of `zoo_stills.js`; pressed twice, or by two at once, it goes on as it was. A move that leaves the room, a wall or the neighbour is not in the list: so Humbaba only walks, and the scorpion does not sting (it would go through the young on its back).
- **The pedestal** (`zoo_pedestal.js`): one tap on button or plaque opens the animal's page in the Creaturepedia, with See It Move, Tame One and Back on the page itself. No page yet: a plaque with its name and the same three. One low block with the button on top, so it hides nothing.
- **Tame One** (`tameAt` in `zoo.js`, `tame_one_test`, mock-tested only): the animal comes beside the visitor, never to a fixed place. The plaza it used to come to is 38 to 103 blocks from the pedestals, and land that far is not loaded on every phone; `spawnEntity` throws there. `beside` wants whole blocks under the whole body and clear air for all of it, in sight, in no room; it loads nothing. `whistle.js` `spotFor` looks at one column, which is too little for the big ones.
  - **New first, old last.** The last animal goes only when the new one is there, alive and, for a mount, tame. Whatever fails removes the new one alone and says so.
  - **Whose it is** stands in a tag, `qol_tame_of:` + player id. Not `qolzoo_…`: `tend` removes every tag with that beginning that it does not know. One from before this tag belongs to nobody and is left alone; so is one whose land is not loaded, until a press near it.
- **The museum's copy of the book:** inside the zoo every page is open, by whatever way one opens the book, and nothing is written into the player's own. `view(p)` in `tome.js` chooses; there is one book. Outside it is the player's own again.
- **Go to Its Room** stands on a page when the animal has a room and the player is in the zoo, or anywhere in creative. Survival outside the zoo does not have the row.
- **Who stands out:** `python3 tools/diorama_view.py --measure` gives each figure's share of the view, its colour distance to what is round it (under 20 is hard to tell) and how much of it is hidden. Rules that came of it: shared side walls in clay and andesite, never brown; the star first in `cast` and always an animal of that room (its page, its moves and "Go to Its Room" go by it; a guest stands further down the list), near the glass, never behind the pedestal; `near` moves a whole scene forward; no ground in the star's own colour (a test); tall plants never before a figure.
- **Rooms that are places:** Therizinosaurus (snow and a frozen river), Diprotodon (a salt lake with ribs in the mud), Thylacoleo (a limestone cave under a hole). Lost with the old building, in git: the shore of the Hatzegopteryx, the waterhole of the kangaroo, the misty lake of the Microraptor.
- **After changing a move, a pose or a place** measure the whole clip, not the pose: `moment()` and `acts()` in `diorama_view.py` give the bones at any second. `tests/living_museum_test.mjs` holds the rest.

## The map on the wall
On the front of the hall, right of its door, 12 by 6.75 blocks, seen on arrival. Left the four islands from above, right the portraits of each house and of who lives on Nature: all read from the plans. One picture of 1280 x 720 (3.7 MB unpacked) on one flat sheet, so it costs a phone next to nothing. `zoo_mural.js` hangs it when somebody is near; it comes back by itself after a rebuild. Redraw: `python3 tools/zoo_mural.py`; `tests/mural_test.mjs` says when it is old.
**A tap takes you there.** Choose an island, a house, a scene, and you stand before its middle, looking at the star. `zoo_guide.js` works out the spot of every room, so a new one gets it by itself; a place outside has its `to` and `look` by hand in `OUTSIDE`. The land is loaded first, and nobody is moved if there is no firm ground. `tests/visit_test.mjs` measures all of it in the blocks the builder lays.

## What he decided
- Who goes where is my call. Style: the **Museo Geominero** in Madrid and London's **Natural History Museum**: Victorian, stone with iron and glass, an academic institution. The hall keeps it: buff stone, dark ribs, a glass vault, the skeleton over the lobby.
- Lag while loading is fine. Figures are there only when someone is near.
- The second floor and the four wings were his idea for a museum that grows with every animal (2026-12-29). With only the best bodies in it there is no need for them now; **say so when this is shown to him.**

## Cost
Counted the same way before and after: [performance](../building/performance.md#the-zoo-in-islands).

## Block technique (2026-12-30, he asked for a polished build that follows the game's logic)
The game has no domes or ribs; fake them.
- Curve: sample the arch in half blocks, then turn each block into a full block, a bottom or top slab, or a stair. Only those shapes. A study of one 41-wide arch used 25 full, 14 slab, 22 stair and reads as a curve.
- Depth: ribs every few blocks standing in front, glass one block behind them (also hides the notches of stairs), walls set back from columns.
- Glass in the curve: full blocks, not panes (panes leave gaps on steps).
- Palette of three: darker base, buff body, dark trim for ribs. Corbels (top slabs) under walkways.
- `minecraft:copper_bars` and `copper_chain` exist (Microsoft's block list); bars for railings, chains only hang straight.
- Odd widths, so each bay and arch has a centre block.
- Stair, slab and block names and states are not verifiable without the game: his look decides.
