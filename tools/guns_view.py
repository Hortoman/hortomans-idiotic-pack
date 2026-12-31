"""Pictures of the overhauled guns (QoL_BP/design/guns2.py) from the files the game gets their numbers from. python3 tools/guns_view.py OUTDIR
First person: the eye is put where his screenshot of 2026-12-25 says the muzzle is (gun_specs.json, "muzzle"). A guess of the pose, good for size and what covers what, not for the exact turn."""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(H); sys.path[:0] = [H, R + "/QoL_BP/design"]
import held, guns2, mob_raster as M
SP = json.load(open(R + "/QoL_BP/design/gun_specs.json")); MET = {"iron": "lime", "copper": "blue", "gold": "red"}
def faces(kind, metal, pose=None, hide=("flash",), blade=None, strap=False):
    hide = tuple(hide) + (() if strap else ("strap",)) + tuple("blade_" + n for n in guns2.BLADES if n != blade)
    s = guns2.KINDS[kind](); root = {"name": "gun", "pivot": [0, 0, 0]}; bones, W, Hh = s.bones(root); s.image({"metal": metal, "shot": "choco" if kind == "hose" else MET[metal]}).save("/tmp/g2.png"); M.GEO.clear()
    M.GEO["h"] = {"description": {"texture_width": W, "texture_height": Hh}, "bones": [b for b in bones if b["name"] not in hide]}; M.client = lambda m: {"geometry": {"default": "h"}, "textures": {"default": os.path.relpath("/tmp/g2", M.RP)}}; return M.faces("h", 0, pose or {})
def chain(kind, stage, pose=None):
    """the chainsword of a stage (0 to 4) as it sits on that gun: the model of the hand, moved by the same three bones as in the game"""
    tail = ("", "_eyed", "_glimmer", "_breaking", "_awake")[stage]; geo = json.load(open(f"{R}/QoL_RP/models/entity/qol_chainsword{tail}_held.geo.json"))["minecraft:geometry"][0]; M.GEO.clear(); M.GEO["h"] = geo; M.client = lambda m: {"geometry": {"default": "h"}, "textures": {"default": "textures/entity/qol_chainsword" + tail}}
    p, r, k = guns2.CHAIN[kind]; old = M.ADDED; M.ADDED = True; out = M.faces("h", 0, {"tilt": (pose or {}).get("kick", {}), "blade": {"position": list(p), "rotation": list(r), "scale": [k] * 3}}); M.ADDED = old; return out
def view(fs, eye, w=600, h=400, pad=1.12, bg=(150, 156, 168)):
    P = np.concatenate([p for p, _ in fs]) * (-1, 1, -1) / 16; lo, hi = P.min(0), P.max(0); mid = (lo + hi) / 2; r = np.linalg.norm(hi - lo) / 2 * pad; e = np.array(eye, float); e /= np.linalg.norm(e); img = np.full((h, w, 3), bg, float); d = np.full((h, w), 1e9)
    M.put(img, d, fs, np.zeros(3), 0, 1, M.camera(mid + e * r * 5, mid, 23)); return np.clip(img, 0, 255).astype(np.uint8)[:, ::-1]
def sliced(fs, n=10):
    """long faces cut into pieces: the drawing leaves out whatever reaches behind the eye, and a gun's side does"""
    out = []
    for P, T in fs:
        long = np.linalg.norm(P[1] - P[0]) >= np.linalg.norm(P[3] - P[0]); L = np.linalg.norm(P[1] - P[0] if long else P[3] - P[0]); size = T.shape[1 if long else 0]; k = min(n, size) if L > 3 else 1; cut = np.linspace(0, size, k + 1).round().astype(int)
        for a, b in zip(cut, cut[1:]):
            u, v = a / size, b / size; q = lambda A, B, t: A + (B - A) * t; out.append((np.array([q(P[0], P[1], u), q(P[0], P[1], v), q(P[3], P[2], v), q(P[3], P[2], u)]) if long else np.array([q(P[0], P[3], u), q(P[1], P[2], u), q(P[1], P[2], v), q(P[0], P[3], v)]), T[:, a:b] if long else T[a:b]))
    return out
