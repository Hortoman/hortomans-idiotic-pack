---
description: "How a button drawn on the game screen reaches a script: the slot trick, what is proved on Android, and how to add more"
type: technique
status: active
updated: "2026-12-30"
tags: [building, hud, bedrock]
---

# Buttons on the game screen

**Proved:** in 2.71.0 a player tapped the button at the top of an Android phone and the quick wheel opened, again and again. Before that several versions did nothing.

## The way it works
A button in `hud_screen.json` cannot call a script. It can press a key of the game, and scripts hear one kind of key: the choice of a slot in the hotbar.

1. The button maps `button.menu_select` to `button.slot_9`, `mapping_type: pressed` (`slot9_button` in `hud_gen.py`).
2. The game selects the ninth slot. `playerHotbarSelectedSlotChange` tells the script, with the slot held before.
3. The script puts the old slot back and opens the wheel (`handleHotbarSlotSelect` in `menu.js`). The player sees no change.

## What made it work, each needed
- **`prevent_touch_input: true`.** Without it the tap falls through to the world: on a phone that was the whole fault.
- `button.slot_9`, not `button.hotbar_select`: that one needs the collection of the hotbar and is dead outside it.
- `always_handle_pointer`, `consume_event`, a layer over the rest (58), fixed size in pixels.
- **No event if the slot is already chosen.** So the ninth is never left selected: the script always springs back, and frees it before it shows a button.
- Ten ticks of rest between two taps; the full map closes on the same key.
- The button is drawn only when the ninth slot is empty or holds the Pack Menu: otherwise a player who picks his ninth item would open the menu.
- Shown and hidden by a zero-width token in the subtitle (`§d§1`), like all the HUD.

## More than one button
There is one key and many wishes. In order of trust:

| Way | State |
|---|---|
| The button opens a wheel, and the wheel has the choices | proved |
| Same button, other meaning by situation (full map open: it closes it) | proved |
| **Pair of keys** (built, waits for its proof)**:** one press mapped to `slot_K` and then `slot_9`; the script sees K come and go within a tick and knows which button it was | **an idea**: no screen of the game was found that sends two keys from one press, and the phone may report only the last slot |

**How the proof runs (`hud_buttons.js`, stand-in tested only).** One button, beside the minimap, is drawn from the start and sends the pair; the others wait.
- K and then the ninth: the pair is proved, a mark is kept on the player (`qol:hud_pairs`) and the other two-key buttons appear.
- Only the ninth: the wheel opens, as with the main button.
- Only K, four times, on a phone: one line in the chat, once, says where to switch the button off. Until 2.81.1 it switched itself off, and swapping two blocks in slots 5 and 6, or a tool picked by the pack, looked just the same.
- The counts are on the Pack Diagnostics card and in the first QR as `key=pair,nine,reversed,first only,proved`. **Read them before writing one more button of this kind.**

For the pair: take K from the middle of the bar, never beside the ninth, because a mouse wheel passes there; two values for each button, so that it is never the slot in hand; no `consume_event` on the first key. If only the ninth arrives, the wheel opens: nobody is left with a dead button. Show the buttons that depend on it only to a player for whom it has been seen to work.

## Not a way
A sneak, a jump or an item in the hand are heard too, but they do something else in the game. Keyboard and pad cannot press a HUD button: they need the item, the command or the gesture.

## Faults found by reading, mended in one place
- **The hand resting on an empty ninth slot kills the button:** no change, no event. The hand is stepped off after a second.
- **A menu asked for while the chat is open** was retried, and two taps queued two menus. Now the newest wins (`forms.js`).
- **"A menu is open" was kept in three places** and could stay true after the menu was gone: the HUD stayed blank. One truth, in `hud.js`.
- Changing only which buttons show must resend the subtitle alone, never the map.
- A button needs its own picture for pressed: without it nobody knows if the tap arrived.

Related: [traps](bedrock-traps.md) · [menus and maps](../game/tools-maps.md) · [testing](testing.md)
