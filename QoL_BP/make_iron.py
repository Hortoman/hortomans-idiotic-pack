#!/usr/bin/env python3
"""Iron that rusts as copper greens (his order, 2027-01-01, 17:10): four cubes (plating, riveted, grating, girder), four ages (clean, stained, rusted, corroded), each also waxed. Writes blocks, textures, recipes, names and
scripts/iron_data.js. Python + numpy + PIL. Run: python3 make_iron.py   The rust follows what was learned for Ares (tools/ares/naked.py, oxide): one field says how far a place has gone; stained steel first, orange front, brown scale, black heart; it begins low and in seams.
Ageing, wax and axe: scripts/iron.js. Waxed blocks carry no component, so a building of thousands costs nothing."""
import json, os
import numpy as np
from PIL import Image
from make_recipes import variants
H = os.path.dirname(os.path.abspath(__file__)); RP = os.path.join(os.path.dirname(H), "QoL_RP")
def wj(p, d): os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(d, open(p, "w"), indent=2)
AGES = ("", "stained_", "rusted_", "corroded_"); TITLE = ("", "Stained ", "Rusted ", "Corroded ")
FORMS = {"iron_plating": ("Iron Plating", "opaque"), "riveted_iron": ("Riveted Iron", "opaque"), "iron_grating": ("Iron Grating", "alpha_test"), "iron_girder": ("Iron Girder", "alpha_test")}
MAP = ("#8b9196", "#7d6a5c", "#7a4428", "#47291f")
hx = lambda *c: np.array([[int(v[i:i + 2], 16) for i in (0, 2, 4)] for v in c], float)
STEEL = hx("3c4146", "565c62", "70777d", "8b9298", "a8aeb3", "c6cbce"); STAIN = hx("4d443c", "6b5d50", "857465", "9d8c7c"); ORANGE = hx("8a4a22", "a85e2b", "c47a3a", "d99a5a"); BROWN = hx("351d16", "4c2a1d", "663823", "7e492b"); HEART = hx("120c0b", "1e1412", "2c1c17")
pick = lambda ramp, v: ramp[np.clip((np.asarray(v) * len(ramp)).astype(int), 0, len(ramp) - 1)]
def noise(seed, cells):
    """smooth, 16 x 16, runs on over the edge, 0 to 1"""
    g = np.random.default_rng(seed).random((cells, cells)); t = np.arange(16) * cells / 16; i = t.astype(int); f = t - i; f = f * f * (3 - 2 * f); a, b = i % cells, (i + 1) % cells
    X = lambda r: g[r][:, a] * (1 - f) + g[r][:, b] * f; n = X(a) * (1 - f)[:, None] + X(b) * f[:, None]; return (n - n.min()) / (n.max() - n.min())
def shape(form):
    """-> light of the clean steel (0..1), how much water stays (0..1), what is open"""
    y, x = np.mgrid[0:16, 0:16]; L = .48 + .16 * (noise(3, 4) - .5) + .10 * (np.random.default_rng(5).random((16, 16)) - .5); wet = .25 + .35 * (y / 15) ** 2; hole = np.zeros((16, 16), bool)
    if form == "iron_plating":          # one rolled sheet: bright above and left, dark below and right, two faint rolling lines
        L[0], L[:, 0] = .72, .66; L[15], L[:, 15] = .22, .30; L[0, 0] = .84; L[5, 2:12] += .07; L[10, 5:14] -= .08; wet[14:] += .3
    if form == "riveted_iron":          # four small plates that meet in a cross, a rivet in every corner
        for a in (0, 8): L[a], L[:, a] = .70, .64
        for a in (7, 15): L[a], L[:, a] = .18, .24
        wet[6:8] += .30; wet[14:] += .30; wet[:, 7:9] += .18
        for a in (2, 5, 10, 13):
            for b in (2, 5, 10, 13): L[a, b] = .90; L[a + 1, b] = .20; wet[a + 1, b] += .45
    if form == "iron_grating":          # flat bars crossing, a frame round them
        hole = (x % 4 > 1) & (y % 4 > 1) & (x > 1) & (x < 14) & (y > 1) & (y < 14); hole = np.roll(hole, 0); L = np.where((x % 4 == 0) | (y % 4 == 0), .70, .36) + .1 * (L - .48); L[0], L[:, 0] = .74, .68; L[15], L[:, 15] = .22, .28; wet += .25 * ((x % 4 < 2) & (y % 4 < 2))
    if form == "iron_girder":          # a frame and two crossed braces, riveted where they meet
        fr = (x < 2) | (x > 13) | (y < 2) | (y > 13); d1, d2 = np.abs(x - y), np.abs(15 - x - y); br = (d1 < 2) | (d2 < 2); hole = ~(fr | br); L = np.where(fr, .55, .46) + .2 * (L - .48); L[0], L[:, 0] = .76, .68; L[15], L[:, 15] = .20, .28; L[1, 1:15] -= .12; L[(x - y == 1) | (x + y == 16)] -= .18
        for a, b in ((1, 1), (1, 14), (14, 1), (14, 14), (7, 7)): L[a, b] = .90; wet[a, b] += .3
        wet += .2 * (d1 + d2 < 4)
    return np.clip(L, 0, .999), np.clip(wet, 0, 1), hole
