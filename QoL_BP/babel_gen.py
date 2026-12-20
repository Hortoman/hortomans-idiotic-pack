#!/usr/bin/env python3
"""Tower of Babel generator (docs/BABEL.md).  OFFLINE tool, pure Python, not part of the game logic.
Run from QoL_BP:  python3 babel_gen.py          writes the B1 test structures + worldgen JSON, then self-tests
                  python3 babel_gen.py --check  only self-tests the files already on disk
It writes .mcstructure files (little-endian NBT, format per Bedrock Wiki 'mcstructure') by hand: no libraries.
Nothing here is tested in game; the guesses are listed in HANDOFF (v2.2.1)."""
import json, os, struct, sys
from array import array

HERE = os.path.dirname(os.path.abspath(__file__))
BLOCK_VERSION = 18168865            # 1.21.60.33, the value the Bedrock Wiki gives for palette entries

# ---------------- little-endian NBT writer ----------------
END, BYTE, SHORT, INT, LONG, FLOAT, DOUBLE, BARR, STR, LIST, COMP, IARR = range(12)

def _s(v):
    b = v.encode("utf-8"); return struct.pack("<H", len(b)) + b

class T:                            # typed values
    def __init__(s, t, v): s.t, s.v = t, v
def i32(v): return T(INT, v)
def i8(v): return T(BYTE, v)
def string(v): return T(STR, v)
def lst(t, items): return T(LIST, (t, items))
def comp(d): return T(COMP, d)      # dict name -> T (insertion order kept)

def _payload(t):
    k, v = t.t, t.v
    if k == BYTE: return struct.pack("<b", v)
    if k == INT: return struct.pack("<i", v)
    if k == STR: return _s(v)
    if k == LIST:
        if isinstance(v, bytes): return v          # pre-built list payload (type byte + count + items): used for the big pieces
        et, items = v
        return struct.pack("<bi", et, len(items)) + b"".join(_payload(i) for i in items)
    if k == COMP:
        out = b""
        for name, val in v.items():
            out += struct.pack("<b", val.t) + _s(name) + _payload(val)
        return out + b"\x00"
    raise ValueError(k)

def nbt_file(root):                 # root compound with an empty name
    return struct.pack("<b", COMP) + _s("") + _payload(comp(root))

# ---------------- little-endian NBT reader (self-test only) ----------------
def read_nbt(b):
    pos = [0]
    def rd(fmt):
        n = struct.calcsize(fmt); v = struct.unpack_from(fmt, b, pos[0])[0]; pos[0] += n; return v
    def rstr():
        n = rd("<H"); s = b[pos[0]:pos[0] + n].decode(); pos[0] += n; return s
    def val(t):
        if t == BYTE: return rd("<b")
        if t == SHORT: return rd("<h")
        if t == INT: return rd("<i")
        if t == STR: return rstr()
        if t == LIST:
            et = rd("<b"); n = rd("<i")
            if et == INT:                                   # fast path (the ghost pieces hold 1.5 million ints per layer)
                a = array("i"); a.frombytes(b[pos[0]:pos[0] + 4 * n]); pos[0] += 4 * n; return list(a)
            return [val(et) for _ in range(n)]
        if t == COMP:
            d = {}
            while True:
                tt = rd("<b")
                if tt == 0: return d
                k = rstr(); d[k] = val(tt)
        raise ValueError("unsupported tag %d" % t)
    t = rd("<b"); rstr(); return val(t)

# ---------------- structures ----------------
def block(name, **states):
    st = {}
    for k, v in states.items():
        st[k] = i8(v) if isinstance(v, bool) else i32(v) if isinstance(v, int) else string(v)
    return dict(name=name, states=st)

AIR = block("minecraft:air")
GOLD = block("minecraft:gold_block")
LAPIS = block("minecraft:lapis_block")
REDSTONE = block("minecraft:redstone_block")

