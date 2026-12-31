#!/usr/bin/env python3
"""The quick wheel's drawing: writes its nodes into QoL_RP/ui/server_form.json and its pictures into QoL_RP/textures/ui.
usage: uv run --with pillow python QoL_BP/make_wheel.py

One set of numbers (HUD units, from the middle of the dialog) gives the places, the touch areas and the pictures:
six keys round (0=N 1=NE 2=SE 3=S 4=SW 5=NW), a grid of four (6 7 / 8 9) and the hub in the very middle ("h": Back, or Close in the first wheel).
The four grid keys are cut round at the corner that meets the hub, so their pictures are drawn at their real size."""
import json, os
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
UI = os.path.join(HERE, "..", "QoL_RP", "textures", "ui")
FORM = os.path.join(HERE, "..", "QoL_RP", "ui", "server_form.json")

GAP, CY = 10, 16                       # air between keys; height of the wheel's middle under the dialog's
GRID, SIDE, POLE = (64, 48), (88, 48), (138, 34)
HUB, RING_OF_AIR = 32, 4               # the hub's diameter and the air round it
W = POLE[0] + 2 * (GAP + SIDE[0])
HEAD = (W, 24)
H = HEAD[1] + 8 + POLE[1] + GAP + 2 * GRID[1] + GAP + GAP + POLE[1]
gx, gy, sx, py = (GRID[0] + GAP) / 2, (GRID[1] + GAP) / 2, POLE[0] / 2 + GAP + SIDE[0] / 2, GRID[1] + GAP / 2 + GAP + POLE[1] / 2
PLACES = {
    "0": (POLE, 0, -py), "1": (SIDE, sx, -gy), "2": (SIDE, sx, gy), "3": (POLE, 0, py), "4": (SIDE, -sx, gy), "5": (SIDE, -sx, -gy),
    "6": (GRID, -gx, -gy), "7": (GRID, gx, -gy), "8": (GRID, -gx, gy), "9": (GRID, gx, gy), "h": ((HUB, HUB), 0, 0),
}
HEAD_Y = -H / 2 + HEAD[1] / 2
DISC = 190
num = lambda v: int(v) if v == int(v) else v
T = "textures/ui/"


# ---- pictures
SLATE = dict(rim=(74, 94, 120), hi=(126, 152, 184), top=(31, 41, 58), low=(26, 34, 49), foot=(11, 15, 23))
BRASS = dict(rim=(138, 107, 58), hi=(208, 170, 100), top=(53, 43, 31), low=(45, 36, 26), foot=(19, 15, 10))
GREEN = dict(rim=(74, 200, 118), hi=(158, 244, 188), top=(27, 71, 50), low=(22, 60, 43), foot=(9, 27, 20))


