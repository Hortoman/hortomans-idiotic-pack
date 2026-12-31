"""DOES IT MAKE SENSE? Reads the clips as the game gets them (models/game) and looks for what no body can do: the blade or a hand inside his own skull or ribs, limbs under the floor, a bone that jumps from one tick to the next, a clip that begins or ends in another stance than the one it is joined to.
python3 sense.py [phase1 phase4a ...] [-v]      one line per fault: clip, tick, how much"""
import glob, importlib.util, json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; SRC = HERE / "models/game"; args = [a for a in sys.argv[1:] if a[0] != "-"]; sys.argv = ["x"]
sp = importlib.util.spec_from_file_location("L", HERE.parents[1] / "ik/live.py"); L = importlib.util.module_from_spec(sp); sp.loader.exec_module(L)
def load(n): look = SRC / ("phase4x" if n[:6] == "phase4" and len(n) > 6 else n); return json.loads(next(look.glob("*.geo.json")).read_text())["minecraft:geometry"][0], {k.rsplit(".", 1)[1]: v for k, v in json.loads(next((SRC / n).glob("*.animation.json")).read_text())["animations"].items()}, json.loads(next((SRC / n).glob("*.moves.json")).read_text())
def curve(ch, T, rest):
    if ch is None: return np.tile(np.array(rest, float), (len(T), 1))
    return np.stack([L.value(ch, t, rest) for t in T]) if isinstance(ch, dict) else np.tile(np.array(ch if isinstance(ch, list) else [ch] * 3, float), (len(T), 1))
def poses(G, a, T):
    B = {b["name"].lower(): b for b in G["bones"]}; ch = {k.lower(): v for k, v in a["bones"].items()}; W = {}; up = lambda n: 0 if not B[n].get("parent") else 1 + up(B[n]["parent"].lower())
    for n in sorted(B, key=up):
        b = B[n]; c = ch.get(n, {}); p = np.array(b.get("pivot", (0, 0, 0)), float); r0 = np.array(b.get("rotation", (0, 0, 0)), float); r, x, s = curve(c.get("rotation"), T, (0, 0, 0)) + r0, curve(c.get("position"), T, (0, 0, 0)), curve(c.get("scale"), T, (1, 1, 1)); R = np.stack([L.turn(q) for q in r]) * s[:, None, :]; t = p + x - np.einsum("tij,j->ti", R, p)
        if b.get("parent"): Rp, tp = W[b["parent"].lower()]; t = np.einsum("tij,tj->ti", Rp, t) + tp; R = Rp @ R
        W[n] = (R, t)
    return B, W
