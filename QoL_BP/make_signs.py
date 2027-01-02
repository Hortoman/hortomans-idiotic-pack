#!/usr/bin/env python3
"""HD minimap sticker pipeline for Hortoman QoL Pack (2.115.1 compatible).

Draws original 256x256 supersampled vector/painterly masters locally using Pillow,
applies a consistent die-cut sticker finish (dark ink keyline, warm ivory or gold
lead lip, snow-contrast outer hairline, grounded drop shadow, and optional blue '+'
pile badge), and downsamples via premultiplied LANCZOS to crisp 96x96 RGBA PNGs.

Outputs:
  - <out-root>/QoL_RP/textures/ui/signs/s<100..N>.png
  - <out-root>/QoL_RP/textures/ui/signs/{marks,rim,points,*_off}.png
  - <out-root>/QoL_BP/scripts/sign_data.js
  - optional 256x256 master stills when --masters-dir is passed

Usage (standalone overlay or inside QoL_BP):
  uv run --offline --with pillow python make_signs.py
  uv run --offline --with pillow python make_signs.py --out-root <dir> --masters-dir <dir>
"""
import argparse
import json
import math
import os

from PIL import Image, ImageChops, ImageDraw, ImageFilter

M = 256            # Master supersampling resolution
OUT_SIZE = 96      # Runtime HD texture size (bilinearly rendered at 45-64 px on phone)

LINE = (24, 20, 30, 255)
EDGE_TOP = (255, 254, 250)
EDGE_BOT = (240, 234, 222)
GOLD_TOP = (255, 228, 92)
GOLD_BOT = (232, 148, 12)
HAIRLINE = (20, 16, 26, 170)
SHADOW_COL = (10, 8, 18, 118)

# Exact waypoint key order MUST remain first so hardcoded HUD IDs stay invariant:
# NONE=100, PILE.pin=103, ONE.house=104, ONE.star=116
WAYPOINT_KEYS = [
    "pin", "house", "chest", "mine", "sword", "star",
    "heart", "tree", "farm", "boat", "fire", "flag",
]
OWN_KEYS = [
    "home", "death", "portal", "gate", "tower", "cenote",
    "nest", "boss", "player", "pet", "goal", "you", "bed",
]
# Creature key -> space-separated entity identifiers (bare = minecraft:, prefixed = pack id)
CREATURE_IDS = {
    "horse": "horse donkey mule skeleton_horse zombie_horse",
    "dog": "wolf",
    "cat": "cat ocelot",
    "parrot": "parrot",
    "warden": "warden",
    "wither": "wither",
    "dragon": "ender_dragon",
    "ares": "qol:ares_1 qol:ares_3",
    "humbaba": " ".join([
        "qol:humbaba_1", "qol:humbaba_2", "qol:humbaba_3", "qol:humbaba_4",
        "qol:humbaba_4a", "qol:humbaba_4b", "qol:humbaba_4c", "qol:humbaba_4d",
        "qol:humbaba_4ab", "qol:humbaba_4ac", "qol:humbaba_4ad",
        "qol:humbaba_4bc", "qol:humbaba_4bd", "qol:humbaba_4cd",
        "qol:humbaba_4abc", "qol:humbaba_4abd", "qol:humbaba_4acd", "qol:humbaba_4bcd",
        "qol:humbaba_4abcd",
    ]),
    "hydra": "qol:hydra_1 qol:hydra_2 qol:hydra_3 qol:hydra_4",
    "nyarlathotep": " ".join(f"qol:nyarlathotep_{i}" for i in range(1, 7)),
    "ant_queen": "qol:ant_queen",
    "therizinosaurus": " ".join([
        "qol:therizinosaurus",
        "qol:look_therizinosaurus_canon",
        "qol:look_therizinosaurus_cassowary",
        "qol:look_therizinosaurus_condor",
        "qol:look_therizinosaurus_crane",
    ]),
    "baryonyx": " ".join([
        "qol:baryonyx",
        "qol:look_baryonyx_concept",
        "qol:look_baryonyx_fossil_mix",
    ]),
}
PAGE_KEYS = ["marks", "rim", "points"]
OFF_KEYS = ["pin", "home", "death", "portal", "tower", "nest", "player", "boss", "pet"]
LEAD_KEYS = set(WAYPOINT_KEYS + ["home", "bed", "death", "goal"])
SMALL_KEYS = ["player_far", "boss_far"]


# ---- Pure-Pillow drawing & shading primitives (256x256 master space) ----

def new_canvas():
    return Image.new("RGBA", (M, M), (0, 0, 0, 0))


def lerp_rgb(a, b, t):
    return (
        int(round(a[0] + (b[0] - a[0]) * t)),
        int(round(a[1] + (b[1] - a[1]) * t)),
        int(round(a[2] + (b[2] - a[2]) * t)),
    )


def vgrad_image(c_top, c_bot, y0=32, y1=224):
    strip = Image.new("RGBA", (1, M))
    px = strip.load()
    span = max(1, y1 - y0)
    for y in range(M):
        t = max(0.0, min(1.0, (y - y0) / span))
        r, g, b = lerp_rgb(c_top, c_bot, t)
        px[0, y] = (r, g, b, 255)
    return strip.resize((M, M), Image.Resampling.NEAREST)


def fill_mask_grad(base, mask, c_top, c_bot, y0=None, y1=None):
    bbox = mask.getbbox()
    if not bbox:
        return
    if y0 is None:
        y0 = bbox[1]
    if y1 is None:
        y1 = bbox[3]
    grad = vgrad_image(c_top, c_bot, y0, y1)
    grad.putalpha(mask)
    base.alpha_composite(grad)


def poly_grad(base, pts, c_top, c_bot, outline=None, width=4):
    mask = Image.new("L", (M, M), 0)
    ImageDraw.Draw(mask).polygon(pts, fill=255)
    fill_mask_grad(base, mask, c_top, c_bot)
    if outline:
        d = ImageDraw.Draw(base)
        d.line(list(pts) + [pts[0]], fill=outline, width=width, joint="curve")


def ellipse_grad(base, box, c_top, c_bot, outline=None, width=4):
    mask = Image.new("L", (M, M), 0)
    ImageDraw.Draw(mask).ellipse(box, fill=255)
    fill_mask_grad(base, mask, c_top, c_bot)
    if outline:
        ImageDraw.Draw(base).ellipse(box, outline=outline, width=width)


def round_rect_grad(base, box, radius, c_top, c_bot, outline=None, width=4):
    mask = Image.new("L", (M, M), 0)
    ImageDraw.Draw(mask).rounded_rectangle(box, radius=radius, fill=255)
    fill_mask_grad(base, mask, c_top, c_bot)
    if outline:
        ImageDraw.Draw(base).rounded_rectangle(box, radius=radius, outline=outline, width=width)


