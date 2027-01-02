---
description: "Anything drawn on the game screen: a menu page, the wheel, a value or a button on the HUD. The steps, the tool of each, and what Android does to our screens"
type: playbook
status: active
updated: "2027-01-01"
tags: [building, menu, hud, bedrock]
---

# The screen

Something new, and nobody here knows whether Bedrock allows it: [ideas and walls](screen-ideas.md).

What is on it today and why: [tools, maps and menus](../game/tools-maps.md). This page is how to change it. Only a phone shows how it looks: **a test that passes says that the logic holds, not that it can be read.**

| I want | File | Run | Test |
|---|---|---|---|
| a card, a page, a setting in the menu | `scripts/menu.js`; default in `config.js` | nothing | `menu_homes_test` |
| a page of pictures with a line under each, from a script of its own | `showShelf` in `scripts/forms.js`: up to 32 cards, four in a row, Back small in its fixed place (the frame of the mob pages) | nothing | `zoo_ways_test` |
| a key of the quick wheel | `scripts/wheel.js` for what it does, `make_wheel.py` for how it looks | `uv run --with pillow python QoL_BP/make_wheel.py` | `hud_buttons_test` |
| a value or a picture on the game screen | `scripts/hud.js` sends, `hud_gen.py` draws | `python3 QoL_BP/hud_gen.py` | `hud_buttons_test`, `minimap_ux_test` |
| a button on the game screen | the same two: [how a button reaches a script](hud-buttons.md); its sign `make_map_buttons.py` | the same | the same, and `map_buttons_test` |
| the frame of a form | `QoL_RP/ui/server_form.json`, by hand except the wheel | nothing | `client_lint`; then the phone |

## A page or a card of the menu

1. **Look for the blunders with a script before the eye:** the same thing in two places, a place with nothing to do, a hole in the grid, something that cannot work where you stand, a state nobody tells. `menu_homes_test` walks the whole menu for them, `hud_buttons_test` the 64 forms of the wheel. A new page goes into them. *It worked when no line says `FAIL`, and a card doubled on purpose does.*
2. **One home for each thing.** The wheel is the shortcut to it, with the same word, picture and colour. Green is ON, red OFF, blue the choice you are on, grey a word of help.
3. **The right kind of card:** `switchCard` for on or off, `choiceCard` for a few choices that go round, `onlyIn(dimension, card)` for what works in one place. A form only for what has no card. Twelve in a grid at most, an even number; the first six are seen without scrolling.
4. **What changes everybody's world** carries `[World]`, and a switch that ends something asks first (`confirmActionDialog`).
5. **The wheel:** six keys in a ring (0 at the top, then clockwise to 5), four round the middle (6 to 9), and in the very middle a round key, the hub: Close in the first wheel, Back in one opened from it. The hub comes by itself, you fill 0 to 9. Place 5 is always the whole page, no place is empty. A `run(player, again)` that opens a page hands `again` to its Back, and the same wheel is there once more (`outTo` in `menu.js`). Never edit its nodes by hand, `make_wheel.py` writes them.
6. **He looks.** One picture of the page is enough; hold it for the next round of tests, not for one errand.

### How a page is declared, opened and left

A page is a value, not a place on a list of pages: `page(title, sub, icon, items, body, grid, extra)`, `form(title, sub, icon, fields)` with fields out of the table `F`, or `action(title, sub, icon, run)`. A constant if it never changes, a function `buildXPage()` if its list depends on something. **To add it, put it among the `items` of its parent;** the card is drawn from its own title, line and icon, and the tap opens it.

```js
const OWLS_PAGE = page("Owls", "What they do", ICON("mobs"), [
  switchCard("Hooting", "owlHoot", "At night", ICON("night_vision")),   // owlHoot: its default goes into config.js
  form("Owl Settings", "How far, how loud", ICON("options"), [F.owlRange]),
  action("Call one", "It lands beside you", ICON("mobs"), (player, cfg, back) => { callOwl(player); return "close"; }),
], "", true);                                 // true: cards in a grid
// in the list of its parent:   OWLS_PAGE,
// from a script or a key:      open(player, OWLS_PAGE, [buildCheatsPage()])
```

(An example, made up; the real one to read is `MAP_PAGE`.)

