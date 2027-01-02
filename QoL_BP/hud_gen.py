#!/usr/bin/env python3
"""Regenerates ../QoL_RP/ui/hud_screen.json with unified shape-switched corner panels
(13 panels total instead of 37 -> ~65% smaller HUD!), flattened additive layer ordering
(map 40 -> bg 41 -> clip 42 -> grid 43 -> bezel 48 -> compass text 52 -> dial 54 -> arrow 56),
strictly fixed pixel sizes (zero 100%c / 100%sm / stack_panel / toggle),
2-copy seam-closed true-color E2 minimap grids, 16-frame animated pixel-art compass,
and one crisp shadowed label per readout bar, with a row-sized backdrop on the bottom-right one.

Run from QoL_BP: python3 hud_gen.py
"""
import json
import os

FX_ALPHA = [1.0, 0.8, 0.6, 0.4, 0.2]
LEVEL_CODES = "0123456789"
STEP_CODES = "abcde"
BAAL_ALPHA = [1.0, 0.7, 0.5, 0.35, 0.22]
FLASH_ALPHA = [1.0, 1.0, 0.75, 0.45, 0.2]
BANNERS = [
    ("chicken_jockey", "f", 256, 64), ("fuck_you_day", "g", 256, 125),
    ("double_monster_day", "h", 256, 124), ("dimensional_shift", "i", 256, 109),
    ("sabbath", "j", 256, 94),
    ("science_day", "m", 256, 101), ("holy_sunday", "n", 256, 101),
    ("jumuah", "p", 256, 95), ("black_sabbath", "q", 320, 54),
    ("chocolate_rain", "s", 256, 85), ("baal", "t", 256, 85),
    ("tower_of_babel", "w", 256, 112),
    ("mars", "s", 256, 112, "01234"), ("cenote", "t", 256, 112, "01234"),   # s and t a second time, with digits: no letter is left
]
PIC_W, PIC_H = 176, 132

GRID_DX = 0.19
HUGE_DX = 0.25
# A round or hex map ends in blank rows, which gridToText sends as empty lines. The label's height leaves the last one
# out, so the centered text hangs about half a line low. Measured on Android: 5.25 font px. A square map has no blank rows.
BLANK_ROW_LIFT = 5.25
BAR_SCALE = 0.58
BAR_LINE_PADDING = 1
BAR_LINE_H = (10 + BAR_LINE_PADDING) * BAR_SCALE
BAR_HALF_W = round(91 * BAR_SCALE, 2)  # half of the widest line of the readout
# TR and map-off readout: right of the hotbar.
BAR_BOTTOM_RIGHT = (-24, -2)
# Its backdrop: one fixed plate per line count. Four lines or more usually hold the diagnostics, which need the wide one.
PLATE_ROWS = range(1, 9)
PLATE_W, PLATE_W_METER = 88, 112
PLATE_PAD = 3

# Android safe corner anchors & offsets (1600x718 @ 2.80x: TR clears Hunger y=25, Night Vision x=1545 & Jump y=242)
CORNERS = {
    "tl": ("top_left", 4, 16, "TL"),
    "tr": ("top_right", -24, 10, "TR"),
    "bl": ("bottom_left", 4, -36, "BL"),
    "br": ("bottom_right", -116, -36, "BR"),
}

# Vertically calibrated 10x16 scales (d_in / (visible_rows * 9.295)) for CELL_ASPECT = 1.195 on Android
SIZES = {
    "c": (76, 0.206),
    "m": (94, 0.208),
    "l": (110, 0.198),
}

# Zero-collision subtitle token families:
#   faces:   §[0-9]§[a-e]
#   banners: §[fghijmnpqstw]§[a-e]
#   splats:  §n§[0-9] (poop on the screen; the banner n has letters)
#   flash:   §u§[a-e]
#   baal:    §v§[a-e]
#   hands:   §k§[0-9a-f]§r§o§[0-9a-f]  (idle hands, number of the picture) · face after a fall: §k§k§[a-d]
#   arrow:   §a§[0-9a-f]  (16-dir red center arrow) · crosshair: §a§g (crisp 28x28 reticle)
#   compass: §c§[0-9a-f]  (16-frame animated pixel-art pocket compass beside minimap)
#   shape:   §e§[0-2]     (0=circ, 1=hex, 2=sq backdrop & N/S hug)
#   bezel:   §b§[0-8]     (shape*3 + frameStyle; omitted when style 3 = Borderless; Huge uses 0..2)
#   plate:   §h§[1-8]     (line count of the bottom-right readout, sizes its backdrop; banners use §h§[a-e])
#   buttons: §d§1 main by slot 9 · §d§4 map by slot 8 · §d§5 map by slot 9 (opens the wheel)
#            §d§[678] gun ability by slot 8, one code a place, its sign §d§[ghijktu] ready, §d§[mnopsqv] not yet
#            §d§c compass drawn on the map button
#   signs:   §d§0 and then only digits, at the very head of the subtitle, closed by §r (see add_signs)
ARROW_CODES = "0123456789abcdef"
SPLATS = [("top_left", "9%", "14%", 26), ("top_left", "24%", "7%", 18), ("top_right", "-12%", "40%", 22), ("top_right", "-27%", "8%", 20), ("left_middle", "5%", "-6%", 20), ("left_middle", "13%", "12%", 28), ("right_middle", "-6%", "4%", 24), ("bottom_left", "22%", "-9%", 24), ("bottom_right", "-22%", "-10%", 20), ("bottom_right", "-7%", "-22%", 28)]
SHAPES = ((0, "circ"), (1, "hex"), (2, "sq"))
FRAME_STYLES = ((0, "white"), (1, "brass"), (2, "cyan"))


# Zero-width prefix hud.js puts before a Jade line. The format specifier counts UTF-8 bytes, and each § takes two.
JADE_MARK = "\u00a7q\u00a7j\u00a7r"
JADE_CLEAR = "\u00a7q\u00a7j\u00a7j"
JADE_HEAD = "\u00a7q\u00a7j"  # what both begin with: the line above the hotbar hides both with one question
JADE_Y = 44  # under the bar the game draws for a boss (its name and bar end at 42 on a phone)
IS_JADE = f"(('%.{len(JADE_MARK.encode())}s' * $atext) = '{JADE_MARK}')"


def contains_binding(binding_name: str, token: str):
    return [
        {"binding_name": binding_name},
        {
            "binding_type": "view",
            "source_property_name": f"(not (({binding_name} - '{token}') = {binding_name}))",
            "target_property_name": "#visible",
        },
    ]


def not_contains_binding(binding_name: str, token: str):
    return [
        {"binding_name": binding_name},
        {
            "binding_type": "view",
            "source_property_name": f"(({binding_name} - '{token}') = {binding_name})",
            "target_property_name": "#visible",
        },
    ]