def key(w, h, c, alpha=242):
    """a key with cut corners: rim, a line of light on top, two close tones and a dark foot"""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(2, 0), (w - 3, 0), (w - 1, 2), (w - 1, h - 3), (w - 3, h - 1), (2, h - 1), (0, h - 3), (0, 2)], fill=(*c["rim"], 255))
    d.rectangle([1, 2, w - 2, h - 3], fill=(*c["low"], alpha)); d.rectangle([2, 1, w - 3, h - 2], fill=(*c["low"], alpha))
    d.rectangle([1, 2, w - 2, h // 2 - 1], fill=(*c["top"], alpha))
    d.line([(2, 1), (w - 3, 1)], fill=(*c["hi"], 255))
    d.rectangle([1, h - 4, w - 2, h - 3], fill=(*c["foot"], 255)); d.line([(2, h - 2), (w - 3, h - 2)], fill=(*c["foot"], 255))
    return im


def bitten(im, slot, rim):
    """cut the corner that meets the hub, and carry the rim along the cut"""
    (w, h), x0, y0 = PLACES[slot]; r = HUB / 2 + RING_OF_AIR; px = im.load()
    for y in range(h):
        for x in range(w):
            far = ((x0 - w / 2 + x + .5) ** 2 + (y0 - h / 2 + y + .5) ** 2) ** .5
            if far < r: px[x, y] = (0, 0, 0, 0)
            elif far < r + 1.2: px[x, y] = (*rim, 255)
    return im


def veil(im, colour, alpha):
    out = Image.new("RGBA", im.size, (0, 0, 0, 0)); a = im.getchannel("A").point(lambda v: alpha if v else 0)
    out.paste((*colour, 255), (0, 0, *im.size)); out.putalpha(a); return out


def hub(pressed=False):
    """a brass boss, the only round key"""
    k = 4; s = HUB * k; im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for r, c in ((16, (22, 17, 10)), (15, (208, 170, 100)), (14, (138, 107, 58)), (12.6, (22, 17, 10)), (11.8, (74, 58, 34) if pressed else (30, 39, 55))):
        d.ellipse([s / 2 - r * k, s / 2 - r * k, s / 2 + r * k - 1, s / 2 + r * k - 1], fill=(*c, 255))
    im = im.resize((HUB, HUB), Image.BOX); im.putalpha(im.getchannel("A").point(lambda v: 255 if v > 110 else 0)); return im


ARROW = ("....#.........", "...##.........", "..###.........", ".########.....", "##########....", ".##########...", "..###...###...", "...##....###..", "....#.....##..", "..........##..", ".........###..", ".......####...")
CROSS = ("##......##", "###....###", ".###..###.", "..######..", "...####...", "...####...", "..######..", ".###..###.", "###....###", "##......##")


def sign(rows, s=18, ink=(18, 14, 9), body=(244, 230, 200)):
    """a bare picture for the round hub and the cross of the title bar: the tiles of the menu have a frame of their own"""
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); x0, y0 = (s - len(rows[0])) // 2, (s - len(rows)) // 2
    on = {(x0 + x, y0 + y) for y, r in enumerate(rows) for x, c in enumerate(r) if c == "#"}
    for x, y in on:
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1)): im.putpixel((x + a, y + b), (*ink, 255))
    for x, y in on: im.putpixel((x, y), (*body, 255))
    return im


def disc():
    """the plate under the keys: smoked glass, one brass rim and a faint inner line. Nothing that crosses the keys"""
    s = DISC; im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); px = im.load()
    for y in range(s):
        for x in range(s):
            r = ((x + .5 - s / 2) ** 2 + (y + .5 - s / 2) ** 2) ** .5; e = s / 2 - r
            if e < 0: continue
            px[x, y] = ((10, 13, 19, 230) if e < 1 else (206, 168, 98, 255) if e < 2 else (138, 107, 58, 255) if e < 4 else (10, 13, 19, 230) if e < 5
                        else (74, 94, 120, 90) if 8 <= e < 9 else (12, 16, 24, 176))
    return im


def shade(w=96, h=64):
    """a soft dark behind everything, so that words read over snow as over a cave"""
    im = Image.new("RGBA", (w, h)); px = im.load()
    for y in range(h):
        for x in range(w):
            u, v = abs(x + .5 - w / 2) / (w / 2), abs(y + .5 - h / 2) / (h / 2); f = max(0, 1 - (u ** 4 + v ** 4)) ** .8
            px[x, y] = (6, 9, 14, round(128 * f))
    return im


