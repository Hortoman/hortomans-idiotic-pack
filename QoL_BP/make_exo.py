#!/usr/bin/env python3
"""Tantalum gear (T64; his order, 2027-01-01, 21:41): the Martian exo armour, sword, axe, the recipe that doubles an upgrade. Script: scripts/exo.js.   python3 make_exo.py [LOOK.png]
Armour pictures: four times as fine as the game's own (256 x 128), on the game's own armour shapes: the rusted plates, teeth and chain of War Engine Ares."""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
import make_icons as MI
H = os.path.dirname(os.path.abspath(__file__)); RP = os.path.join(H, "..", "QoL_RP"); N = 4
wj = lambda p, d: (os.makedirs(os.path.dirname(p), exist_ok=True), open(p, "w").write(json.dumps(d, indent=2)))
# THE PAINT (his order, 2027-01-02, 05:10: reminiscent of the armour of Ares): grey steel plates that lie over each other like his, bare bright edges, rust that eats in from the rims and runs down, brass teeth, chain, black gaps between.
STEEL = np.array([(20, 21, 25), (38, 40, 46), (60, 63, 70), (86, 90, 98), (122, 127, 135), (176, 181, 188)], float); RUST = np.array([(36, 18, 11), (70, 33, 17), (112, 54, 24), (152, 82, 38)], float); BRASS = np.array([(58, 40, 22), (112, 82, 44), (168, 132, 76), (214, 184, 126)], float)
R = np.random.default_rng(64)
def noise(h, w, cells):
    """soft spots, 0..1"""
    o = np.zeros((h, w)); k = 1.0
    for c in cells: g = (R.random((h // c + 3, w // c + 3)) * 255).astype(np.uint8); o += k * np.asarray(Image.fromarray(g).resize(((w // c + 3) * c, (h // c + 3) * c), 2), float)[:h, :w] / 255; k *= .6
    return (o - o.min()) / (o.max() - o.min())
ramp = lambda P, t: P[np.clip(np.round(t), 0, len(P) - 1).astype(int)]
class Sheet:
    def __init__(s): s.a = np.zeros((32 * N, 64 * N, 4), np.uint8); s.n = noise(32 * N, 64 * N, (9, 4, 2)); s.f = R.random((32 * N, 64 * N))
    def mask(s, face, pts): x, y, w, h = face; im = Image.new("L", (64 * N, 32 * N), 0); ImageDraw.Draw(im).polygon([(x + px * (w - 1), y + py * (h - 1)) for px, py in pts], fill=1); m = np.asarray(im).astype(bool).copy(); o = np.zeros_like(m); o[y:y + h, x:x + w] = m[y:y + h, x:x + w]; return o
    def put(s, m, col): s.a[m, :3] = np.clip(col[m], 0, 255); s.a[m, 3] = 255
    def gap(s, face): x, y, w, h = face; m = np.zeros(s.n.shape, bool); m[y:y + h, x:x + w] = True; s.put(m, np.repeat((12 + 10 * s.n)[..., None], 3, 2) * (1.15, 1, .95))
    def plate(s, face, pts, tone=2.4, rust=.5, pal=None, rivets=()):
        """one plate. pts in parts of the face (0..1). Light from the upper left: its upper rims shine, its lower rims are dark and throw a shadow"""
        m = s.mask(face, pts); x, y, w, h = face; sh = np.zeros_like(m); sh[1:, 1:] = m[:-1, :-1]; sh[2:] |= m[:-2]; fm = np.zeros_like(m); fm[y:y + h, x:x + w] = True; sh &= fm & ~m; s.a[sh, :3] = s.a[sh, :3] * .45
        up = m & ~np.roll(m, 1, 0) | m & ~np.roll(m, 1, 1); low = (m & ~np.roll(m, -1, 0) | m & ~np.roll(m, -1, 1)) & ~up
        yy = np.mgrid[0:m.shape[0], 0:m.shape[1]][0]; ys = yy[m]; t = tone + .9 * (1 - (yy - ys.min()) / max(1, np.ptp(ys))) - .45 + (s.n - .5) * 1.3 + (s.f - .5) * .5
        if pal is not None: t = t * .8; t[up] += 1; t[low] -= 1; s.put(m, ramp(pal, t)); return s
        t[up] += 1.5; t[low] -= 1.3; col = ramp(STEEL, t)
        d = np.zeros(m.shape); e = m.copy()
        for k in range(4): e = e & np.roll(e, 1, 0) & np.roll(e, -1, 0) & np.roll(e, 1, 1) & np.roll(e, -1, 1); d += e
        eat = s.n + (1 - d / 4) * .3 + (s.f - .5) * .1; r = eat > 1.2 - rust * .75; q = np.clip((eat - (1.2 - rust * .75)) * 7 + s.f * 1.6, 0, 3); rc = ramp(RUST, 2.6 - q * .8 + up * 1.4 - low * 1.5); col[r] = rc[r]; s.put(m, col)
        for px, py in rivets: cx, cy = int(x + px * (w - 1)), int(y + py * (h - 1)); s.a[cy, cx, :3] = STEEL[5]; s.a[min(cy + 1, 32 * N - 1), cx, :3] = STEEL[0]
        return s
    def teeth(s, face, x0, x1, y, n, down=True, size=.12):
        for i in range(n): a = x0 + (x1 - x0) * i / n; b = x0 + (x1 - x0) * (i + .85) / n; s.plate(face, [(a, y), (b, y), ((a + b) / 2, y + (size if down else -size))], 2.6, pal=BRASS)
        return s
    def chain(s, face, p0, p1, n):
        x, y, w, h = face
        for i in range(n):
            cx, cy = (int(round(o + (p0[k] + (p1[k] - p0[k]) * i / (n - 1)) * (l - 1))) for k, (o, l) in enumerate(((x, w), (y, h))))
            for dx, dy, c in ((0, 0, 0), (1, 1, 0), (-1, 0, 4), (0, -1, 5), (1, 0, 2), (0, 1, 2)) if i % 2 == 0 else ((0, 0, 3), (1, 1, 0), (-1, -1, 4)):
                if x <= cx + dx < x + w and y <= cy + dy < y + h: s.a[cy + dy, cx + dx, :3] = STEEL[c] if s.n[cy, cx] < .55 else RUST[min(3, c // 2 + 1)]
        return s
def box(u, v, w, h, d):
    """the six faces of a box where the game looks for them, in fine pixels: name -> (x, y, w, h)"""
    q = dict(top=(u + d, v, w, d), bottom=(u + d + w, v, w, d), right=(u, v + d, d, h), front=(u + d, v + d, w, h), left=(u + d + w, v + d, d, h), back=(u + 2 * d + w, v + d, w, h)); return {k: tuple(N * i for i in r) for k, r in q.items()}
mir = lambda P: [(1 - x, y) for x, y in P]
ALL = [(0, 0), (1, 0), (1, 1), (0, 1)]
def helmet(S):
    """his head: two long plates that meet in a ridge over the brow, slits under it, his teeth along the jaw"""
    b = box(0, 0, 8, 8, 8)
    for k, f in b.items():
        if k == "bottom": continue
        S.gap(f)
        if k == "top": S.plate(f, [(0, 0), (.47, 0), (.47, 1), (0, 1)], 3, .35, rivets=((.1, .15), (.1, .85))).plate(f, [(.53, 0), (1, 0), (1, 1), (.53, 1)], 2.6, .6, rivets=((.9, .15), (.9, .85))).plate(f, [(.4, 0), (.6, 0), (.56, 1), (.44, 1)], 3.6, .3)
        if k == "front":
            jaw = [(.04, .7), (.2, .8), (.8, .8), (.96, .7), (1, 1), (0, 1)]; S.plate(f, jaw, 2.2, .7, rivets=((.1, .92), (.9, .92))); S.teeth(f, .2, .8, .82, 6, False, .13).teeth(f, .17, .83, .6, 7, True, .14)
            for g in (lambda P: P, mir): S.plate(f, g([(0, .3), (.16, .46), (.13, .68), (0, .78)]), 2, .75).plate(f, g([(.1, .56), (.4, .56), (.46, .4), (.5, .64), (.16, .66)]), 2.6, .45).plate(f, g([(0, 0), (.5, 0), (.5, .44), (.34, .42), (0, .28)]), 3, .5, rivets=(g([(.14, .1)])[0],))
            S.plate(f, [(.41, 0), (.59, 0), (.55, .5), (.5, .58), (.45, .5)], 3.8, .25)
            for x0, x1 in ((.16, .4), (.6, .84)): m = S.mask(f, [(x0, .45), (x1, .5), (x1, .53), (x0, .5)] if x0 < .5 else [(x0, .5), (x1, .45), (x1, .5), (x0, .53)]); S.a[m, :3] = (196, 48, 26)
        if k in ("left", "right"):
            g = (lambda P: P) if k == "left" else mir          # left: the face is at x = 0
            S.plate(f, g([(0, .7), (.62, .6), (.7, 1), (0, 1)]), 2.1, .7).teeth(f, *((.04, .5) if k == "left" else (.5, .96)), .62, 4, True, .12).plate(f, g([(0, .3), (.7, .4), (.64, .62), (0, .62)]), 2.4, .5).plate(f, g([(.55, .25), (1, .2), (1, 1), (.72, 1)]), 2, .8, rivets=(g([(.86, .88)])[0],)).plate(f, g([(0, 0), (1, 0), (1, .3), (.6, .46), (0, .3)]), 3, .5, rivets=(g([(.12, .12)])[0], g([(.88, .12)])[0]))
        if k == "back":
            for i, y in enumerate((.7, .4, .1)): S.plate(f, [(.06 + .03 * i, y), (.94 - .03 * i, y), (.98, y + .3), (.5, y + .4), (.02, y + .3)], 2 + .35 * i, .7 - .1 * i)
            S.plate(f, [(0, 0), (1, 0), (.96, .2), (.5, .3), (.04, .2)], 3.1, .4)
def chest(S):
    for k, f in box(16, 16, 8, 12, 4).items():
        if k == "bottom": continue
        S.gap(f)
        if k == "top": S.plate(f, ALL, 2.6, .6)
        if k == "front":
            for i, y in enumerate((.82, .7, .58)): S.plate(f, [(.06, y), (.94, y), (.9, y + .14), (.5, y + .19), (.1, y + .14)], 1.9 + .3 * i, .75 - .1 * i)
            for g in (lambda P: P, mir): S.plate(f, g([(0, .3), (.3, .42), (.24, .62), (0, .56)]), 2.1, .75).plate(f, g([(0, .02), (.49, .06), (.49, .5), (.3, .56), (0, .36)]), 3, .5, rivets=(g([(.1, .08)])[0], g([(.38, .44)])[0]))
            S.plate(f, [(.42, .02), (.58, .02), (.56, .5), (.5, .6), (.44, .5)], 3.7, .3).chain(f, (.04, .1), (.94, .56), 13)
        if k == "back":
            for i, y in enumerate((.76, .58, .4, .22, .04)): S.plate(f, [(.04, y), (.96, y), (.92, y + .2), (.5, y + .27), (.08, y + .2)], 2 + .2 * i, .75 - .07 * i)
            for i in range(5): S.plate(f, [(.42, .07 + .18 * i), (.58, .07 + .18 * i), (.5, .24 + .18 * i)], 3.8, .25)
        if k in ("left", "right"): [S.plate(f, [(0, y), (1, y), (1, y + .2), (0, y + .2)], 1.8 + .2 * i, .75) for i, y in enumerate((.8, .62, .44, .26))]
    for k, f in box(40, 16, 4, 12, 4).items():
        if k == "bottom": continue
        S.gap(f)
        if k == "top": S.plate(f, ALL, 3, .5, rivets=((.2, .2), (.8, .8))); continue
        S.plate(f, [(.14, .4), (.86, .4), (.86, .56), (.14, .56)], 1.6, .5)          # the piston under the plates
        S.plate(f, [(.06, .62), (.94, .56), (1, .88), (.5, .97), (0, .88)], 2.6, .55, rivets=((.5, .68),)).teeth(f, .08, .92, .86, 3, True, .11)
        for i, y in enumerate((.26, .13, 0)): S.plate(f, [(0, y), (1, y), (1, y + .16), (.5, y + .22), (0, y + .16)], 2.2 + .45 * i, .75 - .15 * i)
def boots(S):
    for k, f in box(0, 16, 4, 12, 4).items():
        if k == "top": continue
        if k == "bottom": S.gap(f); continue
        x, y, w, h = f; f = (x, y + 7 * N, w, h - 7 * N); S.gap(f); S.plate(f, [(0, .55), (1, .55), (1, 1), (0, 1)], 2, .75).plate(f, [(0, .28), (1, .28), (1, .6), (.5, .74), (0, .6)], 2.5, .55).plate(f, [(0, 0), (1, 0), (1, .28), (.5, .42), (0, .28)], 3.1, .45, rivets=((.18, .1), (.82, .1)))
        if k == "front": S.teeth(f, .06, .96, .99, 4, False, .22)          # his claws
def legs(S):
    for k, f in box(16, 16, 8, 12, 4).items():
        if k in ("top", "bottom"): continue
        x, y, w, h = f; f = (x, y + 7 * N, w, h - 7 * N); S.gap(f); S.plate(f, [(0, .3), (1, .3), (1, 1), (0, 1)], 2, .7).plate(f, [(0, 0), (1, 0), (1, .36), (0, .36)], 2.8, .5)
        if k == "front": S.chain(f, (.03, .5), (.97, .5), 13).plate(f, [(.38, .1), (.62, .1), (.56, .85), (.5, 1), (.44, .85)], 3.5, .35)
    for k, f in box(0, 16, 4, 12, 4).items():
        if k in ("top", "bottom"): continue
        S.gap(f); x, y, w, h = f; f = (x, y, w, h * 10 // 12)
        for i, y0 in enumerate((.72, .5)): S.plate(f, [(.06, y0), (.94, y0), (1, y0 + .22), (.5, y0 + .3), (0, y0 + .22)], 2 + .2 * i, .75)
        S.plate(f, [(0, 0), (1, 0), (1, .36), (.5, .48), (0, .36)], 2.7, .5, rivets=((.2, .08), (.8, .08)))
        if k == "front": S.plate(f, [(.2, .44), (.5, .38), (.8, .44), (.84, .58), (.5, .7), (.16, .58)], 3.5, .35).teeth(f, .3, .7, .62, 2, True, .12)
def icons():
    L = MI.line; I = MI.Icon; out = {}
    def worn(rows):
        """16 x 16 by hand: 1-5 steel from dark to bright, a-c rust from dark to light, t u brass, # outline, r his eyes"""
        K = {**{str(k + 1): STEEL[k] for k in range(6)}, **{c: RUST[k + 1] for k, c in enumerate("abc")}, "t": BRASS[2], "u": BRASS[3], "#": (13, 12, 14), "0": (9, 8, 9), "r": (206, 52, 28)}; assert len(rows) == 16 and all(len(r) == 16 for r in rows), [len(r) for r in rows]
        q = I(); q.a = np.array([[(*K[c], 255) if c != "." else (0, 0, 0, 0) for c in r] for r in rows], np.uint8); return q
    out["martian_exo_helmet"] = worn(["................", "....########....", "...#55b66b43#...", "..#54c36654ca#..", "..#4bb35643b3#..", ".#54a33663433b#.", ".#4333a55a33a2#.", ".#a0rr035530rr0#"[:15] + "#", ".#b20000660000a#", ".#4322b355b3322#", ".#3a0u0ut0u0ub2#", "..#20t0t0t0t02#.", "..#b0u0u0u0u0a#.", "..#3ab33b333b2#.", "...#22a2222a2#..", "....#########..."])
    out["martian_exo_chestplate"] = worn(["................", ".####......####.", "#55b4#....#5b43#", "#4bc355##554c3a#", "#33b44566543b32#", "#a2#66356543#2a#", "#22#5564443b#22#", "####4b356643####", "...#33b55466#...", "...#a3355433#...", "...#55b55b44#...", "...#2a3bb332#...", "...#44b5544b#...", "...#a2233b2a#...", "...#22a222a2#...", "....########...."])
    out["martian_exo_leggings"] = worn(["................", "..############..", "..#5b55665b44#..", "..#3654663654#..", "..#a23b55b32a#..", "..#55b4##4b55#..", "..#4b33##33c3#..", "..#3bb2##2b32#..", "..#3665##5663#..", "..#a5b3##3b5a#..", "..#2tu2##2ut2#..", "..#4b43##44b3#..", "..#33a2##2a33#..", "..#55b3##3b54#..", "..#2aa2##2aa2#..", "..######.#####.."])
    out["martian_exo_boots"] = worn(["................", "................", "..#####..#####..", "..#5b4#..#4b5#..", "..#3b3#..#3c3#..", "..#a22#..#22a#..", "..#554#..#455#..", "..#4b3#..#3b4#..", "..#3a2#..#2a3#..", ".#55b4#..#4b55#.", "#55bb3#..#3bb55#", "#4b332#..#233b4#", "#u2u2u#..#u2u2u#", "#t#t#t#..#t#t#t#", ".#.#.#....#.#.#.", "................"])
    i = I(); i.poly([(12.2, 1), (15, 1), (15, 3.8), (6.6, 12.2), (3.8, 9.4)], "coltan", bulge=3); i.px("black", 1, *L(13, 3, 6, 10)).px("amber", 2, (11, 5), (8, 8)); i.tube([(2.6, 7.6), (8.4, 13.4)], 2.2, "gun"); i.tube([(4.8, 11.2), (1.8, 14.2)], 2.2, "leather"); i.ball(1.9, 14.1, 1.3, "red"); out["tantalum_sword"] = i
    i = I(); i.tube([(11.4, 4.6), (2.4, 13.6)], 2.1, "leather"); i.poly([(6.4, 1.2), (11, 1), (14.8, 4.8), (15, 9.6), (12.4, 11.2), (10.6, 7.4), (8.2, 5.2), (5, 3.8)], "coltan", bulge=3); i.px("black", 1, (10, 4), (11, 4), (11, 5), (12, 5), (12, 6)).px("amber", 2, (11, 4)); i.px("red", 1, (3, 12), (2, 13)); out["tantalum_axe"] = i
    return out
GUARD = dict(helmet=("head", 3, 407, "helmet", "helmet_layer_visible"), chestplate=("chest", 8, 592, "chest", "chest_layer_visible"), leggings=("legs", 6, 555, "leggings", "leg_layer_visible"), boots=("feet", 3, 481, "boots", "boot_layer_visible")); ENCH = dict(helmet="armor_head", chestplate="armor_torso", leggings="armor_legs", boots="armor_feet")
REPAIR = {"repair_items": [{"items": ["qol:tantalum"], "repair_amount": "query.max_durability * 0.25"}]}
def item(n, group, comp, cat="equipment"): wj(f"{H}/items/{n}.json", {"format_version": "1.21.60", "minecraft:item": {"description": {"identifier": f"qol:{n}", "menu_category": {"category": cat, "group": f"minecraft:itemGroup.name.{group}"}}, "components": {"minecraft:icon": {"textures": {"default": f"qol_{n}"}}, "minecraft:max_stack_size": 1, **comp}}})
def main():
    names = {}
    for p, (slot, guard, last, _, var) in GUARD.items():
        n = f"martian_exo_{p}"; names[n] = "Martian Exo " + p.capitalize(); item(n, p, {"minecraft:wearable": {"slot": f"slot.armor.{slot}", "protection": guard}, "minecraft:enchantable": {"slot": ENCH[p], "value": 15}, "minecraft:durability": {"max_durability": last, "damage_chance": {"min": 60, "max": 100}}, "minecraft:repairable": REPAIR, "minecraft:tags": {"tags": ["minecraft:is_armor", "minecraft:trimmable_armors"]}})
        wj(f"{RP}/attachables/qol_{n}.json", {"format_version": "1.10.0", "minecraft:attachable": {"description": {"identifier": f"qol:{n}", "materials": {"default": "armor", "enchanted": "armor_enchanted"}, "textures": {"default": f"textures/attachable/qol_martian_exo_{2 if p == 'leggings' else 1}", "enchanted": "textures/misc/enchanted_actor_glint"}, "geometry": {"default": f"geometry.humanoid.armor.{p}"}, "scripts": {"parent_setup": f"variable.{var} = 0.0;"}, "render_controllers": ["controller.render.armor"]}}})
    dig = lambda s, tags: {"query": "query.any_tag(" + ", ".join(f"'{t}'" for t in tags) + ")", "speed": s}
    names["tantalum_sword"] = "Tantalum Sword"; item("tantalum_sword", "sword", {"minecraft:hand_equipped": True, "minecraft:damage": 10, "minecraft:durability": {"max_durability": 2031}, "minecraft:enchantable": {"slot": "sword", "value": 15}, "minecraft:repairable": REPAIR, "minecraft:can_destroy_in_creative": False, "minecraft:digger": {"use_efficiency": True, "destroy_speeds": [{"block": "minecraft:web", "speed": 15}, {"block": "minecraft:bamboo", "speed": 10}]}, "minecraft:tags": {"tags": ["minecraft:is_sword", "minecraft:netherite_tier"]}})
    names["tantalum_axe"] = "Tantalum Axe"; item("tantalum_axe", "axe", {"minecraft:hand_equipped": True, "minecraft:damage": 9, "minecraft:durability": {"max_durability": 2031}, "minecraft:enchantable": {"slot": "axe", "value": 15}, "minecraft:repairable": REPAIR, "minecraft:digger": {"use_efficiency": True, "destroy_speeds": [{"block": {"tags": dig(9, ["wood", "log", "pumpkin", "plant", "minecraft:is_axe_item_destructible"])["query"]}, "speed": 9}]}, "minecraft:tags": {"tags": ["minecraft:is_axe", "minecraft:is_tool", "minecraft:netherite_tier"]}})
    a, b = Sheet(), Sheet(); helmet(a); chest(a); boots(a); legs(b); [Image.fromarray(s.a).save(f"{RP}/textures/attachable/qol_martian_exo_{k}.png") for k, s in ((1, a), (2, b))]
    for n, i in icons().items(): Image.fromarray(i.a).save(f"{RP}/textures/items/qol_{n}.png")
    t = json.load(open(f"{RP}/textures/item_texture.json"))
    for n in names: t["texture_data"][f"qol_{n}"] = {"textures": f"textures/items/qol_{n}"}
    wj(f"{RP}/textures/item_texture.json", t)
    L = open(f"{RP}/texts/en_US.lang", encoding="utf-8").read().splitlines(); L = [l for l in L if l.split("=")[0] not in {f"item.qol:{n}" for n in names}] + [f"item.qol:{n}={v}" for n, v in names.items()]; open(f"{RP}/texts/en_US.lang", "w", encoding="utf-8").write("\n".join(L) + "\n")
    wj(f"{H}/recipes/qol_tantalum_upgrade_twice.json", {"format_version": "1.21.60", "minecraft:recipe_shaped": {"description": {"identifier": "qol:tantalum_upgrade_twice"}, "tags": ["crafting_table"], "pattern": ["TUT", "TIT", "TTT"], "key": {"T": {"item": "qol:tantalum"}, "U": {"item": "qol:tantalum_upgrade"}, "I": {"item": "minecraft:iron_block"}}, "result": {"item": "qol:tantalum_upgrade", "count": 2}, "unlock": {"context": "AlwaysUnlocked"}}})          # as the game does it with its own templates
    if len(sys.argv) > 1: look(a, b, sys.argv[1])
def look(a, b, path):
    """front and back of a man in it, put together from the faces"""
    K = 5; im = Image.new("RGBA", (2 * 80 * K, 36 * 4 * K), (139, 139, 139, 255))
    for j, f in enumerate(("front", "back")):
        ox = 8 + 80 * j
        def put(S, face, x, y, flip=False): X, Y, w, h = face; p = Image.fromarray(S.a[Y:Y + h, X:X + w]); p = p.transpose(0) if flip else p; p = p.resize((w * K, h * K), 0); im.alpha_composite(p, ((ox + x) * K, y * K))
        hd, bd, ar, lg = box(0, 0, 8, 8, 8), box(16, 16, 8, 12, 4), box(40, 16, 4, 12, 4), box(0, 16, 4, 12, 4)
        put(b, lg[f], 16, 84); put(b, lg[f], 32, 84, True); put(b, bd[f], 16, 36); put(a, lg[f], 16, 84); put(a, lg[f], 32, 84, True); put(a, bd[f], 16, 36); put(a, ar[f], 0, 36); put(a, ar[f], 48, 36, True); put(a, hd[f], 16, 4)
    ic = icons(); o = Image.new("RGBA", (im.width, im.height + 200), (139, 139, 139, 255)); o.paste(im, (0, 0)); [o.alpha_composite(Image.fromarray(i.a).resize((128, 128), 0), (4 + 133 * k, im.height + 30)) for k, i in enumerate(ic.values())]; o.convert("RGB").save(path)
if __name__ == "__main__": main()