def arrow_controls():
    ctrls = []
    for i, ch in enumerate(ARROW_CODES):
        tok = f"\u00a7a\u00a7{ch}"
        ctrls.append({
            f"arrow_{i:02d}": {
                "type": "image",
                "texture": f"textures/ui/qol_map_arrow_{i:02d}",
                "size": [14, 14],
                "keep_ratio": True,
                "layer": 16,  # eff 40 + 16 = 56
                "anchor_from": "center",
                "anchor_to": "center",
                "bindings": contains_binding("#hud_subtitle_text_string", tok),
            }
        })
    ctrls.append({
        "crosshair": {
            "type": "image",
            "texture": "textures/ui/qol_map_crosshair",
            "size": [14, 14],
            "keep_ratio": True,
            "layer": 16,  # eff 40 + 16 = 56
            "anchor_from": "center",
            "anchor_to": "center",
            "bindings": contains_binding("#hud_subtitle_text_string", "\u00a7a\u00a7g"),
        }
    })
    return ctrls


def compass_frames():
    """The pixel-art brass pocket compass, sixteen pictures written once: each fills whatever size it is given."""
    return {"type": "panel", "size": [COMPASS, COMPASS], "controls": [
        {f"compass_{i:02d}": {
            "type": "image", "texture": f"textures/ui/qol_compass_{i:02d}", "size": ["100%", "100%"], "keep_ratio": True,
            "anchor_from": "center", "anchor_to": "center", "bindings": contains_binding("#hud_subtitle_text_string", f"\u00a7c\u00a7{ch}"),
        }} for i, ch in enumerate(ARROW_CODES)]}


def compass_labels(is_huge: bool = False):
    # layer 12 -> eff 40 + 12 = 52; corner panels swap N/S offset when §e§1 (flat-top hex) is active
    ctrls = [
        {
            "compass_w": {
                "type": "label", "text": "§lW", "color": [0.98, 0.98, 1.0],
                "shadow": True, "font_scale_factor": 0.60, "layer": 12,
                "anchor_from": "left_middle", "anchor_to": "left_middle", "offset": [-2, 0],
            }
        },
        {
            "compass_e": {
                "type": "label", "text": "§lE", "color": [0.98, 0.98, 1.0],
                "shadow": True, "font_scale_factor": 0.60, "layer": 12,
                "anchor_from": "right_middle", "anchor_to": "right_middle", "offset": [2, 0],
            }
        },
    ]
    if is_huge:
        ctrls.extend([
            {
                "compass_n": {
                    "type": "label", "text": "§lN", "color": [1.0, 0.25, 0.25],
                    "shadow": True, "font_scale_factor": 0.60, "layer": 12,
                    "anchor_from": "top_middle", "anchor_to": "top_middle", "offset": [0, -2],
                }
            },
            {
                "compass_s": {
                    "type": "label", "text": "§lS", "color": [0.98, 0.98, 1.0],
                    "shadow": True, "font_scale_factor": 0.60, "layer": 12,
                    "anchor_from": "bottom_middle", "anchor_to": "bottom_middle", "offset": [0, 2],
                }
            },
        ])
    else:
        ctrls.extend([
            {
                "compass_n_std": {
                    "type": "label", "text": "§lN", "color": [1.0, 0.25, 0.25],
                    "shadow": True, "font_scale_factor": 0.60, "layer": 12,
                    "anchor_from": "top_middle", "anchor_to": "top_middle", "offset": [0, -2],
                    "bindings": not_contains_binding("#hud_subtitle_text_string", "\u00a7e\u00a71"),
                }
            },
            {
                "compass_s_std": {
                    "type": "label", "text": "§lS", "color": [0.98, 0.98, 1.0],
                    "shadow": True, "font_scale_factor": 0.60, "layer": 12,
                    "anchor_from": "bottom_middle", "anchor_to": "bottom_middle", "offset": [0, 2],
                    "bindings": not_contains_binding("#hud_subtitle_text_string", "\u00a7e\u00a71"),
                }
            },
            {
                "compass_n_hex": {
                    "type": "label", "text": "§lN", "color": [1.0, 0.25, 0.25],
                    "shadow": True, "font_scale_factor": 0.60, "layer": 12,
                    "anchor_from": "top_middle", "anchor_to": "top_middle", "offset": [0, 3],
                    "bindings": contains_binding("#hud_subtitle_text_string", "\u00a7e\u00a71"),
                }
            },
            {
                "compass_s_hex": {
                    "type": "label", "text": "§lS", "color": [0.98, 0.98, 1.0],
                    "shadow": True, "font_scale_factor": 0.60, "layer": 12,
                    "anchor_from": "bottom_middle", "anchor_to": "bottom_middle", "offset": [0, -3],
                    "bindings": contains_binding("#hud_subtitle_text_string", "\u00a7e\u00a71"),
                }
            },
        ])
    return ctrls


def map_grid_labels(strip_prefix: str, scale: float, dx: float, dy: float = 0.0):
    """2 horizontal copies close the ~1 font-px inter-glyph gap on true-color E2 tiles."""
    ctrls = []
    for suf, ox in (("", 0.0), ("_x", dx)):
        ctrls.append({
            f"map_grid{suf}": {
                "type": "label",
                "text": "#text",
                "color": [1, 1, 1],
                "shadow": False,
                "text_alignment": "center",
                "font_scale_factor": scale,
                "line_padding": -1,
                "alpha": 1.0,
                "layer": 1,  # eff 40 + 2 + 1 = 43
                "anchor_from": "center",
                "anchor_to": "center",
                "offset": [round(ox, 3), round(dy, 3)],
                "bindings": [
                    {"binding_name": "#hud_title_text_string"},
                    {
                        "binding_type": "view",
                        "source_property_name": f"(#hud_title_text_string - '{strip_prefix}')",
                        "target_property_name": "#text",
                    },
                ],
            }
        })
    return ctrls


# The sharp map (make_map_ink.py): letters of 8 x 9 points at a quarter scale, so that one of them is 2.25 x 2.25 units, nine whole pixels on a phone of 2244 x 1008.
# The same panels show both maps. A title whose prefix ends in this sign carries sharp letters, and then the older labels are hidden.
SHARP, SHARP_SCALE, SHARP_DX = "~", 0.25, 0.25