- **Back** is the third argument of `open`: the list of the pages passed through. A tap adds the page you leave; Back opens the last of the list with the rest. An empty list: Back leaves the menu. So whoever opens a page from outside says where Back leads, as `openZooMenu` does.
- **Who draws the Back card:** `open` itself, whenever there is a way back and the page has no `dock`. A page with a `dock` draws none: `fixedDock(false)` holds Back, `fixedDock(true)` holds Close, for the four tabs. Tabs and dock are drawn only on a grid or a codex page, so **a dock on any other page leaves it without Back.**
- **Grid:** 2 to 12 cards, the Back card counted; with more it becomes a plain list without a word.
- **What a `run` gives back:** nothing: the page comes again, fresh. `"close"`: out of the menu. `"async"`: it shows a screen of its own and must call `back` itself.
- **The game's × ** on a page closes the whole menu; on a form it goes back one page, and so does Save.
- Never call `show` yourself: `open` goes through `showForm`; a menu of another script uses `showForm` or `askForm` of `forms.js`, which wait behind the chat.

## A value on the game screen

This is for a **picture**; a number or a text is [easier](#a-number-or-a-text).

1. The script writes a short code nobody can see at the end of the subtitle: `§` and a letter for what, `§` and a figure for which. The list stands at the head of `hud.js` and again in `hud_gen.py`: **take a pair no other uses ([which are taken](#which-codes-are-taken)), and write it in both.**
2. `hud_gen.py` draws one picture for each code, shown only while the code is there. Never edit `hud_screen.json`.
3. **Put `§r` between two codes** when the end of one and the start of the next could read as a third (`§0§b`, `§0§d`).
4. Send only what changed, never the map with it. *It worked when `hud_buttons_test` is silent and `/qol:diag` shows no new warning.*

### A number or a text

It is done today, and needs no new picture and no code. **The lines under the minimap are plain text:** `composeBar` in `hud.js` collects them (the place, the idiot meter, `§7Event §e1:23`, the live diagnosis), and one label drawn by `hud_gen.py` shows whatever comes. So a new value is one more `parts.push(...)` there, in a `try` of its own as its neighbours have, and `hud_gen.py` stays as it is.

- It shows with the map off too. Eight lines at most have a plate behind them, and only in the corner at the top right.
- With the map on, it is sent when the map is drawn again, 15 ticks or so apart; nothing here runs every tick.
- **Two colour signs side by side in a line can be a code:** `§a§f` turns the arrow on. Put `§r` or a letter between them.
- A word that passes: `setActionBar`, above the hotbar. With `§q§j§r` before it, it goes to the plate at the top (what you look at, `targetText`).
- **A number that stands alone somewhere else on the screen: not done today.** It would need a label of its own in `hud_gen.py`, with its own mark in the subtitle, as `bar_label` has.

### Which codes are taken

The two lists by hand do not agree in everything; the finished file does not lie. From the root, one line for each first sign with its second signs:

```sh
python3 - <<'P'
import json, re
s = json.dumps(json.load(open("QoL_RP/ui/hud_screen.json")), ensure_ascii=False)
use = {}
for a, b in re.findall("§(.)§(.)", " ".join(re.findall("'((?:§.)+)'", s))): use.setdefault(a, set()).add(b)
for a in sorted(use): print("§" + a, *sorted(use[a]))
P
```

(`§r o` and `§k`: the hands use `§k§3§r§o§1`, two figures.) A second sign still free under a first one that is in use is the safe choice. A first sign nobody uses yet has not been tried on a phone.

**`§d§0` opens the signs over the map**, at the head of the subtitle: then digits follow, each behind its `§` ([signs over the map](map-signs.md)). That way a picture can also be moved and chosen by numbers, which the codes above cannot.

## Rules that cost us a round each

**Forms (`server_form.json`)**
- Vanilla `server_form.json` sets `main_screen_content` `size: [0, 0]`, capping `long_form` percentage widths (~49% on Android) until overridden to `["100%", "100%"]`.
- **Never use `type: "grid"` in `server_form.json` on Android:** it stretches items across 100% width and clips lower cards. Build 2-col and 4-col layouts from vertical `stack_panel` columns (`factory` + `#visible` zero-width code pairs like `§w§8§r`/`§w§9§r` and `§c0..3`).
  As built, 2026-12-30 (the file leads): a row `["100%", "100%cm"]`; in it columns `["50%", "100%c"]`, or four of `25%`; cards of a fixed height (48; 60 in the codex); 10 units of room at the end, or the last card is cut.
- **A code for sorting is two whole pairs:** `§w§8`, not `§w8`, which leaves an 8 in the text when the colours are taken out; and no capitals, `§L` and `§R` may be read as `§l` and `§r`.
- **A title that carries a hidden code** (`§q§4`) gets `§r` after it, and the label takes out every form of the code, or it shows.
- Scrolling content of our own needs its own binding to `#form_text`, or the body of the form is missing.
- `.header()`, `.label()`, `.divider()` and `.submitButton()` exist in 2.0.0. In a settings form they help; in a grid of fixed cells they take the place of a card.
- `common_buttons.close_button` does not exist. The green of a switch in focus comes from the game's `settings_common.option_toggle`: changing it changes the game's own settings too, so leave it.
- **A picture that is not there fails without a word:** ask in a test that the file of every `ICON(...)` exists.
- A title of our own needs `$use_custom_title_control: true` and `$custom_title_label`, not `$title_panel`.
- `scrolling_panel` never gets the height `"fill"` in a vertical stack whose neighbours are `100%c`; nor does anything get the width `"fill"` in a stack that a factory filters.
- A text cut together with string subtraction that begins with a figure (`2.5D`) came out blank on Android: put a colour code before it (`notNumeric` in `wheel.js`).
- `collection_index` is ignored on a plain panel: for six fixed places, six factories, each showing only its code (the wheel's are `§w0` to `§w9`, and `§wh` for its middle). No `$variable` inside a list.
- **`ModalFormData` `undefined` slots & tooltips (`@minecraft/server-ui` 2.0):** real Bedrock inserts `undefined` into `res.formValues` for `header()`, `label()`, and `divider()` (Node mocks do not); always filter `v !== undefined` before indexing. Omit `{ tooltip }` on Android because it auto-opens over the top control.
- **`light_content_button` ignores `alpha: 0.0` on Android:** using it as a wheel backdrop/absorber paints solid green/grey. Use `dark_content_button` instead, close with `button.menu_exit`, and override BOTH `$hover_button_texture` and `$pressed_button_texture` on `dark_content_button` to prevent green tap flashes.
- **The values against the green flash** (as of 2.68, not checked against the code since): both textures `textures/ui/button_borderless_dark`, `$dark_border_hover_color` `[0.45, 0.52, 0.62]`, `$dark_border_pressed_color` `[0.84, 0.68, 0.38]`, at **every** use of `dark_content_button`: tabs, dock, cards, codex, rows, hero, wheel.
- `dark_content_button` draws a frame of its own and pushes the content in by 6 units. For a key drawn to the edge: `$button_image_visible: false`, `$border_visible: false`, `$button_content_size: ["100%", "100%"]`, and a pressed picture of its own.
- **Additive layers in `qol_semantic_overlays`:** parent panel sits at `layer: 11`; child images MUST use `layer: 0` (`11 + 0 = 11 < 12`), never repeat `layer: 11`.
- `JSON.stringify` emits literal `§` (not `\u00a7`), and `@`-inherited UI keys keep their full `"name@parent"` key name in parsed JSON.
- A form may come back as `UserBusy` because the chat or another screen is open. Ask again, 20 times with 10 ticks between, and only for the newest form (`forms.js`).

**The game screen (`hud_screen.json`)**
- Avoid `100%sm`, `100%c`, `stack_panel`, and `"toggle"` in `hud_screen.json`; use fixed pixel frames with `clips_children`.
- `glyph_E1.png` collides with Mojang's E1 HUD range; use `glyph_E2.png` with pixels strictly in `x=0..9` (`10×16`), `x=10..15` `alpha=0`, and a point in columns 0 and 9 so the width is always the same.
- Title keepalive (`stayDuration: 45`) only needs wire-payload renewal every ~30 ticks; keep bar-only updates (`idiotDirty`) and 2-tick rotation updates off the terrain scan path.
- **Top-center Jade pill:** `#actionbar_text` does not exist at `root_panel`. Use a second `hud_actionbar_text_factory` host reading `$actionbar_text` with UTF-8 byte-counted `%.9s` prefix (`§q§j§r`) and non-empty invisible clear (`§q§j§j`). That clear must also be filtered out of the line at the bottom (`hud_actionbar_text.visible`). **The same line twice, at the top and over the hotbar (seen on a phone, 2.107.1):** in the bottom line the prefix test stood inside a longer condition and let the text through. 2.109.0 put the format into a variable and kept `not`; a life bar was still seen twice afterwards, and no picture says which two. Since then the question is the one all our other controls are shown by: `($atext - '§q§j') = $atext`, no format, no `not`. **Mock only: one look at an animal on a phone settles it.**
- **Who shows a life bar, and which two can meet** (read from the code, 2027-01-02). Five places: the plate at the top, the same line over the hotbar (plate off, or Full Map open), the bar over the head after a blow, a boss's own (`minecraft:boss`), the hearts of a mount.
  - Plate and line over the hotbar: the fault above.
  - A boss with its own bar, our plate on the same spot and a bar over its head: three at once. Now `hasOwnBar` in `hp.js` keeps ours away; a script cannot ask for `minecraft:boss`, so the ids are a list there, and `hp_test` holds it against the entity files. **A new boss goes into that list.**
  - The mount you sit on: the view hits its neck, so its plate stood beside the hearts the game shows. It is skipped, and what is behind it is found.
  - Over the head and still over the hotbar: with the plate off or the Full Map open the old line was never taken back. Now it always is.
- The plate stands at y 44: a boss's name and bar end at 42 (20 units left free for Android's buttons, then 22). At 29 the plate of any animal beside a boss covered the boss's bar.
- The plate at the top is sent again only every 20 ticks while nothing changed. What speaks there must not wipe the progress of the zoo's building.
- **How often the map is drawn again,** as built 2026-12-30 (`pace` in `hud.js`): walking, every 2 ticks while a pass takes under 10 ms, 3 up to 19, 4 from 20; it takes the lower of the last two, so one hiccup does not slow the map. 4 ticks while new land fills, 15 to 30 standing still.
- **Two copies of the grid, .19 apart,** close the seams between the columns of letters.
- A mark held at the rim sits .72 in and one cell further inwards: rounded without that, it fell outside the round map, because the cells are not square.
- **Round/hex minimap vertical blank-row shift:** Bedrock omits trailing blank rows when centering label text, shifting round maps ~2.5 px (1.1 UI px) down inside the ring while square and Huge maps stay centered. Shift round/hex `map_clip` grids up (`-1.081` on `c`, `-1.092` `m`, `-1.040` `l`) and keep square (`map_clip_sq`) and Huge at `0`.
- **Single-copy readout + `§h§1..8` plates:** removing the 4-copy faux-bold overlap (`BAR_SCALE = 0.58`, `line_padding = 1`) keeps coordinates crisp over terrain; `hud.js` emits `§h§1..8` for the bottom-right line count to pick one of 8 fixed `qol_pill_bg` translucent plates.
- A cell of our map is not square on the phone: 11 wide to 9 high, 1.222 to 1 with `line_padding: -1`, counted on captures of a phone in 2027-01 ([how the letters lie](map-letters.md)). The 1.195 of 2.68, still in `hud_gen.py` and `map.js`, is a little short: at the edge of the Full Map a sign lies up to 2 units off. The scales in `hud_gen.py` allow for it, and so must whatever has to come out round or square.

**The phone**
- It copies no text out of a form or the chat, and hides the log files. What he must send me goes into a QR picture: `diag_qr.js`.
- A finger needs room, and nothing of the game's own under it: [where a button may stand](hud-buttons.md). The sizes the tests hold are in `hud_buttons_test`.

**The generators.** `make_rei_atlas.py` is locked and draws the frames again only with `--rebuild-procedural-frames`; it needs Python 3.12 or newer. `hud_gen.py` runs on any. The stretched frames of the menus (9-slice, picture and JSON) came from `make_ui_lab_assets.py` (as of 2.68, not checked since): look there before mending one by hand.

Related: [HUD buttons](hud-buttons.md) · [traps](bedrock-traps.md) · [a bug to its proof](bug-playbook.md)
