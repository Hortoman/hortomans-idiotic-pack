"""The pictures of the idle hands and of the face after a fall (T48), out of his video and picture (source/). python3 make.py
Cuts out the green, keeps smoke half clear, packs the frames on sheets in QoL_RP/textures/ui and writes where each one lies to frames.json, which QoL_BP/hud_gen.py reads. Needs ffmpeg."""
import json, os, subprocess, tempfile, glob
import numpy as np
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); UI = os.path.join(H, "..", "..", "QoL_RP", "textures", "ui"); BG = np.array((39., 219., 0.)); FPS, STEP = 29.97, 2.997      # 10 pictures a second: one every 2 ticks
SIZE = (320, 180); CLIPS = {"drink": (27, 229), "smoke": (258, 512), "breath": (540, 727)}                                                                          # first and last picture of each in the film
def cut(path):
    a = np.array(Image.open(path).convert("RGB")).astype(float); m = np.maximum(a[..., 0], a[..., 2]); al = np.clip((1 - np.clip(a[..., 1] - m, 0, None) / (BG[1] - BG[0]) - .15) / .77, 0, 1)
    c = np.clip((a - (1 - al[..., None]) * BG) / np.maximum(al[..., None], .02), 0, 255); c[..., 1] = np.minimum(c[..., 1], np.maximum(c[..., 0], c[..., 2]) + 4); g = c.mean(-1, keepdims=True); k = np.clip((.85 - al[..., None]) / .35, 0, 1); c = c * (1 - k) + np.maximum(g, 118) * k          # what is thin is smoke, and smoke is grey
    p = np.dstack([c * al[..., None], al * 255])
    p = np.dstack([np.array(Image.fromarray(p[..., i].astype(np.float32), "F").resize(SIZE, Image.BOX)) for i in range(4)]); q = p[..., 3:] / 255; p[..., :3] = np.where(q > .02, p[..., :3] / np.maximum(q, .02), 0); p[p[..., 3] < 8] = 0; return np.clip(p, 0, 255).astype(np.uint8)
def main():
    out = {"clips": {}}
    with tempfile.TemporaryDirectory() as T:
        subprocess.run(["ffmpeg", "-v", "error", "-i", H + "/source/hands.mp4", T + "/%04d.png"], check=True)
        for name, (a, b) in CLIPS.items():
            F = [cut(f"{T}/{int(round(a + i * STEP)):04d}.png") for i in range(int((b - a) / STEP))]; seen = np.max([f[..., 3] for f in F], 0) > 12; ys, xs = np.nonzero(seen); x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1; w, h = int(x1 - x0), int(y1 - y0)
            cols = min(((c, -(-len(F) // c)) for c in range(1, 60) if c * (w + 2) <= 2048 and -(-len(F) // c) * (h + 2) <= 2048), key=lambda q: q[0] * q[1] * 1e4 + abs(q[0] * w - q[1] * h))[0]; rows = -(-len(F) // cols)
            S = np.zeros((rows * (h + 2), cols * (w + 2), 4), np.uint8); at = []
            for i, f in enumerate(F): x, y = i % cols * (w + 2) + 1, i // cols * (h + 2) + 1; S[y:y + h, x:x + w] = f[y0:y1, x0:x1]; at.append([x, y])                          # a clear line between frames, or a smooth picture bleeds into its neighbour
            Image.fromarray(S).save(f"{UI}/qol_idle_{name}.png", optimize=True); out["clips"][name] = {"box": [round(float(v), 5) for v in (x0 / SIZE[0], y0 / SIZE[1], w / SIZE[0], h / SIZE[1])], "size": [w, h], "at": at}; print(name, len(F), "frames", S.shape[1], "x", S.shape[0], os.path.getsize(f"{UI}/qol_idle_{name}.png") // 1024, "KB")
    im = Image.open(H + "/source/face.jpg").convert("RGB"); f = np.array(im).astype(float); w = f.shape[1]; e = np.clip(np.minimum(np.arange(w), np.arange(w)[::-1]) / 55, 0, 1); f *= e[None, :, None]; Image.fromarray(f.astype(np.uint8)).save(UI + "/qol_saved.png", optimize=True)      # its sides end in black
    json.dump(out, open(H + "/frames.json", "w"))
if __name__ == "__main__": main()