def unified_map_controls(prefix: str, w: int, h: int, scale: float, dx: float, corner_code: str, is_huge: bool = False):
    inner_w = max(8, w - 8)
    inner_h = max(8, h - 8)
    ctrls = []
    if is_huge:
        ctrls.append({
            "map_bg": {
                "type": "image",
                "texture": "textures/ui/qol_map_bg_huge",
                "size": [w, h],
                "layer": 1,  # eff 41
                "anchor_from": "center",
                "anchor_to": "center",
            }
        })
    else:
        for sidx, sname in SHAPES:
            ctrls.append({
                f"map_bg_{sname}": {
                    "type": "image",
                    "texture": f"textures/ui/qol_map_bg_{sname}",
                    "size": [w, h],
                    "layer": 1,  # eff 41
                    "anchor_from": "center",
                    "anchor_to": "center",
                    "bindings": contains_binding("#hud_subtitle_text_string", f"\u00a7e\u00a7{sidx}"),
                }
            })

    def clip(dy, **extra):
        return {
            "type": "panel",
            "size": [inner_w, inner_h],
            "clips_children": True,
            "layer": 2,  # eff 42
            "anchor_from": "center",
            "anchor_to": "center",
            "controls": map_grid_labels(prefix, scale, dx, dy),
            **extra,
        }

    if is_huge:
        older = [{"map_clip": clip(0.0)}]
    else:
        sub, square = "#hud_subtitle_text_string", "\u00a7e\u00a72"
        older = [{"map_clip": clip(-BLANK_ROW_LIFT * scale, bindings=not_contains_binding(sub, square))},
                 {"map_clip_sq": clip(0.0, bindings=contains_binding(sub, square))}]
    whole = {"type": "panel", "size": [w, h], "anchor_from": "center", "anchor_to": "center"}
    ctrls.append({"map_older": {**whole, "controls": older, "bindings": not_contains_binding(TITLE, prefix + SHARP)}})
    ctrls.append({"map_sharp": {**clip(0.0), "controls": map_grid_labels(prefix + SHARP, SHARP_SCALE, SHARP_DX), "bindings": contains_binding(TITLE, prefix + SHARP)}})
    if is_huge:
        for fidx, fname in FRAME_STYLES:
            ctrls.append({
                f"map_bezel_huge_{fname}": {
                    "type": "image",
                    "texture": f"textures/ui/qol_map_frame_huge_{fname}",
                    "size": [w, h],
                    "layer": 8,  # eff 48
                    "anchor_from": "center",
                    "anchor_to": "center",
                    "bindings": contains_binding("#hud_subtitle_text_string", f"\u00a7b\u00a7{fidx}"),
                }
            })
    else:
        for sidx, sname in SHAPES:
            for fidx, fname in FRAME_STYLES:
                tok = f"\u00a7b\u00a7{sidx * 3 + fidx}"
                ctrls.append({
                    f"map_bezel_{sname}_{fname}": {
                        "type": "image",
                        "texture": f"textures/ui/qol_map_frame_{sname}_{fname}",
                        "size": [w, h],
                        "layer": 8,  # eff 48
                        "anchor_from": "center",
                        "anchor_to": "center",
                        "bindings": contains_binding("#hud_subtitle_text_string", tok),
                    }
                })
    ctrls.extend(compass_labels(is_huge=is_huge))
    ctrls.extend(arrow_controls())
    return ctrls


def build_bar_panel(code: str, anchor: str, ox: int, oy: int, sz_code: str):
    prefix = f"qolbar{code}{sz_code}"
    is_top = "top" in anchor
    is_left = "left" in anchor
    align = "center"
    if code == "TR":
        af = at = "bottom_right"
        bx, by = BAR_BOTTOM_RIGHT
        align = "right"
    else:
        size_px = SIZES[sz_code][0]
        af = anchor
        at = "top_middle" if is_top else "bottom_middle"
        # A small left map is narrower than the meter: keep the meter's left edge on screen
        bx = max(ox + size_px / 2, ox + BAR_HALF_W) if is_left else ox - size_px / 2
        by = oy + size_px + 3 if is_top else oy - size_px - 3

    return {f"qol_bar_{code.lower()}_{sz_code}": bar_label(prefix, align, af, at, [round(bx, 3), round(by, 3)])}


def bar_label(prefix: str, align: str, af: str, at: str, offset):
    sub = "#hud_subtitle_text_string"
    return {
        "type": "label",
        "text": "#text",
        "color": [1, 1, 1],
        "shadow": True,
        "text_alignment": align,
        "font_scale_factor": BAR_SCALE,
        "line_padding": BAR_LINE_PADDING,
        "alpha": 1.0,
        "layer": 46,
        "anchor_from": af,
        "anchor_to": at,
        "offset": offset,
        "bindings": [
            {"binding_name": sub},
            {
                "binding_type": "view",
                "source_property_name": f"({sub} - '{prefix}')",
                "target_property_name": "#text",
            },
            {
                "binding_type": "view",
                "source_property_name": f"(not (({sub} - '{prefix}') = {sub}))",
                "target_property_name": "#visible",
            },
        ],
    }


def bar_plate(rows: int):
    bx, by = BAR_BOTTOM_RIGHT
    return {
        "type": "image",
        "texture": "textures/ui/qol_pill_bg",
        "size": [PLATE_W_METER if rows >= 4 else PLATE_W, round(rows * BAR_LINE_H) + PLATE_PAD],
        "alpha": 0.55,  # over the texture's own 0.87: about 0.48 on screen
        "layer": 45,
        "anchor_from": "bottom_right",
        "anchor_to": "bottom_right",
        "offset": [bx + PLATE_PAD, by + 2],
        "bindings": contains_binding("#hud_subtitle_text_string", f"\u00a7h\u00a7{rows}"),
    }


def slot_button(size, offset, slot=9, anchor_from="top_middle", anchor_to="top_middle"):
    """Touch button that selects a hotbar slot; menu.js reacts to that selection. One key only: a phone sends no second one.

    button.slot_9 is the 1-based id vanilla's hud_screen maps the 9 key to. Unlike button.hotbar_select it
    needs no hotbar_items collection, so it can be used outside hotbar_grid.
    Without prevent_touch_input a tap falls through to the world on touch screens.
    """
    return {
        "type": "button",
        "size": size,
        "layer": 58,
        "anchor_from": anchor_from,
        "anchor_to": anchor_to,
        "offset": offset,
        "focus_enabled": False,
        "default_focus_precedence": 10,
        "always_handle_pointer": True,
        "consume_event": True,
        "prevent_touch_input": True,
        "default_control": "def",
        "hover_control": "hvr",
        "pressed_control": "prs",
        "button_mappings": [
            {
                "from_button_id": "button.menu_select",
                "to_button_id": f"button.slot_{slot}",
                "mapping_type": "pressed",
                "consume_event": True,
            }
        ],
    }


# The map button: slot 8, or slot 9 (the wheel) while slot 8 holds something. hud_buttons.js holds the same codes.
MAP_KEYS = ((8, "4"), (9, "5"))
# The map's own buttons (make_map_buttons.py draws their signs). hud_buttons.js says which shows and holds the same letters: slot -> token.
MINI_BTN = [26, 26]  # what a thumb can hit; the sign in its middle is smaller (ZOOM_SIGN, HIDE_SIGN) and has no plate
ZOOM_SIGN, HIDE_SIGN = [15.75, 13.5], [12, 9]  # 21 x 18 and 16 x 12 points, three quarters of a unit each
ZOOM_KEYS = ((7, "\u00a7e\u00a73"), (6, "\u00a7e\u00a74"))
HIDE_KEYS = ((7, "\u00a7e\u00a75"), (6, "\u00a7e\u00a76"))
OPEN_KEYS = ((7, "\u00a7b\u00a7f"), (6, "\u00a7b\u00a7g"), (5, "\u00a7b\u00a7h"))  # a tap on the map itself: the Full Map
SHOW_KEYS = ((8, "\u00a7e\u00a77"), (7, "\u00a7e\u00a78"), (6, "\u00a7e\u00a79"))
ME_KEYS = ((8, "\u00a7d\u00a72"), (9, "\u00a7d\u00a73"))
PIN_KEYS = ((7, "\u00a7d\u00a79"), (6, "\u00a7d\u00a7b"))
# The Full Map's buttons stand beside the land, not on it: one column at its left, the \u00d7 at its right. All have the same plate.
FULL_BTN, FULL_X, FULL_Y, FULL_PITCH = [24, 24], 124, 28, 26
ZOOM_STEPS = [f"\u00a7b\u00a7{c}" for c in "abcde"]
SUB, TITLE = "#hud_subtitle_text_string", "#hud_title_text_string"


