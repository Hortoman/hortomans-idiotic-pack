"""The pictures of FEATURES.md, drawn from the files that are in the pack now: bodies, coats, icons, banners, menu tiles. After any change of a look: python3 tools/feature_pictures.py [name...]
Writes images/f_<name>.webp. Places (Mars, Babel, the zoo) have tools of their own (mars_*.py, town_view.py, zoo_*.py); guns, sword and item icons come from held_view.py.
One picture a section. A new section: one line in PICTURES. handoff_check.py fails when FEATURES.md shows a picture that is not there, when images/ holds one nobody shows, and when a section has none."""
import json, os, sys, math, glob
import numpy as np
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(H); sys.path.insert(0, H); import mob_raster as M
M.ADDED = True; RP = os.path.join(ROOT, "QoL_RP"); OUT = os.path.join(ROOT, "images"); TOP, LOW, INK = (168, 178, 192), (112, 120, 136), (24, 28, 38)
font = lambda n: ImageFont.load_default(n)
def ground(w, h): t = np.linspace(0, 1, h)[:, None, None]; return Image.fromarray((np.array(TOP) * (1 - t) + np.array(LOW) * t + np.zeros((h, w, 3))).astype(np.uint8))
def words(d, xy, t, size=17, fill="white", anchor="mm"): d.text(xy, t, fill=fill, font=font(size), anchor=anchor, stroke_width=2, stroke_fill=INK)
# ---- animals
def move(n, clip):
    a = M.client(n).get("animations", {}); names = [clip] if clip else ["idle", "stand", "a0", "walk", "swim", "fly", "move"]
    return next((k for k in names if a.get(k, "").startswith("animation.qol")), None)
def mob(n, coat=0, yaw=35, pitch=14, clip=None, t=.4, hide=(), size=(300, 230), extra=None, dance=None):
    """one animal, filling its cell. hide: bones not drawn (a wild alien wears no glasses)"""
    geo = M.client(n)["geometry"]; geo = geo.get("suit") or list(geo.values())[0]; M.geometry(geo)
    pose = M.bake(n, [(move(n, clip), t, 1)]) if move(n, clip) else {}
    if dance: c = M.client(n); c0 = M.client; c = {**c, "animations": {"d": f"animation.qol_dance.{n}.{dance}"}}; M.client = lambda _: c; pose = M.bake(n, [("d", t, 1)]); M.client = c0
    if hide: keep = M.GEO[geo]; M.GEO[geo] = {**keep, "bones": [{**b, "cubes": []} if b["name"] in hide else b for b in keep["bones"]]}
    fs = M.faces(n, coat, {**pose, **(extra or {})})
    if hide: M.GEO[geo] = keep
    w, h = size[0] * 2, size[1] * 2; y, p = np.radians(yaw), np.radians(pitch); e = np.array((np.sin(y) * np.cos(p), np.sin(p), np.cos(y) * np.cos(p))); P = np.concatenate([q for q, _ in fs]) * (-1, 1, -1) / 16; mid = (P.min(0) + P.max(0)) / 2; r = np.linalg.norm(np.ptp(P, axis=0)) / 2
    eye, f, rr, u, _ = M.camera(mid + e * r * 6, mid, 20); D = P - eye; z = D @ f; X, Y = D @ rr / z, D @ u / z; k = max(np.ptp(X) / 2, np.ptp(Y) / 2 * w / h) * 1.1; cam = M.camera(eye, eye + f + rr * (X.max() + X.min()) / 2 + u * (Y.max() + Y.min()) / 2, 2 * np.degrees(np.arctan(k)))
    img, dep = np.zeros((h, w, 3)), np.full((h, w), 1e9); M.put(img, dep, fs, np.zeros(3), 0, 1, cam); a = (dep < 1e8) * 255.; im = Image.fromarray(np.dstack([np.clip(img, 0, 255), a]).astype(np.uint8)[:, ::-1]); q = np.array(im).astype(float); q[..., :3] *= q[..., 3:] / 255
    q = np.array(Image.fromarray(q.astype(np.uint8)).resize(size, Image.BOX)).astype(float); q[..., :3] = q[..., :3] / np.maximum(q[..., 3:] / 255, .01); return Image.fromarray(np.clip(q, 0, 255).astype(np.uint8))
