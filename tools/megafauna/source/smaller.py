"""Lighter copies of the films for the page, which has to travel as one file. uv run -q --with pillow python smaller.py [name ...]"""
import os, sys, glob
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
def one(n):
    im = Image.open(f"films/{n}.webp"); fr = []; ms = []; w = 320 if im.width == 400 else 408
    for i in range(im.n_frames): im.seek(i); fr.append(im.convert("RGB").resize((w, round(w * im.height / im.width)), Image.LANCZOS)); ms.append(im.info.get("duration", 50))
    fr[0].save(f"films/page/{n}.webp", save_all=True, append_images=fr[1:], duration=ms, loop=0, quality=30, method=6, minimize_size=True); return os.path.getsize(f"films/page/{n}.webp")
if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__))); os.makedirs("films/page", exist_ok=True); ns = sys.argv[1:] or [os.path.basename(f)[:-5] for f in glob.glob("films/*.webp")]
    with ProcessPoolExecutor() as p: s = dict(zip(ns, p.map(one, ns)))
    print(len(s), "films", sum(s.values()) // 1000, "KB", sorted(((v // 1000, k) for k, v in s.items()), reverse=True)[:9])