def has(prop: str, token: str):
    return f"(not (({prop} - '{token}') = {prop}))"


# What tells the three shapes of the minimap apart (hud.js, setMapTokens).
MAP_SHAPES = {"circ": [f"(({SUB} - '\u00a7e\u00a71') = {SUB})", f"(({SUB} - '\u00a7e\u00a72') = {SUB})"], "hex": [has(SUB, "\u00a7e\u00a71")], "sq": [has(SUB, "\u00a7e\u00a72")]}


def visible_when(*conditions):
    return [
        {"binding_name": TITLE},
        {"binding_name": SUB},
        {"binding_type": "view", "source_property_name": f"({' and '.join(conditions)})", "target_property_name": "#visible"},
    ]


def plate_states(size, plate: str, signs=()):
    """The three looks of a button: a bevel plate, and signs (texture, size, token that shows it or None, shown without it)."""
    out = []
    for state, tex, dy in (("def", plate, 0), ("hvr", plate, 0), ("prs", f"{plate}_pressed", 1)):
        ctrls = []
        for i, (texture, s, token, inverse) in enumerate(signs):
            img = {
                "type": "image", "texture": f"textures/ui/{texture}", "size": s, "layer": 1,
                "anchor_from": "center", "anchor_to": "center", "offset": [0, dy],
            }
            if token:
                img["bindings"] = (not_contains_binding if inverse else contains_binding)(SUB, token)
            ctrls.append({f"sign_{i}": img})
        out.append({state: {"type": "panel", "size": size, "layer": 1, "controls": [
            {"plate": {"type": "image", "texture": f"textures/ui/{tex}", "size": size, "layer": 0}}, *ctrls]}})
    return out


def bare_states(size, signs=(), rest=None):
    """The looks of a button without a plate: its sign alone, over at most a soft shadow (rest: its size). Under a finger a pale ring lights up."""
    out = plate_states(size, "qol_btn_soft", signs)
    for state in out:
        (key, look), = state.items()
        if key == "prs":
            look["controls"][0]["plate"]["texture"] = "textures/ui/qol_btn_glow"
        elif rest:
            look["controls"][0]["plate"].update(size=[rest, rest], anchor_from="center", anchor_to="center")
        else:
            look["controls"].pop(0)
    return out


# Android's own three buttons are 18 x 18, 19.4 apart, one unit below the edge: ours are the next to the right and to the left.
TOP_SIZE, TOP_X, TOP_Y = [18, 18], 39, 1
MAP_BTN = 30  # what a thumb can hit, round the 22 px compass
COMPASS, COMPASS_TUCKED = 22, 16  # tucked: the map is hidden, the compass alone brings it back


# How far the drawn edge of the map lies from its middle towards a corner, in parts of its size (measured on the frame pictures, 128 points wide). A square one: to its sides.
RIM = {"circ": 0.461, "hex": 0.414, "sq": 0.461}
COMPASS_SEEN, OVER, SCREEN_LEFT = 9.6, 3, MINI_BTN[0] / 2 + 0.1  # half of what is drawn of the compass; how far a button reaches over the edge; no field begins outside the screen


def button_places(corner: str, size_px: int, shape: str):
    """Where the map's buttons lie, from its middle: compass, zoom, hide, one in each corner. The compass has the upper corner towards the middle of the screen; the fourth corner stays free, the one nearest to the edge or to the hotbar.
    Round a circle or a hexagon they fill what its square leaves empty and reach a little over its edge; on a square map they lie in its corners and reach a little out of them. map_signs.js holds the same sums (buttonPlaces)."""
    half, rim, left, top = size_px / 2, RIM[shape] * size_px, corner[1] == "l", corner[0] == "t"
    if shape == "sq":
        dial, sign = half - COMPASS_SEEN, lambda w, h: (half - w / 2, half - h / 2)
    else:
        dial = (rim + COMPASS_SEEN - OVER) / 2 ** 0.5
        sign = lambda w, h: ((rim - OVER) / 2 ** 0.5 + (w + h) / 4,) * 2
    (zx, zy), (hx, hy) = sign(*ZOOM_SIGN), sign(*HIDE_SIGN)
    if top:
        zoom, hide = [-zx, zy], [hx, hy]
    else:
        zoom, hide = [-zx if left else zx, -zy], [-hx if left else hx, hy]
    if left:
        for at in (zoom, hide):
            at[0] = max(at[0], SCREEN_LEFT - CORNERS[corner][1] - half)
    return [[round(x, 2), round(y, 2)] for x, y in ([dial if left else -dial, -dial], zoom, hide)]


def tap_fields(size_px: int, shape: str, corner: str = ""):
    """Where a tap on the map itself opens the Full Map: x, y from its middle, width, height. A cross between the fields of the three buttons, so that no field lies over another and nothing depends on which the game asks first.
    The same for all four corners; with a corner, the one corner of a square map that has no button."""
    places = [button_places(c, size_px, shape) for c in CORNERS]
    a, b = (min(abs(at[i]) - f / 2 for p in places for at, f in zip(p, (MAP_BTN, *MINI_BTN))) for i in (0, 1))
    wide = high = RIM[shape] * size_px
    if corner:
        down, right = (1 if corner[0] == "b" else -1), (-1 if corner in ("tl", "br") else 1)
        return [[round(v, 2) for v in (right * (a + wide) / 2, down * (b + high) / 2, wide - a, high - b)]]
    if shape == "circ":
        wide, high = (wide ** 2 - b ** 2) ** 0.5, (high ** 2 - a ** 2) ** 0.5
    elif shape == "hex":                                     # flat at the top, a point at each side
        wide, high = 0.461 * size_px - b / 3 ** 0.5, 0.398 * size_px
    y, h = (b + high) / 2, high - b
    return [[round(v, 2) for v in f] for f in ((0, 0, 2 * wide, 2 * b), (0, -y, 2 * a, h), (0, y, 2 * a, h))]


# The ability of the gun in the hand (T52): right edge, a little under the middle, where the right thumb is. hud_buttons.js holds the same letters.
# The whole right edge below the jump button belongs to the game's own touch buttons: at first ours lay on the action button there (his test of 2.97.0). So it stands inside, above the hotbar, and he may move it: code -> anchor, offset
GUN_BTN, GUN_PLACES = [26, 26], {"6": ("center", [106, 42]), "7": ("center", [-106, 42]), "8": ("top_middle", [66, 16])}
GUN_SIGNS = (("lance", "g", "m"), ("both", "h", "n"), ("vent", "i", "o"), ("fetch", "j", "p"), ("zoom", "k", "s"), ("nail", "t", "q"), ("flush", "u", "v"))


