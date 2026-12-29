#!/usr/bin/env python3
"""Regenerates ../QoL_RP/ui/hud_screen.json with flattened additive layer ordering
(map 40 -> bg 41 -> clip 42 -> grid 43 -> bezel 48 -> compass 52 -> arrow 56),
strictly fixed pixel sizes (zero 100%c / 100%sm / stack_panel / toggle),
2-copy seam-closed true-color E2 minimap grids, and 4-copy fake-bold bars (for █ Idiot Meter).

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
    ("tower_of_babel", "w", 256, 85),
]
PIC_W, PIC_H = 176, 132

GRID_DX = 0.26
HUGE_DX = 0.28
BAR_O = 0.45
BAR_SCALE = 0.42

# Android safe corner anchors & offsets (clears hearts, hunger, Night Vision icon, hotbar, touch buttons)
CORNERS = {
    "tl": ("top_left", 4, 18, "TL"),
    "tr": ("top_right", -22, 16, "TR"),
    "bl": ("bottom_left", 4, -36, "BL"),
    "br": ("bottom_right", -116, -36, "BR"),
}

# Provisional 10x16 scales: the older 16x16 Android capture cannot establish
# the new advance. Keep both seam copies and all corner variants in sync.
SIZES = {
    "c": (82, 0.23),
    "m": (98, 0.225),
    "l": (114, 0.22),
}

VARIANTS = [
    (code + suffix, code, size, scale, shape)
    for suffix, shape in (("o", "circ"), ("q", "sq"))
    for code, (size, scale) in SIZES.items()
]

# 16 directional arrow tokens using prefix 'a' (never collides with 0-9, f-w, u, v)
ARROW_CODES = "0123456789abcdef"


def contains_binding(binding_name: str, token: str):
    return [
        {"binding_name": binding_name},
        {
            "binding_type": "view",
            "source_property_name": f"(not (({binding_name} - '{token}') = {binding_name}))",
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
                "size": [15, 15],
                "keep_ratio": True,
                "layer": 16,  # eff 40 + 16 = 56
                "anchor_from": "center",
                "anchor_to": "center",
                "bindings": contains_binding("#hud_subtitle_text_string", tok),
            }
        })
    return ctrls


def compass_labels():
    # layer 12 -> eff 40 + 12 = 52
    return [
        {
            "compass_n": {
                "type": "label", "text": "N", "color": [1.0, 0.28, 0.28],
                "shadow": True, "font_scale_factor": 0.62, "layer": 12,
                "anchor_from": "top_middle", "anchor_to": "top_middle", "offset": [0, -1],
            }
        },
        {
            "compass_s": {
                "type": "label", "text": "S", "color": [1.0, 1.0, 1.0],
                "shadow": True, "font_scale_factor": 0.62, "layer": 12,
                "anchor_from": "bottom_middle", "anchor_to": "bottom_middle", "offset": [0, 1],
            }
        },
        {
            "compass_w": {
                "type": "label", "text": "W", "color": [1.0, 1.0, 1.0],
                "shadow": True, "font_scale_factor": 0.62, "layer": 12,
                "anchor_from": "left_middle", "anchor_to": "left_middle", "offset": [-1, 0],
            }
        },
        {
            "compass_e": {
                "type": "label", "text": "E", "color": [1.0, 1.0, 1.0],
                "shadow": True, "font_scale_factor": 0.62, "layer": 12,
                "anchor_from": "right_middle", "anchor_to": "right_middle", "offset": [1, 0],
            }
        },
    ]


def map_grid_labels(strip_prefix: str, scale: float, dx: float):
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
                "offset": [round(ox, 3), 0.0],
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


def flat_map_controls(prefix: str, w: int, h: int, scale: float, shape: str, dx: float):
    if shape == "huge":
        bg_tex = "textures/ui/qol_map_bg_huge"
        fr_tex = "textures/ui/qol_map_frame_huge"
    elif shape == "circ":
        bg_tex = "textures/ui/qol_map_bg_circ"
        fr_tex = "textures/ui/qol_map_frame_circ"
    else:
        bg_tex = "textures/ui/qol_map_bg_sq"
        fr_tex = "textures/ui/qol_map_frame_sq"
    inner_w = max(8, w - 8)
    inner_h = max(8, h - 8)
    ctrls = [
        {
            "map_bg": {
                "type": "image",
                "texture": bg_tex,
                "size": [w, h],
                "layer": 1,  # eff 41
                "anchor_from": "center",
                "anchor_to": "center",
            }
        },
        {
            "map_clip": {
                "type": "panel",
                "size": [inner_w, inner_h],
                "clips_children": True,
                "layer": 2,  # eff 42
                "anchor_from": "center",
                "anchor_to": "center",
                "controls": map_grid_labels(prefix, scale, dx),
            }
        },
        {
            "map_bezel": {
                "type": "image",
                "texture": fr_tex,
                "size": [w, h],
                "layer": 8,  # eff 48
                "anchor_from": "center",
                "anchor_to": "center",
            }
        },
    ]
    ctrls.extend(compass_labels())
    ctrls.extend(arrow_controls())
    return ctrls


def build_bar_panel(code: str, anchor: str, ox: int, oy: int, sz_code: str):
    prefix = f"qolbar{code}{sz_code}"
    is_top = "top" in anchor
    is_left = "left" in anchor
    if sz_code == "0":
        af = anchor
        at = anchor
        bx, by = ox, oy
    else:
        size_px = SIZES[sz_code][0]
        af = anchor
        at = "top_middle" if is_top else "bottom_middle"
        bx = ox + size_px / 2 if is_left else ox - size_px / 2
        by = oy + size_px + 3 if is_top else oy - size_px - 3

    shifts = [("", 0.0, 0.0), ("_x", BAR_O, 0.0), ("_y", 0.0, BAR_O), ("_xy", BAR_O, BAR_O)]
    items = []
    for vsuf, dx, dy in shifts:
        items.append({
            f"qol_bar_{code.lower()}_{sz_code}{vsuf}": {
                "type": "label",
                "text": "#text",
                "color": [1, 1, 1],
                "shadow": False,
                "text_alignment": "center",
                "font_scale_factor": BAR_SCALE,
                "line_padding": -1,
                "alpha": 1.0,
                "layer": 46,
                "anchor_from": af,
                "anchor_to": at,
                "offset": [round(bx + dx, 3), round(by + dy, 3)],
                "bindings": [
                    {"binding_name": "#hud_subtitle_text_string"},
                    {
                        "binding_type": "view",
                        "source_property_name": f"(#hud_subtitle_text_string - '{prefix}')",
                        "target_property_name": "#text",
                    },
                    {
                        "binding_type": "view",
                        "source_property_name": f"(not ((#hud_subtitle_text_string - '{prefix}') = #hud_subtitle_text_string))",
                        "target_property_name": "#visible",
                    },
                ],
            }
        })
    return items


def build():
    d = {"namespace": "hud"}
    ctrl = []

    # Flattened fixed-size corner minimap panels (no toggle button, no map_body wrapper)
    for c, (anchor, ox, oy, code) in CORNERS.items():
        for suf, _sz_code, size_px, scale, shape in VARIANTS:
            pref = f"qolmap{code}{suf}"
            name = f"qol_map_{c}_{suf}"
            d[name] = {
                "type": "panel",
                "size": [size_px, size_px],
                "layer": 40,
                "anchor_from": anchor,
                "anchor_to": anchor,
                "offset": [ox, oy],
                "controls": flat_map_controls(pref, size_px, size_px, scale, shape, GRID_DX),
                "bindings": contains_binding("#hud_title_text_string", pref),
            }
            ctrl.append({f"{name}@hud.{name}": {}})

        for sz_code in ("0", "c", "m", "l"):
            for entry in build_bar_panel(code, anchor, ox, oy, sz_code):
                k, v = next(iter(entry.items()))
                d[k] = v
                ctrl.append({f"{k}@hud.{k}": {}})

    # Centered Huge Map (fixed 216x140, clipped 208x132, dedicated 3:2 frame, 2-copy E2 grid 0.28)
    d["qol_map_huge"] = {
        "type": "panel",
        "size": [216, 140],
        "layer": 40,
        "anchor_from": "top_middle",
        "anchor_to": "top_middle",
        "offset": [0, 18],
        "controls": flat_map_controls("qolmapHRh", 216, 140, 0.28, "huge", HUGE_DX),
        "bindings": contains_binding("#hud_title_text_string", "qolmapHRh"),
    }
    ctrl.append({"qol_map_huge@hud.qol_map_huge": {}})

    # Centered 4-copy bar directly under Huge Map (prefix: qolbarHRh)
    for vsuf, dx, dy in (("", 0.0, 0.0), ("_x", BAR_O, 0.0), ("_y", 0.0, BAR_O), ("_xy", BAR_O, BAR_O)):
        bname = f"qol_bar_hr_h{vsuf}"
        d[bname] = {
            "type": "label",
            "text": "#text",
            "color": [1, 1, 1],
            "shadow": False,
            "text_alignment": "center",
            "font_scale_factor": BAR_SCALE,
            "line_padding": -1,
            "alpha": 1.0,
            "layer": 46,
            "anchor_from": "top_middle",
            "anchor_to": "top_middle",
            "offset": [round(dx, 3), round(162 + dy, 3)],
            "bindings": [
                {"binding_name": "#hud_subtitle_text_string"},
                {
                    "binding_type": "view",
                    "source_property_name": "(#hud_subtitle_text_string - 'qolbarHRh')",
                    "target_property_name": "#text",
                },
                {
                    "binding_type": "view",
                    "source_property_name": "(not ((#hud_subtitle_text_string - 'qolbarHRh') = #hud_subtitle_text_string))",
                    "target_property_name": "#visible",
                },
            ],
        }
        ctrl.append({f"{bname}@hud.{bname}": {}})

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

    # Event banners (kinds 0..11, 5 fade steps)
    for kind, (bname, kcode, bw, bh) in enumerate(BANNERS):
        for k, a in enumerate(FX_ALPHA):
            tok = f"\u00a7{kcode}\u00a7{STEP_CODES[k]}"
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
    d["root_panel"] = {"modifications": [{"array_name": "controls", "operation": "insert_front", "value": ctrl}]}
    return d


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "QoL_RP", "ui", "hud_screen.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(build(), f, indent=2)
    print("wrote", out)
