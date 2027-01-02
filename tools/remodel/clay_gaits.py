"""Movement first: big animals as plain clay of a few leaning boxes, on the joints of their finished bodies, and gaits for them. No paint on purpose.
    python3 tools/remodel/clay_gaits.py DIR [thylacoleo diprotodon megatherium]
Leaves DIR/<animal>/ (clay body, clips, one tiny sheet) and DIR/<animal>_today/ (the same new clips beside today's body), ready for tools/ik/live.py, and prints how well the feet hold.
The joints and their turns at rest are read from QoL_RP, so each clip plays on the finished body too. Engine: pieces/quad.py. Why, and what was seen in the owner's clips: .synaptic/knowledge/building/flat-first.md
Boxes are in the numbers of the file: front -z, a lean > 0 lifts the rear end. Gaits are in the numbers of quad.py: turn x > 0 lifts the nose, and on a tail or the loins lets the rear down."""
import json, math, re, shutil, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path[:0] = [str(HERE / "pieces"), str(HERE), str(ROOT / "tools/megafauna/source")]
import numpy as np
from PIL import Image
from kit import M, Z, r, solid
import quad as Q
RP = ROOT / "QoL_RP"; cos = lambda u: math.cos(2 * math.pi * u)
# ---- clay: bone -> boxes (x0, x1, y0, y1, z0, z1, lean, tone). x0 = None: as wide on both sides. Left limbs only; the right ones are the same turned over
CLAY = {
"thylacoleo": ((176, 132, 96), {
    "loins": [(None, 8.4, 20.5, 38, -3, 16, 5, 0), (None, 7.4, 20, 37, 11, 27, -20, 0)], "chest": [(None, 8.8, 15.5, 36.5, -24, 2, 3, 0), (None, 7, 17, 33.5, -30, -19, 10, 0)], "neck": [(None, 6, 20.5, 35, -36, -20, -3, 0)],
    "head": [(None, 7, 26.5, 40, -45, -31, 4, 0), (None, 4.8, 27.5, 35.5, -52, -42, 8, 1), (None, 3, 33, 36, -52.6, -50, 0, 3), (5.9, 7.3, 33.8, 36.6, -43, -39.5, 0, 3), (-7.3, -5.9, 33.8, 36.6, -43, -39.5, 0, 3), (4, 7.4, 38, 42.6, -36, -33.5, 0, 1), (-7.4, -4, 38, 42.6, -36, -33.5, 0, 1)], "jaw": [(None, 4.6, 22.5, 27, -50, -33, -4, 1)], "fangs": [(1.2, 3, 25, 31, -48.5, -46.6, 0, 4), (-3, -1.2, 25, 31, -48.5, -46.6, 0, 4)],
    "tail0": [(None, 4.4, 29, 37.4, 22, 35, 0, 0)], "tail1": [(None, 3.7, 29.9, 37, 32.5, 43, 0, 0)], "tail2": [(None, 3.1, 30.6, 36.6, 41, 51, 0, 0)], "tail3": [(None, 2.5, 31.2, 36, 49, 59, 0, 0)], "tail4": [(None, 2, 31.6, 35.6, 57, 68, 0, 2)],
    "FL": [(4, 13, 13, 35, -22.5, -11, 0, 1)], "FL2": [(5.4, 11.8, 3, 18, -20.8, -12.8, 0, 1)], "FL3": [(4.4, 12.6, 0, 5.6, -29, -13, 0, 2)], "HL": [(4, 12.8, 12.5, 33.5, 7.5, 23, 0, 1)], "HL2": [(5.2, 10.8, 1.5, 16.5, 10.8, 18, 0, 1)], "HL3": [(4, 12, 0, 4.8, -1.5, 17.5, 0, 2)]}),
"diprotodon": ((168, 140, 104), {
    "body": [(None, 18.5, 20, 53, -35, -10, 9, 0), (None, 21, 17.5, 57, -16, 16, 0, 0), (None, 19.5, 19, 55, 10, 33, -8, 0)], "rump": [(None, 16, 22, 49, 25, 41, -12, 0)], "tail": [(None, 1.8, 30, 45, 36, 39, 8, 1)], "neck": [(None, 13, 26, 50.5, -47, -26, 3, 0)],
    "head": [(None, 12, 31, 50.5, -66, -40, 2, 0), (11, 12.6, 42, 45.5, -60, -56.5, 0, 3), (-12.6, -11, 42, 45.5, -60, -56.5, 0, 3)], "earL": [(6.8, 10.8, 49, 59, -48.5, -46, 0, 1)], "earR": [(-10.8, -6.8, 49, 59, -48.5, -46, 0, 1)], "nose": [(None, 10.5, 35, 48.5, -80, -62, 4, 2)], "lip1": [(None, 8, 25.5, 38, -80.5, -71, 0, 2)], "jaw": [(None, 9, 25.5, 32, -71, -44, 0, 1)],
    "FL": [(5.5, 18.8, 17.5, 41, -30, -14.5, 0, 1)], "FL2": [(6.2, 17.6, 5, 21, -28.6, -15.4, 0, 1)], "FL3": [(4.8, 18, 0, 7.5, -33, -12, 0, 2)], "HL": [(5.5, 21.5, 17, 43, 10.5, 29, 0, 1)], "HL2": [(6.4, 18, 5, 21.5, 13, 27.4, 0, 1)], "HL3": [(4.8, 18, 0, 7.5, 8.6, 27, 0, 2)]}),
"megatherium": ((158, 122, 88), {
    "body": [(None, 27.5, 36.5, 81, -4, 35, -1, 0), (None, 23, 39, 77, 28, 54, -17, 0)], "chest": [(None, 25, 37, 79, -38, 8, 3, 0), (None, 20.5, 40, 74.5, -64, -30, 8, 0)], "neck": [(None, 13.5, 46, 71, -85, -52, 3, 0)],
    "head": [(None, 11, 50, 69.5, -104, -78, 4, 0), (None, 7.6, 50.5, 65, -119, -98, 9, 1), (None, 4, 59, 63, -120, -117, 0, 3), (10, 11.6, 59.5, 63, -95, -91, 0, 3), (-11.6, -10, 59.5, 63, -95, -91, 0, 3)], "jaw": [(None, 7, 43, 50.5, -113, -82, -5, 1)], "tail0": [(None, 12, 47, 71, 41, 68, 0, 0)], "tail1": [(None, 10, 49, 69, 62, 85, 0, 0)], "tail2": [(None, 8, 51, 67, 79, 101, 0, 0)], "tail3": [(None, 5.6, 53.5, 64.5, 95, 121, 0, 2)],
    "FL": [(15.5, 31.5, 29, 71.5, -59.5, -41, 0, 1)], "FL2": [(16, 30, 7, 38, -59, -42, 0, 1)], "FL3": [(14, 31, 0, 12.5, -66, -42, 0, 2)], "CL00": [(16.2, 19, -4.6, -.8, -94, -58, 29, 4)], "CL10": [(21.6, 24.4, -4.6, -.8, -94, -58, 29, 4)], "CL20": [(26.8, 29.6, -4.6, -.8, -94, -58, 29, 4)], "HL": [(9.5, 32.5, 20, 71, 17, 46.5, 0, 1)], "HL2": [(10.5, 29.5, 4, 31, 17.4, 42, 0, 1)], "HL3": [(9.5, 29, 0, 10.5, 8, 44, 0, 2)]})}