def add_buttons(d, ctrl):
    def add(name, control):
        d[name] = control
        ctrl.append({f"{name}@hud.{name}": {}})

    not_huge = f"(({TITLE} - 'qolmapHRh') = {TITLE})"
    # The main button. Everything but size, offset, pictures and visibility is as proved on Android.
    add("qol_hud_btn", {
        **slot_button(TOP_SIZE, [TOP_X, TOP_Y]),
        "controls": plate_states(TOP_SIZE, "qol_btn_top", [("qol_sign_wheel", TOP_SIZE, None, False)]),
        "bindings": visible_when(has(SUB, "\u00a7d\u00a71"), not_huge),
    })
    # The map button: a soft shadow under the compass (which is drawn above it), or a map sign when the compass is off. Written once, like zoom and hide; the corners are below.
    for state in bare_states([MAP_BTN, MAP_BTN], [("qol_sign_map", [22, 22], "\u00a7d\u00a7c", True)], MAP_BTN):
        for k, v in state.items():
            d[f"qol_map_btn_{k}"] = v
    for slot, code in MAP_KEYS:
        d[f"qol_map_btn_k{slot}"] = {
            **slot_button([MAP_BTN, MAP_BTN], [0, 0], slot, "center", "center"),
            "controls": [{f"{k}@hud.qol_map_btn_{k}": {}} for k in ("def", "hvr", "prs")],
            "bindings": visible_when(has(SUB, f"\u00a7d\u00a7{code}")),
        }
    signs = [(f"qol_sign_{n}{tail}", GUN_BTN, f"\u00a7d\u00a7{c}", False) for n, on, off in GUN_SIGNS for tail, c in (("", on), ("_off", off))]
    for state in plate_states(GUN_BTN, "qol_btn_gun", signs):
        for k, v in state.items():
            d[f"qol_gun_btn_{k}"] = v
    for code, (anchor, at) in GUN_PLACES.items():
        add(f"qol_gun_btn_{code}", {
            **slot_button(GUN_BTN, at, 8, anchor, "center"),
            "controls": [{f"{k}@hud.qol_gun_btn_{k}": {}} for k in ("def", "hvr", "prs")],
            "bindings": visible_when(has(SUB, f"\u00a7d\u00a7{code}"), not_huge),
        })
    # Full Map open: its options, over the top-left corner of the frame, facing the close button.
    def full(kind, code, slot, row, signs, token, right=False):
        """One button of the Full Map; its looks are written once for both its slots. signs: (texture, size, token that shows it or None)."""
        for state, tex in (("def", "qol_dock_btn"), ("hvr", "qol_dock_btn"), ("prs", "qol_tab_active")):
            d[f"qol_full_{kind}_{state}"] = {"type": "image", "texture": f"textures/ui/{tex}", "size": FULL_BTN, "layer": 1, "controls": [
                {f"sign{i}": {"type": "image", "texture": f"textures/ui/{t}", "size": [s, s], "layer": 1, "anchor_from": "center", "anchor_to": "center",
                              **({"bindings": contains_binding(SUB, tok)} if tok else {})}} for i, (t, s, tok) in enumerate(signs)]}
        add(f"qol_fullmap_{kind}_btn_{code}", {
            **slot_button(FULL_BTN, [FULL_X if right else -FULL_X, FULL_Y + row * FULL_PITCH], slot),
            "controls": [{f"{state}@hud.qol_full_{kind}_{state}": {}} for state in ("def", "hvr", "prs")],
            "bindings": visible_when(has(SUB, token), has(TITLE, "qolmapHRh")),
        })

    full("opt", MAP_KEYS[0][1], MAP_KEYS[0][0], 0, [("menu/options", 18, None)], f"\u00a7d\u00a7{MAP_KEYS[0][1]}")


    # One button in each corner of the map (button_places), no plates. Every corner, size and shape shows the same ones.
    small = [(f"qol_rim_zoom_{i + 1}", ZOOM_SIGN, tok, False) for i, tok in enumerate(ZOOM_STEPS)]
    for kind, signs, keys, shadow in (("zoom", small, ZOOM_KEYS, None), ("open", [], OPEN_KEYS, None), ("hide", [("qol_rim_hide", HIDE_SIGN, None, False)], HIDE_KEYS, None),
                                      ("show", [("qol_sign_map", MINI_BTN, "\u00a7d\u00a7c", True)], SHOW_KEYS, 22)):
        for state in bare_states(MINI_BTN, signs, shadow):
            for k, v in state.items():
                d[f"qol_mini_{kind}_{k}"] = v
        for slot, tok in keys:
            d[f"qol_mini_{kind}_k{slot}"] = {
                **slot_button(MINI_BTN, [0, 0], slot, "center", "center"),
                "controls": [{f"{k}@hud.qol_mini_{kind}_{k}": {}} for k in ("def", "hvr", "prs")],
                "bindings": visible_when(has(SUB, tok)),
            }
    # A tap on the map itself. It shows nothing but the pale ring under the finger.
    def taps(name, fields):
        for slot, _ in OPEN_KEYS:
            d[f"{name}_k{slot}"] = {"type": "panel", "size": ["100%", "100%"], "controls": [
                {f"tap{i}@hud.qol_mini_open_k{slot}": {"size": [w, h], "offset": [x, y]}} for i, (x, y, w, h) in enumerate(fields)]}
    for sz_code, (size_px, _) in SIZES.items():
        for shape in MAP_SHAPES:
            taps(f"qol_tap_{sz_code}_{shape}", tap_fields(size_px, shape))
        for c in CORNERS:
            if c == "bl":                                  # there the map lies on the game's own stick (hud_buttons.js, STICK)
                continue
            taps(f"qol_tap_{sz_code}_{c}", tap_fields(size_px, "sq", c))
    for c in CORNERS:
        anchor, _, _, code_c = CORNERS[c]
        for sz_code, (size_px, _) in SIZES.items():
            for shape, when in MAP_SHAPES.items():
                dial, zoom, hide = button_places(c, size_px, shape)
                add(f"qol_mini_signs_{c}_{sz_code}_{shape}", {
                    "type": "panel", "size": [size_px, size_px], "layer": 0, "anchor_from": anchor, "anchor_to": anchor,
                    "offset": list(CORNERS[c][1:3]),
                    "controls": [*({f"{kind}_{slot}@hud.{base}{slot}": {"offset": at}}
                                   for kind, base, keys, at in (("map", "qol_map_btn_k", MAP_KEYS, dial), ("zoom", "qol_mini_zoom_k", ZOOM_KEYS, zoom), ("hide", "qol_mini_hide_k", HIDE_KEYS, hide)) for slot, _ in keys),
                                 *({f"{name}@hud.{name}": {}} for slot, _ in (OPEN_KEYS if c != "bl" else ()) for name in (f"qol_tap_{sz_code}_{shape}_k{slot}", *([f"qol_tap_{sz_code}_{c}_k{slot}"] if shape == "sq" else []))),
                                 {"compass@hud.qol_compass": {"size": [COMPASS, COMPASS], "layer": 62, "anchor_from": "center", "anchor_to": "center", "offset": dial}}],
                    "bindings": visible_when(has(TITLE, f"qolmap{code_c}{sz_code}"), *when),
                })
        # Hidden: the one thing left of the map, in its corner: a small compass.
        side, edge = (1 if "left" in anchor else -1), (1 if "top" in anchor else -1)
        add(f"qol_mini_back_{c}", {
            "type": "panel", "size": MINI_BTN, "layer": 0, "anchor_from": anchor, "anchor_to": "center",
            "offset": [side * (abs(CORNERS[c][1]) + 13), edge * (abs(CORNERS[c][2]) + 13)],
            "controls": [*({f"show_{slot}@hud.qol_mini_show_k{slot}": {}} for slot, _ in SHOW_KEYS),
                         {"compass@hud.qol_compass": {"size": [COMPASS_TUCKED, COMPASS_TUCKED], "layer": 62, "anchor_from": "center", "anchor_to": "center"}}],
            "bindings": contains_binding(TITLE, f"qolmapOFF{code_c}"),
        })
    # On the Full Map: the zoom under its options, under that a pin with a plus, and a target that brings the map back over the player. The target takes the place of the
    # options, or of the \u00d7 when slot 8 is in use.
    for slot, tok in ZOOM_KEYS:
        full("zoom", slot, slot, 1, [(f"qol_sign_far_{i + 1}", 24, t) for i, t in enumerate(ZOOM_STEPS)], tok)
    for slot, tok in PIN_KEYS:
        full("pin", slot, slot, 2, [(f"signs/s{PIN_PLUS}", 22, None)], tok)
    for slot, tok in ME_KEYS:
        full("me", slot, slot, 0, [("qol_sign_me", 18, None)], tok, right=slot == 9)