def paint(form, age):
    """the shape is the light and stays; age only changes the colour it falls on"""
    L, wet, hole = shape(form); seed = 40 + 7 * list(FORMS).index(form); rng = np.random.default_rng(seed); big, mid, dot = noise(seed, 3), noise(seed + 1, 6), rng.random((16, 16)); c = pick(STEEL, L)
    m = .50 * big + .22 * mid + .30 * wet + .05 * (dot - .5) + (0, -.13, .17, .42)[age]
    if age:
        lit = np.round((.62 + .76 * L) * 7) / 7; lay = lambda ramp, v: pick(ramp, v) * lit[..., None]
        c = np.where((m > .20)[..., None], .45 * c + .55 * lay(STAIN, .45 + .3 * mid), c)          # a brown breath on the steel
        c = np.where((m > .43)[..., None], lay(ORANGE, .20 + .45 * mid + .22 * dot), c)              # the young rust at the front
        c = np.where((m > .55)[..., None], lay(BROWN, .25 + .55 * mid + .2 * dot), c)                # thick scale
        c = np.where((m > .90)[..., None], lay(HEART, .35 + .5 * mid), c)
        c = np.where(((m > .62) & (dot > .95))[..., None], lay(ORANGE, .35 + 0 * dot), c)            # a flake has fallen
        if age < 3: c = np.where(((L > .68) & (dot > (.25, .25, .55)[age]))[..., None], .35 * c + .65 * pick(STEEL, L - .12), c)          # rims and rivets are touched, they stay bare longest
    if age == 3 and hole.any():          # eaten through: a few bars are gone
        gone = rng.random((16, 16)) > .965; fr = np.zeros((16, 16), bool); fr[2:14, 2:14] = True; hole = hole | gone & fr
    if age == 3 and form in ("iron_plating", "riveted_iron"):
        for a, b in rng.integers(2, 14, (4, 2)): c[a, b] = (14, 9, 8); c[a + 1, b] = pick(ORANGE, .4)
    return Image.fromarray(np.dstack((np.clip(c, 0, 255), np.where(hole, 0, 255))).astype(np.uint8), "RGBA")
def main():
    atlas = json.load(open(f"{RP}/textures/terrain_texture.json")); names = {}; wax = {}
    for form, (title, method) in FORMS.items():
        for age in range(4):
            tex = f"qol_{AGES[age]}{form}"; paint(form, age).save(f"{RP}/textures/blocks/{tex}.png"); atlas["texture_data"][tex] = {"textures": f"textures/blocks/{tex}"}
            for waxed in (False, True):
                ident = ("waxed_" if waxed else "") + AGES[age] + form; comp = {"minecraft:geometry": "minecraft:geometry.full_block", "minecraft:material_instances": {"*": {"texture": tex, "render_method": method}}, "minecraft:destructible_by_mining": {"seconds_to_destroy": 3.0},
                    "minecraft:destructible_by_explosion": {"explosion_resistance": 6}, "minecraft:tags": ["minecraft:is_pickaxe_item_destructible", "minecraft:stone_tier_destructible"], "minecraft:map_color": MAP[age]}
                if method == "alpha_test": comp["minecraft:light_dampening"] = 0
                else: comp["minecraft:redstone_conductivity"] = {"redstone_conductor": True, "allows_wire_to_step_down": True}          # a block of our own passes no current on unless told: the lever of the factory was dead on it (his test, 2027-01-02)
                if not waxed and age < 3: comp["qol:rusts"] = {}
                wj(f"{H}/blocks/{ident}.json", {"format_version": "1.26.20", "minecraft:block": {"description": {"identifier": "qol:" + ident, "menu_category": {"category": "construction"}}, "components": comp}}); names[f"tile.qol:{ident}.name"] = ("Waxed " if waxed else "") + TITLE[age] + title
                if waxed:
                    r = {"format_version": "1.21.60", "minecraft:recipe_shapeless": {"description": {"identifier": f"qol:qol_{ident}"}, "tags": ["crafting_table"], "ingredients": [{"item": "qol:" + ident[6:]}, {"item": "minecraft:honeycomb"}], "result": {"item": "qol:" + ident}, "unlock": {"context": "AlwaysUnlocked"}}}
                    wj(f"{H}/recipes/qol_{ident}.json", r); [wj(f"{H}/recipes/qol_{ident}_{s}.json", v) for s, v in variants(r).items()]
        r = {"format_version": "1.21.60", "minecraft:recipe_shapeless": {"description": {"identifier": f"qol:qol_cut_{form}"}, "tags": ["stonecutter"], "ingredients": [{"item": "minecraft:iron_block"}], "result": {"item": "qol:" + form, "count": 8}, "unlock": {"context": "AlwaysUnlocked"}}}
        wj(f"{H}/recipes/qol_cut_{form}.json", r)          # one block of nine ingots gives eight: a little over an ingot each
        for other in FORMS:
            if other != form: wj(f"{H}/recipes/qol_cut_{form}_from_{other}.json", {"format_version": "1.21.60", "minecraft:recipe_shapeless": {"description": {"identifier": f"qol:qol_cut_{form}_from_{other}"}, "tags": ["stonecutter"], "ingredients": [{"item": "qol:" + other}], "result": {"item": "qol:" + form}, "unlock": {"context": "AlwaysUnlocked"}}})
    wj(f"{RP}/textures/terrain_texture.json", atlas); p = f"{RP}/texts/en_US.lang"; lines = [l for l in open(p, encoding="utf-8").read().split("\n") if l.split("=")[0] not in names]
    while lines and not lines[-1]: lines.pop()
    open(p, "w", encoding="utf-8").write("\n".join(lines + [f"{k}={v}" for k, v in names.items()]) + "\n")
    open(f"{H}/scripts/iron_data.js", "w").write(f"// GENERATED by make_iron.py. Do not edit by hand.\nexport const FORMS = {json.dumps(list(FORMS))};\nexport const AGES = {json.dumps(list(AGES))};          // clean, stained, rusted, corroded\n"); print(len(names), "blocks")
if __name__ == "__main__": main()