def pictures():
    def save(name, im, nine=0):
        im.save(f"{UI}/{name}.png")
        if nine:
            with open(f"{UI}/{name}.json", "w") as f: json.dump({"nineslice_size": nine, "base_size": list(im.size)}, f, indent=2); f.write("\n")
    white = (255, 236, 190)
    save("qol_wheel_key", key(24, 24, SLATE), 6); save("qol_wheel_key_on", key(24, 24, GREEN), 6); save("qol_wheel_key_down", veil(key(24, 24, SLATE), white, 70), 6)
    for s in "6789":
        k = bitten(key(*GRID, BRASS), s, BRASS["rim"])
        save(f"qol_wheel_grid_{s}", k); save(f"qol_wheel_grid_{s}_on", bitten(key(*GRID, GREEN), s, GREEN["rim"])); save(f"qol_wheel_grid_{s}_down", veil(k, white, 70))
    save("qol_wheel_hub", hub()); save("qol_wheel_hub_down", hub(True)); save("menu/hub_back", sign(ARROW)); save("menu/hub_close", sign(CROSS)); save("qol_wheel_bg", disc()); save("qol_wheel_shade", shade())


# ---- nodes
TEXT = {"binding_name": "#form_button_text", "binding_type": "collection", "binding_collection_name": "form_buttons"}
view = lambda source, target="#visible": {"binding_type": "view", "source_property_name": source, "target_property_name": target}
image = lambda texture, layer, **o: {"type": "image", "texture": T + texture, "size": ["100%", "100%"], "layer": layer, **o}
centred = {"anchor_from": "center", "anchor_to": "center"}
# The game's own button, without its frame and its margin of 3 units: the keys draw all of themselves.
BARE = {"$button_image_visible": False, "$border_visible": False, "$button_content_size": ["100%", "100%"]}


def content(s):
    (w, h), x, _ = PLACES[s]; grid, pole = s in "6789", s in "03"
    if s == "h":
        parts = [("slot_bg", image("qol_wheel_hub", 9)), ("slot_down", image("qol_wheel_hub_down", 11, ignored="(not $pressed_state)"))]
    else:
        name = f"qol_wheel_grid_{s}" if grid else "qol_wheel_key"
        parts = [("slot_bg", image(name, 9)), ("slot_lit", image(name + "_on", 10, bindings=[TEXT, view("(not ((#form_button_text - '§aON') = #form_button_text))")])),
                 ("slot_hover", image(name + "_down", 11, alpha=0.5, ignored="(not $hover_state)")), ("slot_down", image(name + "_down", 11, ignored="(not $pressed_state)"))]
    out = 5 if grid and x > 0 else -5 if grid else 0        # away from the cut corner
    at = {"anchor_from": "left_middle", "anchor_to": "left_middle", "offset": [8, 0]} if pole else {**centred, "offset": [0, 0]} if s == "h" else {"anchor_from": "top_middle", "anchor_to": "top_middle", "offset": [out, 5]}
    side = 18 if s == "h" else 20
    parts.append(("slot_icon", {"type": "image", "size": [side, side], "layer": 12, **at, "bindings": [
        {**TEXT, "binding_name": "#form_button_texture", "binding_name_override": "#texture"}, {**TEXT, "binding_name": "#form_button_texture_file_system", "binding_name_override": "#texture_file_system"},
        view("(not ((#texture = '') or (#texture = 'loading')))")]}))
    if s != "h":
        # the words keep to the middle of what the picture leaves, one line or two
        width, scale = (w - 60 if pole else w - 12 if grid else w - 8), 0.8 if pole else 0.75
        parts.append(("slot_label", {"type": "label", "text": "#text", "color": [1, 1, 1], "shadow": True, "font_scale_factor": scale, "text_alignment": "center",
                                     "size": [width, "default"], "max_size": [width, 18], **centred, "offset": [out, 0 if pole else 11], "layer": 12,
                                     "bindings": [TEXT, view(f"((#form_button_text - '§w{s}§r') - '§w{s}')", "#text")]}))
    return {"type": "panel", "size": ["100%", "100%"], "controls": [{k: v} for k, v in parts]}


def item(s):
    size = list(PLACES[s][0])
    return {"type": "panel", "size": size, "bindings": [TEXT, view(f"(not ((#form_button_text - '§w{s}') = #form_button_text))")], "controls": [
        {"slot_button@common_buttons.dark_content_button": {"$pressed_button_name": "button.form_button_click", **BARE, "size": size, **centred,
                                                            "$button_content": f"server_form.qol_wheel_content_{s}", "bindings": [{"binding_type": "collection_details", "binding_collection_name": "form_buttons"}]}}]}


