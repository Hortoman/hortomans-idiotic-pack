---
description: "The zoo museum since 2.69.0: two floors like a mall, Victorian stone, iron and glass. Design, his decisions, how it is built and checked"
type: note
status: active
updated: "2027-01-01"
tags: [zoo, museum]
---

# Museum, version 3

First read [the spirit of the zoo](zoo-spirit.md).

Proposals P42 and P43. **Built and released in 2.69.0 (2026-12-30), mock-tested, waits for his test (T35).**

## As built
- `zoo_land.js`: `plan()` places exhibits (wing, floor, side), `shell`, `atrium`, `museum` draw them; `ribShapes()` samples the arch; `nameplate()` the wing names. Room lengths `LENGTH`, floor heights `UP`, `SPRING`.
- East the great meat-eaters, north the sea, south feathers and wings, west mammals; small ones upstairs. Who stands where: `HALLS` in `zoo_catalog.js`, the only list.
- Arched glass barrel roofs replaced the domes (I told him; he did not object). Say so if he asks for domes.
- Spawning by distance: `tend` in `zoo.js`, `NEAR_IN` 26, `NEAR_OUT` 40. It also removes an animal that an older zoo left behind: its tag begins with `qolzoo_` and no room of today knows it. **A new helper in the zoo that tags its own entities `qolzoo_...` must be added to `OTHERS` in `tend`**, or it is swept away.
- Look at it without the game: `python3 tools/zoo_view.py OUTDIR` (four views), `python3 tools/zoo_map.py` (the map).

## Three houses
Layout 24, 2027-01-01, mock-tested, **waits for his yes**: nothing of it is published. The museum is for real animals, the insect house for every bug, a third house for gods and monsters; each species has one room in one house.
- **One list.** `house` in `tools/roster.json` says which house (none: the museum), `HALLS` in `zoo_catalog.js` which hall and in what order. Everything else reads the plan: map, menu, signs, pages, compass. `tests/three_houses_test.mjs` fails on a species with two rooms or none, and on a name in `HALLS` that is nobody's.
- **The nine scenes that stood twice:** the museum's were the better ones, they moved; the house's own are gone. The museum gives the freed ground to its large animals (longer rooms), and no wing is longer than before.
- **Rooms outside the wings** (both small houses) are made by `zoo_rooms.js`, by the same rules as the museum's. A house gives places and materials, nothing more.
- **Bosses are figures only.** Two rows of the roster have `figure: true` (Nyarlathotep's third body, the Pale Hydra's first): they are on no list of animals to call, race or fight, and a boss without a scene gets no room at all, never the living one. `three_houses_test` presses every button of the house and looks for a real boss, its music or its event. Humbaba stands in his fourth body. All three in full size.
- **Cost, counted on the plan:** fills 164086 and now 171912, blocks laid 0.6 % more; most bones in motion in one view 223 in 13 figures and now 212 in 7 (measured the same way for both).
- **An old zoo changes by itself.** `tests/zoo_upgrade_test.mjs` upgrades a zoo of layout 22 and one of 23 by the real way and compares every block with a fresh one. Found there: a figure's tag is its room and number, so 46 old ones had the tag of another animal's figure today and would have stood among them if they woke after the rebuild; `tend` now asks for the animal and the spot too. **When rooms move again:** raise `LAYOUT`, add the layout before to `tests/old_zoos.json`.
- Look: `python3 tools/house_view.py [house|temple]`.

## Dioramas (T39: east wing 2.82.0, everything else 2.84.0; 51 scenes)
- **They replace the exhibits everywhere, one per species** (his words, 2026-12-30: "the dioramas are a replacement to the zoo exhibits"; "We only need one set of exhibits per species"). Designs of one species share its room (`GROUPS` in `zoo_catalog.js`); the extra designs are only in Spawn Mobs (my reading).
- His design: still models in action poses like the American Museum of Natural History, "a small scene and every age, mixed. A humanoid or another animal may join".
- `make_stills.py` makes a second entity `qol:still_<mob>`: same model and skins, no mind, no weight, cannot be hurt; its poses are moments of the mob's own moves. They were frozen; since 2027-01-01 they live (next heading). 73 stills. Look at all poses: `python3 tools/pose_sheet.py OUT.png [mob]`.
- `zoo_dioramas.js`: one entry per scene, in the visitor's terms (left to right, steps in from the glass). `sea` = height of the water, `raised` = upstairs scene with water (its bed needs a block under it, or it runs into the room below).
- **A new animal** without a scene still appears, alive, behind glass (the builder gives glass and a lid to whatever lives, and to nothing else). To give it one: poses in `make_stills.py`, a scene in `zoo_dioramas.js`, then `python3 QoL_BP/make_stills.py`, `python3 QoL_BP/make_zoo.py`. **If a model or its moves change** (Humbaba is being worked on elsewhere), run `make_stills.py` again.
- **Open fronts** (2.109.0; it changed his design, so his word is still wanted): a still scene cannot be hurt, pushed or let out, so its glass only stood before it. Now it has a low edge of half a block (`EDGE` in `zoo_land.js`): one sees where the room begins and may step in and out. Glass stays where it holds something: the water of a sea scene (as high as the water) and anything alive. `tests/scenes_test.mjs` and `insect_house_test` hold the rule.
- **Plants** come with the biome: `GROWS` and `garden()` in `zoo_dioramas.js`, low ones in front, tall ones at the sides and the back, never before a figure. A scene that needs something else says so in its own entry.
- The Therizinosaurus room shows today's animal (`look_therizinosaurus_canon`), a pair, in two coats; its two young keep the older body, because the new one has no ages yet.
- What it costs, counted in the plan, old and new: glass in the rooms 8342 and 3213 blocks, plants 671 and 1211, fills of the whole zoo 162850 and 163293. So it is a clearer view, not a lighter zoo.
- Look: `python3 tools/diorama_view.py OUTDIR [title ...]` draws them with the real models and says what sticks out of a room (6 s each).
- Scenes are my choice: he can swap any. The Idiot is a flat card: turn him to the visitor (face near 0).