class Piece:
    def __init__(self, sx, sy, sz):
        self.size = (sx, sy, sz)
        self.cells = {}             # (x,y,z) -> palette entry; missing = VOID (-1, keeps the world)
        self.entities = {}          # (x,y,z) -> block entity compound (dict of T)
    def set(self, x, y, z, b): self.cells[(x, y, z)] = b
    def fill(self, x0, y0, z0, x1, y1, z1, b):
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                for z in range(z0, z1 + 1): self.set(x, y, z, b)
    def data(self):
        sx, sy, sz = self.size
        pal, idx = [], {}
        def pid(b):
            key = json.dumps(b["name"]) + json.dumps({k: [v.t, v.v] for k, v in b["states"].items()}, sort_keys=True)
            if key not in idx: idx[key] = len(pal); pal.append(b)
            return idx[key]
        flat = []
        for x in range(sx):
            for y in range(sy):
                for z in range(sz):          # x slowest, z fastest (Bedrock Wiki: last coordinate fastest)
                    b = self.cells.get((x, y, z)); flat.append(-1 if b is None else pid(b))
        pos = {}
        for (x, y, z), ent in self.entities.items():
            pos[str((x * sy + y) * sz + z)] = comp({"block_entity_data": comp(ent)})   # key = flat POSITION index (guess, see HANDOFF)
        palette = lst(COMP, [comp({"name": string(b["name"]), "states": comp(b["states"]), "version": i32(BLOCK_VERSION)}) for b in pal])
        root = {
            "format_version": i32(1),
            "size": lst(INT, [i32(sx), i32(sy), i32(sz)]),
            "structure_world_origin": lst(INT, [i32(0), i32(0), i32(0)]),
            "structure": comp({
                "block_indices": lst(LIST, [lst(INT, [i32(v) for v in flat]), lst(INT, [i32(-1)] * len(flat))]),
                "entities": lst(COMP, []),
                "palette": comp({"default": comp({"block_palette": palette, "block_position_data": comp(pos)})}),
            }),
        }
        return nbt_file(root)

def jigsaw(piece, x, y, z, facing, name, target, pool, final):
    """facing_direction 0 down 1 up 2 north 3 south 4 west 5 east (standard Bedrock numbering: GUESS for jigsaw)."""
    piece.set(x, y, z, block("minecraft:jigsaw", facing_direction=facing, rotation=0))
    piece.entities[(x, y, z)] = {
        "id": string("JigsawBlock"), "isMovable": i8(1), "x": i32(x), "y": i32(y), "z": i32(z),
        "name": string(name), "target": string(target), "target_pool": string(pool),
        "joint": string("rollable"), "final_state": string(final),
    }

def test_piece():                   # 16 x 24 x 16: gold floor, lapis pillar, AIR block west, VOID block east
    p = Piece(16, 24, 16)
    p.fill(0, 0, 0, 15, 0, 15, GOLD)
    p.fill(7, 1, 7, 8, 20, 8, LAPIS)
    p.fill(7, 21, 7, 8, 22, 8, REDSTONE)
    p.fill(0, 1, 4, 5, 6, 11, AIR)  # west: explicit air (does it carve the ground?)
    # east x 10..15 is simply not set = void (does the ground stay?)
    return p

def pair_pieces():
    a, b = Piece(8, 8, 8), Piece(8, 8, 8)
    a.fill(0, 0, 0, 7, 7, 7, GOLD); b.fill(0, 0, 0, 7, 7, 7, LAPIS)
    jigsaw(a, 7, 1, 3, 5, "qol:pair_out", "qol:pair_in", "qol:babel_pair_tail", "minecraft:emerald_block")
    jigsaw(b, 0, 1, 3, 4, "qol:pair_in", "minecraft:empty", "minecraft:empty", "minecraft:emerald_block")
    return a, b

