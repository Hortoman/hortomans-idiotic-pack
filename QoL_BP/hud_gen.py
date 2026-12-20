#!/usr/bin/env python3
"""Regenerates ../QoL_RP/ui/hud_screen.json (the map labels). Edit SIZES below, run, rebuild the pack.

Each map is drawn as 4 copies of one label, shifted by `o` GUI px (right / down / both): that fakes a bold font so the
gaps between the full-block glyphs close up. A SMALLER `o` leaves a thin grid between the cells, a bigger one hides it.
One entry per size letter: (letter, font_scale_factor, offset o). Since 1.9.9 there is ONE size, "b" (the minimap and the Huge map
differ only in cell count), so labels exist for 4 corners x 1 size x 4 shifts = 16.
"""
import json, os

# Idiot-meter flash (1.9.8): the image textures/ui/qol_idiot.png is shown while the SUBTITLE text is "qolfx<k>" (k = 0..9),
# one image per step, each a little more transparent: hud.js steps k up to fade it out. Subtitles are hidden together with
# the title (hud_title_text below), so the text never shows.
# Idiot-meter bar (1.9.12): the bar text travels in the SUBTITLE as "qolbar<corner>" + text (+ "qolfx<k>" while the face flashes).
# Its labels use the map's scale and corner, so a bar built with one blank line per map line lands right under the map, but
# their fake-bold offset is BAR_O (0.5, the old gap-closing value) instead of the map's 0.32, so the bar is solid.
BAR_O = 0.5
FX_ALPHA = [1.0, 0.8, 0.6, 0.4, 0.2]  # 5 steps of 16 ticks (1.9.19)
# 1.0.3: one PICTURE per level (make_faces.py draws the faces like die pips into textures/ui/qol_faces_<LL>.png). The subtitle ends
# with a zero-width token made of two colour codes: "§<level-1>§<step a-e>" (e.g. level 3, step 0 = "§2§a"); the picture for that
# level and step is visible while its token is in the subtitle. Colour codes draw nothing, so the bar text needs no stripping.
# (1.9.19-1.0.2 used one image per face slot with "and" / "or" rules; they never showed in game.)
LEVEL_CODES = "0123456789"
STEP_CODES = "abcde"
BAAL_ALPHA = [1.0, 0.7, 0.5, 0.35, 0.22]
FLASH_ALPHA = [1.0, 1.0, 0.75, 0.45, 0.2]
# (texture name, colour code of the kind, displayed width, height): the banners keep their own aspect ratio
BANNERS = [("chicken_jockey", "f", 256, 64), ("fuck_you_day", "g", 256, 125), ("double_monster_day", "h", 256, 124), ("dimensional_shift", "i", 256, 109), ("sabbath", "j", 256, 94),
    # 2.1.24 faith banners (the user's art): kind 5-8, colour codes m n p q (free: f-j banners, 0-9 faces, u flash, a-e steps)
    ("science_day", "m", 256, 101), ("holy_sunday", "n", 256, 101), ("jumuah", "p", 256, 95), ("black_sabbath", "q", 320, 54),
    # 2.2.10 random events: kind 9 chocolate rain (code s), kind 10 Baal (code t); the Baal overlay uses code v (below)
    ("chocolate_rain", "s", 256, 85), ("baal", "t", 256, 85),
    # 2.3.1: kind 11 Tower of Babel (code w), shown after the faint at the gate
    ("tower_of_babel", "w", 256, 85)]
PIC_W, PIC_H = 176, 132
SIZES = [("b", 0.40, 0.32)]
# Top corners sit 1 px from the top edge (3 before 1.9.12: the map has no header line any more and starts at the edge).
CORNERS = {"tl": ("top_left", 3, 1, "TL"), "tr": ("top_right", -3, 1, "TR"), "bl": ("bottom_left", 3, -3, "BL"), "br": ("bottom_right", -3, -3, "BR")}