## They live, without a mind (2.109.0, tried on the official server, not seen in the game)
Seen on a phone: the animals were hard to tell from their rooms, and standing frozen they looked like dolls.
- **At rest** a figure breathes, looks round, sways or works: the motion of its own clip laid over its pose, only on bones that are not legs and carry none, so no foot slides. `LIFE` in `make_stills.py` says which clip; each figure runs on its own clock.
- **Still cheap:** the device plays the clips, the script does nothing at rest (`setStill` only reads, every 40 ticks for who is near, and writes on a change). Beyond 18 blocks the weight of the motion is 0, it fades in from there to 12 (`NEAR`). Figures are drawn only within 40 blocks as before. Worst view in the whole museum: 13 figures, 209 bones in motion; before, none. **Not proved:** that the game saves the work at weight 0, and that a figure behind your back costs nothing. The phone test decides.
- **See It Move:** the star's best one to three moves (`SHOW`), then back to rest by itself. The property `qol:show` starts a move, `seeMove` in `zoo.js` counts the seconds of `zoo_stills.js`; pressed twice, or by two at once, it goes on as it was. A move that leaves the room, a wall or the neighbour is not in the list: so Humbaba only walks, and the scorpion does not sting (it would go through the young on its back).
- **The pedestal** (`zoo_pedestal.js`): one tap on button or plaque opens the animal's page in the Creaturepedia, with See It Move, Tame One and Back on the page itself. No page yet: a plaque with its name and the same three. An open room has one low block with the button on top, so it hides nothing; seas and glass keep the high post.
- **The museum's copy of the book:** inside the zoo every page is open, by whatever way one opens the book, and nothing is written into the player's own. `view(p)` in `tome.js` chooses; there is one book. Outside it is the player's own again.
- **Go to Its Room** stands on a page when the animal has a room and the player is in the zoo, or anywhere in creative. Survival outside the zoo does not have the row.
- **Who stands out:** `python3 tools/diorama_view.py --measure` gives each figure's share of the view, its colour distance to what is round it (under 20 is hard to tell) and how much of it is hidden. Rules that came of it: shared side walls in clay and andesite, never brown; the star first in `cast` and always an animal of that room (its page, its moves and "Go to Its Room" go by it; a guest stands further down the list), near the glass, never behind the pedestal; `near` moves a whole scene forward; no ground in the star's own colour (a test); tall plants never before a figure.
- **Six rooms are places now:** Therizinosaurus (snow and a frozen river, a Maip's prints), Hatzegopteryx (the shore of its island, its narrow trackway), Diprotodon (a salt lake with ribs in the mud), Thylacoleo (a limestone cave under a hole), Kangaroo (a waterhole under a gum), Microraptor (a log over a misty lake). Blocks of the whole museum: 0.2 % more.
- **After changing a move, a pose or a place** measure the whole clip, not the pose: `moment()` and `acts()` in `diorama_view.py` give the bones at any second. `tests/living_museum_test.mjs` holds the rest.

## The map on the wall
West of the north wing's door, 12 by 6.75 blocks, seen from the hub. Left the island from above with sun and shadows, right the portraits on the shelves of its menu, each with the letter of its wing: all read from the plan, nothing typed by hand but the names of the places outside (`PLACES`). One picture of 1280 x 720 (3.7 MB unpacked) on one flat sheet, so it costs a phone next to nothing. `zoo_mural.js` hangs it when somebody is in the hub; it comes back by itself after a rebuild of the zoo. Seven shelves of up to twelve portraits: an eighth kind or a longer shelf makes them smaller (`step`). Proposed and built by the guest side, he has not seen it yet.
**Sorted by what an animal is**, not by the wing that had room for it: `KINDS` in `zoo_catalog.js`, in the order of the alphabet, the same for menu and picture. A new animal falls into its kind by its family in the roster. "New" before a name told a repainted animal from an old one that is gone; signs, map and menu leave it out (`plain`).
**A tap takes you there** (2.109.0, his word is still wanted): choose a part, then an animal or a place, and you stand before it, on your feet, looking at it, its sign in view. `guide()` in `zoo_guide.js` works out the spot of every room from its sign, so a new room gets one by itself; a place outside has its `to` and `look` by hand in `OUTSIDE`. `zooVisit` in `zoo.js` loads the land first, looks for firm ground within two blocks and moves nobody if there is none. The star of the minimap stays for one case, a part that is still being built. `tests/visit_test.mjs` measures all of it in the blocks the builder lays: **a new place outside fails there until its spot is good.** In the zoo its key stands in the first wheel, in the Creaturepedia's place (with a mount or a gun it is in World & Cheats).

## What he decided (2026-12-29)
- A second floor like a mall: terraced walkways, open down the middle, looking down on the first floor.
- **Taller domes** rather than lower rooms.
- Who goes where is my call. He floated: big animals below, medium and small up top. It must grow both **up and out** as animals are added.
- Style: the **Museo Geominero** in Madrid and London's **Natural History Museum**: Victorian, stone with iron and glass, an academic institution.

- Sketches first (2026-12-29); order to build: 2026-12-30.
- Lag while loading is fine. Optimise by **spawning an exhibit's mobs only when someone is near it, and removing them when nobody is**, so they are never all there at once.

## My design (my choice, he can change any of it)
- Every wing has two floors. Ground: tall rooms for the large, then the medium that do not fit above. Upstairs: small and medium. Where possible a family's small ones stand above its big ones, so the family order he chose survives.
- Built in equal bays, so a new animal adds a bay outwards. A third floor only when wings get too long to walk.
- Ground floor under an upstairs walkway, the middle open to the roof. A bridge every few bays. A grand staircase in the hub.
- Roof: long glass vault on iron ribs, with a coloured skylight over the hub (Geominero). This replaces the low-sided dome, so upstairs rooms lose no depth.
- Materials: buff and blue-grey stone, round arches, dark wood cases and railings of iron bars, hanging lanterns. Hub: hanging skeleton (London) over a fountain.

- Sketch of 2026-12-29 (sent to him, not kept in the repository). Ground: east kings and large claws; north sea; south arthropods; west giants (megafauna, Hatzegopteryx, kangaroo). Upstairs: east chupacabra, Komodo, spitter; north trilobite and shore birds; south ants, termites, beetles; west microraptor, sharovipteryx, shrew.

## Checked at build time
- Spawning by distance replaces today's "a missing one comes back" in `populate` (zoo.js). Tame test animals are left alone.
- Real heights of the tallest models; room height follows.
- Room is for upstairs animals too: signs, tame buttons, the basement and `tools/zoo_map.py` (one plan per floor).
- Build time and lag on a phone: more blocks, 65+ animals. The zoo itself is still untested by him.

## Block technique (2026-12-30, he asked for a polished build that follows the game's logic)
The game has no domes or ribs; fake them.
- Curve: sample the arch in half blocks, then turn each block into a full block, a bottom or top slab, or a stair. Only those shapes. A study of one 41-wide arch used 25 full, 14 slab, 22 stair and reads as a curve.
- Depth: ribs every few blocks standing in front, glass one block behind them (also hides the notches of stairs), walls set back from columns.
- Glass in the curve: full blocks, not panes (panes leave gaps on steps).
- Palette of three: darker base, buff body, dark trim for ribs. Corbels (top slabs) under walkways.
- `minecraft:copper_bars` and `copper_chain` exist (Microsoft's block list); bars for railings, chains only hang straight.
- Odd widths, so each bay and arch has a centre block.
- Stair, slab and block names and states are not verifiable without the game: his look decides.

## Water animals not seen (2026-12-30)

His words: "havent been able to see an aquatic mob in the zoos yet, not sure if it was because they fell out and is now fixed". Version unknown; 2.69.0 came out minutes before he wrote. Task T37.

- **Checked on the plan** (fills of `zoo_land.js` laid out block by block, 2.67.0 to 2.69.0): all six water exhibits have water, closed sides and floor, and every animal's spot is in water. They are not in the `monster` family, so Peaceful does not remove them. **Why he saw none: not found**; "they fell out" is not confirmed.
- **Fault found, 2.69.0 only:** upstairs floors of sand, red sand or gravel are one layer with air under it: Trilobite (a water tank), Pelican, Frigatebird, Seagull, Chupacabra. The missing support is confirmed on the plan; that the floor then falls, and the tank empties into the room below, is inferred from how sand works. The mock test does not look for it. Repair: a solid layer under them, or sandstone.

2.70.0: the upstairs sand, red sand and gravel floors are now sandstone, red sandstone and andesite, with a mock check (part of T37; the water animals are still unexplained).