class Big:
    """Array-backed piece for the 64 x 384 x 64 ghost pieces (the dict-backed Piece is too slow for 1.5 million cells)."""
    def __init__(self, sx, sy, sz):
        self.size = (sx, sy, sz); self.arr = array("i", [-1]) * (sx * sy * sz)
        self.pal, self.idx, self.entities = [], {}, {}
    def pid(self, b):
        key = json.dumps(b["name"]) + json.dumps({k: [v.t, v.v] for k, v in b["states"].items()}, sort_keys=True)
        if key not in self.idx: self.idx[key] = len(self.pal); self.pal.append(b)
        return self.idx[key]
    def fill(self, x0, y0, z0, x1, y1, z1, b):
        sx, sy, sz = self.size; v = self.pid(b); run = array("i", [v]) * (z1 - z0 + 1)
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                o = (x * sy + y) * sz; self.arr[o + z0:o + z1 + 1] = run
    def set(self, x, y, z, b): self.fill(x, y, z, x, y, z, b)
    def data(self):
        sx, sy, sz = self.size; n = sx * sy * sz
        pos = {str((x * sy + y) * sz + z): comp({"block_entity_data": comp(ent)}) for (x, y, z), ent in self.entities.items()}
        palette = lst(COMP, [comp({"name": string(b["name"]), "states": comp(b["states"]), "version": i32(BLOCK_VERSION)}) for b in self.pal])
        head = struct.pack("<bi", INT, n)
        layer0 = T(LIST, head + self.arr.tobytes()); layer1 = T(LIST, head + array("i", [-1]).tobytes() * n)
        root = {"format_version": i32(1), "size": lst(INT, [i32(sx), i32(sy), i32(sz)]),
                "structure_world_origin": lst(INT, [i32(0), i32(0), i32(0)]),
                "structure": comp({"block_indices": T(LIST, struct.pack("<bi", LIST, 2) + _payload(layer0) + _payload(layer1)),
                                   "entities": lst(COMP, []),
                                   "palette": comp({"default": comp({"block_palette": palette, "block_position_data": comp(pos)})})})}
        return nbt_file(root)

# ---- B2 ghost Babel: the real 3 x 3 layout, each piece a plain coloured frame (docs/BABEL.md B2) ----
STONE_BRICKS = block("minecraft:stone_bricks")
def conc(c): return block("minecraft:%s_concrete" % c)
# role -> (colour, jigsaw sides it carries). Centre starts; the four edge pieces hang off it; each corner hangs off an east / west piece.
GHOST_ROLES = {"c": "yellow", "n": "blue", "e": "red", "s": "green", "w": "purple",
               "ne": "orange", "se": "pink", "sw": "cyan", "nw": "white"}
SIDE = {"n": (2, 0, -1), "s": (3, 0, 1), "w": (4, -1, 0), "e": (5, 1, 0)}     # facing_direction, dx, dz (north is -z)
OPPOSITE = {"n": "s", "s": "n", "w": "e", "e": "w"}
GHOST_TREE = {"c": ["n", "e", "s", "w"], "e": ["n", "s"], "w": ["n", "s"]}      # piece role -> sides that carry a jigsaw to a child
CHILD = {("c", "n"): "n", ("c", "e"): "e", ("c", "s"): "s", ("c", "w"): "w",
         ("e", "n"): "ne", ("e", "s"): "se", ("w", "n"): "nw", ("w", "s"): "sw"}
PARENT_SIDE = {"n": "s", "e": "w", "s": "n", "w": "e", "ne": "s", "se": "n", "nw": "s", "sw": "n"}   # which side of a child faces its parent
JIG_Y = 8                                                                      # same height in every piece, above the floor ring

def ghost_piece(role, W, H, tag, solo=False):
    p = Big(W, H, W); col = conc(GHOST_ROLES[role]); m = W // 2
    top = H - 1
    for (x0, x1, z0, z1) in ((0, W - 1, 0, 1), (0, W - 1, W - 2, W - 1), (0, 1, 0, W - 1), (W - 2, W - 1, 0, W - 1)):   # perimeter rings: floor, top and every 64 levels
        for y in list(range(0, 2)) + list(range(top - 1, top + 1)) + list(range(63, H - 1, 64)):
            p.fill(x0, y, z0, x1, y, z1, col)
    for (x0, z0) in ((0, 0), (W - 2, 0), (0, W - 2), (W - 2, W - 2)):          # four full-height corner pillars (2 x 2): shows the exact extent
        p.fill(x0, 0, z0, x0 + 1, top, z0 + 1, col)
    if role == "c":
        p.fill(2, 0, 2, W - 3, 0, W - 3, STONE_BRICKS)                          # floor slab at the very bottom
        p.fill(2, 1, 2, W - 3, 200, W - 3, AIR)                                 # the pit: explicit air, 60 x 200 x 60 (does it carve the ground? R3)
        p.fill(m - 1, 1, m - 1, m, 70, m, GOLD)                                 # a gold pillar 70 high in the middle (visible from the rim)
    sides = [] if solo else list(GHOST_TREE.get(role, []))
    if role in PARENT_SIDE and not solo: sides.append(PARENT_SIDE[role])
    for sd in sides:
        f, dx, dz = SIDE[sd]; x = {-1: 0, 0: m, 1: W - 1}[dx]; z = {-1: 0, 0: m, 1: W - 1}[dz]
        if sd == PARENT_SIDE.get(role):          # the receiving jigsaw: points at the parent
            name, target, pool = "qol:g%s_in" % tag + role, "minecraft:empty", "minecraft:empty"
        else:                                    # a sending jigsaw: asks for the child piece
            child = CHILD[(role, sd)]
            name, target, pool = "qol:g%s_%s%s" % (tag, role, sd), "qol:g%s_in%s" % (tag, child), "qol:ghost%s_%s" % (tag, child)
        jig = (x, JIG_Y, z)
        p.fill(*jig, *jig, block("minecraft:jigsaw", facing_direction=f, rotation=0))
        p.entities[jig] = {"id": string("JigsawBlock"), "isMovable": i8(1), "x": i32(x), "y": i32(JIG_Y), "z": i32(z),
                           "name": string(name), "target": string(target), "target_pool": string(pool),
                           "joint": string("rollable"), "final_state": string("minecraft:emerald_block")}
    return p