def tones(c): c = np.array(c, float); return [c, c * .8, c * .5, np.array((30, 24, 24.)), np.array((232, 218, 184.))]
def swap(n): q = Q.SIDE.match(n); return q[1] + Q.OTHER[q[2] or q[4]] + (q[3] or q[5] or "") if q else n
def read(mob): return json.loads((RP / f"models/entity/look_{mob}_adult.geo.json").read_text())["minecraft:geometry"][0]
def clay(mob):
    """(geometry for the game, sheet, the same body for the engine)"""
    g = read(mob); base, parts = CLAY[mob]; B = {b["name"]: b for b in g["bones"]}; cubes = {n: list(v) for n, v in parts.items()}
    for n, v in parts.items():
        w = swap(n)
        if w != n and w not in cubes: cubes[w] = [(-b, -a, *q) for a, b, *q in v]
    need = set()
    for n in cubes:
        while n: need.add(n); n = B[n].get("parent")
    T = tones(base); sheet = np.zeros((16, 16 * 4, 4), np.uint8); sheet[..., 3] = 255
    for i, c in enumerate(T): sheet[:, i * 8:i * 8 + 8, :3] = c
    m = M(mob); bones = []
    for b in g["bones"]:
        n = b["name"]
        if n not in need: continue
        p, a = b["pivot"], b.get("rotation") or (0, 0, 0); k = swap(n); m.bone(k, swap(b["parent"]) if b.get("parent") else None, (-p[0], p[1], p[2]), [], rest=(-a[0], -a[1], a[2])); o = {x: y for x, y in b.items() if x in ("name", "parent", "pivot", "rotation")}; cs = []
        for i, (x0, x1, y0, y1, z0, z1, lean, tone) in enumerate(cubes.get(n, ())):
            x0 = -x1 if x0 is None else x0; c = {"origin": [x0, y0, z0], "size": [x1 - x0, y1 - y0, z1 - z0], "uv": {f: {"uv": [tone * 8 + 1, 1], "uv_size": [6, 6]} for f in ("north", "south", "east", "west", "up", "down")}}; box = [np.array((-x1, y0, z0), float), np.array((x1 - x0, y1 - y0, z1 - z0), float), solid(*T[tone]), {}]; mid = ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
            if lean: c["rotation"], c["pivot"] = [lean, 0, 0], list(mid); m.bone(f"_{k}{i}", k, (-mid[0], *mid[1:]), [box], rest=(-lean, 0, 0))
            else: m.b[k][2].append(box)
            cs.append(c)
        if cs: o["cubes"] = cs
        bones.append(o)
    return {"format_version": "1.12.0", "minecraft:geometry": [{"description": {"identifier": f"geometry.qol_clay_{mob}", "texture_width": 64, "texture_height": 16, "visible_bounds_width": 17, "visible_bounds_height": 15, "visible_bounds_offset": [0, 6, 0]}, "bones": bones}]}, sheet, m
