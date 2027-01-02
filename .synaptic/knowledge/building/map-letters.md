---
description: "A picture made of letters on the HUD: how a phone lays them, how sharp they can be, where their colours can come from, and which limits are measured and which only read"
type: knowledge
status: draft
updated: "2027-01-02"
tags: [building, hud, maps, bedrock, font]
---

# A picture made of letters

Our maps are text: every point is a letter of our own font page, drawn in its own colours, and the HUD shows the text in a label. This page says what such a letter can do. It stands by itself; the map engines only use it. *Measured* means: on captures of this pack on an Android phone (a screen of 2244 x 1008, interface scale 4). The rest says where it was read.

## How a letter lies on the glass (measured)

A page of 256 x 256 holds 16 x 16 letters in squares of 16. All sizes are in units of the interface, times `font_scale_factor`:

| What | Rule | Ours, 10 points wide, `line_padding: -1` |
|---|---|---|
| One point of the page | 1 unit | 1 |
| Step to the next letter | its last opaque column + 1 | 11 |
| Step to the next line | 10 + `line_padding` | 9 |
| Height of the letter | the whole square, 16 | 16 |
| How it is enlarged | nearest point, never smoothed | |

- **Only the top 9 of the 16 rows are seen.** The next line is drawn over the rest. A picture of a tile that squeezes all 16 rows into one line is wrong: on a capture the mean error is 7.1 of 255 for it, and 5.5 for the rule above. Wujie's minimap found the same on Windows: [how it works](https://github.com/peter322930-wq/wujie-minimap/blob/main/docs/HOW_IT_WORKS.md) ("row 10 high, advance = opaque width + 1").
- So a sign drawn over all 16 rows loses its lower half. The diamonds of the creatures looked like triangles on the phone, and the cave view's "ore below you", which lived in the lower half only, was not seen at all. Since 2027-01-02 every mark is drawn whole in rows 0 to 8 (`MARKS` in `make_rei_atlas.py`; the script is locked: `AGAIN=1 uv run -q --with pillow python make_rei_atlas.py --skip-frames` draws the page again, then read `git diff`), and `minimap_ux_test` holds it there. In the legend and in chat the whole letter shows, so a sign with a ground of its own goes on with it below.
- **The width comes from the columns alone.** A letter with empty rows at the top stays in its place, like the small letters of any font.
- **A mark needs a ground of its own.** Where a letter is clear, the letter of the line above shows through, but only down to row 6: it is 16 rows high and its line 9. In rows 7 and 8 the bare ground of the map shows, a black streak under every round mark. So marks stand on a dark plate that fills the nine rows.
- A point of the land is 11 wide and 9 high, 1.22 to 1. Code that says 1.195, or a line of 9.295, puts signs up to 2 units off at the edge of the Full Map.
- The step of one point between two letters is a gap. A second label over the first, moved by that step, closes it. Moved by less, threads of the rows below shine through.
- **Square points:** 8 wide and 9 high gives a step of 9 by 9. At `font_scale_factor` .25 and interface scale 4, one point of the page is one pixel of the glass. Nothing sharper exists on that phone: a larger page would only make the letters larger ([MCPE-129710](https://mojira.dev/MCPE-129710): "Doubling the size of these image just makes the characters physically larger on-screen").
- At interface scale 3 one row in four falls out. What must be seen has to be two points thick.

## How much fits

| Limit | Known |
|---|---|
| Letters in one title | 4,941 shown on an Android phone, 14.8 KB. Wujie shows 65 x 65 on Windows. A page that says 512 letters at most ([kirbycope](https://github.com/kirbycope/minimap-bedrock)) is contradicted by both |
| Free pages | E4 to F8, 21 pages of 256 letters ([wiki](https://wiki.bedrock.dev/text/custom-emojis)). E0 and E1 belong to the game, E2 and E3 are ours. Only E2 and E3 have been seen on a phone |
| Several pages in one text | They are drawn page by page, a later page over an earlier one (Wujie, Windows). A letter taller than its line would cover the line below: nothing under row 9 |
| Memory | 256 KB a page, unpacked. On disk about 4 KB |
| Half transparent points | Not tried on a phone. Where the two labels overlap they would count twice. Use opaque ones |
| Colour codes on a drawn letter | Only white ones can be coloured (read, not tried on the HUD) |
| Interface scale not at its default | Colours of drawn letters in titles may be "crushed" ([MCPE-184059](https://mojira.dev/MCPE-184059), reopened). Not seen with this pack |

## Where a colour can come from (asked of the official server, 1.26.71)

- **Every block answers with the colour the game's own held map gives it.** `block.getComponent("minecraft:map_color")`, in the stable `@minecraft/server` 2.6.0, has `color`, `tintedColor` (grass, leaves and water of this climate) and `tintMethod`. All 1,555 blocks that could be placed answered, the 53 of this pack too. `Block.getMapColor()` is another thing and only in the beta.
- They share 114 colours. With the grass and leaves of other climates, 64 inks carry them; the farthest any moves is light grey concrete to clay (0.10 in OKLab, a difference one can see), most do not move.
- Alpha 0 means: the game leaves it off its map (glass, rails, torches).
- It costs 2.8 µs, seven times a `typeId` (0.4 µs). So ask once for each kind of block and keep it; grass and leaves once for each chunk.
- Odd ones: grass path and farmland are the same brown as dirt, lava is pure red like a red block. A map for travellers needs its own three.

## What the letters may cost

(The trial. What the finished painter costs in the map: [the sharp land](sharp-map.md).)

Written as plain numbers over an `Int16Array` of heights with a margin, the rules "colour, slope, edge" for 4,895 points take 1.0 to 2.2 ms seen from above, against 0.6 to 0.9 ms for the flat painter of today, and 1.7 to 3.2 ms with raised blocks against 1.3 to 1.6 ms, in Node on a Mac with the compiler off (`--jitless`, as on the phone). The same rules with objects, closures and text keys took ten times that. A point whose look follows from the land alone keeps its letter when the player walks: only the new edge has to be painted, 0.03 to 0.09 ms.