def block(geo, tex, yaw=30, pitch=22):
    """a block with a body of its own, as if it were an animal"""
    g = json.load(open(f"{RP}/models/blocks/{geo}.geo.json"))["minecraft:geometry"][0]; n = g["description"]["identifier"]; M.geometry("geometry.qol_solifuge"); M.GEO[n] = g; c0 = M.client; M.client = lambda _: {"geometry": {"default": n}, "textures": {"default": f"textures/blocks/{tex}"}, "animations": {}}; im = mob("x", yaw=yaw, pitch=pitch); M.client = c0; return im
def cell(c, size):
    if "block" in c: im = block(*c["block"]); out = Image.new("RGBA", size); im = im.resize((size[0] - 40, round((size[0] - 40) * im.height / im.width))); out.paste(im, (20, (size[1] - 26 - im.height) // 2), im); words(ImageDraw.Draw(out), (size[0] // 2, size[1] - 15), c["say"], 16); return out
    if "mob" in c: im = mob(c["mob"], **{k: v for k, v in c.items() if k not in ("mob", "say")}, size=(size[0], size[1] - 26))
    else:
        p = c["pic"]; im = Image.open(p if os.path.isabs(p) else os.path.join(ROOT, p)).convert("RGBA"); im = im.crop(c["crop"]) if "crop" in c else im; s = min((size[0] - 16) / im.width, (size[1] - 40) / im.height); s = max(1, int(s)) if im.width <= 64 and s > 1 else s; im = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.NEAREST if im.width <= 64 else Image.LANCZOS)
    out = Image.new("RGBA", size); out.paste(im, ((size[0] - im.width) // 2, (size[1] - 26 - im.height) // 2), im); words(ImageDraw.Draw(out), (size[0] // 2, size[1] - 15), c.get("say", ""), 16); return out
def job(q): return cell(*q)
def sheet(rows, size=(300, 240)):
    flat = [(c, size) for r in rows for c in r]
    with Pool(min(4, len(flat))) as p: done = iter(p.map(job, flat, 1))
    W = max(map(len, rows)) * size[0]; S = ground(W, len(rows) * size[1])
    for j, r in enumerate(rows):
        for i, _ in enumerate(r): im = next(done); S.paste(im, ((W - len(r) * size[0]) // 2 + i * size[0], j * size[1]), im)
    return S
def coats(n, names, **k): return [dict(mob=n, coat=i, say=s, **k) for i, s in enumerate(names)]
one = lambda n, say, **k: dict(mob=n, say=say, **k); pic = lambda p, say="", **k: dict(pic=p, say=say, **k); icon = lambda n, say: pic(f"QoL_RP/textures/items/{n}.png", say); tile = lambda n, say: pic(f"QoL_RP/textures/ui/menu/{n}.png", say)
banner = lambda n, say="": pic(f"QoL_RP/textures/ui/qol_banner_{n}.png", say); tome = lambda n, say: pic(f"QoL_RP/textures/ui/tome/{n}.png", say)
# ---- things that are not animals
def dancers():
    """the three dances on bodies of the pack, from the clips the game plays"""
    rows = []
    for d, ts in (("default", (.35, 1.1, 1.9, 2.6)), ("gangnam", (.3, .9, 1.7, 2.4)), ("carlton", (.3, .9, 1.4, 2.0))):
        r = []
        for (n, clip, coat), t in zip((("solifuge", None, 0), ("look_baryonyx_concept", None, 0), ("look_therizinosaurus_canon", None, 1), ("alien_gun", None, 0)), ts): r.append(dict(mob=n, dance=d, t=t, coat=coat, yaw=12, say={"default": "default dance", "gangnam": "Gangnam Style", "carlton": "the Carlton"}[d]))
        rows.append(r)
    return rows
def ages():
    """one animal at its three ages, beside a player's height"""
    S = ground(1200, 420); d = ImageDraw.Draw(S); x = 40
    for n, coat, (a, b, c) in (("scorpion", 0, (.25, .55, 1)), ("look_baryonyx_concept", 0, (.25, .55, 1))):
        for s, say in ((a, "young"), (b, "teenage"), (c, "adult")): w = round(330 * s); h = round(330 * s); im = mob(n, coat, size=(w, h)); S.paste(im, (x, 372 - h), im); words(d, (x + w // 2, 396), say, 15); x += w - round(18 * s)
        x += 26
    return S
def order():
    """which piece of land is made first: rank() of scripts/rush.js"""
    S = Image.new("RGB", (1200, 420), (28, 32, 44)); d = ImageDraw.Draw(S); n, c = 27, 15; rank = {}
    for i in range(n):
        for j in range(n):
            x0, z0 = (i - n // 2) * 16 - 8, (j - n // 2) * 16 - 8; dx, dz = max(x0, 0, -x0 - 16), max(z0, 0, -z0 - 16); mx, mz = x0 + 8, z0 + 8; far = math.hypot(mx, mz); rank[i, j] = math.hypot(dx, dz) * (1 - .45 * (-mz / far if far else 0)) + far * 1e-3
    for k, (i, j) in enumerate(sorted(rank, key=rank.get)): t = k / len(rank); d.rectangle([40 + i * c, 8 + j * c, 40 + i * c + c - 2, 8 + j * c + c - 2], fill=tuple(int(a * (1 - t) + b * t) for a, b in zip((250, 214, 96), (52, 74, 130))))
    m = 40 + n // 2 * c + 7, 8 + n // 2 * c + 7; d.polygon([(m[0], m[1] - 13), (m[0] - 8, m[1] + 8), (m[0], m[1] + 3), (m[0] + 8, m[1] + 8)], fill=(226, 60, 60), outline="white")
    for y, t, s in ((70, "The order in which land is made", 26), (120, "yellow first, blue last; you look up", 18), (190, "you walk      gentle: the game stays smooth", 19), (225, "you stand still      up to 220 ms a tick, with your yes", 19), (290, "Mars       5 chunks each way, 10 while you stand still", 19), (325, "the zoo    96 blocks each way, 256 while you stand still", 19)): d.text((490, y), t, fill="white" if s > 20 else (190, 200, 220), font=font(s), anchor="lm")
    return S
def nine(p, w, h, k, b=6):
    """a menu tile stretched as the game does: corners whole, the middle pulled"""
    im = Image.open(f"{RP}/textures/ui/{p}.png").convert("RGBA"); W, Hh = im.size; b = min(b, W // 3); out = Image.new("RGBA", (w, h))
    for x0, x1, X0, X1 in ((0, b, 0, b * k), (b, W - b, b * k, w - b * k), (W - b, W, w - b * k, w)):
        for y0, y1, Y0, Y1 in ((0, b, 0, b * k), (b, Hh - b, b * k, h - b * k), (Hh - b, Hh, h - b * k, h)): out.paste(im.crop((x0, y0, x1, y1)).resize((max(1, X1 - X0), max(1, Y1 - Y0)), 0), (X0, Y0))
    return out
def wheel():
    """the quick wheel, with the places and pictures server_form.json gives its keys"""
    k = 3; F = json.load(open(RP + "/ui/server_form.json")); C = {n.split("@")[0]: v for c in F["qol_wheel_dialog"]["controls"] for n, v in c.items()}; S = ground(1200, 760); cx, cy = 600, 380; d = ImageDraw.Draw(S)
    def face(t, w, h): t = os.path.basename(t); return nine(t, w * k, h * k, k) if os.path.exists(f"{RP}/textures/ui/{t}.json") else Image.open(f"{RP}/textures/ui/{t}.png").convert("RGBA").resize((w * k, h * k), 0)
    def put(im, x, y): S.paste(im, (int(cx + x * k - im.width / 2), int(cy + y * k - im.height / 2)), im)
    for n in ("wheel_shade", "wheel_bg"): put(face(C[n]["texture"], *C[n]["size"]), *C[n].get("offset", (0, 0)))
    (w, h), (x, y) = C["wheel_head"]["size"], C["wheel_head"]["offset"]; put(nine("qol_dialog_bg", w * k, h * k, k), x, y); words(d, (cx, cy + y * k), "Quick Wheel", 26)
    say = dict(zip("0123456789h", [("zoo", "World & Cheats"), ("view_surface", "Map Options"), ("map", "Full Map"), ("../../items/qol_tome", "Creaturepedia"), ("tools", "Gear & Tools"), ("options", "Full Menu"), ("preset_minimal", "Minimap\nON"), ("night_vision", "Night\nON"), ("waypoint", "Waypoint"), ("sort_inv", "Sort"), ("hub_close", "")]))
    for i, (pic_, t) in say.items():
        (w, h), (x, y) = C["qol_wheel_mount_" + i]["size"], C["qol_wheel_mount_" + i]["offset"]; c = {n: v for e in F["qol_wheel_content_" + i]["controls"] for n, v in e.items()}; put(face(c["slot_lit" if "ON" in t else "slot_bg"]["texture"], w, h), x, y)
        q = Image.open(f"{RP}/textures/ui/menu/{pic_}.png").convert("RGBA"); I = c["slot_icon"]; s = I["size"][0]; q = q.resize((s * k, s * k), 0 if q.width <= 32 else Image.LANCZOS); (a, b), side = I["offset"], I["anchor_from"]
        put(q, *((x - w / 2 + a + s / 2, y) if side == "left_middle" else (x, y) if side == "center" else (x + a, y - h / 2 + b + s / 2)))
        if t: a, b = c["slot_label"]["offset"]; d.multiline_text((cx + (x + a) * k, cy + (y + b) * k), t, fill="white", font=font(20), anchor="mm", align="center", spacing=2, stroke_width=2, stroke_fill=INK)
    return S.crop((40, 20, 1160, 740))
def minimap():
    """four views, with the pack's own map tiles; the scene is made up"""
    import tempfile, importlib; sys.path.insert(0, os.path.join(ROOT, "QoL_BP")); t = tempfile.mkdtemp(); os.environ["QOL_PREVIEW_OUT"] = t + "/m.png"; import make_rei_atlas as R; from pathlib import Path
    src = os.path.join(ROOT, "QoL_BP", "make_rei_atlas.py"); code = open(src).read(); i = code.index("def build_preview("); keep = {p: open(p, "rb").read() for p in glob.glob(RP + "/font/glyph_E*.png") + glob.glob(ROOT + "/QoL_BP/scripts/map*.js")}
    try: out = R.build_atlas_and_js()
    finally: [open(p, "wb").write(b) for p, b in keep.items()]
    R.PREVIEW_OUT = Path(t + "/m.png"); R.build_preview(Image.open(RP + "/font/glyph_E2.png").convert("RGBA"), *out[1:]); im = Image.open(t + "/m.png").convert("RGB"); W = im.width; return im.crop((40, 84, W - 40, 1080))
def tabs():
    rows = [[tile("quick", "Play"), tile("map", "Map"), tile("options", "Settings"), tile("cheats", "World & Cheats")], [tile("sort_inv", "Sort"), tile("dump_chests", "Chests"), tile("mobs", "Spawn Mobs"), tile("presets", "Presets")]]; return sheet(rows, (240, 190))
def faces_():
    S = ground(1200, 300); d = ImageDraw.Draw(S)
    for i in range(10): im = Image.open(f"{RP}/textures/ui/qol_faces_{i + 1:02d}.png").convert("RGBA").resize((232, 174), Image.LANCZOS); im = im.resize((116, 87), Image.LANCZOS); x, y = 60 + i % 5 * 220, 18 + i // 5 * 140; S.paste(im, (x, y), im); words(d, (x + 58, y + 104), f"{(i + 1) * 25} points", 14)
    return S
def ufo():
    S = ground(1200, 560); d = ImageDraw.Draw(S); b = Image.new("RGBA", S.size); q = ImageDraw.Draw(b); q.polygon([(540, 200), (660, 200), (710, 520), (490, 520)], fill=(90, 240, 120, 90)); q.polygon([(570, 200), (630, 200), (650, 520), (550, 520)], fill=(190, 255, 200, 90)); u = mob("ufo", size=(460, 300), yaw=0, pitch=2); S.paste(u, (370, 0), u); S.paste(b, (0, 0), b)
    W = dict(alien_gun=("glasses",), alien_dome=("kippa",), alien_cat=("blood",))
    for i, (n, x, y, s) in enumerate((("alien_dome", 555, 330, 90), ("alien_gun", 250, 360, 170), ("alien_cat", 420, 390, 140), ("alien_gun", 760, 350, 180), ("alien_cat", 930, 390, 140), ("alien_dome", 90, 380, 150))): im = mob(n, size=(s, s), yaw=(20, -25)[i % 2], hide=bare(n)); S.paste(im, (x, y), im)
    return S
def bare(n): return ("tamed",)          # the bone a tame alien's gear hangs on (render_controllers/qol_alien_*.json)
def act_(n, name): return next(k for k, v in M.client(n)["animations"].items() if str(v).endswith(f".{name}"))          # the key of a clip by its name: the bosses number theirs
BLOWN, WHOLE = tuple(p + x + "_" + q for p in ("jb",) for x in "croj" for q in "lr"), tuple(f"jw{x}_{q}" for x in "cr" for q in "lr")
def ares():
    """his three states, and what comes out of him"""
    e, n, b = "ares_engine", "ares_abomination", "ares_phoenix"; return sheet([[one(e, "War Engine Ares", clip=act_(e, "idle"), hide=BLOWN, yaw=-40), one(e, "his mouth is open", clip=act_(e, "roar"), t=1.5, hide=WHOLE, yaw=-40)], [one(n, "Forgotten Abomination", clip=act_(n, "run"), t=.2, yaw=-40), one(b, "Black Phoenix", clip=act_(b, "beats"), t=.05, yaw=-40, pitch=20)]], (470, 330))
def phoenix():
    """on its nest, in the air, on its feet, and its egg"""
    b = "ares_phoenix"; return sheet([[one(b, "on its egg", clip=act_(b, "brood"), yaw=-50), one(b, "for whoever saved it", clip=act_(b, "bow"), yaw=-50), one(b, "for everybody else", clip=act_(b, "threat"), t=1.1, yaw=-40)], [one(b, "gliding", clip=act_(b, "soar"), yaw=-35, pitch=35), one(b, "a beat of the wings", clip=act_(b, "beats"), t=.05, yaw=-60), icon("qol_phoenix_egg", "Phoenix Egg")]], (390, 290))
def relics(): return sheet([[icon("qol_phoenix_down", "Phoenix Down"), icon("qol_foreskin_necklace", "Necklace"), icon("qol_tantalum_upgrade", "Tantalum Upgrade"), icon("qol_martian_exo_helmet", "Martian exo"), icon("qol_martian_exo_chestplate", "armour"), icon("qol_martian_exo_leggings", ""), icon("qol_martian_exo_boots", ""), icon("qol_tantalum_sword", "sword"), icon("qol_tantalum_axe", "axe")]], (150, 170))
def nyar():
    r = [one("nyarlathotep_phase1", "the mummy", yaw=35, pitch=10, clip="a0"), one("nyarlathotep_phase2", "the worm wears the skull", yaw=35, pitch=10, clip="a0"), one("nyarlathotep_phase3", "carried by ropes", yaw=35, pitch=12, clip="a0"), one("nyarlathotep_phase4", "the tower", yaw=35, pitch=12, clip="a0"), one("nyarlathotep_heir", "the small skull that must be fed", yaw=50, pitch=12, clip="a0"), one("nyarlathotep_grown", "fed enough: another tower", yaw=35, pitch=12, clip="a0")]; return sheet([r[:3], r[3:]], (460, 460))
def hydra():
    r = [one("hydra_1", "whole, sewn shut", yaw=50, pitch=16, clip="a0"), one("hydra_2", "the mouth opens four ways", yaw=50, pitch=16, clip="a0"), one("hydra_3", "two heads", yaw=40, pitch=18, clip="a0"), one("hydra_4", "laid open", yaw=40, pitch=24, clip="a0")]; return sheet([r[:2], r[2:]], (700, 440))
def humbaba():
    r = [one("humbaba_phase0", "on his post", yaw=8, pitch=4), one("humbaba_phase1", "the Starved", yaw=20), one("humbaba_phase2", "the Flayed", yaw=20), one("humbaba_phase3", "the Held", yaw=20), one("humbaba_phase4", "Humbaba", yaw=20)]; return sheet([r], (300, 420))
def where():
    """who lives where, out of the spawn rules themselves"""
    B = {"desert": "desert", "savanna": "savanna", "plains": "plains", "forest": "forest", "jungle": "jungle", "swamp": "swamp", "taiga": "taiga", "beach": "beach", "ocean": "ocean", "mesa": "badlands"}; who = {b: [] for b in B}
    for f in sorted(glob.glob(ROOT + "/QoL_BP/spawn_rules/*.json")):
        t = open(f).read(); n = os.path.basename(f)[:-5]; p = f"{RP}/textures/ui/tome/{n}.png"
        for b in B:
            if f'"{b}"' in t and os.path.exists(p): who[b].append(p)
    m = max(map(len, who.values())); c = 74; S = ground(130 + m * c, len(B) * c + 8); d = ImageDraw.Draw(S)
    for j, (b, l) in enumerate(who.items()):
        words(d, (118, 8 + j * c + c // 2), B[b], 17, anchor="rm")
        for i, p in enumerate(l): im = Image.open(p).convert("RGBA").resize((c - 6, c - 6), Image.LANCZOS); S.paste(im, (130 + i * c, 8 + j * c), im)
    return S
def overlays():
    import importlib.util; s = importlib.util.spec_from_file_location("screen", H + "/overlay/screen.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); S = Image.new("RGB", (1284, 356), INK); base = Image.open(OUT + "/zoo_safari.jpg").convert("RGB")
    for i, what in enumerate((8, 110, "f")):
        im = Image.new("RGB", (640, 360), (120, 160, 210)); im.paste((96, 140, 70), (0, 190, 640, 360)); (m.face(im, 0) if what == "f" else m.hands(im, what)); im = im.resize((424, 238), Image.LANCZOS); S.paste(im, (i * 430, 60)); d = ImageDraw.Draw(S); words(d, (i * 430 + 212, 30), ("idle: a drink", "idle: a smoke", "saved from a deadly fall")[i], 20)
    return S.crop((0, 0, 1284, 310))
MEGA = [("look_diprotodon_adult", "Diprotodon"), ("look_megatherium_adult", "Megatherium"), ("look_thylacoleo_adult", "Thylacoleo"), ("look_whollydooleya_adult", "Whollydooleya"), ("look_palorchestes_adult", "Palorchestes"), ("look_pangolin_adult", "giant pangolin"), ("look_echidna_adult", "giant echidna")]
CLAW = ["chupacabra", "gigantoraptor", "deinocheirus", "maip", "saurophaganax", "therizinosaurus", "baryonyx"]
PICTURES = {
    "solifuge": lambda: sheet([coats("solifuge", ["", "", ""])]), "scorpion": lambda: sheet([coats("scorpion", ["", "", ""])]), "amblypygid": lambda: sheet([coats("amblypygid", ["", "", ""], pitch=30)]), "uropygid": lambda: sheet([coats("uropygid", ["", "", ""], pitch=26)]),
    "mantis": lambda: sheet([coats("mantis", ["female", "", ""]), coats("mantis_male", ["male", "", ""])]), "sea_mounts": lambda: sheet([[one("mosasaur", "Mosasaur"), one("elasmosaur", "elasmosaur"), one("hatzegopteryx", "Hatzegopteryx")], coats("jaekelopterus", ["Jaekelopterus", "", ""], pitch=24)]),
    "anomalocaris": lambda: sheet([[one("anomalocaris", "", pitch=22), one("anomalocaris", "", yaw=130, pitch=30)]], (420, 300)), "flying_chests": lambda: sheet([[one("pelican", "pelican"), one("pelican", "", yaw=120), one("frigatebird", "frigatebird"), one("frigatebird", "", yaw=140, pitch=30)]]), "kangaroo": lambda: sheet([[one("kangaroo", ""), one("kangaroo", "", yaw=-30), one("kangaroo", "", yaw=150)]]),
    "alien_pets": lambda: sheet([[one("alien_gun", "gun alien: glasses", yaw=20), one("alien_dome", "dome alien: Kippa", yaw=20), one("alien_cat", "cat alien: Dead Bat", yaw=20)]]), "aliens": lambda: sheet([[one("alien_gun", "gun alien", yaw=20, hide=bare("alien_gun")), one("alien_dome", "dome alien", yaw=20, hide=bare("alien_dome")), one("alien_cat", "cat alien", yaw=20, hide=bare("alien_cat"))]]),
    "megafauna": lambda: sheet([[dict(mob=n, coat=i, say=s if not i else "") for n, s in MEGA] for i in range(5)], (230, 190)), "kings": lambda: sheet([coats("look_therizinosaurus_canon", ["Therizinosaurus", ""]) + [one("look_therizinosaurus_cassowary", "cassowary")], coats("look_baryonyx_concept", ["Baryonyx", "", ""]) + [one("look_baryonyx_fossil_mix", "after the fossils")], [one("look_therizinosaurus_condor", "condor"), one("look_therizinosaurus_crane", "crane")]]),
    "insects": lambda: sheet([[one("look_beetle_adult", "dung beetle"), one("look_beetle_ball", "with its ball"), one("look_rhino_male", "rhinoceros beetle"), one("look_rhino_female", "female"), one("look_rhino_grub", "grub")], [one("look_termite_worker", "termite worker"), one("look_termite_jaws", "soldier"), one("look_termite_glue", "glue soldier"), one("look_termite_king", "king"), one("look_termite_queen", "queen")]], (240, 200)),
    "seagull": lambda: sheet([[one("seagull", ""), one("seagull", "", yaw=-40, pitch=24), one("seagull", "", yaw=140, pitch=30)]]), "lizards": lambda: sheet([[one("komodo", "Komodo dragon"), one("komodo", "", yaw=140, pitch=24), one("spitter", "Spitter"), one("spitter", "", yaw=-30)]]), "claws": lambda: sheet([[dict(mob=n, coat=i, say="" if i else n.capitalize()) for n in CLAW] for i in range(3)], (230, 190)),
    "small_beasts": lambda: sheet([[one("mosasaur", "Mosasaur", yaw=-35, pitch=22), one("elasmosaur", "Elasmosaur", yaw=-35, pitch=26), one("hatzegopteryx", "Hatzegopteryx", yaw=-25)], [one("sharovipteryx", "Sharovipteryx", pitch=30), one("sharovipteryx", "1 in 20", coat=1, pitch=30), one("microraptor", "Microraptor")]]), "shrew": lambda: sheet([[one("shrew", "shrew"), *coats("mixopterus", ["Mixopterus", "", ""], pitch=28)]]),
    "trilobite": lambda: sheet([[one("trilobite", "", pitch=30), one("trilobite", "", yaw=140, pitch=40)]], (420, 280)), "gliding": lambda: sheet([[one("microraptor", "", yaw=-30, pitch=-18), one("sharovipteryx", "", yaw=30, pitch=-24), one("sharovipteryx", "", coat=1, yaw=160, pitch=50)]]),
    "lurkers": lambda: sheet([[one("tree_lurker", "tree lurker", pitch=6), one("rock_troll", "rock troll", yaw=15), one("devils_horse", "devil's horse", pitch=26)]], (300, 300)), "idiots": lambda: sheet([[one("idiot", "", yaw=0, pitch=0), one("idiot", "", yaw=0, pitch=0), one("idiot", "", yaw=0, pitch=0)]], (220, 220)),
    "ants": lambda: sheet([[one("worker_ant", "worker"), one("soldier_ant", "soldier"), one("ant_queen", "queen"), one("ant_larva", "larva")]]), "astronauts": lambda: sheet([[tome("astronaut_husk", "husk"), tome("astronaut_parched", "parched")]], (320, 320)), "ages": ages, "where": where, "living_land": lambda: sheet([[tile("ecosystem", "the living land"), tile("density", "how many"), tile("spawn_roll", "what turns up"), tile("clear_wild", "send the wild ones away")]], (260, 180)),
    "tome": lambda: sheet([[icon("qol_tome", "the Tome"), *[tome(n, s) for n, s in (("look_therizinosaurus_canon", "Therizinosaurus"), ("look_baryonyx_concept", "Baryonyx"), ("scorpion", "scorpion"), ("kangaroo", "kangaroo"))]], [tome(n, s) for n, s in (("solifuge", "solifuge"), ("mosasaur", "Mosasaur"), ("mantis", "mantis"), ("trilobite", "trilobite"), ("pelican", "pelican"))]], (230, 220)),
    "whistle": lambda: sheet([[icon("qol_copper_whistle", "copper"), icon("qol_gold_whistle", "gold"), icon("qol_reins", "the reins of a mount")]], (260, 200)), "boogie": lambda: sheet(dancers(), (270, 230)), "coltan": lambda: sheet([[icon("qol_raw_coltan", "raw coltan"), icon("qol_tantalum", "tantalum"), icon("qol_tantalum_nugget", "nugget"), pic("QoL_RP/textures/blocks/qol_return_pad.png", "Martian Beacon")], [pic(f"QoL_RP/textures/blocks/qol_{n}.png", s) for n, s in (("coltan_ore", "coltan ore"), ("red_terracotta_iron_ore", "iron ore"), ("white_terracotta_gold_ore", "gold ore"), ("brown_terracotta_redstone_ore", "redstone ore"))]], (240, 190)),
    "foreskin": lambda: sheet([[icon("qol_foreskin", "Foreskin"), icon("qol_foreskin_painting", "Painting"), icon("totem", "Necklace"), icon("qol_kippa", "Kippa")], [icon("qol_regen_potion", "Regeneration Potion"), icon("qol_splash_regen_potion", "splash"), icon("qol_communion", "Communion"), icon("qol_dark_pact", "Dark Pact")]], (240, 190)), "radio": lambda: sheet([[dict(block=("qol_radio", "qol_radio"), say="radio block"), icon("qol_portable_radio", "portable radio")]], (300, 260)),
    "worm": lambda: sheet([[one("poop_worm", "crawls", clip="crawl", yaw=60), one("poop_worm", "draws back", clip="spring", t=1.0, yaw=70), one("poop_worm", "drinks", clip="feast", yaw=60), one("poop_worm", "goes under", clip="sink", t=1.5, yaw=60)]]), "humbaba": humbaba, "hydra": hydra, "nyar": nyar, "timer": lambda: sheet([[banner("chicken_jockey"), banner("chocolate_rain")], [banner("baal"), tile("crazyst", "Events & Chaos")]], (520, 200)), "war": ufo, "arack": lambda: sheet([[one("amblypygid", "whip spider"), one("uropygid", "whip scorpion", coat=1), one("solifuge", "solifuge", coat=1), one("scorpion", "scorpion")]], (330, 260)), "jockey": lambda: sheet([[banner("chicken_jockey")]], (640, 200)), "chocolate": lambda: sheet([[banner("chocolate_rain")]], (640, 240)), "baal": lambda: sheet([[banner("baal"), pic("QoL_RP/textures/ui/qol_baal.png")]], (460, 380)),
    "ares": ares, "phoenix": phoenix, "relics": relics,
    "hydra_egg": lambda: sheet([[icon("qol_hydra_egg", "Pale Hydra Spawn Egg")]], (300, 200)),
    "days": lambda: sheet([[banner("fuck_you_day", "Monday"), banner("dimensional_shift", "Tuesday"), banner("double_monster_day", "Thursday")]], (420, 250)), "faiths": lambda: sheet([[banner("science_day", "Wednesday: atheist"), banner("jumuah", "Friday: Muslim"), banner("sabbath", "Saturday: Jewish")], [banner("holy_sunday", "Sunday: Christian"), banner("black_sabbath", "Saturday night: Satanist")]], (400, 200)),
    "overlays": overlays, "meter": faces_, "order": order, "menu": tabs, "wheel": wheel, "minimap": minimap, "life": lambda: sheet([[tile("tools", "auto tool"), tile("harvest", "trees, veins, crops"), tile("fill", "fill tools"), tile("inventory", "refill"), tile("sort_inv", "sort")], [tile("dump_chests", "chests"), tile("hp", "health bars"), tile("night_vision", "night vision"), tile("durability", "durability"), tile("map_markers", "death trail")]], (220, 180)),
}
if __name__ == "__main__":
    for n in sys.argv[1:] or PICTURES:
        im = PICTURES[n]().convert("RGB"); im.save(f"{OUT}/f_{n}.webp", quality=88, method=6); print(n, im.size, os.path.getsize(f"{OUT}/f_{n}.webp") // 1024, "KB", flush=True)
