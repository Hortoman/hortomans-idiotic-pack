"""TURNING ON THE SPOT. The game turns the whole mob, so a foot that shall stay where it is must go round the other way under him, exactly as fast. One foot is nailed down, the other goes ahead into the turn; the head is there first, the chest next, the hips last.
    RATE: degrees a tick at which the clip is true; the fight plays it as fast as he really turns (boss_kit.js, gait)
python3 turns.py [name+phase ...] -> /tmp/moves"""
from gaits import *
RATE, LEN = {1: 3.6, 2: 5.6, 4: 6.4}, {1: 24, 2: 16, 4: 16}
def turn(M, side):
    """side 1: towards -x of the drawing, -1: towards +x"""
    ph = M.phase; n, hm = LEN[ph], HOME(M); duty = .58; S = RATE[ph] * n * duty; FT = {q: hm["feet" + q][0][2:4] for q in "RL"}; at0 = dict(R=0.0, L=.5) if side > 0 else dict(L=0.0, R=.5)          # the foot on the inside goes first
    def where(q, i):
        u = (i / n - at0[q]) % 1; down = u < duty; m = 0 if down else mj((u - duty) / (1 - duty), .04, .96); a = side * (S / 2 - S * u / duty if down else -S / 2 + S * m); r = math.radians(a); (x, z), yw = FT[q]
        return V(x * math.cos(r) + z * math.sin(r), 1.9 + (0 if down else 6.5 * math.sin(math.pi * m)), z * math.cos(r) - x * math.sin(r)), yw + a, (0 if down else 30 * math.sin(math.pi * m) ** 1.5)
    B0, C0, H0 = V(*hm["body"][0][1]), V(*hm["chest"][0][1]), V(0, 0, 0) if ph == 4 else V(4, 0, -8); j0 = 3 if ph == 4 else 5; w = lambda i: 2 * math.pi * i / n; lean = lambda i: math.sin(w(i) + (.6 if side > 0 else math.pi + .6)); r0, l0 = V(*hm["R"]["swing"][0][1]), V(*hm["L"]["swing"][0][1]); lag = {1: 1.0, 2: .8, 4: .8}[ph]
    A = Act(M, n, True, soft=1.6, breath=.3, look=(-46 * side, 16, -62), body=[(i, B0 + V(-2.6 * lean(i), -1.9 + .9 * math.cos(2 * w(i)), 0, -5, -5 * side * 0 + 3 * math.sin(w(i)), 4.0 * lean(i))) for i in range(n)], chest=[(i, C0 + V(-5 + 2 * math.sin(2 * w(i)), 13 * side, 3 * side)) for i in range(n)], head=[(i, H0 + V(3 * math.sin(2 * w(i) - 1), 10 * side, -5 * side)) for i in range(n)], jaw=[(i, j0 + 6 + 5 * math.sin(2 * w(i) - .8)) for i in range(n)],
        R=dict(swing=[(i, r0 + V((-16 if side > 0 else 14) * lag, 5 * math.sin(w(i) - 1), 0)) for i in range(n)]), L=dict(swing=[(i, l0 + V((14 if side > 0 else -16) * lag, 5 * math.sin(w(i) + 2), 0)) for i in range(n)]))
    for q in "RL": A.k[q] = {**hm[q], **A.k[q]}
    A.k["carried"] = [[(where(q, i)[0][0], where(q, i)[0][2], 1.0 if where(q, i)[2] == 0 else .15) for q in "RL"] for i in range(n)]
    A.feet = lambda P, i: [M.leg(P, q, where(q, i)[0], where(q, i)[2], where(q, i)[1], -14) for q in "RL"]
    F, x = done(M, A.run(), "turn_l" if side > 0 else "turn_r", loop=True); x["turns"] = RATE[ph]; return F, x
TURNS = dict(turn_r=lambda M: turn(M, -1), turn_l=lambda M: turn(M, 1))          # r: the game's yaw grows. That is towards +x of the drawing: what the drawings call his right (-x) is the game's left, in all files alike
if __name__ == "__main__":
    import engine
    for ph in RATE:
        todo = {k: v for k, v in TURNS.items() if not sys.argv[1:] or f"{k}{ph}" in sys.argv[1:]}
        if not todo: continue
        M = engine.cast(ph, True); M.phase = ph; stance(ph)
        for k, fn in todo.items(): F, x = fn(M); check(M, F, x); m = len(F); look(M, F, x, out=f"{k}{ph}", frames=[round(j * m / 6) for j in range(6)], cols=6, W=330, H=260, sc=2.3, at=(0, 34, -8), yaw=150)
