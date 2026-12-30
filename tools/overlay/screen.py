"""What the HUD file would put on the screen: python3 screen.py OUT.png. Read from hud_screen.json, not from the film."""
import json, os, sys
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); RP = os.path.join(H, "..", "..", "QoL_RP"); D = json.load(open(RP + "/ui/hud_screen.json")); T = {}
tex = lambda p: T.setdefault(p, Image.open(f"{RP}/{p}.png").convert("RGBA")); pc = lambda v: float(v.rstrip("%")) / 100
def hands(im, i):
    p = D["qol_idle_hands"]; W, h = im.size; ph = W * float(p["size"][1].rstrip("%x")) / 100; c = p["controls"][i][f"hand_{i:03d}"]; (u, v), (a, b) = c["uv"], c["uv_size"]
    f = tex(c["texture"]).crop((u, v, u + a, v + b)).resize((round(pc(c["size"][0]) * W), round(pc(c["size"][1]) * ph)), Image.BILINEAR); im.paste(f, (round(pc(c["offset"][0]) * W), round(h - ph + pc(c["offset"][1]) * ph)), f)
def face(im, k):
    a = D[f"qol_saved_{k}"]["controls"][1]["face"]["alpha"]; n = Image.new("RGB", im.size); f = tex("textures/ui/qol_saved").convert("RGB"); s = min(im.width / f.width, im.height / f.height); f = f.resize((round(f.width * s), round(f.height * s))); n.paste(f, ((im.width - f.width) // 2, (im.height - f.height) // 2)); im.paste(Image.blend(im, n, a))
if __name__ == "__main__":
    S = Image.new("RGB", (1600, 1480), "white"); y = 0
    for size in ((640, 360), (800, 360), (480, 360)):
        x = 0
        for what in (8, 40, 110, 185, "f0", "f2"):
            w = Image.new("RGB", size, (120, 160, 210)); w.paste((96, 140, 70), (0, size[1] // 2, *size)); face(w, int(what[1])) if isinstance(what, str) else hands(w, what); w = w.resize((size[0] * 2 // 5, size[1] * 2 // 5)) if 0 else w.resize((size[0] // 3 + 40, int(size[1] * (size[0] // 3 + 40) / size[0]))); S.paste(w, (x, y)); x += w.width + 6
        y += 200
    S.crop((0, 0, 1600, 600)).save(sys.argv[1])
