"""The five animals to scale, first boxes from the numbers in the science notes, *-model.md. Preview only, no final model.
uv run --with pillow --with numpy python family.py   Front is -z, 16 px = 1 block."""
import os
import numpy as np
from PIL import Image, ImageDraw
import diprotodon_v2 as D
from diprotodon_v2 import A, M, cube, flat, noise, mix, steps, items, draw, panel, grounded, F, OUT, EYE, CLAW
Z = (0, 0, 0); r = lambda x=0, y=0, z=0: ((x, y, z), Z)

def fur(top, mid, low, y0, y1, k=1.0, stripes=0, long=0):
    top, mid, low = A(*top), A(*mid), A(*low)
    def f(x, y, z):
        n = (noise(x, y, z) * .3 + noise(x, y, z, 3) * .3 - .3) * k
        if long: n = n + .22 * (noise(x, np.floor(y / 5), z) - .5)
        t = (y - y0) / (y1 - y0) + n; c = mix(mix(low, mid, steps(t * 2)), top, steps(t * 2 - 1))
        if stripes: c = mix(c, A(62, 52, 46), .55 * ((np.floor(z / 2) % 2 == 0) & (y > stripes)))
        return c
    return f
def eyes(x, y, z, s=1): return [cube(k * x, y, y + s, z, z + s, .5, flat(EYE)) for k in (-1, 1)]

def megatherium():
    m = M(); f = fur((176, 122, 72), (140, 92, 56), (98, 66, 46), 12, 40, long=1); bare = flat((70, 56, 52)); claw = flat(CLAW)
    m.bone("body", None, (0, 26, 16), [cube(0, lo, hi, a, b, w, f) for a, b, w, lo, hi in ((-24, -13, 20, 21, 37), (-13, 0, 23, 19, 39), (0, 12, 27, 18, 40), (12, 22, 25, 19, 38))] + [cube(0, 37.5, 41, -10, 14, 14, f), cube(0, 16.5, 20, -8, 14, 18, f)])
    m.bone("neck", "body", (0, 31, -22), [cube(0, 25, 35.5, -32, -22, 12, f)])
    m.bone("head", "neck", (0, 31, -31), [cube(0, 26, 34, -38, -30, 9.5, f), cube(0, 26.5, 32, -44, -38, 7, f), cube(0, 27, 31.5, -46, -44, 6, bare)] + eyes(4.8, 31, -38, 1.2) + [cube(k * 4.8, 32, 35, -33.5, -32, 1.6, f) for k in (-1, 1)])
    m.bone("jaw", "head", (0, 27, -34), [cube(0, 24, 26.6, -43, -33, 6, f)])
    m.bone("tail", "body", (0, 30, 21), [cube(0, 24, 35, 21, 33, 11, f)]); m.bone("tail2", "tail", (0, 29.5, 32), [cube(0, 25.5, 33.5, 32, 43, 8, f)]); m.bone("tail3", "tail2", (0, 29.5, 42), [cube(0, 27, 32, 42, 53, 5, f)])
    for k, n in ((-1, "R"), (1, "L")):
        x = k * 9.5; m.bone("H" + n, "body", (x, 26, 15), [cube(x, 12, 29, 8.5, 21.5, 10.5, f)]); m.bone("H" + n + "2", "H" + n, (x, 13, 15), [cube(x, 2, 13, 10, 20, 9, f)])
        m.bone("H" + n + "3", "H" + n + "2", (x, 3, 15), [cube(x, 0, 4, 6, 21, 9, flat((92, 66, 48))), cube(x - k * 2, 1, 2.6, 2.5, 6, 1.8, claw)])
        x = k * 11; m.bone("F" + n, "body", (x, 30, -19), [cube(x, 15, 33, -23, -15, 7, f)]); m.bone("F" + n + "2", "F" + n, (x, 16, -19), [cube(x, 3, 17, -22.5, -15.5, 7.6, f)])
        m.bone("F" + n + "3", "F" + n + "2", (x, 3.5, -19), [cube(x, 0, 3.6, -23.5, -17, 6, bare)] + [cube(x - k * d, .6, 2, -27.5, -23.5, 1.2, claw) for d in (-2, 0, 2)])
    return m