# The signs on the map: pictures of their own over the land, not points of it. A binding moves each: #anchored_offset_value_x/y are parts of the
# parent's size, and only from an edge or a corner. hud.js puts SIGN_MARK at the head of the subtitle and then nine digits a sign, each behind
# a \u00a7 so that no label ever shows them: three for the picture, three across, three down. map_signs.js holds the same boxes.
# The engine reads a cut that looks like a number as one, and a 0 or 1 as yes or no: so pictures and places run from 100 to 999.
# After "))" it loses the next term: so every cut is a step of its own.
SIGN_MARK, SIGN_CHECK, SIGN_SIZE = "\u00a7d\u00a70", "\u00a7d\u00a7a", 16
SIGN_BOX, SIGN_BOX_HUGE = 140, (240, 160)     # the map lies in the part from 0.1 to 1 of its box
SIGNS_MINI, SIGNS_HUGE = 10, 20
SIGN_TEXTURE = "textures/ui/signs/s"
PIN_PLUS = 103                                # the pin with a plus: PILE.pin in sign_data.js
SIGN_LEADS = 2                                # the first two, the followed sign and its pointer, lie over the others


def sign_cut(first: int, digits: int, name: str):
    """The digits from place `first` on, as a number in the property `name`."""
    head = len(SIGN_MARK.encode())
    a, b = head + 3 * first, head + 3 * (first + digits)
    return [
        {"binding_type": "view", "source_property_name": f"(('%.{b}s' * {SUB}) - ('%.{a}s' * {SUB}))", "target_property_name": f"#{name}_cut"},
        {"binding_type": "view", "source_property_name": f"((#{name}_cut - '\u00a7') - 0)", "target_property_name": f"#{name}_n"},
    ]


