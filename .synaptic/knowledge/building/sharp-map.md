---
description: "The sharp land of the map: how the painter works for both engines, what it costs, where its switch is, how to change a colour or a letter, and how to check it on a phone"
type: knowledge
status: draft
updated: "2027-01-02"
tags: [building, hud, maps, bedrock, performance]
---

# The sharp land

Both map engines, `2.5D Diorama` and `Rei 2D`, can draw the land in two kinds of letters: the older ones (a tile of 10 points for each kind of material) and the sharp ones (one point of the page is one pixel of the glass, in the colour the game gives the block). **Mock only: nobody has seen the sharp ones on a phone, and the older ones stay the default.** What a letter can do at all is in [a picture made of letters](map-letters.md).

| I want | Where | Then run |
|---|---|---|
| sharp land by default in one engine | `SHARP_DEFAULT` in `scripts/map_engines.js`, one word | `sharp_map_test` |
| another colour, a new mark of a material, other edges | the tables at the top of `make_map_ink.py` | `uv run -q --with pillow --with numpy python make_map_ink.py`, then `map_ink_test` |
| other rules of light, slope or shadow | `scripts/map_ink.js`, tables `STEEP`, `LONG`, `SOFT`, `BAND` by zoom | `map_ink_test`, then look at a picture |
| a block that comes out in a wrong colour | `scripts/map_colors.js` | `sharp_map_test` |
| to see it | `SHARP=1 OUT=/tmp/l.json sh tests/run_tests.sh map_lands.mjs`, then `tools/map_look.py` | |
| the player's arrow | `make_map_arrow.py` | `minimap_ux_test` |

**The switch:** Map > Map Settings > `Sharp land`. Saved as `mapSharp`: true, false, or null for the default of the engine in use. The form writes it only when it was changed, so a later change of the default still reaches everybody who never touched it. It hangs on the engine that was chosen, not on the one that draws: where `Rei 2D` stands in for the diorama the letters do not change.

## How it is drawn

1. **The point.** Height, one of 64 inks, a hint of the material (planks, bricks, furrows, rails, leaves), depth of water. No rule knows a block by name, so the blocks of other packs come out right.
2. **The land.** Each point gets one of seven lights from its slope, and is a slope or an edge: a step that goes on the same way before or after it is a slope and gets no line.
3. **The picture.** In the diorama the points move up with their height first, and the front of a wall shows its own material, two rows at most. Then edges, shadows and shores choose the letter.
4. **The letters.** 4,969 drawings on 20 pages, E4 to F7, 104 KB on disk; `map_ink_data.js` says where each lies. Both files come from `make_map_ink.py`; never mend them by hand.
5. **The glass.** Every label of the land stands twice, half a point apart: that closes the seams. The views are 31, 39 and 47 points square and 89 x 55 for the Full Map, in the same panels as before.

**Bright and steep ground.** On red sand, snow and sand the lit steps used to run together, because the bright channel is already full. So no ink starts at full white, and what a bright colour cannot give by growing it gives by paling (`ink` and `shaded` in `make_map_ink.py`). The last step of light comes only at eight blocks a block, so a canyon on Mars reads as hills and not as two flat tones.

**Only what changed is painted.** A step of the player moves the finished picture and paints its rim. The test compares such a picture with one painted whole, letter by letter. One painter at rest does nothing: no read, no paint.

## What it costs

A walk over four lands (village, mountain, Mars, sea) through the real `map.js`, 20 ticks a second, in Node on a Mac with the compiler off. Compare the columns; do not read them as times of a phone.

| ms a tick, mean | older | sharp |
|---|---|---|
| minimap, 2.5D | .17 to .19 | .24 to .33 |
| minimap, Rei 2D | .10 to .18 | .17 to .21 |
| Full Map, 2.5D | .64 to .89 | .79 to .95 |
| Full Map, Rei 2D | .40 to .59 | .38 to .46 |

- The minimap in sharp letters costs 1.4 to 2 times the older one (the sea in Rei 2D nothing more); its slow ticks (95 of 100 are faster) rise from .4 to .7 up to .7 to 1.3. The Full Map costs about the same. **The minimap is on all day, so the older letters stay the default** until a phone says otherwise.
- Letters on the glass: 871 to 755 on the minimap, 5,001 to 4,949 on the Full Map. At most 578 reads in a tick, under the cap of 640.
- The HUD file grew by 56 KB, the pages are 20 more.
- Tried and dropped: skipping points that did not change saved 5 % and made the painter longer.

## On a phone

**Pack Diagnostics > Sharp Map Check** shows one card for a minute; one photo says all. From the top: two rows with letters of every page, all inks in their seven lights, the small marks, one made land in both engines, and five stickers on white crosses.

| In the photo | Means |
|---|---|
| a gap or a box in the two rows | the game did not load that page |
| dull or wrong stripes | colours are crushed at this interface scale |
| thin lines through the land | the second copy does not lie half a point away |
| a cross that looks out | the stickers are off |
| the line of text | what one whole picture costs here; the older and the sharp one side by side |

Related: [a picture made of letters](map-letters.md) · [signs over the map](map-signs.md) · [the screen](screen.md) · [tools and maps](../game/tools-maps.md)