LEGS = ("FL", "FR", "HL", "HR")
def rig(mob, m):
    kw = dict(thylacoleo=dict(front="chest", hind="loins", tail=[f"tail{i}" for i in range(5)]), diprotodon=dict(), megatherium=dict(front="chest", tail=[f"tail{i}" for i in range(4)]))[mob]
    return Q.Rig(m, {n: dict(bones=(n, n + "2", n + "3"), least=dict(megatherium=14., thylacoleo=6.).get(mob, 9.)) for n in LEGS}, unit=32, **kw)
# ---- gaits. u: share of the stride; the first hind foot lands at 0
def gallop(g, sec, blocks, seq, duty, pitch, flex, hop, head, tail, S, B={}, reach={}, sway=0., trunk=("chest", "loins"), lag=.06, N=60):
    """pitch: (degrees, when the nose is highest) · flex: (degrees the loins tuck, degrees the chest drops, when the back is most bent) · hop: [(units, when)] one for each moment in the air · head: (share of the trunk's turns that neck and head undo, units late)
    tail: (degrees at the root, when it is highest, more for each joint, later for each joint)"""
    tilt = lambda u: pitch[0] * cos(u - pitch[1]); bend = lambda u: cos(u - flex[2])
    def body(t):
        u = t / sec; o = dict(pitch=tilt(u), y=sum(h * max(0., cos((u - w + .5) % 1 - .5)) ** 2 for h, w in hop) + S.get("sit", 0.), fly=sum(.35 * h * max(0., cos(u - w)) ** 4 for h, w in hop), roll=sway * cos(u - .3), yaw=.6 * sway * cos(u - .05))
        if flex[0]: o[trunk[1]] = (flex[0] * bend(u), 0, 0); o[trunk[0]] = (-flex[1] * bend(u), 0, 0)
        return o
    def pose(t):
        u = t / sec; v = u - lag; turn = tilt(v) - flex[1] * bend(v); o = {"neck": r(-turn * head[0] * .6 + head[1]), "head": r(-turn * head[0] * .4 + head[2])}
        if "jaw" in g.m.b: o["jaw"] = r(-4 + 3 * cos(u - .7))
        for i, k in enumerate(g.tail): o[k] = r(tail[3] * (i == 0) - (tail[0] + tail[2] * i) * cos(u - tail[1] - tail[4] * i) - (.75 * (tilt(u) + flex[0] * bend(u)) if i == 0 else 0), 2. * cos(u - .2 - .08 * i))          # the root gives back most of what the hips turn
        return o
    w = lambda t: -blocks * g.unit * t / sec; F = {k: {"ride": (w, S.get("keep", .4)), **S.get("all", {}), **S.get(k, {})} for k in "FH"}
    return Q.run(g, sec, N, blocks, duty, seq, B={**dict(low=S.get("low", 2.), bob=0., roll=0., drop=1.5, twist=2., lean=.05, blur=.035, steady=.8, tail=(0., .05), slide=(1., 3.), hip=.6, give=.06), **B}, S=F, reach=reach, pose=pose, body=body, short=[])
def thylacoleo(g):
    sec, blocks = .5, 3.8
    fr = gallop(g, sec, blocks, dict(HL=0., HR=.09, FL=.47, FR=.58), dict(H=.21, F=.18), pitch=(5.5, .24), flex=(13, 5, .93), hop=[(6., .38), (5., .88)], head=(.95, 2, -2), tail=(5, .24, 3.5, -7, .07), reach=dict(H=-3, F=-2),
        S=dict(low=.3, keep=.8, all=dict(peel=40., land=10.), F=dict(up=5.5, fold=50., curl=0.), H=dict(up=6., fold=46.)), sway=1.5)
    return [Q.clip(g, "gallop", fr, sec, step=blocks, travel=lambda t: blocks * g.unit * t / sec)]
