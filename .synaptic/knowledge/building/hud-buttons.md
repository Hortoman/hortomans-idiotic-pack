---
description: "How a button drawn on the game screen reaches a script: the slot trick, what is proved on Android, and how to add more"
type: technique
status: active
updated: "2027-01-02"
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
- `always_handle_pointer`, `consume_event`, `default_focus_precedence: 10`, `focus_enabled: false`, no `button_up_right_of_first_refusal`; a layer over the rest (58), fixed size in pixels.
- **No event if the slot is already chosen.** So the ninth is never left selected: the script always springs back, and frees it before it shows a button.
- Ten ticks of rest between two taps; the full map closes on the same key.
- The button is drawn only when the ninth slot is empty or holds the Pack Menu: otherwise a player who picks his ninth item would open the menu.
- Shown and hidden by a zero-width token in the subtitle (`§d§1`), like all the HUD.

## More than one button: one key each
**Two keys from one press do not work on Android.** Seen on a phone with 2.84.0: of a press mapped to `slot_K` and then `slot_9` only the first key arrives. The hand jumps to another slot and nothing opens. Do not build it again; the pairs, their proof and the buttons that waited for it are gone since 2.86.1.

| Way | State |
|---|---|
| The button opens a wheel, and the wheel has the choices | proved |
| Same button, other meaning by situation (full map open: it closes it) | proved |
| The eighth key means the gun's ability while a gun is in the hand (T52, 2.95.0) | seen on his phone (2026-12-31); whether it works he did not say |
| **A slot of its own for each button:** wheel = ninth, map = eighth | same mechanism as the proved one; the eighth **not yet seen on a phone** |

**The price is a slot.** A slot counts as a button only while it is empty and its button is on the screen, never on a keyboard.
- The eighth holds something: the compass presses the ninth and the wheel opens. No button is ever dead, and nobody's item opens a menu.
- Two are always there. A third wish goes into the wheel, unless the player has slots to spare: see the map's own buttons.
- Riding: "Your Mount" stands in the wheel in place of Diagnostics.
- `/qol:diag`, first QR: `key=<ninth>,<eighth>,<the map's own>`, how many presses of each arrived.
- Who had switched the map button off because it was dead gets it back once (`qol:map_button_one_key`).

**Where a button may stand (his test, 2026-12-31).** The gun button stood at the right edge under the middle and lay on the game's own action button. The right 135 units from the jump button down belong to the game's touch buttons, the left 135 to the stick. Free on every phone: between the thumbs above the hotbar, and the top. `GUN_PLACES` in `hud_gen.py` holds three places, a setting chooses; `hud_buttons_test` keeps all three out of those fields. The size of the fields is my estimate from one screen size: he can move his buttons in the game's settings.

A button cannot tell how long it is held: a script hears one key, once.

## The map's own buttons: zoom, hide, pin, bring back, back to me
Asked for so that zooming and hiding need no menu. **Mock-tested only** (the press itself); slots 7 and 6 use the same mechanism as the proved ninth.

| Button | Where | Key | Price |
|---|---|---|---|
| Zoom, its five steps lit | a small sign on the lower left corner of the map's square (a map at the bottom: its upper outer corner); on the Full Map under its options | slot 7, or 6 if 7 is in use | that empty slot cannot be chosen as an empty hand |
| Hide | a small sign on the lower right corner (a map at the bottom: its lower outer one) | slot 6 (7 where there is no zoom) | the same |
| The map itself | a tap on the small map opens the Full Map; not at the lower left, where it lies on the game's stick | slot 5; 6 or 7 if fewer are empty | that empty slot cannot be chosen as an empty hand |
| Pin | on the Full Map under its zoom: a waypoint under the cross, or where he stands | slot 6, or 7 where there is no zoom | the same; `§d§9`, `§d§b` |
| Bring back | the small compass, alone in the map's corner, only after he hid it himself | slot 8, 7 or 6, the first empty | nothing while the map is shown |
| Target, back to me | on the moved Full Map, in place of its options; in place of the × if slot 8 is in use | slot 8 or 9 | the options wait until the map is back |

- **No slot is taken that holds something,** and none his hand has rested on for five ticks: an empty hand is a choice too. Fewer empty slots, fewer buttons: **hide goes first, then the zoom, then the tap on the map, the compass last.** The wheel still has everything. The compass and the gun keep slot 8 as before.
- Never on a keyboard or pad. Controls & HUD switches them off.
- A tap on the empty slot 5, 6 or 7 in the hotbar itself is the same key: it opens the map, zooms or hides.
- **One definition for twelve places** (`qol_mini_zoom_k7`, `qol_map_btn_k8` and their like, in a panel `qol_mini_signs_*` for each corner, size and shape); the compass too is drawn once, `qol_compass`, and named wherever it stands. Copies would have cost 250 KB.
- The letters behind `§d` are nearly used up, so these codes are capitals that `codeToken` turns into `§e§3` to `§e§9` and `§b§a` to `§b§h`. `hud_gen.py` holds the same list and the test compares them.
- Signs: `make_map_buttons.py`; the pin is a sticker of the map (`make_signs.py`).
- **The Full Map has one column at its left and the × at its right, all beside the land and with one plate** (`FULL_X`, `full()` in `hud_gen.py`). Before, the zoom lay on the land and had a plate of its own. The looks are written once for both slots of a button: 15 KB less.