MW = {"neck": r(6), "head": r(-10), "tail": r(20), "tail2": r(8), "tail3": r(4), "HL": r(10), "HR": r(-12), "HL2": r(-6), "HR2": r(8), "FL": r(-14), "FR": r(14), "FL2": r(6), "FR2": r(-4), "FL3": r(6), "FR3": r(-8)}
MU = {"body": r(47), "neck": r(-14), "head": r(-18), "tail": r(4), "tail2": r(-14), "tail3": r(-30), "HL": r(-43), "HR": r(-43), "HL2": r(-4), "HR2": r(-4), "FL": r(92, 0, 8), "FR": r(70, 0, -10), "FL2": r(14), "FR2": r(34), "FL3": r(-30), "FR3": r(-20)}

def thylacoleo():
    m = M(); f = fur((160, 136, 104), (134, 112, 86), (186, 172, 146), 5, 12, .9, stripes=9.2); p = fur((148, 124, 96), (120, 100, 78), (70, 60, 54), 0, 10); bare = flat((58, 48, 46)); claw = flat(CLAW)
    m.bone("body", None, (0, 9, 5), [cube(0, 6, 12.4, -1, 8, 6.4, f), cube(0, 11.8, 13.2, 1, 7, 4.4, f)]); m.bone("chest", "body", (0, 9, -1), [cube(0, 5.6, 11.8, -8, 0, 6.6, f)])
    m.bone("neck", "chest", (0, 9, -7), [cube(0, 7, 11, -10, -7, 4.6, f)])
    m.bone("head", "neck", (0, 9, -10), [cube(0, 7.6, 11.4, -14, -9.6, 5, f), cube(0, 7.8, 9.8, -15.6, -14, 3.4, f), cube(0, 9.1, 9.9, -15.8, -15.4, 1.6, bare)] + [cube(k * 1.5, 9.7, 10.7, -14.2, -13.9, 1, flat((226, 170, 60))) for k in (-1, 1)] + [cube(k * 1.5, 9.8, 10.6, -14.35, -14.1, .45, flat(EYE)) for k in (-1, 1)] + [cube(k * 2.3, 11, 12.8, -11.8, -10.8, 1.7, p) for k in (-1, 1)] + [cube(k * .5, 7.1, 8, -15.7, -15.2, .7, flat((240, 234, 214))) for k in (-1, 1)])
    m.bone("tail", "body", (0, 11, 7.5), [cube(0, 9.8, 12, 7.5, 13, 2.2, f)]); m.bone("tail2", "tail", (0, 11, 13), [cube(0, 10.1, 11.8, 13, 17.5, 1.7, f)]); m.bone("tail3", "tail2", (0, 11, 17.5), [cube(0, 10.3, 11.5, 17.5, 21.5, 1.2, flat((66, 56, 50)))])
    for k, n in ((-1, "R"), (1, "L")):
        x = k * 2.4; m.bone("H" + n, "body", (x, 9.5, 5.5), [cube(x + k * .4, 4.6, 11, 3.6, 8, 2.8, p)]); m.bone("H" + n + "2", "H" + n, (x, 5, 5), [cube(x, 1, 5.4, 4.6, 7, 2, p)]); m.bone("H" + n + "3", "H" + n + "2", (x, 1, 6), [cube(x, 0, 1.3, 2.8, 7, 2.2, bare)])
        x = k * 2.9; m.bone("F" + n, "chest", (x, 9, -6), [cube(x, 4.8, 10.6, -7.8, -4.4, 2.7, p)]); m.bone("F" + n + "2", "F" + n, (x, 5.4, -6), [cube(x, 1, 5.8, -7.6, -5, 2.5, p)]); m.bone("F" + n + "3", "F" + n + "2", (x, 1, -6), [cube(x, 0, 1.4, -9, -5, 2.9, bare), cube(x - k * 1.9, .3, 1, -8.2, -7.2, 1.2, claw)] + [cube(x + d, .1, .8, -9.8, -9, .5, claw) for d in (-1, 0, 1)])
    return m