def mount(s):
    size, x, y = PLACES[s]
    return {"type": "stack_panel", "orientation": "horizontal", "size": list(size), **centred, "offset": [num(x), num(y + CY)], "layer": 30 if s == "h" else 4, "collection_name": "form_buttons",
            "factory": {"name": "buttons", "control_name": f"server_form.qol_wheel_item_{s}"}, "bindings": [{"binding_name": "#form_button_length", "binding_name_override": "#collection_length"}]}


def head():
    label = lambda text, scale, side, y, colour, binds: {"type": "label", "text": text, "color": colour, "shadow": True, "font_scale_factor": scale, "text_alignment": "center", "size": ["100% - 68px", "default"],
                                                         "max_size": ["100% - 68px", 10], "anchor_from": side, "anchor_to": side, "offset": [0, y], "layer": 2, "bindings": binds}
    title = {"binding_name": "#title_text"}
    return {"type": "panel", "size": list(HEAD), **centred, "offset": [0, num(HEAD_Y)], "layer": 3, "controls": [
        {"head_bg": image("qol_dialog_bg", 0)},
        {"head_title": label("#text", 1.0, "top_middle", 3, [1, 1, 1], [title, view("((#title_text - '§q§w§r') - '§q§w')", "#text")])},
        {"head_body": label("#form_text", 0.75, "bottom_middle", -3, [0.76, 0.82, 0.9], [{"binding_name": "#form_text"}])},
        # In a wheel inside another the hub goes back one step, so the way out of everything is here. The first wheel closes with its hub.
        {"head_close": {"type": "panel", "size": [34, 24], "anchor_from": "right_middle", "anchor_to": "right_middle", "layer": 6, "bindings": [title, view("(not ((#title_text - ' > ') = #title_text))")], "controls": [
            {"wheel_close@common_buttons.dark_content_button": {"$pressed_button_name": "button.menu_exit", **BARE, "$focus_enabled": False, "size": ["100%", "100%"], "$button_content": "server_form.qol_wheel_close_content"}}]}}]}


def nodes(form):
    for k in [k for k in form if k.startswith("qol_wheel_")]: del form[k]
    form["qol_anim_wheel"] = {"anim_type": "alpha", "from": 0.4, "to": 1.0, "duration": 0.08, "easing": "out_cubic"}
    form["qol_wheel_dialog"] = {"type": "panel", "size": [num(W), num(H)], **centred, "layer": 4, "anims": ["@server_form.qol_anim_wheel"], "controls": [
        {"wheel_shade": {**image("qol_wheel_shade", 0), "size": [num(W + 70), num(H + 40)], **centred}},
        {"wheel_bg": {**image("qol_wheel_bg", 1), "size": [DISC, DISC], **centred, "offset": [0, CY]}},
        {"wheel_head": head()}, *[{f"qol_wheel_mount_{s}": mount(s)} for s in PLACES]]}
    form["qol_wheel_close_content"] = {"type": "panel", "size": ["100%", "100%"], "controls": [
        {"close_down": {**image("qol_wheel_key_down", 1, ignored="(not $pressed_state)"), "size": ["100% - 6px", "100% - 6px"]}},
        {"close_picture": {"type": "image", "texture": T + "menu/hub_close", "size": [18, 18], "layer": 12}}]}
    for s in PLACES: form[f"qol_wheel_item_{s}"] = item(s); form[f"qol_wheel_content_{s}"] = content(s)


if __name__ == "__main__":
    pictures()
    form = json.load(open(FORM, encoding="utf-8")); nodes(form)
    with open(FORM, "w", encoding="utf-8") as f: json.dump(form, f, indent=2)
    print(f"wheel: {num(W)} x {num(H)}, {len(PLACES)} places")
