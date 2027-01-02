---
description: "How to look at a place before he does: method, tools that draw builds and land, his taste, what only the game can show. Began as the hand-over of the chat that built 2.72.0 to 2.84.0"
type: note
status: active
updated: "2027-01-02"
tags: [handoff, builds, zoo, mars]
---

# How to look at a place before he does

**Open it when you change a build, an island or land:** the method, the tools and his taste below still hold. The state is that of 2.84.0; where the note of an area says otherwise, the note wins.

The chat that built these retired on 2026-12-30, at his word. Nothing is held back, nothing is half done. Everything below is on `main`; the facts live in the linked notes, this page only says where and how.

## State at 2.84.0
| Place | Last built | Read |
|---|---|---|
| Babel and its town | 2.73.0 | [babel](../game/babel.md) |
| Mars: land, tubes, green underworld, towns, temple, hell | 2.80.0 | [mars](../game/mars.md) |
| Anthills and nests | 2.82.0 | [ants](../game/ants.md) |
| Zoo island, sewer, four lands, amenities, towns on its Mars | 2.84.0 | [zoo spirit](../game/zoo-spirit.md) first, then [zoo island](../game/zoo-island.md) |
| Museum: dioramas everywhere, one per species | 2.84.0 | [museum](../game/museum-v2.md) |
| Safari: only the Outback lives | 2.84.0 | [safari](../game/safari.md) |
| Order and pace of land made by script | 2.83.0 | [performance](performance.md) |

**All of it is mock-tested only.** His tests: T3.99 to T3.106 in the [game tests](../../playgrounds/T3-game-tests/tasks.md).

## Method that worked
1. Ask what the build is *for* before drawing; gather the questions in one form, my pick marked.
2. Write the build as pure data (a list of fills) in a module without the game. Then the same list can be drawn, measured and tested here.
3. **Look at it before he does.** Draw it, find the ugly thing, repair, draw again.
4. Test what is sacred: heights, gaps, corridors, water that must not run out, ground that must be walkable.
5. Fix the place first, then the look: rooms, slots and plots never move.

## Tools to look at things (all from the repository's root)
| Tool | Shows |
|---|---|
| `tools/zoo_map.py` | the one map of the zoo dimension (redraw after every zoo change) |
| `tools/isle_view.py`, `zoo_island_view.py`, `amenity_view.py`, `safari_view.py`, `diorama_view.py`, `museum_sheet.py` | the zoo from inside and outside, each with an output folder (the last: one sheet of all scenes) |
| `tools/isle_map.py`, `tools/pantheon_view.py` | the Tests island from above; every body of the Pantheon from its walk |
| `tools/pose_sheet.py` | every frozen pose of the still figures |
| `tools/mars_map.py`, `mars_atlas.py` | Mars from above, its biomes, its underground |
| `tools/rush_sim.py` | which order of making land serves a player best |
They draw flat colours and half blocks: shape and layout, never a screenshot.

## His taste, as far as builds go
- Likes: the old sphinx, the black pyramid far off, trails, gates, one shared height for all worlds, maps when he is lost.
- Does not want: giant statues, ugly outer stairs, square boxes, two of the same thing where one will do (one set of stands, one exhibit per species).
- Sacred: the zoo's layout and its room to grow. Special biomes are Alfaromega's.

## What only the game can show
- How long the island and the lands take on his phone, and how much standing still helps.
- Whether copying the End wakes the dragon; whether the Overworld piece fits the island's edge in his world.
- Whether still figures under water look right, and whether 46 scenes load without a hitch as he walks (they come within 26 blocks, go beyond 40).
- The husk and the parched inside the still astronauts' suits use the game's own models: they could not be drawn here.

## Ideas left, not promised
Small Bosch demons and the bird king for hell (he said "not for now"), Nyarlathotep (T36), the whole Babel from world generation (T40.4b), something for the eight plots and safari room 8.

## A place with a mechanism: the factory of Ares (2027-01-01)

- **Read the land before choosing the spot:** the steepest wall of two basins was found by measuring all of them (`mars_factory.py`), not by looking at a map.
- Draw the build upright in its own directions and turn it when it is written.
- **Prove three things in code:** one can walk from the land to the end and back, no lava has an open side, and nobody can be locked in (walk it with the gate shut).
- Leaves of a big gate are moved by the script: a piston pulls one block.
- **Trails by a slime mould** (`make_trails.py`): the cost of a tube is what walking it costs, so it finds the passes by itself. Afterwards walk the whole planet again: the first net had shut 17 caves.
- Cut the building in half and draw it (`tools/factory_view.py OUT cut`): it shows at once what no view from inside does.
