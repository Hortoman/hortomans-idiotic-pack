#!/usr/bin/env python3
"""Tower of Babel generator: writes the nine .mcstructure pieces, the worldgen JSON and babel_rooms.js, then self-tests.
Run from QoL_BP:  python3 babel_gen.py          build and self-test
                  python3 babel_gen.py --check  self-test the files already on disk
The .mcstructure files (little-endian NBT) are written by hand. Nothing here is tested in game."""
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

ROLE_RC = {"c": (1, 1), "n": (0, 1), "s": (2, 1), "w": (1, 0), "e": (1, 2), "nw": (0, 0), "ne": (0, 2), "sw": (2, 0), "se": (2, 2)}   # the nine pieces, (row, col); the same table is TOWER_ROLES in scripts/babel.js

def structure(ids, blocks):
    """ids: [x, y, z] of int32 indexes into `blocks` (-1 = leave the world as it is) -> .mcstructure bytes"""
    sx, sy, sz = ids.shape; n = ids.size; head = struct.pack("<bi", INT, n); void = b"\xff" * (4 * n)
    palette = lst(COMP, [comp({"name": string(b["name"]), "states": comp(b["states"]), "version": i32(BLOCK_VERSION)}) for b in blocks])
    return nbt_file({"format_version": i32(1), "size": lst(INT, [i32(v) for v in (sx, sy, sz)]), "structure_world_origin": lst(INT, [i32(0)] * 3),
        "structure": comp({"block_indices": T(LIST, struct.pack("<bi", LIST, 2) + _payload(T(LIST, head + ids.astype("<i4").tobytes(order="C"))) + _payload(T(LIST, head + void))), "entities": lst(COMP, []), "palette": comp({"default": comp({"block_palette": palette, "block_position_data": comp({})})})})})

# ---------------- worldgen JSON ----------------
FV = "1.21.20"
def biome(tag): return [{"test": "has_biome_tag", "operator": "==", "value": tag}]
# bottom of every piece at world Y -64, whatever the terrain
WORLD = dict(heightmap_projection="none", start_height={"type": "constant", "value": {"absolute": -64}}, terrain_adaptation="none",
             max_distance_from_center=128, liquid_settings="ignore_waterlogging",
             biome_filters=[{"any_of": biome("plains") + biome("desert") + biome("savanna")}])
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
    import babel_tower
    for d in ("worldgen", "structures/qol"): shutil.rmtree(os.path.join(HERE, d), ignore_errors=True)
    def js(path, obj): write(path, json.dumps(obj, indent=2) + "\n", "w")
    js("worldgen/template_pools/babel_c.json", pool_json("qol:babel_c", "qol/babel_c"))      # only the middle: the game never made the other eight (official server 1.26.71), the script places them
    js("worldgen/structures/babel.json", structure_json("qol:babel", "qol:babel_c", WORLD))
    js("worldgen/structure_sets/babel.json", set_json("qol:babel_set", "qol:babel", 20261906))
    babel_tower.emit()
    import mars_tomb
    mars_tomb.emit()
    import mars_hell
    mars_hell.emit(mars_tomb.surface_of(mars_hell))
    import mars_factory          # the factory of Ares on the rim of the canyon (T64)
    mars_factory.emit()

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

def selftest():
    for role in ROLE_RC:
        root, pal = check_structure("structures/qol/babel_%s.mcstructure" % role, (64, 384, 64))
        assert any(p["name"] == "minecraft:air" for p in pal) and not any("jigsaw" in p["name"] for p in pal), role      # the pit is air in the pieces: placing them opens it
    ids = set()
    for d in ("template_pools", "structure_sets", "structures"):
        for fn in sorted(os.listdir(os.path.join(HERE, "worldgen", d))):
            o = json.load(open(os.path.join(HERE, "worldgen", d, fn)))
            body = [v for k, v in o.items() if k.startswith("minecraft:")][0]
            ident = body["description"]["identifier"]; assert ident not in ids, ident; ids.add(ident)
            if "elements" in body:
                loc = body["elements"][0]["element"]["location"]; assert os.path.exists(os.path.join(HERE, "structures", loc + ".mcstructure")), loc
            if "start_pool" in body: assert body["start_pool"] in ids, body["start_pool"]
    print("babel_gen self-test: OK (%d identifiers, 9 pieces)" % len(ids))

if __name__ == "__main__":
    if "--check" not in sys.argv: build()
    selftest()