def diprotodon(g):
    sec, blocks = .7, 3.0
    fr = gallop(g, sec, blocks, dict(HL=0., HR=.13, FL=.42, FR=.56), dict(H=.29, F=.28), pitch=(5, .2), flex=(0, 0, .9), hop=[(5., .92), (2., .36)], head=(1.5, -5, 1), tail=(0, 0, 0, 0, 0), reach=dict(H=-3, F=-2),
        S=dict(low=.5, keep=.6, all=dict(peel=34., land=6.), F=dict(up=6.5, fold=46.), H=dict(up=5.5, fold=40.)), sway=1.8, B=dict(slide=(1.5, 4.)), lag=.1)
    return [Q.clip(g, "gallop", fr, sec, step=blocks, travel=lambda t: blocks * g.unit * t / sec)]
def megatherium(g):
    """the slow one: each arm is swung far out and set down, the weight rolls over it, the hips follow"""
    sec, blocks = 2.1, 2.1
    def pose(t): u = t / sec; return {"neck": r(-3 - 2 * cos(2 * (u - .12)), 4 * cos(u - .3)), "head": r(2 + 2.5 * cos(2 * (u - .2)), 3 * cos(u - .38), 2 * cos(u - .35)), "jaw": r(-2), **{k: r((3 if i == 0 else 0) + 1.5 * cos(2 * (u - .1 - .06 * i)), (4 + i) * cos(u - .55 - .07 * i)) for i, k in enumerate(g.tail)}}
    body = lambda t: dict(yaw=2 * cos(t / sec - .55), pitch=1.3 * cos(2 * (t / sec - .05)))
    fr = Q.run(g, sec, 84, blocks, dict(H=.68, F=.64), dict(HL=0., FL=.22, HR=.5, FR=.72), B=dict(low=4., bob=1.6, roll=5., drop=4., twist=6., lean=.32, blur=.1, slide=(2., 6.), hip=.5, blade=2., steady=.9, tail=(0., .1)), S=dict(F=dict(up=15., peel=12., fold=26., land=8., over=.93, curl=0.), H=dict(up=7., peel=30., fold=34., land=8.)), reach=dict(F=-6, H=-2), pose=pose, body=body, short=[])
    return [Q.clip(g, "lumber", fr, sec, step=blocks, travel=lambda t: blocks * g.unit * t / sec)]
GAIT = dict(thylacoleo=thylacoleo, diprotodon=diprotodon, megatherium=megatherium)
def main(out, mobs):
    import quad_check as C
    for mob in mobs:
        geo, sheet, m = clay(mob); g = rig(mob, m); cs = GAIT[mob](g); d = Path(out) / mob; shutil.rmtree(d, True); d.mkdir(parents=True); an = Q.written(g, cs, f"qol_clay_{mob}")
        for a in an["animations"].values(): a.pop("anim_time_update", None)              # the page plays by the clock; in the game the stride runs on the ground covered (Clip.step)
        (d / f"{mob}.geo.json").write_text(json.dumps(geo, separators=(",", ":"))); Image.fromarray(sheet).save(d / f"{mob}_clay.png"); (d / f"{mob}.animation.json").write_text(json.dumps(an, separators=(",", ":")))
        t = Path(out) / f"{mob}_today"; shutil.rmtree(t, True); t.mkdir(); shutil.copy(RP / f"models/entity/look_{mob}_adult.geo.json", t); coat = sorted((RP / "textures/entity").glob(f"look_{mob}_adult_*.png"))[0]; shutil.copy(coat, t)
        old = json.loads((RP / f"animations/look_{mob}_adult.animation.json").read_text())["animations"]; (t / "x.animation.json").write_text(json.dumps({"format_version": "1.8.0", "animations": {**an["animations"], **{k: {a: b for a, b in v.items() if a != "anim_time_update"} for k, v in old.items() if k.endswith(".walk")}}}))
        speed = {c.name: c.step * 32 / c.sec for c in cs}; (d / "run.json").write_text(json.dumps(speed)); walk = next((v for k, v in old.items() if k.endswith(".walk")), {}); by = re.search(r"step \* ([\d.]+)", str(walk.get("anim_time_update", ""))); (t / "run.json").write_text(json.dumps({**speed, **({"walk": 32 / float(by[1])} if by else {})}))          # how fast the floor goes by on the page
        n = sum(len(b.get("cubes", ())) for b in geo["minecraft:geometry"][0]["bones"]); print(f"{mob}: {n} boxes, {len(geo['minecraft:geometry'][0]['bones'])} bones, {[(c.name, c.sec, c.keys(), 'keys', len(c.tracks), 'bones move') for c in cs]}"); C.table(C.Body(g), cs, None)
if __name__ == "__main__": main(sys.argv[1], sys.argv[2:] or list(GAIT))