TW = {"neck": r(-6), "head": r(4), "tail": r(12), "tail2": r(-14), "tail3": r(-22), "HL": r(18), "HR": r(-20), "HL2": r(-14), "HR2": r(16), "FL": r(-22), "FR": r(20), "FL2": r(10), "FR2": r(-8)}
TP = {"body": r(-6), "chest": r(-10), "neck": r(-14), "head": r(-22), "tail": r(56), "tail2": r(14), "tail3": r(-30), "HL": r(28), "HR": r(28), "HL2": r(-50), "HR2": r(-50), "HL3": r(28), "HR3": r(28), "FL": r(48, 0, 4), "FR": r(20), "FL2": r(-16), "FR2": r(4), "FL3": r(-14), "FR3": r(-8)}

def whollydooleya():
    m = M(); f = fur((62, 52, 48), (50, 42, 40), (42, 36, 35), 3, 9, .8); bare = flat((150, 96, 92)); w = flat((226, 218, 204)); scar = flat((178, 120, 110)); tooth = flat((240, 234, 214)); red = flat((168, 60, 56))
    m.bone("body", None, (0, 6, 4), [cube(0, 4, 8.8, -1, 6.4, 4.2, f), cube(0, 8.4, 9.4, -2, 4, 3, f), cube(2.12, 5.2, 7.4, 1, 1.7, .3, scar), cube(2.12, 5, 7, 2.6, 3.3, .3, scar)]); m.bone("chest", "body", (0, 6, -1), [cube(0, 3.8, 9.2, -5.6, 0, 4.8, f), cube(0, 4, 6.6, -5.9, -5, 3.8, w)])
    m.bone("neck", "chest", (0, 7, -5), [cube(0, 5.4, 9.4, -7.4, -5, 4.2, f)])
    m.bone("head", "neck", (0, 7.4, -7.2), [cube(0, 6.6, 10.2, -10.4, -7, 4.6, f), cube(0, 6.8, 8.8, -12.4, -10.4, 3, f), cube(0, 8, 9, -12.7, -12.2, 1.5, bare)] + [cube(1.5, 8.8, 9.6, -10.6, -10.3, .8, flat(EYE)), cube(-1.5, 8.8, 9.6, -10.6, -10.3, .8, w)] + [cube(k * 1, 5.7, 7, -12.2, -11.6, .5, tooth) for k in (-1, 1)] + [cube(0, 6.5, 6.9, -12.2, -8, 2.4, red)])
    m.bone("earL", "head", (1.9, 10, -8), [cube(2, 9.8, 12.2, -8.2, -7.4, 1.9, bare)]); m.bone("earR", "head", (-1.9, 10, -8), [cube(-2, 9.8, 11.2, -8.2, -7.4, 1.9, bare)])
    m.bone("jaw", "head", (0, 6.8, -7.4), [cube(0, 5.4, 6.8, -11.8, -7.2, 3, f), cube(0, 6.7, 7, -11.4, -7.6, 2.2, red)] + [cube(k * .9, 6.8, 7.8, -11.7, -11.2, .5, tooth) for k in (-1, 1)])
    m.bone("tail", "body", (0, 7.6, 6), [cube(0, 6.4, 8.6, 6, 10, 2.2, f)]); m.bone("tail2", "tail", (0, 7.4, 10), [cube(0, 6.8, 8.2, 10, 13, 1.4, f)])
    for k, n in ((-1, "R"), (1, "L")):
        for e, z, par in (("H", 4.4, "body"), ("F", -3.6, "chest")): x = k * 1.7; m.bone(e + n, par, (x, 6, z), [cube(x, 2.6, 6.8, z - 1.2, z + 1.4, 1.9, f)]); m.bone(e + n + "2", e + n, (x, 3, z), [cube(x, .6, 3.2, z - .9, z + .9, 1.5, f), cube(x, 0, .8, z - 2, z + 1, 1.8, bare)])
    return m