def first(fs, kind, w=600, h=400):
    fs = sliced(fs)
    k = SP["kinds"][kind]; mz = {"gun": -7.2, "shotgun": -11, "postal": -11, "rifle": -11.1, "postal_rifle": -11.1, "nailgun": -11.4, "hose": -11.2}[kind]; f, right, down = SP["kinds"][k.get("like", kind)]["muzzle"]; u = 16 / 1.4
    eye = np.array([-right * u, down * u + .6, mz + max(f, .9) * u + 5]) / 16; img = np.zeros((h, w, 3)); yy = np.linspace(0, 1, h)[:, None]; img[:] = np.where(yy < .52, 1, 0)[..., None] * (142, 182, 236) + np.where(yy >= .52, 1, 0)[..., None] * (104, 148, 78); d = np.full((h, w), 1e9)
    q = [(p * (-1, 1, 1), t) for p, t in fs]; E = eye * (1, 1, 1); fwd = np.array([.16, -.03, -1.]); fwd = np.array([0, 0, -1.])
    M.put(img, d, [(p * (-1, 1, -1), t) for p, t in fs], np.zeros(3), 0, 1, M.camera(E, E + fwd, 84)); cy, cx = h // 2, w // 2; img[cy - 6:cy + 7, cx - 1:cx + 1] = 240; img[cy - 1:cy + 1, cx - 6:cx + 7] = 240; return np.clip(img, 0, 255).astype(np.uint8)
def page(cells, cols, out):
    f = ImageFont.load_default(18); rows = []
    for i in range(0, len(cells), cols):
        r = []
        for name, a in cells[i:i + cols]: q = Image.fromarray(a); ImageDraw.Draw(q).text((12, 8), name, fill="black", font=f); r.append(np.array(q))
        while len(r) < cols: r.append(np.full_like(r[0], 150))
        rows.append(np.concatenate(r, 1))
    Image.fromarray(np.concatenate(rows)).save(out); print(out)
def pictures(o):
    """the two pictures of FEATURES.md"""
    a, back, cat, front, no = (1, .35, .55), (-.7, .5, -1), (.75, .4, -1), (-.45, .3, 1), ("flash", "hot"); c = lambda k, m, st: faces(k, m, None, no, None, True) + chain(k, st); b = lambda k, m, blade: faces(k, m, None, no, blade)
    page([("Handgun", view(faces("gun", "iron", None, no), a)), ("Handgun, from behind", view(faces("gun", "gold", None, no), back)), ("Shotgun", view(faces("shotgun", "copper", None, no), a)), ("Shotgun, from behind", view(faces("shotgun", "iron", None, no), back)), ("Assault rifle", view(faces("rifle", "gold", None, no), a)), ("Assault rifle, half hot", view(faces("rifle", "copper", {"heat": {"scale": [1, 1, .5]}}), back))], 2, o + "/guns.png")
    page([("Diamond sword", view(b("shotgun", "copper", "diamond"), a)), ("Gilgamesh's Chainsword", view(c("gun", "iron", 0), a)), ("with the eye", view(c("shotgun", "copper", 1), a)), ("falling apart", view(c("rifle", "iron", 3), a)), ("Postal shotgun, the cursed one", view(c("postal", "gold", 4), cat)), ("Postal rifle", view(c("postal_rifle", "iron", 2), front))], 2, o + "/gun_bayonets.png")
    page([("Nailgun", view(faces("nailgun", "iron", None, ("flash", "coil")), a)), ("Nailgun, charging", view(faces("nailgun", "copper", {"coil": {"scale": [1, 1, .7]}}), back)), ("Chocolate hose", view(faces("hose", "copper", None, no), a)), ("Chocolate hose, half clogged", view(faces("hose", "gold", {"heat": {"scale": [1, 1, .5]}}), back))], 2, o + "/guns_odd.png")
if __name__ == "__main__":
    o = sys.argv[1]; os.makedirs(o, exist_ok=True); no = ("flash", "heat"); shot = lambda k: {"slide": {"position": [0, 0, guns2.SLIDE[SP["kinds"][k].get("like", k)]]}, "kick": {"position": [0, .2, 1], "rotation": [-7, 0, 0]}}
    page([(n + t, first(faces(k, m, p, h), k)) for n, k, m in (("handgun", "gun", "iron"), ("shotgun", "shotgun", "copper"), ("rifle", "rifle", "gold")) for t, p, h in (("", None, no), (", the shot", shot(k), ("heat",)))], 2, o + "/guns_first.png"); pictures(o)
