---
description: "The signs over the map: small pictures the script moves over the HUD. How they are laid, what each letter means, how to add one, and what only a phone can show"
type: knowledge
status: draft
updated: "2027-01-02"
tags: [building, hud, maps, bedrock]
---

# Signs over the map

A sign used to be made of the same points as the land: six across, no edge, no shadow. Since this layer it is a picture of its own over the land, 24 x 24 points in 12 units, upright and the same size at every zoom. **Mock only: nobody has seen it on a phone.** The switch back to the old points is `mapStickers: false` (Map > Map Signs > `Drawn as`).

| I want | File | Run | Test |
|---|---|---|---|
| a new picture, or another drawing | `QoL_BP/make_signs.py`: a drawing of 16 x 16 letters; edge, outline and shadow come by themselves | `uv run --with pillow python make_signs.py` | `map_signs_test` |
| **a picture for one more creature** | `CREATURES` in `make_signs.py`: its name, the identifiers it stands for, a drawing of 16 x 16 letters | the same | `map_signs_test` |
| another kind of sign, its weight, who gives way | `scripts/map_signs.js`: `KINDS`, `gather`, `layOut` | nothing | `map_signs_test` |
| more signs at once, their size, the boxes | `SIGN_*` in `hud_gen.py` and the same numbers in `map_signs.js` | `python3 hud_gen.py` | `map_signs_test` holds the two together |
| the two pages, or the pin button | `scripts/map_pages.js`; the small pictures that are off come from `make_signs.py` too | nothing | `map_pages_test` |
| a place the map should know | `found(player, kind, dim, at)` in `waypoints.js`, once he was there | nothing | `map_signs_test` |

## How a picture is moved

A HUD file can move a control by a number: `use_anchored_offset: true` and the properties `#anchored_offset_value_x` and `_y`, a part of the parent's size. The game's own phone HUD does it with the height. So the script sends digits, and the file cuts them out of the subtitle.

- **Where:** at the head of the subtitle, before `qolbar`. First the mark `§d§0`, then for each sign nine digits, each behind its `§`, then `§r`. A digit behind `§` is a colour: no label shows it.
- **The nine:** three for the picture, three for east, three for south. Ten signs on the minimap, 20 on the Full Map: 186 and 366 letters. (Two digits for the picture left ten numbers free; three leave about 800.)
- **The box** of the layer is larger than the map, which fills its part from .1 to 1. So a place is always 100 to 999, never a number that begins with 0. One step is 0.14 units, 0.4 of a screen point. Pictures are 100 to 999, so every number has three digits and none is read as no or yes.
- **The first place** is the sign that leads, the second its golden pointer. An empty place is picture 100, which is clear.

## What the language of the file wants

Each line cost somebody a round; `tests/sign_reader.mjs` refuses what breaks the first four.

1. After two closing brackets no further sum: every cut gets a property of its own.
2. `'%.9s' * #text` counts bytes, not letters: `§0` is three.
3. `-` takes away every copy it finds. The head of a cut begins with the mark, which stands there once.
4. A text that looks like a number becomes one. A text is never divided: that hangs the game. A part of one is written `.001`.
5. The `#texture` of a picture can be put together: `('textures/ui/signs/s' + #p_n)`.

## Who shows, and who gives way

- **Only what he found or set, or what the map showed before:** his waypoints, home, a fresh death, portals he went through, towers, cenotes and anthills he was at, players, bosses, tame animals. Never what is still to be found.
- **Whose animal:** `tameable` and `tamemount` name the owner, but most animals drop them once tame, and `is_tamed` names nobody. Such a one shows to every player (`tamedBy` in `mobs.js`). The answer is kept for ten seconds, "wild" only for two: on the official server a horse tamed while on the map had waited ten seconds for its sign.
- **Portals:** kept when he really stands in one on the other side, up to ten seconds after the change; the event alone names a wrong place ([traps](bedrock-traps.md)).
- **One leads:** the goal set on the zoo's map, else the waypoint he follows, else a fresh death, else home. It has a golden edge, and out of sight it waits inside the rim with a pointer outside it. In a corner with a button ([the map's own](hud-buttons.md)) both move inwards; a sign that would lie under the pointer is left out.
- **Weight:** the lead, death, players, bosses, waypoints, home, pets, finds. Closer than 11 units the weightier one stays and carries a blue plus.
- Players and bosses out of sight are a dot at the rim. Animals keep the small marks; beside one of its kind, closer than four points, a peaceful animal is left out.
- A small mark under a sign is not drawn, and no sign but the lead lies under his arrow. The arrow is above all of them (layer 56, the signs 53 and 55).

## Creatures

A tame animal or a boss shows its own picture if `CREATURES` has one, else the paw or the mask. That is all a new one needs: one entry, one run. An identifier without a colon means the game's own. Only the head, seen from the side or from the front, with a clean outline: at 24 points nothing else can be told apart. Peaceful and hostile herds keep the small marks, or the map would be full of pictures.

## What it costs

One query for creatures is shared with the small marks, and nobody asks when neither needs it. No block is read. The same picture gives the same text, so standing still sends nothing new. The file grew by 55 KB, 125 controls and 675 bindings.

## What only a phone can show

Whether Android moves a picture by these numbers at all: it was measured by others on Windows, and the game itself uses only the height on phones. **Pack Diagnostics > Map Signs Check** lays five signs on five white crosses of the old kind for a minute. A cross that looks out means the numbers are off; no sign at all, that the cut or the move fails; then `Drawn as` on the page Map Signs brings back the old marks.

Under the × three fields each try one step alone, so that one photo says which fails. In each a sticker should stand in the middle:

| Field | What it tries | If it is empty, or stands in the corner |
|---|---|---|
| 1, a pin | the picture chosen by digits, in a fixed place | empty: the cut, or the `#texture` put together |
| 2, a house | a fixed picture moved by digits | corner: the cut of a place, or the sum with `.001` |
| 3, a star | a fixed picture moved by a fixed number | corner: Android does not move by these numbers, and the way is dead |

Related: [the screen](screen.md) · [HUD buttons](hud-buttons.md) · [tools and maps](../game/tools-maps.md)