GHOST_SIZES = {"64": (64, 384), "63": (63, 383)}     # the documented limit says "smaller than 64 x 384 x 64": test both readings

# ---------------- worldgen JSON ----------------
FV = "1.21.20"
SURFACE = dict(heightmap_projection="world_surface", start_height={"type": "constant", "value": {"absolute": -3}})
HIGH = dict(heightmap_projection="none", start_height={"type": "constant", "value": {"absolute": 90}})
def biome(tag): return [{"test": "has_biome_tag", "operator": "==", "value": tag}]
FULL = dict(terrain_adaptation="none", max_distance_from_center=80, liquid_settings="apply_waterlogging")
# Diagnosis matrix (2.2.2): every variant differs from t_a in ONE setting. id suffix -> (folder, piece, extra fields)
VARIANTS = {}      # 2.2.5: B1 is closed (single piece and jigsaw pair both generated in his world), so no test variant generates any more.
# 2.2.5 B2: the two ghost structures. Bottom of the piece at world Y -64, independent of the terrain; max distance 128 (the documented maximum).
GHOST = dict(heightmap_projection="none", start_height={"type": "constant", "value": {"absolute": -64}},
             terrain_adaptation="none", max_distance_from_center=128, liquid_settings="apply_waterlogging",
             biome_filters=biome("overworld"))
# 2.2.4: the 2.2.2 matrix (t_a, t_c, t_d, t_e, t_f) proved that generation works (floating t_d / t_e were seen); only these two stay.
def structure_json(ident, pool, extra):
    body = {"description": {"identifier": ident}, "step": "surface_structures", "max_depth": 3, "start_pool": pool}
    body.update(extra)
    return {"format_version": FV, "minecraft:jigsaw": body}
def pool_json(ident, loc):
    return {"format_version": FV, "minecraft:template_pool": {
        "description": {"identifier": ident},
        "elements": [{"element": {"element_type": "minecraft:single_pool_element", "location": loc, "projection": "rigid"}, "weight": 1}]}}
def set_json(ident, struct_id, salt, spacing=40, separation=12):
    return {"format_version": FV, "minecraft:structure_set": {
        "description": {"identifier": ident},
        "placement": {"type": "minecraft:random_spread", "salt": salt, "separation": separation, "spacing": spacing, "spread_type": "linear"},
        "structures": [{"structure": struct_id, "weight": 1}]}}

def write(path, data, mode="wb"):
    full = os.path.join(HERE, path); os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, mode) as f: f.write(data)