at = lambda W, n, p: np.einsum("tij,j->ti", W[n][0], np.array(p, float)) + W[n][1]
def cloud(B, n): b = B[n]; return np.concatenate([L.corners(c, b) for c in b["cubes"]]) if b.get("cubes") else None
def audit(n):
    G, A, mv = load(n); out = []; idle = None
    for k, a in A.items():
        if k in ("peel",) or k.startswith("lean") or not a["bones"]: continue
        N = max(2, round(a.get("animation_length", .1) * 20)); T = np.arange(N + 1) / 20; B, W = poses(G, a, T); real = [b for b in B if B[b].get("cubes")]; J = {b: at(W, b, B[b].get("pivot", (0, 0, 0))) for b in B if not b.startswith(("blood", "cord", "gut", "drool", "link", "tongue", "seg", "thr", "stump", "away", "pool", "stilt", "wisp", "rag", "eye", "sword"))}; there = {b: np.abs(np.linalg.det(W[b][0])) > .2 for b in J}
        if k == "idle": idle = {b: v[0] for b, v in J.items()}; idleW = {b: W[b][0][0] for b in J}
        # his own skull and ribs as balls; blade as a line
        ball = {}
        for b, sh in (("head", .62), ("chest", .55)):
            c = cloud(B, b)
            if c is not None: m = np.median(c, 0); r = sh * float(np.median(np.linalg.norm(c - m, axis=1))); ball[b] = (at(W, b, m), r)
        if not {"a", "b"} <= set(n[6:]) and "sword" in B and B["sword"].get("cubes") and np.abs(np.linalg.det(W["sword"][0])).max() > .2:
            c = cloud(B, "sword"); u, s, v = np.linalg.svd(c - c.mean(0), full_matrices=False); d = v[0]; q = (c - c.mean(0)) @ d; e0, e1 = c.mean(0) + d * np.quantile(q, .02), c.mean(0) + d * np.quantile(q, .98); P0, P1 = at(W, "sword", e0), at(W, "sword", e1)
            for b, (m, r) in ball.items():
                w = np.clip(np.einsum("ti,ti->t", m - P0, P1 - P0) / np.maximum(1e-6, np.einsum("ti,ti->t", P1 - P0, P1 - P0)), 0, 1); z = np.linalg.norm(P0 + (P1 - P0) * w[:, None] - m, axis=1); bad = z < r * .75
                if bad.sum() >= 2: out.append((k, "blade in his own " + b, int(np.argmin(z)), f"{int(bad.sum())} ticks"))
        for q in "rl":
            h = f"hand{q}"
            if h not in J or not there[h].all(): continue
            m, r = ball.get("chest", (None, 0)); z = np.linalg.norm(at(W, f"f1b{q}", B[f"f1b{q}"]["pivot"]) - m, axis=1) if m is not None and f"f1b{q}" in B else None
            if z is not None and (z < r * .6).sum() >= 2: out.append((k, f"hand {q} in his own ribs", int(np.argmin(z)), f"{int((z < r * .6).sum())} ticks"))
        low = np.min([np.where(there[b], J[b][:, 1], 99) for b in J if b in real], axis=0)
        if low.min() < -2.2 and k not in ("sink", "fall_apart", "rise", "gather"): out.append((k, "under the floor", int(np.argmin(low)), f"{low.min() * 1.55 / 16:.2f} blocks: " + min((b for b in J if b in real), key=lambda b: np.where(there[b], J[b][:, 1], 99).min())))
        for b in ("hips", "chest", "head", "handr", "handl", "footr", "footl"):
            if b not in J or not there[b].all(): continue
            v = np.diff(J[b], axis=0); acc = np.linalg.norm(np.diff(v, axis=0), axis=1)
            if len(acc) and acc.max() > (17 if b[:4] in ("hand", "foot") else 9): out.append((k, f"jerk of {b}", int(np.argmax(acc)) + 1, f"{acc.max():.0f} units in one tick"))
        m = mv.get(k, {})
        if idle and not a.get("loop") is True and not m.get("frm") and not any(k.startswith(x) for x in ("grab_", "chain_", "seize_", "snap_", "break_free", "opened", "gather", "rise", "sink", "wake", "a_b", "b_a", "slam_", "reach_", "back_")): 
            d = max((float(np.linalg.norm(J[b][0] - idle[b])), b) for b in ("hips", "chest", "head", "handr", "handl", "footr", "footl") if b in idle and there[b].all())
            if d[0] > 9: out.append((k, f"begins away from idle ({d[1]})", 0, f"{d[0]:.0f} units"))
        if idle and a.get("loop") is not True and not m.get("to") and not any(k.startswith(x) for x in ("death", "fall_apart", "sink", "burst", "grab", "chain", "seize", "snap", "open_", "off_", "a_b", "b_a", "wake", "gather")):
            d = max((float(np.linalg.norm(J[b][-1] - idle[b])), b) for b in ("hips", "chest", "head", "handr", "handl", "footr", "footl") if b in idle and there[b].all())
            if d[0] > 9: out.append((k, f"ends away from idle ({d[1]})", N, f"{d[0]:.0f} units"))
    return out
if __name__ == "__main__":
    tot = 0
    for n in args or sorted(p.name for p in SRC.iterdir() if p.name.startswith("phase") and p.name not in ("phase4x", "phase0")):
        r = audit(n); tot += len(r); print(n, len(r), "faults"); [print(f"   {k:16s} {w:34s} tick {t:3d}  {h}") for k, w, t, h in r]
    print(tot, "in all")