WS = {"chest": r(6), "neck": r(12), "head": r(12), "jaw": r(-52), "earL": r(0, 0, -10), "earR": r(0, 0, 10), "tail": r(-10), "tail2": r(-8), "FL": r(-14), "FR": r(10), "FL2": r(6), "HL": r(8), "HR": r(-10)}

def palorchestes():
    m = M(); f = fur((134, 122, 104), (106, 96, 84), (80, 72, 66), 5, 19, long=1); arm = fur((112, 100, 88), (92, 72, 54), (98, 66, 42), 1, 10); bare = flat((96, 74, 70)); claw = flat((220, 208, 180))
    m.bone("body", None, (0, 15, 8), [cube(0, lo, hi, a, b, w, f) for a, b, w, lo, hi in ((-14, -7, 12.4, 6.4, 15.6), (-7, 1, 13.4, 5.8, 17), (1, 8, 13.2, 6.6, 18.4), (8, 13, 11.4, 8, 18.8))] + [cube(0, 17, 20, 2, 11, 7, f)])
    m.bone("neck", "body", (0, 12, -13), [cube(0, 8, 14.4, -18, -13, 7.4, f)])
    m.bone("head", "neck", (0, 11, -17.5), [cube(0, 8, 13.6, -21.5, -17, 5.6, f), cube(0, 8, 12, -24.5, -21.5, 4.2, f), cube(0, 8, 10.8, -26.6, -24.5, 3.2, f)] + eyes(2.9, 11.6, -21) + [cube(k * 2.6, 13, 15.4, -19, -18, 1.6, f) for k in (-1, 1)]); m.bone("lip", "head", (0, 9.6, -26.4), [cube(0, 7.4, 10.4, -28.4, -26.4, 2.8, bare)]); m.bone("jaw", "head", (0, 8.4, -20), [cube(0, 6.6, 8.2, -25.6, -19, 3.2, f)]); m.bone("tongue", "jaw", (0, 8, -25), [cube(0, 7.7, 8.2, -32, -25, 1, flat((190, 110, 116)))])
    m.bone("tail", "body", (0, 15, 12.5), [cube(0, 12, 17.6, 12.5, 19, 5.4, f)]); m.bone("tail2", "tail", (0, 14.8, 19), [cube(0, 13, 16.6, 19, 27, 3.2, f)])
    for k, n in ((-1, "R"), (1, "L")):
        x = k * 4; m.bone("H" + n, "body", (x, 15, 8), [cube(x, 7, 17, 4.6, 11.6, 5.4, f)]); m.bone("H" + n + "2", "H" + n, (x, 7.6, 8), [cube(x, 1, 8, 6, 10.4, 4.2, f)]); m.bone("H" + n + "3", "H" + n + "2", (x, 1, 8), [cube(x, 0, 1.6, 4.4, 10, 3.8, bare)] + [cube(x + d, .1, 1, 2.6, 4.4, .7, claw) for d in (-1.2, 0, 1.2)])
        x = k * 5.4; m.bone("F" + n, "body", (x, 11, -10), [cube(x, 5.6, 13, -12.8, -7.4, 4.8, arm)]); m.bone("F" + n + "2", "F" + n, (x, 6.6, -10), [cube(x, 1, 7.4, -12.2, -8, 4.2, arm)]); m.bone("F" + n + "3", "F" + n + "2", (x, 1.4, -10), [cube(x, 0, 2, -13, -8, 4, bare)] + [cube(x + d, 0, 1.4, -16, -13, .8, claw) for d in (-1.4, 0, 1.4)])
    return m
PW = {"neck": r(-6), "head": r(-6), "lip": r(-24), "tongue": r(0), "tail": r(18), "tail2": r(14), "HL": r(14), "HR": r(-14), "FL": r(-4, 0, 42), "FR": r(16, 0, -42), "FL2": r(0, 0, -58), "FR2": r(4, 0, 58), "FL3": r(0, 0, 16), "FR3": r(-10, 0, -16)}
PD = {**PW, "body": r(-7), "neck": r(-14), "head": r(-10), "lip": r(-40), "tongue": r(-26), "FL": r(20, 0, 44), "FL2": r(8, 0, -56), "FR": r(34, 0, -46), "FR2": r(4, 0, 60), "FR3": r(-24, 0, -16)}

