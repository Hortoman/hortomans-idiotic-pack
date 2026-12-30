"""Looks at the dances, read back from the clip the game would get.
    python3 film.py sheet OUT.png dummy default 0 .2 .4 ...        pictures at those seconds
    python3 film.py film OUT.mp4 mob [mob ...]                     the three dances, all of them together, each with one of our beats
VANILLA = the resource_pack folder of Mojang's bedrock-samples, for the zombie; it is not kept here."""
import os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..")]
import mob_raster as M, bodies
from fit import Body
from steps import DANCES
from beats import BEATS, SR, save
M.ADDED = True
def paint(mob):
    if mob == "dummy":
        p = "/tmp/dance_dummy.png"; im = np.zeros((4, 24, 4), np.uint8); im[..., 3] = 255
        for i, c in enumerate(((235, 232, 225), (120, 122, 130), (240, 132, 48), (62, 142, 230), (250, 205, 70), (30, 30, 36))): im[:, i * 4:i * 4 + 4, :3] = c
        Image.fromarray(im).save(p); return p
    if mob == "alien_kippah":
        a, k = Image.open(M.RP + "/textures/entity/qol_alien_gun.png").convert("RGBA"), Image.open(M.RP + "/textures/attachable/qol_kippa.png").convert("RGBA"); k = Image.fromarray((np.asarray(k) * (.2, .32, .85, 1)).astype(np.uint8)); im = Image.new("RGBA", (a.width * 80 // 64, a.height)); im.paste(a, (0, 0)); im.paste(k.resize((16 * a.width // 64,) * 2, 0), (a.width, 0)); im.save("/tmp/dance_alien.png"); return "/tmp/dance_alien.png"
    return os.environ["VANILLA"] + "/textures/entity/zombie/zombie.png" if mob == "zombie" else os.path.join(M.RP, bodies.PAINT[mob])
class Star:
    def __init__(s, mob):
        s.mob = mob; geo = bodies.vanilla(os.environ["VANILLA"], "zombie.geo.json", "geometry.zombie.v1.8") if mob == "zombie" else bodies.GEO[mob]()
        k = dict(bodies.MOBS[mob]); k.update(pose=k["pose"]()) if "pose" in k else None; s.stance = k.get("pose") or {}; s.body = Body(geo, **k); g = bodies.modern(geo); [b.pop("cubes", 0) for b in g["bones"] if b.get("neverRender") or b["name"].startswith(bodies.HIDE.get(mob, "-"))]; g["description"]["identifier"] = "dance_" + mob; M.GEO.update({"dance_" + mob: g}); s.clips = {}; s.path = os.path.relpath(os.path.realpath(paint(mob)), os.path.realpath(M.RP))[:-4]
        s.client = {"geometry": {"default": "dance_" + mob}, "textures": {"default": s.path}}
    def faces(s, dance, t):
        if dance not in s.clips: s.clips[dance] = s.body.dance(DANCES[dance])
        c = s.clips[dance]; t %= c["animation_length"]; pose = {b: {k: M.number(v, t, (0, 0, 0)) for k, v in ch.items()} for b, ch in c["bones"].items()}; [pose.setdefault(b, {}).update(scale=v["scale"]) for b, v in s.stance.items() if "scale" in v]; old, M.client = M.client, lambda m: s.client
        try: return M.faces(s.mob, 0, pose)
        finally: M.client = old
    def frame(s, dances):
        P = np.concatenate([p for d in dances for t in np.linspace(0, DANCES[d].length, 33)[:-1] for p, _ in s.faces(d, t)]) * (-1, 1, -1) / 16; return P.min(0), P.max(0)
def shot(star, dance, t, size, box, yaw=0, colour=(196, 202, 212)):
    w, h = size; lo, hi = box; mid = (lo + hi) / 2; r = max((hi[1] - lo[1]) / 2, (hi[0] - lo[0]) / 2 * h / w) * 1.1; img = np.empty((h, w, 3)); img[:] = colour; depth = np.full((h, w), 1e9); a = np.radians(yaw)
    dist = r / np.tan(np.radians(15)); eye = mid + np.array((np.sin(a), .16, np.cos(a))) * dist; cam = M.camera(eye, mid, 30 * w / h if w < h else 30 * w / h)
    n = 5; e = max(abs(lo[[0, 2]]).max(), abs(hi[[0, 2]]).max()) * 1.25; tile = np.linspace(-e, e, 2 * n + 1); floor = [(np.array([[tile[i], lo[1], tile[j]], [tile[i + 1], lo[1], tile[j]], [tile[i + 1], lo[1], tile[j + 1]], [tile[i], lo[1], tile[j + 1]]]) * (-16, 16, -16), np.array([[[(96, 74, 140, 255), (132, 96, 176, 255)][(i + j) % 2]]], np.uint8)) for i in range(2 * n) for j in range(2 * n)]
    M.put(img, depth, floor, np.zeros(3), 0, 1, cam); M.put(img, depth, star.faces(dance, t), np.zeros(3), 0, 1, cam); return np.clip(img, 0, 255).astype(np.uint8)[:, ::-1]                        # mob_raster draws a mirror image: a mob that looks at you has its right hand on your left
if __name__ == "__main__":
    if sys.argv[1] == "sheet":
        out, mob, dance, *ts = sys.argv[2:]; s = Star(mob); box = s.frame([dance]); ims = [Image.fromarray(shot(s, dance, float(t), (200, 260), box)) for t in ts]; n = 9; S = Image.new("RGB", (n * 200, (len(ims) + n - 1) // n * 260))
        for i, (im, t) in enumerate(zip(ims, ts)): ImageDraw.Draw(im).text((4, 3), t, fill="black"); S.paste(im, (i % n * 200, i // n * 260))
        S.save(out)
    else:
        from multiprocessing import Pool
        out, *mobs = sys.argv[2:]; fps, w, h = 24, 360, 480; stars = [Star(m) for m in mobs]; plan, sound = [], []; across = 2 if len(mobs) > 1 else 1
        for dance, rounds, beat in (("default", 1, "skinned"), ("gangnam", 1, "yoinky"), ("carlton", 5, "hoedown")):
            n = round(DANCES[dance].length * rounds * fps); plan += [(dance, i / fps, i / n) for i in range(n)]; x = BEATS[beat]()[:, :round(n / fps * SR)]; x[:, -2000:] *= np.linspace(1, 0, 2000); sound.append(x); [s.faces(dance, 0) for s in stars]
        boxes = {(m, d): s.frame([d]) for m, s in zip(mobs, stars) for d in DANCES}
        def one(q):
            d, t, part = q; T = []
            for m, s in zip(mobs, stars): im = Image.fromarray(shot(s, d, t, (w, h), boxes[m, d], 26 * np.sin(2 * np.pi * part))); ImageDraw.Draw(im).text((8, 6), f"{DANCES[d].title}   {t % DANCES[d].length:.1f} s" if s is stars[0] else m, fill="black"); T.append(np.asarray(im))
            return np.concatenate([np.concatenate(T[i:i + across], 1) for i in range(0, len(T), across)]).tobytes()
        save(out + ".wav", np.concatenate(sound, 1))
        ff = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w * across}x{h * (-(-len(mobs) // across))}", "-r", str(fps), "-i", "-", "-i", out + ".wav", "-c:a", "aac", "-pix_fmt", "yuv420p", "-crf", "22", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
        with Pool(2) as p: [ff.stdin.write(b) for b in p.imap(one, plan, 4)]
        ff.stdin.close(); ff.wait(); os.remove(out + ".wav")
