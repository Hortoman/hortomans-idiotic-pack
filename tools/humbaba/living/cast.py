"""The two box figures of fight_page.py besides the warden: a player in netherite and a skeleton archer. Bones and joints as in the game, so that what Humbaba does to a caught player (humbaba_victim.animation.json) plays on them; the looks and their few plain moves are my own."""
import io, random
from PIL import Image
COL = dict(skin=(196, 142, 108), steel=(62, 58, 64), dark=(44, 41, 47), trim=(112, 84, 140), blade=(86, 80, 90), gold=(226, 178, 52), wood=(120, 88, 52), iron=(150, 150, 154), bone=(200, 198, 186), hole=(34, 32, 32), eye=(60, 90, 170), string=(230, 230, 230)); N = list(COL)
def sheet():
    r = random.Random(4); im = Image.new("RGBA", (len(N) * 8, 8))
    for i, k in enumerate(N): [im.putpixel((i * 8 + x, y), (*[max(0, min(255, c + d)) for c in COL[k]], 255)) for x in range(8) for y in range(8) for d in [r.randint(-9, 9)]]
    return im
def cube(o, s, c, f=0, **k): i = N.index(c); return dict(origin=o, size=s, inflate=f, uv={q: {"uv": [i * 8, 0], "uv_size": [8, 8]} for q in ("north", "south", "east", "west", "up", "down")}, **k)
def geo(kind):
    if kind == "player":
        arm = lambda x: [cube([x, 12, -2], [4, 12, 4], "skin"), cube([x, 17, -2], [4, 7, 4], "steel", .7), cube([x, 21, -2], [4, 1, 4], "trim", .8)]; leg = lambda x: [cube([x, 0, -2], [4, 12, 4], "dark", .3), cube([x, 0, -2], [4, 4, 4], "steel", .7), cube([x, 7, -2], [4, 1, 4], "trim", .5)]
        C = dict(body=[cube([-4, 12, -2], [8, 12, 4], "steel", .6), cube([-1, 13, -2.8], [2, 9, 1], "trim")], head=[cube([-4, 24, -4], [8, 8, 8], "skin"), cube([-4, 29, -4], [8, 3, 8], "steel", .7), cube([-4, 24, 0], [8, 6, 4], "steel", .7), cube([-1, 28, -4.9], [2, 4, 1], "trim"), cube([-3, 27, -4.2], [2, 1, 1], "eye"), cube([1, 27, -4.2], [2, 1, 1], "eye")],
            rightArm=arm(-8) + [cube([-6.6, 12.4, -5], [1.2, 1.2, 5], "wood"), cube([-7, 11.4, -6], [2, 3.4, 1], "gold"), cube([-6.5, 11.6, -19], [1, 2.6, 13], "blade")], leftArm=arm(4) + [cube([8.6, 9, -6], [1, 15, 11], "wood"), cube([9.2, 14, -2.5], [1, 5, 4], "iron")], rightLeg=leg(-3.9), leftLeg=leg(-.1))
    else:
        C = dict(body=[cube([-4, 12, -2], [8, 2, 4], "bone"), cube([-1, 13, -.5], [2, 10, 2], "bone")] + [cube([-4, y, -2], [8, 1, 4], "bone") for y in (16, 18.5, 21)] + [cube([-3, y, -2.1], [6, 1.4, 3], "hole", -.1) for y in (17, 19.6)], head=[cube([-4, 24, -4], [8, 8, 8], "bone"), cube([-3, 27, -4.1], [2, 2, 1], "hole"), cube([1, 27, -4.1], [2, 2, 1], "hole"), cube([-2.5, 25, -4.1], [5, 1, 1], "hole")],
            rightArm=[cube([-6, 12, -1], [2, 12, 2], "bone")], leftArm=[cube([4, 12, -1], [2, 12, 2], "bone"), cube([4.5, 11, -7], [1, 1.2, 14], "wood"), cube([4.8, 12.5, -7], [.4, .4, 14], "string")], rightLeg=[cube([-3, 0, -1], [2, 12, 2], "bone")], leftLeg=[cube([1, 0, -1], [2, 12, 2], "bone")])
    P = dict(root=(None, [0, 0, 0]), body=("root", [0, 24, 0]), head=("root", [0, 24, 0]), rightArm=("body", [-5, 22, 0]), leftArm=("body", [5, 22, 0]), rightLeg=("root", [-1.9, 12, 0]), leftLeg=("root", [1.9, 12, 0]))
    return {"minecraft:geometry": [{"description": {"identifier": "x", "texture_width": len(N) * 8, "texture_height": 8}, "bones": [{"name": b, **({"parent": p} if p else {}), "pivot": v, "cubes": C.get(b, [])} for b, (p, v) in P.items()]}]}
def moves(kind):
    r = lambda *k: {"rotation": {f"{t:.2f}": v for t, v in k}}; still = lambda *v: {"rotation": list(v)}
    legs = lambda T, a: dict(rightLeg=r((0, [a, 0, 0]), (T / 2, [-a, 0, 0]), (T, [a, 0, 0])), leftLeg=r((0, [-a, 0, 0]), (T / 2, [a, 0, 0]), (T, [-a, 0, 0]))); clip = lambda T, bones, loop=True: dict(loop=loop, animation_length=T, bones=bones)
    dead = dict(root=dict(rotation={"0.00": [0, 0, 0], "0.50": [0, 0, 88]}, position={"0.00": [0, 0, 0], "0.50": [0, 4, 0]})); rest = still(-18, 0, 0)
    if kind == "player": return dict(stand=clip(2, dict(rightArm=rest, leftArm=rest)), run=clip(.55, dict(**legs(.55, 48), rightArm=r((0, [-50, 0, 0]), (.27, [15, 0, 0]), (.55, [-50, 0, 0])), leftArm=r((0, [15, 0, 0]), (.27, [-45, 0, 0]), (.55, [15, 0, 0])), body=still(6, 0, 0))),
        strike=clip(.45, dict(**legs(.45, 25), rightArm=r((0, [-140, 20, 0]), (.15, [-50, -25, 0]), (.45, [-18, 0, 0])), leftArm=rest, body=r((0, [0, 14, 0]), (.15, [6, -16, 0]), (.45, [0, 0, 0])))), guard=clip(1, dict(leftArm=still(-65, 55, 0), rightArm=rest, body=still(14, 0, 0), rightLeg=still(18, 0, 0), leftLeg=still(-18, 0, 0), head=still(4, 0, 0))),
        eat=clip(.3, dict(rightArm=r((0, [-88, -30, 0]), (.15, [-98, -30, 0]), (.3, [-88, -30, 0])), leftArm=rest, head=r((0, [8, 0, 0]), (.15, [0, 0, 0]), (.3, [8, 0, 0])), **legs(.6, 0))), dead=clip(.5, dead, False))
    return dict(stand=clip(2, dict(leftArm=still(-20, 0, 0))), walk=clip(1, dict(**legs(1, 28), leftArm=still(-30, 0, 0))), aim=clip(1, dict(rightArm=still(-90, -28, 0), leftArm=still(-90, 6, 0))), dead=clip(.5, dead, False))
def png(im): b = io.BytesIO(); im.save(b, "PNG"); return b.getvalue()