def person():
    m = M(); g, s, t = flat((196, 150, 118)), flat((60, 132, 150)), flat((62, 66, 110)); m.bone("head", None, Z, [cube(0, 12, 24, -2, 2, 8, s), cube(-2, 0, 12, -2, 2, 3.98, t), cube(2, 0, 12, -2, 2, 3.98, t), cube(-6, 12, 24, -2, 2, 4, g), cube(6, 12, 24, -2, 2, 4, g), cube(0, 24, 32, -4, 4, 8, g), cube(0, 30, 32.4, -4.2, 4.2, 8.3, flat((84, 58, 40)))] + [cube(k * 2, 27, 28.4, -4.3, -4, 1.4, flat(EYE)) for k in (-1, 1)]); return m

SKY, GRASS = (182, 200, 208), (146, 158, 106); leaf, bark = flat((84, 120, 58), .45), lambda x, y, z: A(112, 86, 56) * (.72 + .4 * noise(x * 3, y / 5, z * 3))[..., None]
def shot(name, m, P, sc, yaw, pitch, cx, cy, horizon, extra=(), at=Z, W=640, H=460, sky=SKY, ground=GRASS):
    im, zb = panel(W, H, sky, ground, horizon); draw(im, zb, list(extra) + grounded(m, P, at), cx, cy, sc, yaw, pitch); Image.fromarray(im.astype("uint8")).save(f"{OUT}/family_{name}.png")
I = np.eye(3); block = lambda *c: (I, A(*Z), list(c))

def main():
    mg, th, wh, pa, di = megatherium(), thylacoleo(), whollydooleya(), palorchestes(), D.beast()
    # the line-up: everybody at one scale
    W, H = 1500, 620; im, zb = panel(W, H, SKY, GRASS, 470); sc = 5.6; one = [(person(), {}, 80, 150), (wh, WS, 190, 128), (th, TW, 330, 118), (pa, PW, 535, 122), (di, D.walk(0), 850, 120), (mg, MU, 1230, 118), (mg, MW, 1340, 122)]
    for m, P, x, yaw in one[:-1]: draw(im, zb, grounded(m, P), x, 560, sc, yaw, 7)
    img = Image.fromarray(im.astype("uint8")); d = ImageDraw.Draw(img)
    for k in range(6): d.line((14, 560 - k * 16 * sc, 26, 560 - k * 16 * sc), fill=(60, 66, 70), width=2); d.text((30, 552 - k * 16 * sc), f"{k}", font=F(14), fill=(60, 66, 70))
    img.save(f"{OUT}/family_lineup.png")
    shot("megatherium", mg, MU, 4.3, 122, 7, 330, 425, 350, [block(cube(0, 0, 100, -50, -34, 16, bark), cube(0, 66, 82, -34, -22, 14, flat((206, 160, 70), .3)), cube(0, 84, 104, -72, -14, 56, leaf))])
    shot("megatherium_walk", mg, MW, 6, 122, 8, 330, 400, 310)
    shot("thylacoleo", th, TP, 13, 142, 8, 330, 330, 460, [block(cube(0, -9, 0, -13, 9, 15, bark), cube(-15, -14, 7, 12, 40, 26, leaf), cube(22, -12, 4, 6, 40, 20, leaf))])
    shot("whollydooleya", wh, WS, 20, 144, 8, 330, 360, 270)
    shot("palorchestes", pa, PD, 10, 136, 12, 300, 360, 250, [block(cube(-6, 0, 1.6, -34, -18, 13, flat((104, 74, 50), .4)), cube(9, 0, 2.6, -36, -25, 9, flat((118, 84, 56), .4)))])
    shot("diprotodon", di, D.walk(.1), 8.6, 128, 9, 345, 400, 300)
if __name__ == "__main__": main()