### A tap on the map: what is known of press and drag
- **JSON UI has no "released".** A mapping is `global`, `pressed`, `double_pressed` or `focused` ([list](https://wiki.bedrock.dev/json-ui/json-ui-documentation)); nothing in it says whether `pressed` comes as the finger goes down or up, and no mapping asks "without a drag".
- The game's own hotbar has `button_up_right_of_first_refusal` beside `pressed`. Another project, which rebuilds the game, says that the hotbar of 26.30 chooses on release. Nobody has measured it for a button of a pack, which here goes without that flag.
- **`prevent_touch_input` has a price here:** the same project says that a finger which begins on such a button turns no view, even when it slides off. So where the map is, a thumb cannot start to look round. Without the flag the tap would hit the world.
- So the script looks at both sides of the press (`whenStill`): a view that turned more than 4 degrees in the six ticks before it, or turns in the three after it, was no tap. Mock-tested only. A thumb that starts on the map, turns nothing and sends the key as it comes down still opens it: for that there is a switch, Map Settings > Tap the small map.
- **No field lies over another:** the tap has a cross between the three buttons (`tap_fields`), so nothing depends on which the game would ask first. About a sixth of the land is left out, at the sides of the buttons.

### How they look: the sign, not the plate
Seen on a phone with 2.113.0: three grey plates of 26 in a column beside the map were far too big, and the compass was lost among them. So: signs without plates, **one in each corner of the map, close to it and a little over its edge.** The map with its buttons takes hardly more room than the map alone: at most 2 units over its square.

- **The compass leads.** 22 wide, on a shadow one hardly sees, over everything else of ours. It shows in every state of the map, the side view too, and 16 wide when the map is hidden. It has the upper corner towards the middle of the screen.
- **Zoom and hide are signs of 16 x 14 and 12 x 9 without a plate.** `button_places` in `hud_gen.py` puts all three: round a circle or hexagon 3 units over the drawn edge, in what the square leaves empty; on a square map in its corners, over the land, on purpose. So each shape has its own panel.
- **The fourth corner stays free:** the one at the edge of the screen, or next to the hotbar. A pin there would cost one more empty slot, pressed by mistake it leaves a waypoint behind, and the Full Map has it already.
- **The stickers of the map keep out of the corners that have a button.** `buttonPlaces` in `map_signs.js` holds the same sums; a sticker, or the pointer with its sign, slides towards the middle, so its direction stays true. `map_buttons_test` compares the two and lets at most 15 % of a sticker lie under a button.
- **What a thumb can hit is larger than what one sees:** a field of 26 round each sign, 30 round the compass (`MINI_BTN`, `MAP_BTN`). A pale ring lights up under the finger, so that a tap is seen to arrive.
- A layer adds up: a button's own counts on top of its panel's. The panel of the signs is at 0, the compass at 22 in a panel at 40; otherwise the buttons cover it.

**Why the compass seemed gone in 2.113.0.** Worked out with the real bindings and the real text, not seen on a phone: its controls are the same as in 2.112.0 and no code of 2.113.0 clashes with it. It was missing in three states: its switch off, the side view while crouching, and the map hidden, where a grey plate with a folded map stood instead. Which of them it was is not known. All three are mended; whoever had the switch off gets the compass back once (`qol:compass_back`), then the switch is theirs again.

`map_buttons_test` walks all states, corners and sizes with `ui_reader.mjs`, a small model of how the game reads `hud_screen.json`: what shows, where, how large, what lies over what. It does not lay out text: the lines under the map are taken as a box as wide as the idiot meter.

## The wheel: one set of lines
A title bar on top, a ring of six, a grid of four round the middle, and in the very middle the round hub: one step out.

- **The title says where you are** (`Quick Wheel > Map Options`), with one line of state under it. So the middle needs no words and is free for keys.
- **The ring goes to places, the grid acts at once:** switches and quick deeds. The grid has a finish of its own, bronze in a brass frame, and a key that is on lights up green (`qol_tile`, `qol_tile_on`). It lights when its text holds `§aON`.
- **Edges in line, the same gap everywhere** (`GAP` in `make_wheel.py`, 10 today). `hud_buttons_test.mjs` measures it: change a size and it names the edge that moved. The whole is 334 x 226; do not pass 340, a tablet has no more.
- Ring: picture left, words right, both centred in height, so one line and two lines look alike. Grid: picture above, words below, never side by side with another picture.
- In a wheel opened from another the hub goes back one step, and the × in the title bar closes everything.

**Measure words with the game's own letter widths** (the test does), and believe only a screenshot: once a picture lay over its word on the phone though our drawing and the overlap test had passed.

A setting with states shows its state in the picture too (the four `corner_*` pictures), and says what it does in the wheel itself: "Auto" was tapped for weeks without anybody knowing what it did.

## Not a way
A sneak, a jump or an item in the hand are heard too, but they do something else in the game. Keyboard and pad cannot press a HUD button: they need the item, the command or the gesture.

## Faults found by reading, mended in one place
- **The hand resting on an empty ninth slot kills the button:** no change, no event. The hand is stepped off after a second.
- **A menu asked for while the chat is open** was retried, and two taps queued two menus. Now the newest wins (`forms.js`).
- **"A menu is open" was kept in three places** and could stay true after the menu was gone: the HUD stayed blank. One truth, in `hud.js`.
- Changing only which buttons show must resend the subtitle alone, never the map.
- A button needs its own picture for pressed: without it nobody knows if the tap arrived.

Related: [the screen](screen.md) · [traps](bedrock-traps.md) · [menus and maps](../game/tools-maps.md) · [testing](testing.md)