def build():
    import shutil
    for d in ("worldgen", "structures/qol"): shutil.rmtree(os.path.join(HERE, d), ignore_errors=True)
    write("structures/qol/babel_test_a.mcstructure", test_piece().data())         # kept: the Beta > Babel (test) buttons place these (Plan B)
    a, b = pair_pieces()
    write("structures/qol/babel_pair_a.mcstructure", a.data())
    write("structures/qol/babel_pair_b.mcstructure", b.data())
    def js(path, obj): write(path, json.dumps(obj, indent=2) + "\n", "w")
    if "--ghost" in sys.argv:        # the old ghost size tests are only built on request
        for tag, (W, H) in GHOST_SIZES.items():
            solo = tag == "63"
            for r in (["c"] if solo else list(GHOST_ROLES)):
                write("structures/qol/ghost%s_%s.mcstructure" % (tag, r), ghost_piece(r, W, H, tag, solo).data())
    # 2.3.0: world generation places ONLY a buried marker (8 x 8 x 3 gold at Y -62..-60); babel.js finds it, loads the area and places the real tower
    # (one of three terrain variants) in ONE tick, so nothing is ever seen half built. See docs/BABEL.md.
    mk = Piece(8, 3, 8); mk.fill(0, 0, 0, 7, 2, 7, GOLD)
    write("structures/qol/babel_marker.mcstructure", mk.data())
    js("worldgen/template_pools/babel_marker.json", pool_json("qol:babel_marker", "qol/babel_marker"))
    js("worldgen/structures/babel.json", structure_json("qol:babel", "qol:babel_marker", dict(MARKER)))
    js("worldgen/structure_sets/babel.json", {"format_version": FV, "minecraft:structure_set": {
        "description": {"identifier": "qol:babel_set"},
        "placement": {"type": "minecraft:random_spread", "salt": 20261906, "separation": 12, "spacing": 40, "spread_type": "linear"},
        "structures": [{"structure": "qol:babel", "weight": 1}]}})
    import subprocess
    for tag, rim in BABEL_VARIANTS:           # one process per variant (babel_calc reads BABEL_RIM at import)
        env = dict(os.environ, BABEL_RIM=str(rim))
        subprocess.run([sys.executable, os.path.join(HERE, "babel_tower.py"), "--emit", tag], check=True, env=env, cwd=HERE)

BABEL_VARIANTS = [("babela", 64), ("babelb", 88), ("babelc", 112)]      # rim Y (babel.js VARIANTS): same tower (38 storeys, Y -64..319), the pit is 128 / 152 / 176 deep and always reaches Y -64
MARKER = dict(heightmap_projection="none", start_height={"type": "constant", "value": {"absolute": -62}},
              terrain_adaptation="none", max_distance_from_center=16, liquid_settings="apply_waterlogging", biome_filters=biome("overworld"))

# ---------------- self-test ----------------
def check_structure(path, expect_size):
    root = read_nbt(open(os.path.join(HERE, path), "rb").read())
    sx, sy, sz = root["size"]; assert (sx, sy, sz) == expect_size, (path, root["size"])
    n = sx * sy * sz
    st = root["structure"]; layers = st["block_indices"]
    assert len(layers) == 2 and all(len(l) == n for l in layers), path
    pal = st["palette"]["default"]["block_palette"]
    assert all(-1 <= v < len(pal) for v in layers[0]), path
    assert all(v == -1 for v in layers[1]), path
    for k in st["palette"]["default"]["block_position_data"]:
        assert 0 <= int(k) < n and layers[0][int(k)] != -1, (path, k)
    return root, pal

