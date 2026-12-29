#!/usr/bin/env python3
"""Regenerates ../QoL_RP/ui/hud_screen.json (Xaero-style minimap, collapse toggle,
coords + context pill, directional arrows, idiot faces, event banners, flash, baal).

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

# Corners: code -> (anchor, offset x, offset y, prefix code)
CORNERS = {
    "tl": ("top_left", 4, 4, "TL"),
    "tr": ("top_right", -4, 4, "TR"),
    "bl": ("bottom_left", 4, -4, "BL"),
    "br": ("bottom_right", -4, -4, "BR"),
}

# Minimap variants: suffix -> (font_scale_factor, shape)
VARIANTS = [
    ("co", 0.42, "circ"),
    ("mo", 0.36, "circ"),
    ("lo", 0.32, "circ"),
    ("cq", 0.42, "sq"),
    ("mq", 0.36, "sq"),
    ("lq", 0.32, "sq"),
]

# 16 directional arrow tokens using first char 'a' (never collides with 0-9, f-w)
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
                "size": [14, 14],
                "keep_ratio": True,
                "layer": 45,
                "anchor_from": "center",
                "anchor_to": "center",
                "bindings": contains_binding("#hud_subtitle_text_string", tok),
            }
        })
    return ctrls


def compass_labels():
    return [
        {
            "compass_n": {
                "type": "label", "text": "N", "color": [1.0, 0.96, 0.75],
                "shadow": True, "font_scale_factor": 0.72, "layer": 44,
                "anchor_from": "top_middle", "anchor_to": "top_middle", "offset": [0, -2],
            }
        },
        {
            "compass_s": {
                "type": "label", "text": "S", "color": [1.0, 1.0, 1.0],
                "shadow": True, "font_scale_factor": 0.72, "layer": 44,
                "anchor_from": "bottom_middle", "anchor_to": "bottom_middle", "offset": [0, 2],
            }
        },
        {
            "compass_w": {
                "type": "label", "text": "W", "color": [1.0, 1.0, 1.0],
                "shadow": True, "font_scale_factor": 0.72, "layer": 44,
                "anchor_from": "left_middle", "anchor_to": "left_middle", "offset": [-2, 0],
            }
        },
        {
            "compass_e": {
                "type": "label", "text": "E", "color": [1.0, 1.0, 1.0],
                "shadow": True, "font_scale_factor": 0.72, "layer": 44,
                "anchor_from": "right_middle", "anchor_to": "right_middle", "offset": [2, 0],
            }
        },
    ]


def map_frame_panel(prefix: str, scale: float, shape: str, include_arrows: bool = True, include_compass: bool = True):
    bg_tex = "textures/ui/qol_map_bg_circ" if shape == "circ" else "textures/ui/qol_map_bg_sq"
    fr_tex = "textures/ui/qol_map_frame_circ" if shape == "circ" else "textures/ui/qol_map_frame_sq"
    ctrls = [
        {
            "map_bg": {
                "type": "image",
                "texture": bg_tex,
                "size": ["100%sm + 4px", "100%sm + 4px"],
                "layer": 39,
                "anchor_from": "center",
                "anchor_to": "center",
            }
        },
        {
            "map_grid": {
                "type": "label",
                "text": "#text",
                "color": [1, 1, 1],
                "shadow": False,
                "text_alignment": "center",
                "font_scale_factor": scale,
                "line_padding": 0,
                "alpha": 1.0,
                "layer": 40,
                "anchor_from": "center",
                "anchor_to": "center",
                "bindings": [
                    {"binding_name": "#hud_title_text_string"},
                    {
                        "binding_type": "view",
                        "source_property_name": f"(#hud_title_text_string - '{prefix}')",
                        "target_property_name": "#text",
                    },
                ],
            }
        },
        {
            "map_bezel": {
                "type": "image",
                "texture": fr_tex,
                "size": ["100%sm + 8px", "100%sm + 8px"],
                "layer": 42,
                "anchor_from": "center",
                "anchor_to": "center",
            }
        },
    ]
    if include_compass:
        ctrls.extend(compass_labels())
    if include_arrows:
        ctrls.extend(arrow_controls())
    return {
        "type": "panel",
        "size": ["100%c", "100%c"],
        "controls": ctrls,
        "bindings": contains_binding("#hud_title_text_string", prefix),
    }


def pill_bar_panel(code: str, align: str = "center"):
    prefix = f"qolbar{code}"
    return {
        "type": "panel",
        "size": ["100%c", "100%c"],
        "controls": [
            {
                "pill_bg": {
                    "type": "image",
                    "texture": "textures/ui/qol_map_pill_bg",
                    "size": ["100%sm + 8px", "100%sm + 4px"],
                    "layer": 40,
                    "anchor_from": "center",
                    "anchor_to": "center",
                }
            },
            {
                "pill_text": {
                    "type": "label",
                    "text": "#text",
                    "color": [1, 1, 1],
                    "shadow": True,
                    "text_alignment": align,
                    "font_scale_factor": 0.62,
                    "line_padding": 0,
                    "alpha": 1.0,
                    "layer": 41,
                    "anchor_from": "center",
                    "anchor_to": "center",
                    "bindings": [
                        {"binding_name": "#hud_subtitle_text_string"},
                        {
                            "binding_type": "view",
                            "source_property_name": f"(#hud_subtitle_text_string - '{prefix}')",
                            "target_property_name": "#text",
                        },
                    ],
                }
            },
        ],
        "bindings": contains_binding("#hud_subtitle_text_string", prefix),
    }


def corner_toggle_control(c: str, anchor: str, code: str):
    is_left = "left" in anchor
    toggle_name = f"qol_map_toggle_{c}"
    return {
        "type": "toggle",
        "size": [16, 16],
        "layer": 50,
        "focus_enabled": False,
        "anchor_from": "top_left" if not is_left else "top_right",
        "anchor_to": "top_left" if not is_left else "top_right",
        "offset": [0, 0],
        "$toggle_name": toggle_name,
        "$toggle_state_binding_name": f"#{toggle_name}_state",
        "$toggle_default_state": False,
        "default_control": "open_icon",
        "checked_control": "closed_icon",
        "hover_control": "open_icon",
        "checked_hover_control": "closed_icon",
        "controls": [
            {
                "open_icon": {
                    "type": "image",
                    "texture": "textures/ui/qol_map_btn_open",
                    "size": [16, 16],
                    "layer": 50,
                }
            },
            {
                "closed_icon": {
                    "type": "image",
                    "texture": "textures/ui/qol_map_btn_closed",
                    "size": [16, 16],
                    "layer": 50,
                }
            },
        ],
        "bindings": contains_binding("#hud_title_text_string", f"qolmap{code}"),
    }


def build():
    d = {"namespace": "hud"}
    ctrl = []

    # Per-corner Xaero-style minimap containers with touch collapse toggle + coords/context pill
    for c, (anchor, ox, oy, code) in CORNERS.items():
        toggle_ctrl_name = f"qol_map_toggle_{c}"
        d[toggle_ctrl_name] = corner_toggle_control(c, anchor, code)

        stack_children = []
        for suf, scale, shape in VARIANTS:
            pref = f"qolmap{code}{suf}"
            name = f"qol_map_{c}_{suf}"
            d[name] = map_frame_panel(pref, scale, shape, include_arrows=True, include_compass=True)
            stack_children.append({f"{name}@hud.{name}": {}})

        # Standalone bar inside stack (visible when map expanded OR when map is hidden if bar prefix present)
        bar_name = f"qol_bar_{c}"
        d[bar_name] = pill_bar_panel(code, "center")
        stack_children.append({
            f"{bar_name}_spacer": {
                "type": "panel",
                "size": [1, 3],
                "bindings": contains_binding("#hud_subtitle_text_string", f"qolbar{code}"),
            }
        })
        stack_children.append({f"{bar_name}@hud.{bar_name}": {}})

        stack_name = f"qol_map_stack_{c}"
        d[stack_name] = {
            "type": "stack_panel",
            "orientation": "vertical",
            "size": ["100%c", "100%c"],
            "controls": stack_children,
            "bindings": [
                {
                    "binding_type": "view",
                    "source_control_name": toggle_ctrl_name,
                    "source_property_name": "(not #toggle_state)",
                    "target_property_name": "#visible",
                }
            ],
        }

        container_name = f"qol_map_container_{c}"
        d[container_name] = {
            "type": "panel",
            "size": ["100%c", "100%c"],
            "anchor_from": anchor,
            "anchor_to": anchor,
            "offset": [ox, oy],
            "controls": [
                {f"{stack_name}@hud.{stack_name}": {}},
                {f"{toggle_ctrl_name}@hud.{toggle_ctrl_name}": {}},
            ],
        }
        ctrl.append({f"{container_name}@hud.{container_name}": {}})

    # Centered Huge Map (top_middle, thin square bezel, no compass arrows clutter)
    d["qol_map_huge"] = {
        **map_frame_panel("qolmapHRh", 0.30, "sq", include_arrows=True, include_compass=True),
        "anchor_from": "top_middle",
        "anchor_to": "top_middle",
        "offset": [0, 4],
    }
    ctrl.append({"qol_map_huge@hud.qol_map_huge": {}})

    # Standalone Top-Right bar fallback when map is toggled OFF (for idiot meter / event timer)
    d["qol_bar_tr_solo"] = {
        **pill_bar_panel("TR", "center"),
        "anchor_from": "top_right",
        "anchor_to": "top_right",
        "offset": [-4, 4],
        "bindings": [
            {"binding_name": "#hud_title_text_string"},
            {"binding_name": "#hud_subtitle_text_string"},
            {
                "binding_type": "view",
                "source_property_name": "(((#hud_title_text_string - 'qolmapTR') = #hud_title_text_string) and (not ((#hud_subtitle_text_string - 'qolbarTR') = #hud_subtitle_text_string)))",
                "target_property_name": "#visible",
            },
        ],
    }
    ctrl.append({"qol_bar_tr_solo@hud.qol_bar_tr_solo": {}})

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
