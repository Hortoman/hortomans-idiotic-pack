"""The blood account of the worms, played many times over (his rules, 2026-12-31 11:17): a worm costs him S of his health when it comes out; it leaps up to three times and gets fatter with each bite; then it crawls home, the fatter the slower; home it heals 1.5 S; killed on the way it costs him another .5 S.
Tried and thrown away (mine): a worm that is a third full brings a third. Then he loses on every worm even if nobody cares, and ignoring them is free. So: enough is enough, all or nothing. NEED bites are 'enough'.
    python3 economy.py            how long a phase takes for four kinds of player, how many worms, what they gave and took
Everything in per cent of the health of the phase and in seconds. No game: only arithmetic."""
import random, statistics as st
PH = {1: dict(every=22, size=(1, 2), cap=3), 2: dict(every=18, size=(2, 3), cap=5), 3: dict(every=14, size=(2, 4), cap=8), 4: dict(every=12, size=(3, 5), cap=10)}      # more and more worms
S, HOME, LEAP, WAY = 1.6, 1.9, 3.0, 11.0                                                          # cost of a worm; blocks a second hungry; seconds between leaps; blocks to him
SLOW = (1.0, .80, .62, .46)                                                                       # speed home by how full it is
WHO = dict(ignores=dict(dps=1.15, dodge=.55, hunt=0.), mixed=dict(dps=1.0, dodge=.60, hunt=.5), hunts=dict(dps=1.0, dodge=.65, hunt=1.), beginner=dict(dps=.55, dodge=.35, hunt=.4), master=dict(dps=1.45, dodge=.88, hunt=.8))
NEED = 1; KILL = 1.5                                                                                        # seconds of the player for one worm
def play(ph, w, rng, S=S):
    p = PH[ph]; hp, t, worms, nxt, busy = 100., 0., [], 6., 0.; got = dict(out=0, home=0, dead=0, heal=0., bites=0); low = 100.
    while hp > 0 and t < 900:
        t += .5; busy = max(0, busy - .5)
        if busy <= 0: hp -= w["dps"] * .5
        if t >= nxt and hp > 12:
            for _ in range(min(rng.randint(*p["size"]), p["cap"] - len(worms))): worms.append(dict(n=0, fat=0, at=t + 1.5 + rng.random() * 2, way=WAY)); hp -= S; got["out"] += 1
            nxt = t + p["every"] * (.8 + .4 * rng.random())
        for x in list(worms):
            if x["n"] < 3:
                if t >= x["at"]:
                    x["n"] += 1; x["at"] = t + LEAP
                    if rng.random() > w["dodge"]: x["fat"] += 1; got["bites"] += 1
            else:
                x["way"] -= HOME * SLOW[x["fat"]] * .5
                if x["way"] <= 0: ok = x["fat"] >= NEED; hp = min(100, hp + 1.5 * S * ok); got["heal"] += 1.5 * S * ok; got["home"] += ok; worms.remove(x); continue
            if busy <= 0 and rng.random() < w["hunt"] * (.22 if x["n"] < 3 else .30 + .12 * x["fat"]) * .5: busy = KILL; hp -= .5 * S; got["dead"] += 1; worms.remove(x)
        low = min(low, hp)
    return t, got
if __name__ == "__main__":
    rng = random.Random(4)
    for NEED in (1, 2):
        for s in (1.0, 1.6, 2.4):
            print(f"\n{NEED} bite(s) are enough, a worm costs {s} %    (seconds for a phase · worms out · killed · home fed · net of all worms for him % · bites a minute)")
            for n, w in WHO.items():
                L = []
                for ph in PH: R = [play(ph, w, rng, s) for _ in range(300)]; m = lambda f: st.mean(f(r) for r in R); L.append(f"{ph}: {m(lambda r: r[0]):3.0f}s {m(lambda r: r[1]['out']):2.0f} {m(lambda r: r[1]['dead']):2.0f} {m(lambda r: r[1]['home']):2.0f} {m(lambda r: r[1]['heal'] - s * r[1]['out'] - .5 * s * r[1]['dead']):+4.0f} {m(lambda r: r[1]['bites'] / r[0] * 60):3.0f}")
                print(f"  {n:9}", "   ".join(L))