def radial_glow(base, cx, cy, rx, ry, color, alpha_peak=180):
    layer = Image.new("RGBA", (M, M), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    steps = 8
    for i in range(steps, 0, -1):
        t = i / steps
        a = int(alpha_peak * (1.0 - t * 0.85) ** 1.4 / steps * 2.4)
        a = max(1, min(255, a))
        d.ellipse([cx - rx * t, cy - ry * t, cx + rx * t, cy + ry * t], fill=(*color[:3], a))
    base.alpha_composite(layer)


def dilate_circle(alpha, radius):
    """Isotropic circular morphological dilation in pure Pillow (preserves fine tips cleanly)."""
    if radius <= 0:
        return alpha.copy()
    out = alpha.copy()
    # Multi-ring circular offset union gives smooth round joins without boxiness
    rings = [radius] if radius <= 4 else [max(1, radius // 2), radius]
    for r in rings:
        n = max(12, int(round(2 * math.pi * r * 0.85)))
        n = min(32, n)
        step = out.copy()
        for i in range(n):
            ang = 2.0 * math.pi * i / n
            dx = int(round(math.cos(ang) * r))
            dy = int(round(math.sin(ang) * r))
            if dx or dy:
                step = ImageChops.lighter(step, ImageChops.offset(out, dx, dy))
        out = step
    return out.filter(ImageFilter.GaussianBlur(0.85))


def solid_layer(color, alpha):
    im = Image.new("RGBA", (M, M), (*color[:3], 0))
    if len(color) == 4 and color[3] < 255:
        a = alpha.point(lambda v: (v * color[3]) // 255)
    else:
        a = alpha
    im.putalpha(a)
    return im


def finish_sticker(art, gold=False, with_pile=False, rim_scale=1.0):
    """Wrap 256x256 master artwork with ink outline, ivory/gold die-cut rim, snow hairline, and drop shadow."""
    a = art.getchannel("A")
    # Clean binary-ish core for crisp outlines while preserving AA on art itself
    a_core = a.point(lambda v: 255 if v >= 48 else int(v * 5))

    r_ink = max(3, int(round(6 * rim_scale)))
    r_lip = max(6, int(round(14 * rim_scale))) if not gold else max(7, int(round(16 * rim_scale)))
    r_hair = r_lip + max(2, int(round(3 * rim_scale)))

    m_ink = dilate_circle(a_core, r_ink)
    m_lip = dilate_circle(a_core, r_lip)
    m_hair = dilate_circle(a_core, r_hair)

    # 1. Soft grounded drop shadow offset (+4, +7)
    sh_alpha = ImageChops.offset(m_hair, 4, 7).filter(ImageFilter.GaussianBlur(5.5))
    # Clear wrapped edges from offset
    d_clear = ImageDraw.Draw(sh_alpha)
    d_clear.rectangle([0, 0, M, 6], fill=0)
    d_clear.rectangle([0, 0, 4, M], fill=0)
    out = solid_layer(SHADOW_COL, sh_alpha)

    # 2. Outer dark hairline (guarantees contrast on bright Snow & Ice!)
    out.alpha_composite(solid_layer(HAIRLINE, m_hair))

    # 3. Die-cut ivory or burnished gold sticker lip
    lip_grad = vgrad_image(GOLD_TOP if gold else EDGE_TOP, GOLD_BOT if gold else EDGE_BOT, 24, 232)
    lip_grad.putalpha(m_lip)
    out.alpha_composite(lip_grad)

    # 4. Inner dark ink contour around artwork
    out.alpha_composite(solid_layer(LINE, m_ink))

    # 5. Master artwork on top
    out.alpha_composite(art)

    # 6. Optional '+' pile badge in upper-right corner
    if with_pile:
        out.alpha_composite(draw_pile_badge())
    return out


def draw_pile_badge():
    im = new_canvas()
    cx, cy, r = 204, 52, 34
    # Drop shadow
    d = ImageDraw.Draw(im)
    d.ellipse([cx - r - 5 + 2, cy - r - 5 + 4, cx + r + 5 + 2, cy + r + 5 + 4], fill=(10, 8, 18, 120))
    # Outer dark hairline + ivory ring + dark ink border
    d.ellipse([cx - r - 7, cy - r - 7, cx + r + 7, cy + r + 7], fill=(20, 16, 26, 200))
    d.ellipse([cx - r - 4, cy - r - 4, cx + r + 4, cy + r + 4], fill=(255, 252, 244, 255))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=LINE)
    # Sapphire gradient disc
    ri = r - 5
    ellipse_grad(im, [cx - ri, cy - ri, cx + ri, cy + ri], (82, 174, 255), (26, 86, 204))
    # Crisp white '+' with subtle bottom bevel
    d = ImageDraw.Draw(im)
    arm, thick = 16, 6
    d.rounded_rectangle([cx - thick, cy - arm + 2, cx + thick, cy + arm + 2], radius=3, fill=(14, 48, 122, 170))
    d.rounded_rectangle([cx - arm, cy - thick + 2, cx + arm, cy + thick + 2], radius=3, fill=(14, 48, 122, 170))
    d.rounded_rectangle([cx - thick, cy - arm, cx + thick, cy + arm], radius=3, fill=(255, 255, 255, 255))
    d.rounded_rectangle([cx - arm, cy - thick, cx + arm, cy + thick], radius=3, fill=(255, 255, 255, 255))
    return im


def downsample_hd(master, size=OUT_SIZE):
    """Premultiplied LANCZOS downscale to prevent dark/white fringe halos."""
    r, g, b, a = master.split()
    # Premultiply RGB by alpha
    pm = Image.merge("RGBA", (
        ImageChops.multiply(r, a),
        ImageChops.multiply(g, a),
        ImageChops.multiply(b, a),
        a,
    )).resize((size, size), Image.Resampling.LANCZOS)
    pr, pg, pb, pa = pm.split()
    rp, gp, bp, ap = pr.load(), pg.load(), pb.load(), pa.load()
    out = Image.new("RGBA", (size, size))
    op = out.load()
    for y in range(size):
        for x in range(size):
            av = ap[x, y]
            if av == 0:
                op[x, y] = (0, 0, 0, 0)
            elif av == 255:
                op[x, y] = (rp[x, y], gp[x, y], bp[x, y], 255)
            else:
                op[x, y] = (
                    min(255, (rp[x, y] * 255 + av // 2) // av),
                    min(255, (gp[x, y] * 255 + av // 2) // av),
                    min(255, (bp[x, y] * 255 + av // 2) // av),
                    av,
                )
    return out


def faded(im):
    """Desaturated translucent icon for OFF state on Map Signs page."""
    l = im.convert("L").point(lambda v: int(v * 0.58 + 26))
    a = im.getchannel("A").point(lambda v: int(v * 0.58))
    return Image.merge("RGBA", (l, l, l, a))


# ============================================================================
# PRIORITY MARKERS: BED, HOME/SPAWN, WAYPOINT, DEATH, PORTAL, END GATE, YOU
# ============================================================================

def draw_bed():
    """Confirmed respawn Bed: 3/4 sculptural oak bed with plump cream pillow & rich crimson quilt."""
    im = new_canvas()
    d = ImageDraw.Draw(im)
    # Rear legs & headboard (left-back)
    poly_grad(im, [(46, 98), (74, 82), (74, 174), (46, 188)], (166, 110, 58), (94, 56, 26), LINE, 5)
    # Headboard panel facing front-right
    poly_grad(im, [(46, 98), (110, 66), (110, 128), (46, 160)], (188, 128, 68), (120, 74, 34), LINE, 5)
    d.line([(54, 102), (104, 77)], fill=(224, 170, 110, 220), width=4)
    # Bed frame side skirt & front-right footboard
    poly_grad(im, [(50, 156), (156, 200), (208, 170), (208, 148), (156, 176), (50, 134)],
              (152, 98, 48), (88, 52, 24), LINE, 5)
    # Legs (front-left, front-bottom, back-right)
    for lx, ly, lh in [(50, 164, 30), (148, 184, 32), (192, 160, 30)]:
        round_rect_grad(im, [lx, ly, lx + 16, ly + lh], 4, (132, 82, 38), (72, 42, 18), LINE, 4)
    # Mattress / white sheet base under pillow & fold
    poly_grad(im, [(56, 128), (116, 96), (204, 134), (152, 168)], (255, 255, 255), (212, 220, 232), LINE, 4)
    # Plump pillow tucked against headboard
    poly_grad(im, [(62, 120), (106, 96), (138, 112), (96, 138)], (255, 255, 255), (216, 224, 236), (124, 132, 148, 255), 4)
    d.line([(72, 118), (104, 102)], fill=(255, 255, 255, 255), width=5)
    # Rich folded crimson-scarlet quilt (covering lower 2/3)
    poly_grad(im, [(92, 138), (142, 108), (206, 136), (156, 172)], (242, 66, 58), (168, 24, 34), LINE, 5)
    # Blanket draped front edge
    poly_grad(im, [(92, 138), (156, 172), (156, 190), (92, 156)], (196, 36, 42), (132, 18, 28), LINE, 4)
    poly_grad(im, [(156, 172), (206, 136), (206, 158), (156, 190)], (168, 26, 34), (110, 14, 24), LINE, 4)
    # White sheet fold lip & bright quilt crease highlight
    d.line([(94, 137), (142, 109)], fill=(255, 250, 244, 255), width=7)
    d.line([(114, 144), (158, 118)], fill=(255, 134, 120, 210), width=5)
    # Footboard rail accent
    poly_grad(im, [(154, 166), (210, 136), (210, 154), (154, 184)], (178, 118, 60), (114, 68, 30), LINE, 4)
    return im


def draw_home():
    """Honest Home / Generic Respawn emblem (compass-hearthstone medallion, NOT a bed)."""
    im = new_canvas()
    d = ImageDraw.Draw(im)
    # Outer beveled bronze-gold octagon medallion
    pts = []
    for i in range(8):
        a = (i + 0.5) * math.pi / 4
        pts.append((128 + math.cos(a) * 82, 128 + math.sin(a) * 82))
    poly_grad(im, pts, (246, 198, 92), (164, 104, 28), LINE, 5)
    # Deep twilight-indigo inner sanctuary disc
    ellipse_grad(im, [64, 64, 192, 192], (58, 66, 108), (28, 30, 56), LINE, 5)
    # Warm glow behind star
    radial_glow(im, 128, 128, 52, 52, (255, 206, 86), 190)
    # 4-point respawn beacon star + crisp center core
    star = [
        (128, 68), (144, 112), (188, 128), (144, 144),
        (128, 188), (112, 144), (68, 128), (112, 112),
    ]
    poly_grad(im, star, (255, 250, 214), (255, 184, 52), LINE, 4)
    # Small corner compass ticks
    for a in (math.pi / 4, 3 * math.pi / 4, 5 * math.pi / 4, 7 * math.pi / 4):
        x1, y1 = 128 + math.cos(a) * 34, 128 + math.sin(a) * 34
        x2, y2 = 128 + math.cos(a) * 52, 128 + math.sin(a) * 52
        d.line([(x1, y1), (x2, y2)], fill=(255, 224, 130, 220), width=5)
    ellipse_grad(im, [116, 116, 140, 140], (255, 255, 255), (255, 226, 140))
    return im


def draw_pin():
    """Sculptural glossy ruby-red map teardrop waypoint pin."""
    im = new_canvas()
    # Build smooth teardrop mask
    mask = Image.new("L", (M, M), 0)
    dm = ImageDraw.Draw(mask)
    cx, cy, r = 128, 102, 62
    dm.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
    dm.polygon([(cx - r + 4, cy + 20), (cx + r - 4, cy + 20), (cx, 218)], fill=255)
    fill_mask_grad(im, mask, (255, 92, 82), (176, 22, 34), 40, 218)
    # Lower rim depth shadow
    d = ImageDraw.Draw(im)
    # Glossy crescent highlight top-left
    radial_glow(im, 102, 78, 34, 26, (255, 210, 196), 175)
    d.arc([cx - r + 10, cy - r + 10, cx + r - 10, cy + r - 10], 195, 265, fill=(255, 226, 216, 210), width=8)
    # Recessed ivory center jewel
    d.ellipse([cx - 29, cy - 29, cx + 29, cy + 29], fill=(128, 16, 24, 255))
    ellipse_grad(im, [cx - 24, cy - 24, cx + 24, cy + 24], (255, 255, 255), (222, 228, 238), LINE, 3)
    return im


def draw_death():
    """Carved ivory Last Death skull with bold sockets & crisp teeth."""
    im = new_canvas()
    d = ImageDraw.Draw(im)
    # Cranium + jaw silhouette
    mask = Image.new("L", (M, M), 0)
    dm = ImageDraw.Draw(mask)
    dm.ellipse([54, 42, 202, 168], fill=255)
    dm.rounded_rectangle([80, 146, 176, 212], radius=16, fill=255)
    fill_mask_grad(im, mask, (255, 255, 252), (194, 202, 216), 42, 212)
    # Subtle cheekbone & brow shading
    radial_glow(im, 106, 76, 44, 28, (255, 255, 255), 140)
    # Deep charcoal eye sockets with subtle crimson danger glint
    ellipse_grad(im, [72, 92, 116, 138], (42, 30, 44), (16, 12, 22), LINE, 3)
    ellipse_grad(im, [140, 92, 184, 138], (42, 30, 44), (16, 12, 22), LINE, 3)
    d.ellipse([88, 108, 100, 120], fill=(224, 62, 68, 210))
    d.ellipse([156, 108, 168, 120], fill=(224, 62, 68, 210))
    # Nasal cleft
    d.polygon([(128, 134), (118, 158), (138, 158)], fill=LINE)
    # Separated teeth notches
    for tx in (102, 128, 154):
        d.rounded_rectangle([tx - 5, 176, tx + 5, 212], radius=3, fill=LINE)
    d.line([(82, 174), (174, 174)], fill=(156, 164, 178, 180), width=4)
    return im


def draw_portal():
    """Beveled obsidian Nether Portal frame with glowing swirling violet vortex."""
    im = new_canvas()
    d = ImageDraw.Draw(im)
    # Obsidian outer arch
    round_rect_grad(im, [56, 38, 200, 218], 14, (64, 48, 96), (26, 18, 42), LINE, 5)
    # Bevel highlights on obsidian blocks
    d.line([(64, 46), (192, 46)], fill=(116, 94, 158, 210), width=5)
    d.line([(64, 46), (64, 210)], fill=(96, 74, 138, 190), width=5)
    # Glowing violet portal interior
    round_rect_grad(im, [80, 62, 176, 194], 6, (186, 84, 255), (98, 26, 182), LINE, 4)
    radial_glow(im, 128, 128, 44, 58, (245, 162, 255), 220)
    # Swirl ribbons
    d.arc([92, 78, 164, 152], 20, 230, fill=(248, 204, 255, 230), width=7)
    d.arc([94, 108, 162, 178], 200, 45, fill=(224, 140, 255, 220), width=7)
    d.ellipse([116, 114, 140, 142], fill=(255, 236, 255, 240))
    # Corner obsidian accents
    for x, y in [(68, 50), (186, 50), (68, 204), (186, 204)]:
        d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(154, 114, 220, 220))
    return im


def draw_gate():
    """End Portal: luminous Eye of Ender set in a sculpted teal-obsidian roundel."""
    im = new_canvas()
    d = ImageDraw.Draw(im)
    ellipse_grad(im, [44, 44, 212, 212], (52, 136, 116), (18, 54, 52), LINE, 5)
    ellipse_grad(im, [60, 60, 196, 196], (138, 248, 196), (34, 154, 108), LINE, 4)
    radial_glow(im, 128, 128, 56, 56, (198, 255, 218), 185)
    # Vertical Ender slit pupil
    ellipse_grad(im, [110, 74, 146, 182], (28, 18, 44), (10, 8, 18), (12, 40, 32, 255), 3)
    # Crisp specular highlight
    d.ellipse([86, 82, 110, 104], fill=(255, 255, 255, 235))
    d.ellipse([148, 150, 160, 162], fill=(214, 255, 234, 180))
    return im


def draw_you():
    """Sleek dimensional navigation chevron for the player's position on panned Full Map."""
    im = new_canvas()
    left = [(128, 42), (56, 208), (128, 168)]
    right = [(128, 42), (200, 208), (128, 168)]
    poly_grad(im, left, (255, 255, 255), (192, 224, 255), LINE, 5)
    poly_grad(im, right, (108, 186, 255), (34, 98, 214), LINE, 5)
    ImageDraw.Draw(im).line([(128, 50), (128, 164)], fill=(255, 255, 255, 220), width=4)
    return im


# ============================================================================
# SUPPORTED PACK BOSSES, KINGS, VANILLA BOSSES & BOSS FALLBACK
# ============================================================================

def draw_ares():
    """War Engine Ares (qol:ares_1/3): rusted iron armored war-engine snout, exhaust crest, rivets, molten eye & steel teeth."""
    im = new_canvas()
    d = ImageDraw.Draw(im)
    # Twin angular rusted iron exhaust/armor fins rising from back-left carapace
    poly_grad(im, [(50, 96), (40, 48), (74, 58), (94, 86)], (188, 86, 38), (92, 40, 18), LINE, 5)
    poly_grad(im, [(86, 78), (94, 42), (124, 56), (128, 86)], (134, 140, 152), (56, 60, 70), LINE, 5)
    # Heavy hunched iron carapace / neck hood (back-left)
    poly_grad(im, [(42, 152), (58, 76), (132, 58), (166, 86), (144, 178), (54, 188)],
              (124, 130, 142), (48, 52, 62), LINE, 5)
    # Oxidized rust plating patches across hood
    poly_grad(im, [(66, 82), (126, 64), (144, 90), (84, 112)], (222, 104, 44), (134, 52, 22))
    poly_grad(im, [(48, 136), (94, 126), (88, 170), (50, 166)], (192, 84, 36), (112, 42, 18))
    # Angular armored upper snout jutting right
    poly_grad(im, [(98, 92), (188, 82), (220, 116), (208, 144), (110, 144)],
              (160, 166, 178), (68, 74, 86), LINE, 5)
    # Bright beveled steel ridge + rust scar along snout
    d.line([(106, 94), (184, 86)], fill=(224, 232, 244, 230), width=5)
    poly_grad(im, [(128, 94), (182, 90), (196, 108), (140, 112)], (226, 108, 44), (146, 56, 22))
    # Hinged lower steel jaw + dark furnace maw
    poly_grad(im, [(106, 144), (206, 142), (198, 188), (116, 194)], (44, 20, 20), (20, 10, 12), LINE, 4)
    poly_grad(im, [(102, 172), (204, 166), (196, 200), (108, 206)], (132, 138, 152), (56, 62, 74), LINE, 5)
    # Jagged forged bright steel teeth
    for tx in (128, 150, 172, 192):
        d.polygon([(tx - 7, 144), (tx + 7, 144), (tx, 168)], fill=(234, 240, 248, 255), outline=LINE)
        d.polygon([(tx - 5, 174), (tx + 5, 174), (tx, 158)], fill=(208, 214, 226, 255), outline=LINE)
    # Molten amber furnace eye under heavy iron brow
    radial_glow(im, 144, 114, 28, 22, (255, 138, 24), 230)
    poly_grad(im, [(122, 106), (162, 100), (158, 126), (124, 124)], (255, 242, 112), (255, 96, 16), LINE, 4)
    # Steel rivets along cheek & hood
    for rx, ry in [(76, 118), (102, 160), (114, 80), (186, 104)]:
        d.ellipse([rx - 5, ry - 5, rx + 5, ry + 5], fill=(224, 230, 240, 255), outline=LINE)
    return im


def draw_humbaba():
    """Humbaba (qol:humbaba_1..4abcd): obsidian-brown demon giant with wide curved horns & twin pale fangs."""
    im = new_canvas()
    d = ImageDraw.Draw(im)
    # Extra-wide sweeping ivory bull horns arcing dramatically outward & up
    left_horn = [(86, 106), (48, 84), (34, 42), (56, 48), (78, 74), (104, 86)]
    right_horn = [(170, 106), (208, 84), (222, 42), (200, 48), (178, 74), (152, 86)]
    poly_grad(im, left_horn, (255, 246, 224), (132, 98, 78), LINE, 5)
    poly_grad(im, right_horn, (255, 246, 224), (132, 98, 78), LINE, 5)
    # Craggy obsidian-charcoal monstrous head
    head = [(72, 92), (128, 72), (184, 92), (192, 146), (168, 192), (128, 206), (88, 192), (64, 146)]
    poly_grad(im, head, (92, 58, 52), (34, 20, 24), LINE, 5)
    # Heavy furrowed brow ridges
    poly_grad(im, [(74, 104), (122, 118), (116, 132), (72, 120)], (128, 82, 72), (58, 36, 34), LINE, 4)
    poly_grad(im, [(182, 104), (134, 118), (140, 132), (184, 120)], (128, 82, 72), (58, 36, 34), LINE, 4)
    # Glowing crimson-orange demonic eyes
    radial_glow(im, 98, 130, 20, 14, (255, 84, 28), 215)
    radial_glow(im, 158, 130, 20, 14, (255, 84, 28), 215)
    d.polygon([(82, 124), (114, 132), (96, 144)], fill=(255, 214, 82, 255), outline=LINE)
    d.polygon([(174, 124), (142, 132), (160, 144)], fill=(255, 214, 82, 255), outline=LINE)
    # Grim open maw
    d.polygon([(88, 158), (168, 158), (156, 192), (100, 192)], fill=(24, 12, 16, 255), outline=LINE)
    # Signature oversized curved pale bone fangs protruding well below jaw
    poly_grad(im, [(88, 152), (116, 156), (98, 222)], (255, 250, 234), (198, 178, 148), LINE, 5)
    poly_grad(im, [(168, 152), (140, 156), (158, 222)], (255, 250, 234), (198, 178, 148), LINE, 5)
    # Center jagged teeth
    for tx in (120, 136):
        d.polygon([(tx - 6, 158), (tx + 6, 158), (tx, 178)], fill=(238, 226, 206, 255), outline=LINE)
    return im


def draw_hydra():
    """The Pale Hydra (qol:hydra_1..4): S-curved pale bone serpentine neck with crimson dorsal spines."""
    im = new_canvas()
    d = ImageDraw.Draw(im)
    # Jagged crimson dorsal spines running along the arched neck
    spines = [
        [(62, 178), (40, 158), (68, 150)],
        [(68, 148), (44, 122), (76, 118)],
        [(78, 116), (56, 86), (92, 86)],
        [(94, 84), (82, 50), (116, 62)],
        [(118, 60), (124, 38), (144, 58)],
    ]
    for sp in spines:
        poly_grad(im, sp, (214, 62, 66), (112, 20, 28), LINE, 4)
    # Sweeping pale bone-ivory S-curved neck
    neck = [
        (60, 206), (58, 152), (76, 98), (116, 62), (164, 66),
        (170, 96), (130, 98), (108, 134), (106, 178), (114, 208),
    ]
    poly_grad(im, neck, (246, 238, 226), (178, 152, 142), LINE, 5)
    # Elongated pale draconic skull curving down-right
    skull = [(126, 66), (192, 74), (218, 108), (200, 132), (138, 120), (120, 96)]
    poly_grad(im, skull, (255, 250, 242), (206, 186, 172), LINE, 5)
    # Gaping lower pale jaw & blood-red mouth interior
    poly_grad(im, [(136, 116), (204, 134), (196, 168), (132, 146)], (134, 24, 34), (58, 10, 16), LINE, 4)
    poly_grad(im, [(130, 140), (198, 158), (186, 178), (124, 158)], (236, 224, 212), (176, 156, 144), LINE, 5)
    # Sharp teeth
    for tx, ty in [(156, 124), (174, 128), (192, 132)]:
        d.polygon([(tx - 5, ty), (tx + 5, ty + 2), (tx - 1, ty + 18)], fill=(255, 252, 246, 255), outline=LINE)
    # Hollow dark eye socket with sinister crimson pupil
    d.polygon([(148, 86), (176, 92), (168, 108), (146, 102)], fill=LINE)
    d.ellipse([158, 92, 168, 102], fill=(238, 68, 68, 255))
    # Ribbed pale neck bands
    for ny in (132, 156, 180):
        d.line([(66, ny), (104, ny + 8)], fill=(150, 116, 110, 180), width=4)
    return im


def draw_nyarlathotep():
    """Nyarlathotep (qol:nyarlathotep_1..6): radial crown of dark crimson-obsidian branching tendrils behind pale horror mask."""
    im = new_canvas()
    d = ImageDraw.Draw(im)
    # Iconic radial fan of 7 jagged dark-crimson / charred-bone tendrils flaring behind head
    tendrils = [
        [(108, 138), (64, 114), (42, 76), (62, 86), (84, 108), (118, 122)],
        [(114, 122), (82, 82), (76, 44), (94, 62), (106, 90), (124, 114)],
        [(122, 114), (116, 68), (128, 36), (140, 68), (134, 114)],
        [(142, 122), (174, 82), (180, 44), (162, 62), (150, 90), (132, 114)],
        [(148, 138), (192, 114), (214, 76), (194, 86), (172, 108), (138, 122)],
        [(100, 156), (56, 154), (40, 128), (64, 134), (108, 142)],
        [(156, 156), (200, 154), (216, 128), (192, 134), (148, 142)],
    ]
    for td in tendrils:
        poly_grad(im, td, (158, 48, 48), (48, 18, 22), LINE, 4)
    # Elongated haunted pale-bone visage in foreground
    mask_pts = [(88, 116), (128, 96), (168, 116), (164, 174), (128, 214), (92, 174)]
    poly_grad(im, mask_pts, (226, 206, 196), (122, 92, 88), LINE, 5)
    # Dark vertical void fissure & hollow agonized eyes
    d.polygon([(128, 108), (116, 148), (128, 196), (140, 148)], fill=(34, 14, 20, 255))
    d.polygon([(98, 134), (120, 144), (106, 158)], fill=(26, 12, 18, 255))
    d.polygon([(158, 134), (136, 144), (150, 158)], fill=(26, 12, 18, 255))
    # Faint eldritch crimson gleam inside fissure
    radial_glow(im, 128, 146, 14, 24, (230, 56, 68), 210)
    d.ellipse([122, 138, 134, 156], fill=(255, 190, 172, 230))
    return im


def draw_ant_queen():
    """Ant Queen (qol:ant_queen): deep mahogany-red chitin head, curving mandibles, antennae & golden stripe."""
    im = new_canvas()
    d = ImageDraw.Draw(im)
    # Sweeping elbowed antennae
    for sign in (-1, 1):
        pts = [(128 + sign * 24, 92), (128 + sign * 58, 52), (128 + sign * 88, 66)]
        d.line(pts, fill=LINE, width=14, joint="curve")
        d.line(pts, fill=(176, 66, 38, 255), width=7, joint="curve")
    # Strong curved serrated pincer mandibles at bottom
    left_mand = [(94, 156), (78, 188), (108, 212), (120, 198), (104, 180), (114, 162)]
    right_mand = [(162, 156), (178, 188), (148, 212), (136, 198), (152, 180), (142, 162)]
    poly_grad(im, left_mand, (110, 34, 20), (44, 14, 10), LINE, 5)
    poly_grad(im, right_mand, (110, 34, 20), (44, 14, 10), LINE, 5)
    # Broad glossy mahogany-crimson chitin head capsule
    ellipse_grad(im, [64, 72, 192, 178], (216, 74, 42), (112, 26, 16), LINE, 5)
    # Regal golden-ochre chitin crown chevron (queen stripe accent)
    poly_grad(im, [(94, 88), (128, 76), (162, 88), (152, 108), (128, 98), (104, 108)],
              (255, 214, 108), (196, 128, 36), LINE, 4)
    # Twin glossy obsidian compound eyes
    ellipse_grad(im, [72, 114, 106, 154], (58, 48, 62), (14, 12, 18), LINE, 4)
    ellipse_grad(im, [150, 114, 184, 154], (58, 48, 62), (14, 12, 18), LINE, 4)
    d.ellipse([80, 122, 92, 134], fill=(255, 255, 255, 235))
    d.ellipse([158, 122, 170, 134], fill=(255, 255, 255, 235))
    return im


def draw_therizinosaurus():
    """Therizinosaurus King: hooked dark beak, fiery orange eye, crimson wattle, russet-white crest & fanned triple scythe claws."""
    im = new_canvas()
    d = ImageDraw.Draw(im)
    # Feathered warm russet-chestnut neck & crest (upper-right)
    neck = [(114, 52), (172, 46), (206, 78), (204, 142), (186, 176), (124, 168), (104, 114)]
    poly_grad(im, neck, (214, 108, 46), (108, 48, 22), LINE, 5)
    # Iconic bright ivory-cream feathered throat stripe
    poly_grad(im, [(124, 96), (172, 86), (178, 154), (132, 160)], (255, 248, 238), (196, 184, 168), LINE, 4)
    # Vivid scarlet hanging throat wattle
    poly_grad(im, [(100, 104), (134, 102), (136, 148), (110, 154), (94, 132)],
              (248, 56, 54), (154, 18, 26), LINE, 4)
    # Bold hooked slate-black bird-of-prey beak projecting left
    beak = [(134, 56), (76, 62), (38, 92), (58, 114), (130, 104)]
    poly_grad(im, beak, (120, 128, 146), (42, 46, 58), LINE, 5)
    d.line([(50, 92), (122, 88)], fill=LINE, width=4)
    d.line([(76, 68), (122, 66)], fill=(192, 202, 218, 220), width=4)
    # Intense fiery orange-red ringed eye
    ellipse_grad(im, [118, 58, 158, 98], (255, 118, 30), (194, 28, 18), LINE, 4)
    d.ellipse([130, 70, 146, 86], fill=LINE)
    d.ellipse([132, 70, 139, 77], fill=(255, 246, 192, 255))
    # Signature FANNED TRIPLE SCYTHE CLAWS sweeping dramatically across bottom-left (breaks silhouette cleanly!)
    claw1 = [(164, 156), (112, 150), (62, 164), (36, 188), (74, 178), (118, 172), (168, 172)]
    claw2 = [(176, 172), (126, 170), (80, 186), (54, 212), (94, 200), (136, 190), (182, 188)]
    claw3 = [(186, 188), (144, 190), (108, 206), (90, 226), (124, 216), (160, 206), (194, 202)]
    for cl, ct, cb in [
        (claw1, (164, 170, 186), (54, 56, 68)),
        (claw2, (148, 154, 170), (46, 48, 60)),
        (claw3, (132, 138, 154), (38, 40, 52)),
    ]:
        poly_grad(im, cl, ct, cb, LINE, 4)
    d.line([(62, 172), (128, 158)], fill=(232, 238, 248, 220), width=4)
    d.line([(80, 192), (142, 178)], fill=(220, 226, 238, 210), width=4)
    return im


def draw_baryonyx():
    """Baryonyx King: long crocodile-like slate-blue snout, russet nasal stripe, golden eye & serrated jaw."""
    im = new_canvas()
    d = ImageDraw.Draw(im)
    # Armored dark slate-blue head & muscular neck crest (left)
    head = [(44, 186), (48, 104), (88, 66), (142, 68), (156, 116), (124, 196)]
    poly_grad(im, head, (76, 110, 134), (28, 46, 62), LINE, 5)
    # Iconic long narrow crocodile-like upper snout extending right
    snout = [(108, 76), (206, 98), (218, 122), (202, 138), (106, 132)]
    poly_grad(im, snout, (94, 134, 158), (38, 62, 82), LINE, 5)
    # Distinctive russet-ochre crest stripe along top of snout (from look_baryonyx_concept.png)
    poly_grad(im, [(106, 76), (174, 92), (168, 104), (104, 90)], (218, 116, 56), (148, 66, 28))
    # Pale throat underside
    poly_grad(im, [(52, 162), (112, 158), (116, 194), (50, 194)], (176, 184, 180), (110, 118, 118))
    # Open crimson-gummed mouth & lower jaw
    poly_grad(im, [(104, 130), (202, 138), (190, 168), (100, 164)], (152, 34, 40), (74, 14, 20), LINE, 4)
    poly_grad(im, [(98, 156), (196, 162), (188, 182), (96, 178)], (72, 104, 126), (32, 48, 64), LINE, 5)
    # Serrated ivory fish-catching teeth along the long snout
    for tx, ty in [(126, 133), (144, 134), (162, 136), (180, 138), (196, 139)]:
        d.polygon([(tx - 5, ty), (tx + 5, ty), (tx, ty + 15)], fill=(252, 248, 236, 255), outline=LINE)
    for tx, ty in [(134, 160), (154, 161), (174, 162)]:
        d.polygon([(tx - 4, ty), (tx + 4, ty), (tx, ty - 11)], fill=(240, 236, 224, 255), outline=LINE)
    # Fierce golden-amber reptilian eye under dark brow ridge
    ellipse_grad(im, [92, 86, 124, 116], (255, 226, 76), (222, 134, 18), LINE, 4)
    d.polygon([(108, 90), (113, 101), (108, 112), (103, 101)], fill=LINE)
    d.ellipse([99, 92, 105, 98], fill=(255, 255, 255, 240))
    return im


def draw_warden():
    """Warden (minecraft:warden): sculk-teal horned blind skull with glowing cyan acoustic tendrils."""
    im = new_canvas()
    d = ImageDraw.Draw(im)
    # Wide flaring bioluminescent cyan acoustic sensors/ears
    left_ear = [(84, 96), (48, 62), (42, 92), (56, 108), (44, 126), (62, 136), (86, 128)]
    right_ear = [(172, 96), (208, 62), (214, 92), (200, 108), (212, 126), (194, 136), (170, 128)]
    poly_grad(im, left_ear, (112, 248, 255), (26, 146, 174), LINE, 5)
    poly_grad(im, right_ear, (112, 248, 255), (26, 146, 174), LINE, 5)
    radial_glow(im, 64, 96, 24, 24, (110, 250, 255), 140)
    radial_glow(im, 192, 96, 24, 24, (110, 250, 255), 140)
    # Deep sculk-navy armored head block
    round_rect_grad(im, [78, 66, 178, 196], 18, (40, 96, 118), (16, 42, 58), LINE, 5)
    # Smooth bone-pale blind forehead crest
    round_rect_grad(im, [94, 78, 162, 114], 10, (192, 206, 202), (120, 140, 142), LINE, 4)
    # Deep gaping dark sonic cavity
    round_rect_grad(im, [92, 124, 164, 182], 12, (16, 24, 34), (8, 12, 20), LINE, 4)
    # Glowing cyan acoustic core & bone teeth ribs
    radial_glow(im, 128, 154, 28, 22, (82, 246, 255), 210)
    for tx in (106, 128, 150):
        d.rounded_rectangle([tx - 6, 124, tx + 6, 142], radius=3, fill=(214, 226, 220, 255), outline=LINE)
        d.rounded_rectangle([tx - 6, 164, tx + 6, 182], radius=3, fill=(214, 226, 220, 255), outline=LINE)
    return im


def draw_wither():
    """Wither (minecraft:wither): iconic triad of three blackened skulls with glowing pale eyes."""
    im = new_canvas()
    d = ImageDraw.Draw(im)
    # Dark skeletal spine & ribs below heads
    round_rect_grad(im, [114, 152, 142, 212], 6, (72, 76, 88), (28, 30, 38), LINE, 4)
    for ry in (166, 186):
        round_rect_grad(im, [88, ry, 168, ry + 12], 5, (86, 90, 102), (38, 40, 50), LINE, 4)
    # Flanking side skulls (left & right)
    for sx, sy, sw, sh in [(46, 96, 48, 52), (162, 96, 48, 52)]:
        round_rect_grad(im, [sx, sy, sx + sw, sy + sh], 10, (92, 96, 110), (34, 36, 46), LINE, 5)
        d.rectangle([sx + 8, sy + 18, sx + 20, sy + 28], fill=(238, 248, 255, 255))
        d.rectangle([sx + 28, sy + 18, sx + 40, sy + 28], fill=(238, 248, 255, 255))
        d.line([(sx + 10, sy + 38), (sx + sw - 10, sy + 38)], fill=LINE, width=4)
    # Commanding central skull (larger & higher)
    round_rect_grad(im, [86, 56, 170, 158], 14, (112, 118, 134), (38, 40, 52), LINE, 5)
    # Glowing icy-white eyes
    radial_glow(im, 108, 98, 16, 12, (206, 236, 255), 180)
    radial_glow(im, 148, 98, 16, 12, (206, 236, 255), 180)
    d.rounded_rectangle([96, 90, 118, 106], radius=3, fill=(246, 252, 255, 255), outline=LINE)
    d.rounded_rectangle([138, 90, 160, 106], radius=3, fill=(246, 252, 255, 255), outline=LINE)
    # Stern grim jaw line
    d.rounded_rectangle([100, 126, 156, 144], radius=4, fill=(22, 22, 30, 255))
    for tx in (112, 128, 144):
        d.line([(tx, 126), (tx, 144)], fill=(122, 128, 142, 255), width=4)
    return im


def draw_dragon():
    """Ender Dragon (minecraft:ender_dragon): obsidian horned dragon head with glowing magenta eyes."""
    im = new_canvas()
    d = ImageDraw.Draw(im)
    # Swept-back silver-obsidian horns
    poly_grad(im, [(86, 86), (52, 46), (78, 52), (108, 76)], (176, 182, 198), (74, 76, 90), LINE, 5)
    poly_grad(im, [(170, 86), (204, 46), (178, 52), (148, 76)], (176, 182, 198), (74, 76, 90), LINE, 5)
    # Broad obsidian dragon skull
    skull = [(68, 86), (128, 68), (188, 86), (192, 142), (168, 174), (88, 174), (64, 142)]
    poly_grad(im, skull, (72, 64, 88), (24, 20, 34), LINE, 5)
    # Forward ridged snout
    snout = [(88, 134), (168, 134), (162, 196), (94, 196)]
    poly_grad(im, snout, (88, 80, 108), (34, 30, 48), LINE, 5)
    # Fierce glowing violet-magenta eyes
    radial_glow(im, 96, 118, 22, 14, (230, 74, 255), 220)
    radial_glow(im, 160, 118, 22, 14, (230, 74, 255), 220)
    d.polygon([(78, 110), (114, 118), (106, 132), (80, 124)], fill=(242, 116, 255, 255), outline=LINE)
    d.polygon([(178, 110), (142, 118), (150, 132), (176, 124)], fill=(242, 116, 255, 255), outline=LINE)
    d.ellipse([94, 116, 104, 126], fill=(255, 232, 255, 255))
    d.ellipse([152, 116, 162, 126], fill=(255, 232, 255, 255))
    # Nostrils & fangs
    d.ellipse([104, 158, 116, 170], fill=LINE)
    d.ellipse([140, 158, 152, 170], fill=LINE)
    for tx in (102, 120, 136, 154):
        d.polygon([(tx - 6, 192), (tx + 6, 192), (tx, 210)], fill=(238, 232, 246, 255), outline=LINE)
    return im


def draw_boss_fallback():
    """Legible Boss fallback (Elder Guardian & unmapped bosses): fierce crimson-obsidian horned oni mask."""
    im = new_canvas()
    d = ImageDraw.Draw(im)
    # Curved golden-ivory horns (not a generic crown!)
    poly_grad(im, [(82, 92), (48, 52), (76, 56), (104, 82)], (255, 224, 122), (186, 116, 28), LINE, 5)
    poly_grad(im, [(174, 92), (208, 52), (180, 56), (152, 82)], (255, 224, 122), (186, 116, 28), LINE, 5)
    # Fierce crimson demon mask
    face = [(70, 86), (128, 70), (186, 86), (190, 146), (166, 194), (128, 210), (90, 194), (66, 146)]
    poly_grad(im, face, (238, 62, 58), (132, 20, 32), LINE, 5)
    # Angry slanted glowing eyes
    radial_glow(im, 98, 126, 20, 14, (255, 216, 76), 200)
    radial_glow(im, 158, 126, 20, 14, (255, 216, 76), 200)
    d.polygon([(80, 114), (116, 128), (94, 138)], fill=(255, 242, 164, 255), outline=LINE)
    d.polygon([(176, 114), (140, 128), (162, 138)], fill=(255, 242, 164, 255), outline=LINE)
    # Snarling jaw with white fangs
    d.rounded_rectangle([92, 158, 164, 190], radius=8, fill=(28, 12, 18, 255), outline=LINE, width=4)
    for tx in (104, 152):
        d.polygon([(tx - 7, 158), (tx + 7, 158), (tx, 184)], fill=(255, 250, 238, 255), outline=LINE)
    for tx in (120, 136):
        d.polygon([(tx - 5, 190), (tx + 5, 190), (tx, 174)], fill=(246, 236, 224, 255), outline=LINE)
    return im


# ============================================================================
# HARMONIZED HD WAYPOINTS, LANDMARKS, PETS, POINTERS & PAGE ICONS
# ============================================================================

def draw_house():
    im = new_canvas()
    d = ImageDraw.Draw(im)
    # Chimney
    round_rect_grad(im, [154, 54, 180, 108], 4, (132, 140, 152), (76, 82, 94), LINE, 4)
    # Walls
    round_rect_grad(im, [68, 118, 188, 206], 6, (250, 246, 238), (206, 202, 196), LINE, 5)
    # Pitched crimson roof
    poly_grad(im, [(46, 124), (128, 52), (210, 124), (192, 134), (128, 78), (64, 134)],
              (242, 74, 64), (164, 28, 36), LINE, 5)
    # Oak door & sky window
    round_rect_grad(im, [86, 146, 122, 206], 5, (176, 116, 62), (104, 62, 30), LINE, 4)
    round_rect_grad(im, [138, 142, 172, 174], 5, (134, 220, 255), (56, 132, 218), LINE, 4)
    d.ellipse([110, 174, 117, 181], fill=(255, 224, 108, 255))
    return im


def draw_chest():
    im = new_canvas()
    d = ImageDraw.Draw(im)
    round_rect_grad(im, [52, 66, 204, 198], 14, (226, 152, 68), (138, 78, 30), LINE, 5)
    # Metal corner bands & lid seam
    d.rectangle([54, 120, 202, 134], fill=(78, 48, 26, 255))
    d.line([(62, 76), (194, 76)], fill=(255, 206, 132, 210), width=5)
    # Latch plate
    round_rect_grad(im, [112, 106, 144, 154], 6, (255, 240, 170), (196, 144, 42), LINE, 4)
    d.ellipse([123, 122, 133, 134], fill=LINE)
    return im


def draw_mine():
    im = new_canvas()
    d = ImageDraw.Draw(im)
    # Wooden handle diagonal
    d.line([(64, 198), (168, 94)], fill=LINE, width=24)
    d.line([(64, 198), (168, 94)], fill=(184, 122, 66, 255), width=14)
    d.line([(66, 194), (162, 98)], fill=(224, 168, 108, 200), width=4)
    # Curved diamond pickaxe head
    head = [(78, 60), (144, 62), (194, 112), (196, 178), (174, 164), (164, 118), (136, 90), (92, 82)]
    poly_grad(im, head, (150, 246, 255), (36, 138, 214), LINE, 5)
    d.line([(96, 68), (142, 72), (182, 112)], fill=(232, 254, 255, 230), width=5)
    return im


def draw_sword():
    im = new_canvas()
    d = ImageDraw.Draw(im)
    # Blade
    poly_grad(im, [(102, 140), (192, 50), (208, 50), (208, 66), (118, 156)],
              (238, 252, 255), (72, 168, 236), LINE, 5)
    d.line([(114, 142), (198, 58)], fill=(255, 255, 255, 220), width=5)
    # Gold crossguard
    poly_grad(im, [(74, 118), (92, 108), (148, 164), (138, 182)], (255, 224, 88), (204, 132, 22), LINE, 5)
    # Grip & pommel
    d.line([(98, 158), (62, 194)], fill=LINE, width=22)
    d.line([(98, 158), (62, 194)], fill=(154, 96, 48, 255), width=12)
    ellipse_grad(im, [48, 180, 78, 210], (255, 226, 96), (198, 128, 24), LINE, 4)
    return im


def draw_star():
    im = new_canvas()
    pts = []
    for i in range(10):
        r = 84 if i % 2 == 0 else 38
        a = -math.pi / 2 + i * math.pi / 5
        pts.append((128 + math.cos(a) * r, 132 + math.sin(a) * r))
    poly_grad(im, pts, (255, 244, 120), (232, 152, 18), LINE, 5)
    radial_glow(im, 120, 112, 34, 34, (255, 255, 220), 175)
    return im


def draw_heart():
    im = new_canvas()
    mask = Image.new("L", (M, M), 0)
    dm = ImageDraw.Draw(mask)
    dm.ellipse([48, 56, 134, 142], fill=255)
    dm.ellipse([122, 56, 208, 142], fill=255)
    dm.polygon([(52, 114), (204, 114), (128, 206)], fill=255)
    fill_mask_grad(im, mask, (255, 92, 92), (176, 22, 38), 56, 206)
    radial_glow(im, 86, 86, 26, 20, (255, 222, 220), 180)
    return im


def draw_tree():
    im = new_canvas()
    round_rect_grad(im, [110, 142, 146, 208], 6, (176, 114, 62), (96, 56, 26), LINE, 5)
    mask = Image.new("L", (M, M), 0)
    dm = ImageDraw.Draw(mask)
    for cx, cy, r in [(128, 86, 48), (88, 112, 38), (168, 112, 38), (128, 126, 42)]:
        dm.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
    fill_mask_grad(im, mask, (148, 228, 92), (38, 128, 54), 38, 168)
    radial_glow(im, 108, 76, 30, 24, (216, 255, 160), 140)
    return im


def draw_farm():
    im = new_canvas()
    d = ImageDraw.Draw(im)
    round_rect_grad(im, [48, 162, 208, 204], 10, (178, 122, 66), (98, 58, 28), LINE, 5)
    for wx in (80, 128, 176):
        d.line([(wx, 162), (wx, 74)], fill=(72, 166, 62, 255), width=8)
        for wy in (76, 100, 124):
            ellipse_grad(im, [wx - 16, wy - 10, wx + 16, wy + 12], (255, 228, 98), (212, 146, 28), LINE, 3)
    return im


def draw_boat():
    im = new_canvas()
    d = ImageDraw.Draw(im)
    # Mast & crisp billowed sail
    d.line([(122, 54), (122, 152)], fill=LINE, width=10)
    poly_grad(im, [(126, 56), (196, 142), (126, 142)], (255, 255, 255), (210, 220, 234), LINE, 4)
    poly_grad(im, [(118, 70), (74, 142), (118, 142)], (242, 246, 252), (194, 206, 222), LINE, 4)
    # Hull
    poly_grad(im, [(50, 146), (206, 146), (184, 186), (72, 186)], (216, 146, 74), (124, 72, 30), LINE, 5)
    # Water wave
    d.arc([48, 174, 112, 204], 180, 360, fill=(84, 188, 255, 255), width=9)
    d.arc([102, 174, 164, 204], 180, 360, fill=(84, 188, 255, 255), width=9)
    d.arc([154, 174, 212, 204], 180, 360, fill=(84, 188, 255, 255), width=9)
    return im


def draw_fire():
    im = new_canvas()
    d = ImageDraw.Draw(im)
    # Crossed campfire logs
    d.line([(62, 198), (194, 174)], fill=LINE, width=22)
    d.line([(62, 198), (194, 174)], fill=(154, 96, 48, 255), width=12)
    d.line([(62, 174), (194, 198)], fill=LINE, width=22)
    d.line([(62, 174), (194, 198)], fill=(176, 114, 62, 255), width=12)
    # Outer flame
    outer = [(128, 44), (178, 108), (180, 158), (128, 184), (76, 158), (78, 108)]
    poly_grad(im, outer, (255, 114, 34), (206, 36, 26), LINE, 5)
    inner = [(128, 86), (158, 134), (150, 168), (128, 178), (106, 168), (98, 134)]
    poly_grad(im, inner, (255, 248, 146), (255, 176, 34))
    return im


def draw_flag():
    im = new_canvas()
    d = ImageDraw.Draw(im)
    # Pennant
    poly_grad(im, [(86, 56), (202, 74), (184, 104), (202, 134), (86, 146)],
              (102, 194, 255), (34, 102, 208), LINE, 5)
    # Pole & base
    d.line([(82, 52), (82, 204)], fill=LINE, width=16)
    d.line([(82, 52), (82, 204)], fill=(196, 142, 82, 255), width=8)
    round_rect_grad(im, [62, 194, 104, 212], 5, (164, 112, 62), (96, 58, 28), LINE, 4)
    return im


def draw_tower():
    """Tower of Babel stepped ziggurat with glowing golden beacon crown."""
    im = new_canvas()
    d = ImageDraw.Draw(im)
    tiers = [
        (56, 166, 200, 206),
        (72, 128, 184, 168),
        (88, 92, 168, 130),
        (106, 62, 150, 94),
    ]
    for x0, y0, x1, y1 in tiers:
        round_rect_grad(im, [x0, y0, x1, y1], 5, (206, 152, 92), (128, 82, 42), LINE, 5)
    # Dark arched portal & windows
    round_rect_grad(im, [114, 174, 142, 206], 8, (48, 34, 28), (18, 14, 16))
    for wx in (96, 128, 160):
        d.rectangle([wx - 6, 140, wx + 6, 156], fill=LINE)
    for wx in (108, 148):
        d.rectangle([wx - 6, 104, wx + 6, 118], fill=LINE)
    # Beacon flame
    radial_glow(im, 128, 52, 22, 18, (255, 226, 86), 210)
    ellipse_grad(im, [114, 42, 142, 66], (255, 250, 180), (255, 178, 34), LINE, 3)
    return im


def draw_cenote():
    """Jungle-rimmed deep turquoise cenote sinkhole."""
    im = new_canvas()
    ellipse_grad(im, [46, 54, 210, 202], (116, 204, 78), (38, 118, 48), LINE, 5)
    ellipse_grad(im, [64, 72, 192, 184], (148, 154, 164), (84, 90, 102), LINE, 4)
    ellipse_grad(im, [78, 86, 178, 170], (86, 224, 248), (24, 88, 182), LINE, 4)
    radial_glow(im, 118, 116, 28, 20, (196, 252, 255), 175)
    return im


def draw_nest():
    """Terracotta anthill mound with dark central tunnel."""
    im = new_canvas()
    poly_grad(im, [(46, 198), (106, 68), (150, 68), (210, 198)], (202, 128, 68), (112, 60, 28), LINE, 5)
    ellipse_grad(im, [96, 134, 160, 198], (44, 26, 20), (16, 10, 12), LINE, 4)
    ellipse_grad(im, [116, 76, 140, 96], (54, 34, 24), (20, 12, 14))
    return im


def draw_player():
    """Friendly player portrait sticker."""
    im = new_canvas()
    d = ImageDraw.Draw(im)
    # Shoulders / sapphire tunic
    poly_grad(im, [(58, 206), (72, 156), (184, 156), (198, 206)], (86, 176, 248), (34, 92, 196), LINE, 5)
    # Head
    round_rect_grad(im, [78, 56, 178, 154], 16, (248, 196, 154), (206, 138, 96), LINE, 5)
    # Hair cap
    poly_grad(im, [(76, 98), (78, 56), (178, 56), (180, 98), (166, 84), (90, 84)],
              (136, 88, 50), (78, 46, 24), LINE, 4)
    # Crisp eyes
    d.rounded_rectangle([96, 104, 114, 120], radius=4, fill=(255, 255, 255, 255))
    d.rounded_rectangle([142, 104, 160, 120], radius=4, fill=(255, 255, 255, 255))
    d.rectangle([104, 106, 114, 120], fill=(38, 92, 186, 255))
    d.rectangle([142, 106, 152, 120], fill=(38, 92, 186, 255))
    d.arc([110, 126, 146, 144], 15, 165, fill=(120, 68, 42, 255), width=5)
    return im


def draw_pet():
    """Warm sculpted paw emblem for tame animals without a bespoke species icon."""
    im = new_canvas()
    # Main pad
    ellipse_grad(im, [76, 124, 180, 202], (228, 164, 98), (144, 86, 40), LINE, 5)
    # Four toes
    for cx, cy, rx, ry in [(72, 106, 20, 26), (108, 76, 20, 28), (148, 76, 20, 28), (184, 106, 20, 26)]:
        ellipse_grad(im, [cx - rx, cy - ry, cx + rx, cy + ry], (236, 174, 106), (150, 92, 44), LINE, 5)
    return im


def draw_goal():
    """Zoo / guided goal wooden trail signpost."""
    im = new_canvas()
    d = ImageDraw.Draw(im)
    round_rect_grad(im, [118, 56, 138, 204], 5, (174, 118, 62), (96, 58, 28), LINE, 5)
    poly_grad(im, [(54, 76), (182, 76), (206, 106), (182, 136), (54, 136)],
              (255, 224, 96), (214, 146, 24), LINE, 5)
    d.line([(72, 98), (168, 98)], fill=(96, 58, 18, 220), width=7)
    d.line([(72, 116), (152, 116)], fill=(96, 58, 18, 220), width=7)
    ellipse_grad(im, [88, 190, 168, 212], (116, 204, 78), (44, 128, 52), LINE, 4)
    return im


def draw_horse():
    im = new_canvas()
    d = ImageDraw.Draw(im)
    # Mane
    poly_grad(im, [(74, 62), (112, 54), (106, 176), (62, 176)], (98, 58, 30), (54, 30, 16), LINE, 5)
    # Ears
    poly_grad(im, [(98, 80), (110, 44), (128, 76)], (206, 144, 86), (134, 82, 42), LINE, 5)
    # Neck + snout
    poly_grad(im, [(78, 196), (90, 82), (144, 74), (196, 124), (182, 152), (138, 140), (138, 196)],
              (216, 156, 94), (138, 86, 44), LINE, 5)
    # Bridle / collar accent
    poly_grad(im, [(76, 174), (142, 174), (146, 198), (72, 198)], (228, 62, 56), (146, 24, 30), LINE, 4)
    d.ellipse([126, 96, 142, 112], fill=LINE)
    d.ellipse([129, 98, 134, 103], fill=(255, 255, 255, 240))
    return im


def draw_dog():
    im = new_canvas()
    d = ImageDraw.Draw(im)
    # Pointed ears
    poly_grad(im, [(68, 108), (64, 52), (108, 82)], (188, 194, 206), (118, 124, 138), LINE, 5)
    poly_grad(im, [(188, 108), (192, 52), (148, 82)], (188, 194, 206), (118, 124, 138), LINE, 5)
    # Face
    round_rect_grad(im, [66, 76, 190, 186], 28, (220, 226, 236), (142, 148, 162), LINE, 5)
    ellipse_grad(im, [96, 132, 160, 180], (255, 255, 255), (218, 224, 234))
    # Red collar + gold tag
    round_rect_grad(im, [82, 176, 174, 202], 8, (238, 64, 58), (154, 24, 32), LINE, 4)
    ellipse_grad(im, [118, 182, 138, 202], (255, 228, 96), (206, 140, 22), LINE, 3)
    # Eyes & nose
    d.ellipse([90, 112, 108, 130], fill=LINE)
    d.ellipse([148, 112, 166, 130], fill=LINE)
    d.ellipse([94, 115, 100, 121], fill=(255, 255, 255, 240))
    d.ellipse([152, 115, 158, 121], fill=(255, 255, 255, 240))
    d.polygon([(114, 142), (142, 142), (128, 160)], fill=LINE)
    return im


def draw_cat():
    im = new_canvas()
    d = ImageDraw.Draw(im)
    poly_grad(im, [(66, 112), (62, 54), (112, 84)], (255, 166, 74), (196, 98, 28), LINE, 5)
    poly_grad(im, [(190, 112), (194, 54), (144, 84)], (255, 166, 74), (196, 98, 28), LINE, 5)
    ellipse_grad(im, [60, 78, 196, 194], (255, 178, 84), (204, 104, 30), LINE, 5)
    ellipse_grad(im, [98, 136, 158, 184], (255, 252, 246), (232, 224, 214))
    # Bright green eyes
    ellipse_grad(im, [84, 112, 112, 138], (164, 246, 104), (56, 156, 48), LINE, 3)
    ellipse_grad(im, [144, 112, 172, 138], (164, 246, 104), (56, 156, 48), LINE, 3)
    d.ellipse([94, 118, 104, 132], fill=LINE)
    d.ellipse([152, 118, 162, 132], fill=LINE)
    d.polygon([(118, 146), (138, 146), (128, 158)], fill=(244, 132, 138, 255))
    return im


def draw_parrot():
    im = new_canvas()
    d = ImageDraw.Draw(im)
    # Hooked yellow-ivory beak
    poly_grad(im, [(86, 106), (52, 120), (62, 152), (96, 136)], (255, 228, 96), (204, 140, 26), LINE, 5)
    # Scarlet head & neck
    ellipse_grad(im, [78, 56, 188, 166], (248, 72, 62), (172, 24, 34), LINE, 5)
    # Yellow & cobalt wing shoulder
    poly_grad(im, [(102, 146), (192, 132), (196, 198), (112, 202)], (72, 162, 248), (28, 78, 186), LINE, 5)
    poly_grad(im, [(106, 142), (186, 130), (178, 158), (112, 164)], (255, 224, 78), (218, 146, 22))
    # White eye patch
    ellipse_grad(im, [90, 84, 134, 124], (255, 255, 255), (226, 232, 242), LINE, 3)
    d.ellipse([104, 96, 120, 112], fill=LINE)
    d.ellipse([107, 98, 112, 103], fill=(255, 255, 255, 240))
    return im


def draw_far_dot(c_top, c_bot):
    """Compact luminous faceted gem for off-screen player_far / boss_far rim dots."""
    im = new_canvas()
    ellipse_grad(im, [82, 82, 174, 174], c_top, c_bot, LINE, 5)
    radial_glow(im, 114, 110, 24, 20, (255, 255, 255), 185)
    return im


def draw_pointer(k):
    """Crisp beveled golden directional arrowhead for 16 directions (0 = North, clockwise)."""
    im = new_canvas()
    ang = k * math.pi / 8.0
    ca, sa = math.cos(ang), math.sin(ang)

    def rot(x, y):
        return (128 + x * ca - y * sa, 128 + x * sa + y * ca)

    # Left & right bevel halves
    left = [rot(0, -78), rot(-48, 52), rot(0, 26)]
    right = [rot(0, -78), rot(48, 52), rot(0, 26)]
    poly_grad(im, left, (255, 240, 128), (242, 168, 22), LINE, 4)
    poly_grad(im, right, (242, 178, 36), (196, 112, 10), LINE, 4)
    return im


def draw_page_marks():
    """Map Signs page icon for Mob Marks (clean creeper-green stylized mob mark)."""
    im = new_canvas()
    d = ImageDraw.Draw(im)
    round_rect_grad(im, [56, 56, 200, 200], 18, (132, 220, 92), (48, 134, 52), LINE, 5)
    d.rectangle([82, 92, 114, 124], fill=LINE)
    d.rectangle([142, 92, 174, 124], fill=LINE)
    d.rectangle([114, 124, 142, 162], fill=LINE)
    d.rectangle([96, 142, 114, 178], fill=LINE)
    d.rectangle([142, 142, 160, 178], fill=LINE)
    return im


def draw_page_rim():
    """Map Signs page icon for At the Rim."""
    im = new_canvas()
    ellipse_grad(im, [56, 56, 200, 200], (124, 212, 86), (48, 134, 58), LINE, 5)
    # Red boss gem + blue player gem perched at rim
    ellipse_grad(im, [156, 70, 206, 120], (255, 96, 88), (176, 24, 34), LINE, 4)
    ellipse_grad(im, [54, 144, 104, 194], (98, 188, 255), (34, 96, 208), LINE, 4)
    return im


def draw_page_points():
    """Map Signs page icon for legacy Map Points fallback."""
    im = new_canvas()
    round_rect_grad(im, [110, 48, 146, 208], 6, (255, 255, 255), (206, 212, 224), LINE, 5)
    round_rect_grad(im, [48, 110, 208, 146], 6, (255, 255, 255), (206, 212, 224), LINE, 5)
    round_rect_grad(im, [104, 104, 152, 152], 8, (255, 84, 76), (174, 24, 34), LINE, 5)
    return im


DRAWERS = {
    # Waypoints
    "pin": draw_pin,
    "house": draw_house,
    "chest": draw_chest,
    "mine": draw_mine,
    "sword": draw_sword,
    "star": draw_star,
    "heart": draw_heart,
    "tree": draw_tree,
    "farm": draw_farm,
    "boat": draw_boat,
    "fire": draw_fire,
    "flag": draw_flag,
    # Own map signs
    "home": draw_home,
    "bed": draw_bed,
    "death": draw_death,
    "portal": draw_portal,
    "gate": draw_gate,
    "tower": draw_tower,
    "cenote": draw_cenote,
    "nest": draw_nest,
    "boss": draw_boss_fallback,
    "player": draw_player,
    "pet": draw_pet,
    "goal": draw_goal,
    "you": draw_you,
    # Creatures (pets, vanilla bosses, pack bosses, pack kings)
    "horse": draw_horse,
    "dog": draw_dog,
    "cat": draw_cat,
    "parrot": draw_parrot,
    "warden": draw_warden,
    "wither": draw_wither,
    "dragon": draw_dragon,
    "ares": draw_ares,
    "humbaba": draw_humbaba,
    "hydra": draw_hydra,
    "nyarlathotep": draw_nyarlathotep,
    "ant_queen": draw_ant_queen,
    "therizinosaurus": draw_therizinosaurus,
    "baryonyx": draw_baryonyx,
    # Far dots
    "player_far": lambda: draw_far_dot((118, 198, 255), (34, 96, 212)),
    "boss_far": lambda: draw_far_dot((255, 98, 92), (178, 24, 36)),
    # Page-only icons
    "marks": draw_page_marks,
    "rim": draw_page_rim,
    "points": draw_page_points,
}


def main():
    parser = argparse.ArgumentParser(description="Build HD minimap stickers and sign_data.js")
    default_root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    parser.add_argument("--out-root", default=default_root, help="Pack or overlay root containing QoL_BP and QoL_RP")
    parser.add_argument("--masters-dir", default=None, help="Optional folder to save 256x256 master PNGs")
    args = parser.parse_args()

    out_tex = os.path.join(args.out_root, "QoL_RP", "textures", "ui", "signs")
    out_js = os.path.join(args.out_root, "QoL_BP", "scripts", "sign_data.js")
    os.makedirs(out_tex, exist_ok=True)
    os.makedirs(os.path.dirname(out_js), exist_ok=True)
    if args.masters_dir:
        os.makedirs(args.masters_dir, exist_ok=True)

    # Index 0 = s100 (fully transparent empty slot)
    made = [Image.new("RGBA", (OUT_SIZE, OUT_SIZE), (0, 0, 0, 0))]
    codes = {"one": {}, "lead": {}, "pile": {}}

    def add(master_im):
        made.append(downsample_hd(master_im, OUT_SIZE))
        return 99 + len(made)

    ordered_keys = WAYPOINT_KEYS + OWN_KEYS + list(CREATURE_IDS.keys())
    masters = {}
    for k in ordered_keys:
        raw = DRAWERS[k]()
        masters[k] = raw
        one_m = finish_sticker(raw, gold=False, with_pile=False)
        if args.masters_dir:
            one_m.save(os.path.join(args.masters_dir, f"{k}.png"), optimize=True)
        codes["one"][k] = add(one_m)
        if k in LEAD_KEYS:
            lead_m = finish_sticker(raw, gold=True, with_pile=False)
            codes["lead"][k] = add(lead_m)
        if k not in ("you", "goal"):
            pile_m = finish_sticker(raw, gold=False, with_pile=True)
            codes["pile"][k] = add(pile_m)

    for k in SMALL_KEYS:
        raw = DRAWERS[k]()
        codes["one"][k] = add(finish_sticker(raw, gold=False, with_pile=False, rim_scale=0.85))

    codes["pointer"] = add(finish_sticker(draw_pointer(0), gold=False, with_pile=False, rim_scale=0.85))
    for i in range(1, 16):
        add(finish_sticker(draw_pointer(i), gold=False, with_pile=False, rim_scale=0.85))

    # Sanity invariants for 2.115.1 HUD bindings
    assert len(made) <= 900, f"Too many signs ({len(made)} > 900)"
    assert codes["pile"]["pin"] == 103, f"PIN_PLUS drifted: {codes['pile']['pin']}"
    assert codes["one"]["house"] == 104, f"house drifted: {codes['one']['house']}"
    assert codes["one"]["star"] == 116, f"star drifted: {codes['one']['star']}"

    for old in os.listdir(out_tex):
        if old.endswith(".png"):
            os.remove(os.path.join(out_tex, old))

    for i, im in enumerate(made):
        im.save(os.path.join(out_tex, f"s{100 + i}.png"), optimize=True)

    # Page icons and *_off faded states
    for k in PAGE_KEYS:
        im = downsample_hd(finish_sticker(DRAWERS[k]()), OUT_SIZE)
        im.save(os.path.join(out_tex, f"{k}.png"), optimize=True)
        faded(im).save(os.path.join(out_tex, f"{k}_off.png"), optimize=True)
    for k in OFF_KEYS:
        im = made[codes["one"][k] - 100]
        faded(im).save(os.path.join(out_tex, f"{k}_off.png"), optimize=True)

    creature_map = {
        (ident if ":" in ident else "minecraft:" + ident): k
        for k, ids in CREATURE_IDS.items()
        for ident in ids.split()
    }
    with open(out_js, "w", encoding="utf-8") as f:
        f.write("// Written by make_signs.py, never by hand: the number of each sticker in textures/ui/signs. lead: golden edge, the sign that leads. pile: several in one place.\n")
        f.write(f"export const NONE = 100, POINTER = {codes['pointer']};   // POINTER: north, then fifteen more clockwise\n")
        for name in ("ONE", "LEAD", "PILE"):
            f.write(f"export const {name} = {json.dumps(codes[name.lower()])};\n")
        f.write(f"export const CREATURES = {json.dumps(creature_map)};   // identifier -> the picture in ONE and PILE\n")
        f.write(f"export const PICTURES = {json.dumps(WAYPOINT_KEYS)};   // what a waypoint can look like\n")

    total_bytes = sum(os.path.getsize(os.path.join(out_tex, fn)) for fn in os.listdir(out_tex) if fn.endswith(".png"))
    print(f"generated {len(made)} numbered HD stickers ({OUT_SIZE}x{OUT_SIZE}) + page/off icons; total {total_bytes / 1024:.1f} KB")


if __name__ == "__main__":
    main()