def ghost_selftest():
    def cell(root, pal, x, y, z):
        sx, sy, sz = root["size"]; v = root["structure"]["block_indices"][0][(x * sy + y) * sz + z]
        return None if v == -1 else pal[v]["name"]
    for tag, (W, H) in GHOST_SIZES.items():
        if not os.path.exists(os.path.join(HERE, "structures/qol/ghost%s_c.mcstructure" % tag)): continue
        for r in (["c"] if tag == "63" else list(GHOST_ROLES)):
            root, pal = check_structure("structures/qol/ghost%s_%s.mcstructure" % (tag, r), (W, H, W))
            col = "minecraft:%s_concrete" % GHOST_ROLES[r]
            assert cell(root, pal, 0, 0, 0) == col and cell(root, pal, W - 1, H - 1, W - 1) == col, (tag, r)     # pillars reach the full extent
            assert cell(root, pal, 0, H // 2, 0) == col and cell(root, pal, W // 2, H // 2, W // 2) in (None, "minecraft:air", "minecraft:gold_block"), (tag, r)
            nj = len(root["structure"]["palette"]["default"]["block_position_data"])
            want = 0 if tag == "63" else {"c": 4, "e": 3, "w": 3}.get(r, 1)
            assert nj == want, (tag, r, nj, want)
            if r == "c":
                assert cell(root, pal, 10, 5, 10) == "minecraft:air" and cell(root, pal, 10, 0, 10) == "minecraft:stone_bricks"
    # every jigsaw of the tower set (and of the ghost64 set when present) must find its partner: sender target = receiver name, pool exists
    for tag in ("ghost64", "babel"):
        if not os.path.exists(os.path.join(HERE, "structures/qol/%s_c.mcstructure" % tag)): continue
        names = {}; targets = []
        for r in GHOST_ROLES:
            root, pal = check_structure("structures/qol/%s_%s.mcstructure" % (tag, r), (64, 384, 64))
            for ent in root["structure"]["palette"]["default"]["block_position_data"].values():
                e = ent["block_entity_data"]; names[e["name"]] = r
                if e["target"] != "minecraft:empty": targets.append((r, e["target"], e["target_pool"]))
        assert len(targets) == 8, len(targets)
        for r, t, pool in targets:
            assert t in names and pool == "qol:%s_%s" % (tag, names[t]), (r, t, pool)
        assert len(set(t for _, t, _ in targets)) == 8       # every non-centre piece is requested exactly once (no overlaps)
        print("self-test %s: OK (9 pieces of 64 x 384 x 64, 8 jigsaw links resolve, each piece requested once)" % tag)

def selftest():
    r, pal = check_structure("structures/qol/babel_test_a.mcstructure", (16, 24, 16))
    names = [p["name"] for p in pal]; assert set(names) == {"minecraft:gold_block", "minecraft:lapis_block", "minecraft:redstone_block", "minecraft:air"}, names
    flat = r["structure"]["block_indices"][0]
    def at(x, y, z): return pal[flat[(x * 24 + y) * 16 + z]]["name"] if flat[(x * 24 + y) * 16 + z] != -1 else None
    assert at(0, 0, 0) == "minecraft:gold_block" and at(7, 10, 7) == "minecraft:lapis_block" and at(7, 21, 8) == "minecraft:redstone_block"
    assert at(2, 3, 6) == "minecraft:air" and at(12, 3, 6) is None and at(0, 10, 0) is None
    for f in ("a", "b"):
        r, pal = check_structure("structures/qol/babel_pair_%s.mcstructure" % f, (8, 8, 8))
        assert len(r["structure"]["palette"]["default"]["block_position_data"]) == 1
        j = [p for p in pal if p["name"] == "minecraft:jigsaw"]; assert len(j) == 1 and j[0]["states"]["rotation"] == 0
    ghost_selftest()
    r, pal = check_structure("structures/qol/babel_marker.mcstructure", (8, 3, 8)); assert [p["name"] for p in pal] == ["minecraft:gold_block"]
    for tag, rim in BABEL_VARIANTS:
        for role in ("c", "n", "s", "w", "e", "nw", "ne", "sw", "se"):
            root, pal = check_structure("structures/qol/%s_%s.mcstructure" % (tag, role), (64, 384, 64))
            assert not root["structure"]["palette"]["default"]["block_position_data"], (tag, role)     # no jigsaw blocks any more
    ids = set()
    for d in ("structures", "template_pools", "structure_sets", "jigsaw_structures"):
        if not os.path.isdir(os.path.join(HERE, "worldgen", d)): continue
        for fn in sorted(os.listdir(os.path.join(HERE, "worldgen", d))):
            o = json.load(open(os.path.join(HERE, "worldgen", d, fn)))
            body = [v for k, v in o.items() if k.startswith("minecraft:")][0]
            ident = body["description"]["identifier"]; assert ident not in ids, ident; ids.add(ident)
            if "elements" in body:
                loc = body["elements"][0]["element"]["location"]; assert os.path.exists(os.path.join(HERE, "structures", loc + ".mcstructure")), loc
    for d in ("structures", "jigsaw_structures"):
        if not os.path.isdir(os.path.join(HERE, "worldgen", d)): continue
        for fn in os.listdir(os.path.join(HERE, "worldgen", d)):
            o = json.load(open(os.path.join(HERE, "worldgen", d, fn)))["minecraft:jigsaw"]; assert o["start_pool"] in ids, o["start_pool"]
    print("babel_gen self-test: OK (%d identifiers, all pieces read back, pool and file references resolve)" % len(ids))

if __name__ == "__main__":
    if "--check" not in sys.argv: build()
    selftest()