def add_signs(d, ctrl):
    for k in range(SIGNS_HUGE):
        at = k * 9
        d[f"qol_pin_{k}"] = {
            "type": "panel", "size": [0, 0], "layer": 5 if k < SIGN_LEADS else 3,
            "anchor_from": "top_left", "anchor_to": "top_left", "use_anchored_offset": True,
            "property_bag": {"#anchored_offset_value_x": 0.0, "#anchored_offset_value_y": 0.0},
            "bindings": [
                {"binding_name": SUB},
                *sign_cut(at + 3, 3, "x"), {"binding_type": "view", "source_property_name": "(#x_n * .001)", "target_property_name": "#anchored_offset_value_x"},
                *sign_cut(at + 6, 3, "y"), {"binding_type": "view", "source_property_name": "(#y_n * .001)", "target_property_name": "#anchored_offset_value_y"},
            ],
            "controls": [{"pic": {
                "type": "image", "texture": f"{SIGN_TEXTURE}100", "size": [SIGN_SIZE, SIGN_SIZE], "bilinear": True, "layer": 0,
                "anchor_from": "center", "anchor_to": "center",
                "bindings": [
                    {"binding_name": SUB},
                    *sign_cut(at, 3, "p"), {"binding_type": "view", "source_property_name": f"('{SIGN_TEXTURE}' + #p_n)", "target_property_name": "#texture"},
                ],
            }}],
        }

    def group(name, size, anchor, offset, title, count):
        d[name] = {
            "type": "panel", "size": size, "layer": 50, "anchor_from": anchor, "anchor_to": anchor, "offset": offset,
            "controls": [{f"p{k}@hud.qol_pin_{k}": {}} for k in range(count)],
            "bindings": visible_when(has(SUB, SIGN_MARK), has(TITLE, title)),
        }
        ctrl.append({f"{name}@hud.{name}": {}})

    lead = SIGN_BOX // 10
    for c, (anchor, ox, oy, code) in CORNERS.items():
        group(f"qol_signs_{c}", [SIGN_BOX, SIGN_BOX], anchor, [ox - lead if "left" in anchor else ox, oy - lead if "top" in anchor else oy], f"qolmap{code}", SIGNS_MINI)
    # Only while the signs are being checked (map_signs.js, startCheck), under the \u00d7: each tries one step of the way alone, so that one photo
    # says which fails. 1: the picture read from the digits, in a fixed place. 2: a fixed picture moved by the digits. 3: one moved by a fixed number.
    # Read or moved as they should be, all three stand in the middle of their dark field.
    chosen = {"type": "image", "texture": f"{SIGN_TEXTURE}100", "size": [SIGN_SIZE, SIGN_SIZE], "layer": 1, "bindings": d["qol_pin_2"]["controls"][0]["pic"]["bindings"]}
    def moved(bag, bindings, picture):
        return {"type": "panel", "size": [0, 0], "layer": 1, "anchor_from": "top_left", "anchor_to": "top_left", "use_anchored_offset": True,
                "property_bag": {"#anchored_offset_value_x": bag, "#anchored_offset_value_y": bag}, "bindings": bindings,
                "controls": [{"pic": {"type": "image", "texture": f"{SIGN_TEXTURE}{picture}", "size": [SIGN_SIZE, SIGN_SIZE], "layer": 0, "anchor_from": "center", "anchor_to": "center"}}]}
    by_digits = [{"binding_name": SUB}, *(b for axis, at in (("x", 21), ("y", 21)) for b in
                 (*sign_cut(at, 3, axis), {"binding_type": "view", "source_property_name": f"(#{axis}_n * .001)", "target_property_name": f"#anchored_offset_value_{axis}"}))]
    d["qol_sign_probes"] = {
        "type": "panel", "size": [40, 110], "layer": 50, "anchor_from": "top_middle", "anchor_to": "top_middle", "offset": [FULL_X + 8, FULL_Y + 30],
        "controls": [{f"probe{i}": {"type": "image", "texture": "textures/ui/qol_pill_bg", "size": [40, 34], "offset": [0, 37 * i], "anchor_from": "top_left", "anchor_to": "top_left", "controls": [{"it": it}]}}
                     for i, it in enumerate((chosen, moved(0.0, by_digits, 104), moved(0.5, [], 116)))],
        "bindings": visible_when(has(SUB, SIGN_CHECK), has(TITLE, "qolmapHRh")),
    }
    ctrl.append({"qol_sign_probes@hud.qol_sign_probes": {}})
    w, h = SIGN_BOX_HUGE
    group("qol_signs_huge", [w, h], "top_middle", [-w // 20, 28 - h // 10], "qolmapHRh", SIGNS_HUGE)


def close_state(state: str, texture: str, color):
    return {
        state: {
            "type": "image",
            "texture": f"textures/ui/{texture}",
            "size": [24, 24],
            "layer": 1,
            "controls": [
                {
                    "close_x": {
                        "type": "label",
                        "text": "\u00d7",
                        "color": color,
                        "shadow": True,
                        "localize": False,
                        "font_scale_factor": 2.0,
                        "layer": 1,
                        "anchor_from": "center",
                        "anchor_to": "center",
                    }
                }
            ],
        }
    }


def build():
    d = {"namespace": "hud"}
    ctrl = []

    # 12 unified fixed-size corner minimap panels (one per corner x size; shape & border switch via subtitle tokens)
    for c, (anchor, ox, oy, code) in CORNERS.items():
        for sz_code, (size_px, scale) in SIZES.items():
            pref = f"qolmap{code}{sz_code}"
            name = f"qol_map_{c}_{sz_code}"
            d[name] = {
                "type": "panel",
                "size": [size_px, size_px],
                "layer": 40,
                "anchor_from": anchor,
                "anchor_to": anchor,
                "offset": [ox, oy],
                "controls": unified_map_controls(pref, size_px, size_px, scale, GRID_DX, code, is_huge=False),
                "bindings": contains_binding("#hud_title_text_string", pref),
            }
            ctrl.append({f"{name}@hud.{name}": {}})

        # With the map off, hud.js only emits qolbarTR0, regardless of corner.
        for sz_code in ("0", "c", "m", "l"):
            if sz_code == "0" and code != "TR":
                continue
            for k, v in build_bar_panel(code, anchor, ox, oy, sz_code).items():
                d[k] = v
                ctrl.append({f"{k}@hud.{k}": {}})

    # Centered Huge Map (fixed 216x140, clipped 208x132, dedicated 3:2 frames, calibrated 2-copy E2 grid 0.224)
    d["qol_map_huge"] = {
        "type": "panel",
        "size": [216, 140],
        "layer": 40,
        "anchor_from": "top_middle",
        "anchor_to": "top_middle",
        "offset": [0, 28],
        "controls": unified_map_controls("qolmapHRh", 216, 140, 0.224, HUGE_DX, "HR", is_huge=True),
        "bindings": contains_binding("#hud_title_text_string", "qolmapHRh"),
    }
    ctrl.append({"qol_map_huge@hud.qol_map_huge": {}})

    # Centered single-line bar directly under Huge Map (y=170 clears the vanilla actionbar around y=179 on Android)
    d["qol_bar_hr_h"] = bar_label("qolbarHRh", "center", "top_middle", "top_middle", [0, 170])
    ctrl.append({"qol_bar_hr_h@hud.qol_bar_hr_h": {}})

    for rows in PLATE_ROWS:
        name = f"qol_bar_plate_{rows}"
        d[name] = bar_plate(rows)
        ctrl.append({f"{name}@hud.{name}": {}})

    # Idiot-meter face flashes (levels 1..10, 5 fade steps)
    for lv in range(1, 11):
        for k, a in enumerate(FX_ALPHA):
            tok = f"\u00a7{LEVEL_CODES[lv - 1]}\u00a7{STEP_CODES[k]}"
            name = f"qol_fx_{lv:02d}_{k}"
            d[name] = {
                "type": "image", "texture": f"textures/ui/qol_faces_{lv:02d}",
                "size": [PIC_W, PIC_H], "keep_ratio": True, "alpha": a, "layer": 60,
                "anchor_from": "center", "anchor_to": "center", "offset": [0, -24],
                "bindings": contains_binding("#hud_subtitle_text_string", tok),
            }
            ctrl.append({f"{name}@hud.{name}": {}})

    # Event banners (kinds 0..13, 5 fade steps)
    for kind, (bname, kcode, bw, bh, *steps) in enumerate(BANNERS):
        for k, a in enumerate(FX_ALPHA):
            tok = f"\u00a7{kcode}\u00a7{(steps[0] if steps else STEP_CODES)[k]}"
            name = f"qol_banner_{kind}_{k}"
            d[name] = {
                "type": "image", "texture": f"textures/ui/qol_banner_{bname}",
                "size": [bw, bh], "keep_ratio": True, "alpha": a, "layer": 62,
                "anchor_from": "top_middle", "anchor_to": "top_middle", "offset": [0, 28],
                "bindings": contains_binding("#hud_subtitle_text_string", tok),
            }
            ctrl.append({f"{name}@hud.{name}": {}})

    # Flashbang (5 fade steps)
    for k, a in enumerate(FLASH_ALPHA):
        tok = f"\u00a7u\u00a7{STEP_CODES[k]}"
        name = f"qol_flash_{k}"
        d[name] = {
            "type": "image", "texture": "textures/ui/qol_flash",
            "size": ["100%", "100%"], "keep_ratio": False, "alpha": a, "layer": 63,
            "anchor_from": "center", "anchor_to": "center",
            "bindings": contains_binding("#hud_subtitle_text_string", tok),
        }
        ctrl.append({f"{name}@hud.{name}": {}})

    # Baal overlay (5 fade steps)
    for k, a in enumerate(BAAL_ALPHA):
        tok = f"\u00a7v\u00a7{STEP_CODES[k]}"
        name = f"qol_baal_{k}"
        d[name] = {
            "type": "image", "texture": "textures/ui/qol_baal",
            "size": ["100%", "100%"], "keep_ratio": True, "alpha": a, "layer": 61,
            "anchor_from": "center", "anchor_to": "center",
            "bindings": contains_binding("#hud_subtitle_text_string", tok),
        }
        ctrl.append({f"{name}@hud.{name}": {}})

    # Idle hands and the face after a fall (T48, scripts/overlays.js, tools/overlay). As wide as the screen and standing on its lower edge: on a long phone the top is cut, never the sleeves
    film = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools", "overlay", "frames.json")))["clips"]; hands = []; pct = lambda v: f"{round(v * 100, 3):g}%"
    for name, c in film.items():
        x, y, w, h = c["box"]
        for uv in c["at"]:
            i = len(hands); hands.append({f"hand_{i:03d}": {"type": "image", "texture": f"textures/ui/qol_idle_{name}", "uv": uv, "uv_size": c["size"], "bilinear": True, "size": [pct(w), pct(h)], "anchor_from": "top_left", "anchor_to": "top_left", "offset": [pct(x), pct(y)],
                "bindings": contains_binding("#hud_subtitle_text_string", f"\u00a7k\u00a7{ARROW_CODES[i >> 4]}\u00a7r\u00a7o\u00a7{ARROW_CODES[i & 15]}")}})
    d["qol_idle_hands"] = {"type": "panel", "size": ["100%", "56.25%x"], "anchor_from": "bottom_middle", "anchor_to": "bottom_middle", "layer": 1, "controls": hands}
    ctrl.append({"qol_idle_hands@hud.qol_idle_hands": {}})
    for k, a in enumerate((1.0, 0.75, 0.5, 0.25)):
        d[f"qol_saved_{k}"] = {"type": "panel", "size": ["100%", "100%"], "layer": 64, "bindings": contains_binding("#hud_subtitle_text_string", f"\u00a7k\u00a7k\u00a7{'abcd'[k]}"), "controls": [
            {"dark": {"type": "image", "texture": "textures/ui/qol_flash", "color": [0, 0, 0], "size": ["100%", "100%"], "alpha": a, "layer": 0}}, {"face": {"type": "image", "texture": "textures/ui/qol_saved", "size": ["100%", "100%"], "keep_ratio": True, "bilinear": True, "alpha": a, "layer": 1}}]}
        ctrl.append({f"qol_saved_{k}@hud.qol_saved_{k}": {}})

    # Poop on the screen (scripts/stink.js): ten small splashes at the rim, never in the middle nor over a button's sign; which of them, the script draws by lot
    for k, (anchor, x, y, w) in enumerate(SPLATS):
        name = f"qol_splat_{k}"
        d[name] = {"type": "image", "texture": f"textures/ui/qol_splat_{k % 4}", "size": [w, w], "alpha": 0.85, "layer": 2, "anchor_from": anchor, "anchor_to": "center", "offset": [x, y], "bindings": contains_binding("#hud_subtitle_text_string", f"\u00a7n\u00a7{k}")}
        ctrl.append({f"{name}@hud.{name}": {}})

    # The gloom on the screen (scripts/gloom.js): the edge goes black, four steps, the middle stays clear. The letters f to i are free behind n: a banner uses a to e
    for k in range(4):
        d[f"qol_gloom_{k}"] = {"type": "image", "texture": f"textures/ui/qol_gloom_{k + 1}", "size": ["100%", "100%"], "bilinear": True, "layer": 1, "bindings": contains_binding("#hud_subtitle_text_string", f"\u00a7n\u00a7{'fghi'[k]}")}
        ctrl.append({f"qol_gloom_{k}@hud.qol_gloom_{k}": {}})

    add_signs(d, ctrl)
    d["qol_compass"] = compass_frames()
    add_buttons(d, ctrl)

    # Huge Map close button: at the right of the frame, in line with the options at its left
    d["qol_fullmap_close_btn"] = {
        **slot_button(FULL_BTN, [FULL_X, FULL_Y]),
        "controls": [
            close_state("def", "qol_dock_btn", [1, 1, 1]),
            close_state("hvr", "qol_dock_btn", [1, 0.85, 0.3]),
            close_state("prs", "qol_tab_active", [1, 0.4, 0.4]),
        ],
        "bindings": visible_when(has(TITLE, "qolmapHRh"), f"(({SUB} - '{ME_KEYS[1][1]}') = {SUB})"),
    }
    ctrl.append({"qol_fullmap_close_btn@hud.qol_fullmap_close_btn": {}})

    # Jade-style top-center entity inspector pill. The engine hands actionbar text over only as the $actionbar_text
    # variable of controls spawned by hud_actionbar_text_factory (there is no #actionbar_text binding), so a second
    # host of that factory spawns the pill, and vanilla's fade (destroy_at_end) removes it: nothing can stay on screen.
    # Size and text fade come from the vanilla control; the host is full-screen, like vanilla's own
    # root_panel/hud_actionbar_text_area, so top_middle is the top of the screen.
    # Vanilla's own background fade starts from the player's text background opacity, which would wash out the rim.
    d["qol_jade_bg_fade"] = {
        "anim_type": "alpha",
        "easing": "in_expo",
        "duration": 3,
        "from": 1.0,
        "to": 0,
        "destroy_at_end": "hud_actionbar_text",
        "end_event": "hud_actionbar_text_complete",
    }
    d["qol_jade_pill@hud.hud_actionbar_text"] = {
        "texture": "textures/ui/qol_pill_bg",
        "alpha": "@hud.qol_jade_bg_fade",
        "layer": 47,
        "anchor_from": "top_middle",
        "anchor_to": "top_middle",
        "offset": [0, JADE_Y],
        "$atext": "$actionbar_text",
        "visible": IS_JADE,
        "controls": [
            {
                "pill_text": {
                    "type": "label",
                    "anchor_from": "center",
                    "anchor_to": "center",
                    "color": [1, 1, 1],
                    "layer": 1,
                    "text": "$actionbar_text",
                    "shadow": True,
                    "localize": False,
                    "font_scale_factor": 0.72,
                    "alpha": "@hud.anim_actionbar_text_alpha_out",
                }
            }
        ],
    }
    d["qol_jade_area"] = {
        "type": "panel",
        "size": ["100%", "100%"],
        "factory": {
            "name": "hud_actionbar_text_factory",
            "control_ids": {"hud_actionbar_text": "hud_actionbar_text@hud.qol_jade_pill"},
        },
        "bindings": not_contains_binding("#hud_title_text_string", "qolmapHRh"),
    }
    ctrl.append({"qol_jade_area@hud.qol_jade_area": {}})

    # Hide vanilla title/subtitle while carrying qolmap payload
    d["hud_title_text"] = {
        "bindings": [
            {"binding_name": "#hud_title_text_string"},
            {
                "binding_type": "view",
                "source_property_name": "((#hud_title_text_string - 'qolmap') = #hud_title_text_string)",
                "target_property_name": "#visible",
            },
        ]
    }
    # The vanilla bottom actionbar shows everything except Jade lines and the invisible Jade clear marker. Seen on a phone (2.107.1): with the
    # format inside the 'not' of a longer condition both plates showed, though the same format works alone in the pill. A variable that holds the
    # format may be put in only when it is asked for, and then it is the same condition again. So: no format and no 'not', but the question
    # every other control here is shown by on a phone, "is the text the same without these signs?".
    d["hud_actionbar_text"] = {
        "$atext": "$actionbar_text",
        "visible": f"(($atext - '{JADE_HEAD}') = $atext)",
    }
    d["root_panel"] = {"modifications": [{"array_name": "controls", "operation": "insert_front", "value": ctrl}]}
    return d


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "QoL_RP", "ui", "hud_screen.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(build(), f, indent=2)
    print("wrote", out)