def build(sizes=SIZES):
    d = {"namespace": "hud"}
    ctrl = []
    for s, scale, o in sizes:
        d[f"qol_map_base_{s}"] = {"type": "label", "text": "#text", "color": [1, 1, 1], "shadow": False, "text_alignment": "center",
            "font_scale_factor": scale, "line_padding": -1, "alpha": 1.0, "layer": 40, "controls": [],
            "bindings": [{"binding_name": "#hud_title_text_string"},
                {"binding_type": "view", "source_property_name": "(#hud_title_text_string - $qol_prefix)", "target_property_name": "#text"},
                {"binding_type": "view", "source_property_name": "(not ((#hud_title_text_string - $qol_prefix) = #hud_title_text_string))", "target_property_name": "#visible"}]}
    for c, (anchor, x, z, code) in CORNERS.items():
        for s, scale, o in sizes:
            for v, (dx, dz) in {"": (0, 0), "_x": (o, 0), "_y": (0, o), "_xy": (o, o)}.items():
                name = f"qol_map_{c}_{s}{v}"
                d[f"{name}@hud.qol_map_base_{s}"] = {"$qol_prefix": f"qolmap{code}{s}", "anchor_from": anchor, "anchor_to": anchor, "offset": [round(x + dx, 3), round(z + dz, 3)]}
                ctrl.append({f"{name}@hud.{name}": {}})
    strip = "#hud_subtitle_text_string - $qol_bar_prefix"
    expr = f"({strip})"
    scale = SIZES[0][1]
    d["qol_bar_base"] = {"type": "label", "text": "#text", "color": [1, 1, 1], "shadow": False, "text_alignment": "center",
        "font_scale_factor": scale, "line_padding": -1, "alpha": 1.0, "layer": 41, "controls": [],
        "bindings": [{"binding_name": "#hud_subtitle_text_string"},
            {"binding_type": "view", "source_property_name": expr, "target_property_name": "#text"},
            {"binding_type": "view", "source_property_name": f"(not (({strip}) = #hud_subtitle_text_string))", "target_property_name": "#visible"}]}
    for c, (anchor, x, z, code) in CORNERS.items():
        for v, (dx, dz) in {"": (0, 0), "_x": (BAR_O, 0), "_y": (0, BAR_O), "_xy": (BAR_O, BAR_O)}.items():
            name = f"qol_bar_{c}{v}"
            d[f"{name}@hud.qol_bar_base"] = {"$qol_bar_prefix": f"qolbar{code}", "anchor_from": anchor, "anchor_to": anchor, "offset": [round(x + dx, 3), round(z + dz, 3)]}
            ctrl.append({f"{name}@hud.{name}": {}})
    for lv in range(1, 11):
        for k, a in enumerate(FX_ALPHA):
            tok = f"\u00a7{LEVEL_CODES[lv - 1]}\u00a7{STEP_CODES[k]}"
            name = f"qol_fx_{lv:02d}_{k}"
            d[name] = {"type": "image", "texture": f"textures/ui/qol_faces_{lv:02d}", "size": [PIC_W, PIC_H], "keep_ratio": True, "alpha": a, "layer": 60,
                "anchor_from": "center", "anchor_to": "center", "offset": [0, -24],
                "bindings": [{"binding_name": "#hud_subtitle_text_string"},
                    {"binding_type": "view", "source_property_name": f"(not ((#hud_subtitle_text_string - '{tok}') = #hud_subtitle_text_string))", "target_property_name": "#visible"}]}
            ctrl.append({f"{name}@hud.{name}": {}})
    # Event banners (2.0.0; 2.1.5: one picture per KIND). Token "\u00a7<kind code>\u00a7<step a-e>" at the end of the subtitle (zero-width colour codes like the
    # faces; hud.js sends them from events.js eventBanner / eventBannerKind). Kind 0 = chicken jockey (kept), 1-4 = the daily events (banners_src/).
    for kind, (bname, kcode, bw, bh) in enumerate(BANNERS):
        for k, a in enumerate(FX_ALPHA):
            tok = f"\u00a7{kcode}\u00a7{STEP_CODES[k]}"
            name = f"qol_banner_{kind}_{k}"
            d[name] = {"type": "image", "texture": f"textures/ui/qol_banner_{bname}", "size": [bw, bh], "keep_ratio": True, "alpha": a, "layer": 62,
                "anchor_from": "top_middle", "anchor_to": "top_middle", "offset": [0, 28],
                "bindings": [{"binding_name": "#hud_subtitle_text_string"},
                    {"binding_type": "view", "source_property_name": f"(not ((#hud_subtitle_text_string - '{tok}') = #hud_subtitle_text_string))", "target_property_name": "#visible"}]}
            ctrl.append({f"{name}@hud.{name}": {}})
    # Flashbang (2.1.5, schizophrenia.js): a full-screen white picture, token "\u00a7u\u00a7<step a-e>", 5 steps of 4 ticks that fade out.
    for k, a in enumerate(FLASH_ALPHA):
        tok = f"\u00a7u\u00a7{STEP_CODES[k]}"
        name = f"qol_flash_{k}"
        d[name] = {"type": "image", "texture": "textures/ui/qol_flash", "size": ["100%", "100%"], "keep_ratio": False, "alpha": a, "layer": 63,
            "anchor_from": "center", "anchor_to": "center",
            "bindings": [{"binding_name": "#hud_subtitle_text_string"},
                {"binding_type": "view", "source_property_name": f"(not ((#hud_subtitle_text_string - '{tok}') = #hud_subtitle_text_string))", "target_property_name": "#visible"}]}
        ctrl.append({f"{name}@hud.{name}": {}})
    # Baal overlay (2.2.10): token "\u00a7v\u00a7<step a-e>": the picture flashes at full strength, fades to a low steady alpha (step e stays while the curse lasts).
    for k, a in enumerate(BAAL_ALPHA):
        tok = f"\u00a7v\u00a7{STEP_CODES[k]}"
        name = f"qol_baal_{k}"
        d[name] = {"type": "image", "texture": "textures/ui/qol_baal", "size": ["100%", "100%"], "keep_ratio": True, "alpha": a, "layer": 61,
            "anchor_from": "center", "anchor_to": "center",
            "bindings": [{"binding_name": "#hud_subtitle_text_string"},
                {"binding_type": "view", "source_property_name": f"(not ((#hud_subtitle_text_string - '{tok}') = #hud_subtitle_text_string))", "target_property_name": "#visible"}]}
        ctrl.append({f"{name}@hud.{name}": {}})
    d["hud_title_text"] = {"bindings": [{"binding_name": "#hud_title_text_string"},
        {"binding_type": "view", "source_property_name": "((#hud_title_text_string - 'qolmap') = #hud_title_text_string)", "target_property_name": "#visible"}]}
    d["root_panel"] = {"modifications": [{"array_name": "controls", "operation": "insert_front", "value": ctrl}]}
    return d


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "QoL_RP", "ui", "hud_screen.json")
    json.dump(build(), open(out, "w"), indent=2)
    print("wrote", out)
