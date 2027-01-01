---
description: "What other mods do on a screen, what Bedrock lets us copy, what the newer forms would give, and the walls nobody gets through"
type: reference
status: draft
updated: "2027-01-01"
tags: [building, menu, hud, research]
---

# Ideas for the screen, and how far Bedrock goes

To change what is there: [the screen](screen.md). This page is for a **new** page, wheel or value: who solved it well, and whether it can be done here. Read in documents and in other mods on 2026-12-29, **not tried in the pack unless the line says so**. Order nothing from it: an idea becomes a task only on his word.

## Who solved what

| From | What they do well | The same here |
|---|---|---|
| Xaero's minimap | a mark where you died, arrows for higher and lower, filters by kind | a mark and `▲+12` in the line under the map; plain forms do it |
| JourneyMap | one tap between whole ways of seeing | one key that goes round a few presets |
| YACL, Sodium, Cloth Config | settings in groups, a word of help, reset by section | headers and dividers in a form, a question before a reset |
| Jade | a small plate at the top with what you look at, and nothing else | built: the plate at the top, `targetText` |
| Create | pictures that show the thing itself; wheels | the picture of a card shows its state; the wheel is built |
| Quark, Sophisticated Backpacks | sort and stack always one tap away | built: the dock |
| MiniHUD, BetterF3 | two or three lines you choose, not a wall | lines under the map, each with its switch |
| Better on Bedrock, Actions & Stuff | one hand in all pictures; guides with portraits | the codex with four portraits in a row |

**More power must make it simpler:** the rest stays one step away, the thumb finds the usual deeds in one place, a colour says the state before the words do.

## Possible with our own `server_form.json`

- **Several zones out of one list of buttons** (tabs, cards, dock): each zone shows only the texts that carry its code. A hidden one takes no room in a stack, and `response.selection` still counts in the order of `.button()`. In use.
- **Items as the game draws them:** `item_renderer` with `#item_id_aux`, as the Chest-UI packs do. Cells of 36 x 36 or more for a finger, never the 18 x 18 of a chest.
- **A bar inside a card:** two pictures, the upper one with `clip_direction: "left"` and `#clip_ratio`.
- **Tabs without going back to the script:** a radio `toggle_group` that shows one part of the buttons. Good for some 16 to 24 deeds; for more, tabs that ask the script.
- There is no sine in JSON UI: places on a ring are worked out beforehand.
- It counts text in **bytes** (`§` is two) and cannot cut by pattern: short fixed codes only.

## The newer forms (`@minecraft/server-ui` above 2.0)

We ship 2.0.0. A phone has answered that all of this is there ([traps](bedrock-traps.md), `ui=cmoirth`); `ddui_probe.js` asks without breaking anything. The versions are from Microsoft's pages.

| From | Gives |
|---|---|
| 2.1.0 | `CustomForm`, `MessageBox`, `Observable*`: a form that changes while it is open, without closing and opening |
| 2.2.0 | `.image()`, pictures one can touch |
| 2.4.0 | `.multiButtonRow()`: tabs and dock side by side without JSON UI |
| game 1.26.60 to .70 | `ddui/styling/*.json` in the resource pack, still `beta`: colours, room, frames by `styleId` |

- **All of it is modal:** none gives something that stays on the game screen.
- **Why it matters:** Mojang is moving its own screens to Ore UI, which packs cannot change. What leans deep on JSON UI may one day break.
- **If we ever move** (my choice, nothing decided): settings and hubs to `CustomForm`; what needs a place of its own, the wheel and the codex, stays in `server_form.json`.

## Walls

- No button on the game screen calls a script or a command: [the way round](hud-buttons.md). A switch that only shows or hides a part, `#toggle_state` to `#visible` in `root_panel` outside the title panels, needs no script. Not tried on a phone, and `"toggle"` is on the list of [what to avoid there](screen.md).
- No pointer rests over anything on a phone: what matters stands on the card.
- A touch on sneak can last one tick or less: wait a little before calling it "held" (`playerButtonInput`).
- No dragging of items inside a form.
- The game's own list of effects is drawn by the game (`mob_effects_renderer`): no script can hang a setting on it.

Related: [the screen](screen.md) · [HUD buttons](hud-buttons.md) · [what is there today](../game/tools-maps.md)
