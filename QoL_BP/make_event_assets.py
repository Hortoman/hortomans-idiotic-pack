#!/usr/bin/env python3
"""2.2.11: the user SENT the real Baal image (textures/ui/qol_baal.png + the banner head) and the chocolate rain song (sounds/qol/chocolate_rain.ogg): those three files are REAL now and this script must NOT overwrite them (it is kept only for the particle, angel.ogg and baal.ogg, and the chocolate banner).
2.2.10: PLACEHOLDER art + sound for the Chocolate Rain and Baal events (the user will send the real Baal image and the chocolate rain song;
drop them over the same file names and rebuild: textures/ui/qol_baal.png, qol_banner_baal.png, qol_banner_chocolate_rain.png, sounds/qol/chocolate_rain.ogg).
Run from QoL_BP: python3 make_event_assets.py  (needs Pillow, numpy, ffmpeg). Offline tool, not shipped logic."""
if __name__ == "__main__": __import__("guard").old(__file__)
import os, math, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont
RP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "QoL_RP")
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"

def banner(name, text, top, bot, fg, w=512, h=170):
    im = Image.new("RGBA", (w, h))
    px = im.load()
    for y in range(h):
        t = y / (h - 1)
        c = tuple(int(top[i] * (1 - t) + bot[i] * t) for i in range(3)) + (235,)
        for x in range(w): px[x, y] = c
    d = ImageDraw.Draw(im)
    d.rectangle([3, 3, w - 4, h - 4], outline=fg + (255,), width=4)
    size = 78
    while True:
        f = ImageFont.truetype(FONT, size)
        tw = d.textlength(text, font=f)
        if tw <= w - 50: break
        size -= 4
    d.text(((w - tw) / 2, h / 2 - size * 0.62), text, font=f, fill=fg + (255,), stroke_width=3, stroke_fill=(0, 0, 0, 255))
    return im

def choc_banner():
    im = banner("chocolate_rain", "CHOCOLATE RAIN", (110, 62, 30), (52, 26, 12), (255, 226, 170))
    d = ImageDraw.Draw(im)
    for x in range(14, 512, 38):                       # drips along the top edge
        l = 14 + (x * 7) % 26
        d.rounded_rectangle([x, 4, x + 12, 4 + l], radius=6, fill=(70, 36, 16, 255))
    return im

def babel_banner():
    im = banner("tower_of_babel", "TOWER OF BABEL", (206, 170, 104), (120, 86, 46), (40, 90, 100))
    d = ImageDraw.Draw(im)
    for x in range(10, 512, 24): d.rectangle([x, 8, x + 10, 14], fill=(46, 150, 160, 255))      # a turquoise frieze, like the Ishtar gate
    for x in range(10, 512, 24): d.rectangle([x, 156, x + 10, 162], fill=(46, 150, 160, 255))
    return im

def baal_overlay(n=512):
    """a horned silhouette with glowing eyes on transparent: only ~25 % of the pixels are drawn, so it can stay on screen at low alpha."""
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = n // 2
    d.polygon([(c - 70, 190), (c - 190, 40), (c - 120, 60), (c - 150, 10), (c - 40, 120)], fill=(60, 0, 0, 255))       # horns
    d.polygon([(c + 70, 190), (c + 190, 40), (c + 120, 60), (c + 150, 10), (c + 40, 120)], fill=(60, 0, 0, 255))
    d.ellipse([c - 120, 120, c + 120, 360], fill=(30, 0, 0, 255))                                                            # head
    d.polygon([(c - 60, 330), (c + 60, 330), (c, 470)], fill=(30, 0, 0, 255))                                                # beard
    for sx in (-1, 1):
        d.polygon([(c + sx * 25, 230), (c + sx * 85, 205), (c + sx * 70, 250)], fill=(255, 40, 10, 255))                      # eyes
    d.polygon([(c - 50, 320), (c + 50, 320), (c + 30, 345), (c - 30, 345)], fill=(255, 60, 20, 255))                         # mouth
    return im

def wav(path, x, sr=32000):
    x = np.clip(x, -1, 1); x = (x * 32767 * 0.8).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(x.tobytes())

def ogg(src, dst):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-c:a", "libvorbis", "-q:a", "3", dst], check=True)

def sounds():
    sr = 32000; out = os.path.join(RP, "sounds", "qol"); tmp = "/tmp/qol_snd"; os.makedirs(tmp, exist_ok=True)
    # music-box arpeggio (placeholder for the song)
    notes = [523.25, 659.25, 783.99, 880.0, 783.99, 659.25, 587.33, 659.25]
    t = np.arange(int(sr * 0.5)) / sr; seq = []
    for r in range(6):
        for f in notes:
            seq.append(np.sin(2 * np.pi * f * t) * np.exp(-5 * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-8 * t))
    # angelic choir pad: a major chord, slow swell, shimmer
    t = np.arange(int(sr * 6)) / sr; env = np.sin(np.pi * np.minimum(t / 6, 1)) ** 1.5
    pad = sum(np.sin(2 * np.pi * f * t + 0.3 * np.sin(2 * np.pi * 5 * t)) / (k + 1) for k, f in enumerate([261.6, 329.6, 392.0, 523.25, 659.25, 784.0, 1046.5]))
    wav(f"{tmp}/a.wav", pad * env * 0.22); ogg(f"{tmp}/a.wav", f"{out}/angel.ogg")
    # Baal: low rumble with a tritone growl
    t = np.arange(int(sr * 3)) / sr; env = np.exp(-0.6 * t)
    g = np.sin(2 * np.pi * 55 * t) + 0.8 * np.sin(2 * np.pi * 77.8 * t) + 0.3 * np.random.default_rng(1).standard_normal(len(t))
    wav(f"{tmp}/b.wav", g * env * 0.4); ogg(f"{tmp}/b.wav", f"{out}/baal.ogg")

def particle():
    im = Image.new("RGBA", (8, 8), (92, 51, 23, 255)); ImageDraw.Draw(im).rectangle([0, 0, 7, 1], fill=(130, 78, 40, 255))
    im.save(os.path.join(RP, "textures", "particle", "qol_choc.png"))

if __name__ == "__main__":
    ui = os.path.join(RP, "textures", "ui")
    choc_banner().save(os.path.join(ui, "qol_banner_chocolate_rain.png"))
    babel_banner().save(os.path.join(ui, "qol_banner_tower_of_babel.png"))
    particle(); sounds()
    for src in ("chocolate_rain", "baal"):
        pass
    print("done")
