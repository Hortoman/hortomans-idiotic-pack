"""python3 make.py hydra [names...]    makes the sounds of a score into out/<score>/ (.ogg) with score.json, the list the conductor reads, and checks every one of them."""
import importlib, json, subprocess, sys, re
from pathlib import Path
import numpy as np
HERE = Path(__file__).parent; sys.path.insert(0, str(HERE)); import kit as k
OUT = HERE / "out"
def loud(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr.split("Summary:")[1]; return float(re.search(r"I:\s+(-?[\d.]+)", r)[1]), float(re.search(r"Peak:\s+(-?[\d.]+)", r)[1])
def save(path, x, q=2.5): subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(k.SR), "-ac", "2", "-i", "-", "-c:a", "libvorbis", "-q:a", str(q), str(path)], input=x.T.astype("<f4").tobytes(), check=True)
def load(path): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "2", "-ar", str(k.SR), "-"], capture_output=True, check=True).stdout, "<f4").reshape(-1, 2).T.astype(float)
def rms(x): return 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
def onset(x, t, late=4):
    """in which tick, near t, does it jump the most? (loudness over 5 ms, highs counted more)"""
    m = k.hp(x.mean(0), 60, 1); h = 220; e = np.sqrt((m[:len(m) // h * h].reshape(-1, h) ** 2).mean(1)) + 1e-4; a, z = int((t - late) * k.TICK / h), int((t + late) * k.TICK / h); a = max(4, a); d = [np.log(e[i:i + 4].mean() / e[max(0, i - 6):i].mean()) for i in range(a, min(z, len(e) - 4))]; i = int(np.argmax(d)); return (a + i) * h / k.TICK, float(np.exp(d[i]))
def check(name, x, info):
    """what can be wrong with it, measured on the file as it will be played"""
    bad = []; lu, pk = info["lufs"], info["peak"]
    if pk > 0: bad.append(f"clips: {pk} dB")
    phone = rms(k.hp(x.mean(0), 250, 4)) - rms(x.mean(0)); info["phone"] = round(phone, 1)
    if phone < -14: bad.append(f"too deep for a phone: {phone:.0f} dB are left of it")
    info["punch"] = round(20 * np.log10(np.abs(x).max()) - lu, 1)
    if info["punch"] < 9.5: bad.append(f"a flat brick, no blow stands out of it: {info['punch']} dB from the middle to the top")
    if "loop" in info:
        if abs(x.shape[1] - info["ticks"] * k.TICK) > 2: bad.append(f"the loop is {x.shape[1] / k.TICK:.2f} ticks long, not {info['ticks']}")
        j = np.concatenate([x[:, -2205:], x[:, :2205]], 1).mean(0); d = np.abs(np.diff(j)); step = d[2204] / (np.percentile(np.abs(np.diff(x.mean(0))), 99.9) + 1e-9); info["seam"] = round(float(step), 2)
        if step > 1.5: bad.append(f"the seam clicks: {step:.1f}")
    for t, w in info.get("marks", []):
        if t < 2 or t >= info["ticks"]: continue
        at, jump = onset(x, t); info.setdefault("heard", []).append([w, t, round(at, 2), round(jump, 1)])
        if w in STRONG and (abs(at - t) > 1.1 or jump < 1.35): bad.append(f"{w} should fall in tick {t}, heard in {at:.1f} (x{jump:.1f})")
    return bad
STRONG = {"roar", "burst", "thud", "crash", "bolt"}
def like(M, out, names):
    """how near it is to the song it takes after, in what makes a style: colour, weight, width, how much stands out, how many blows. Never notes"""
    import dissect
    for n in names:
        card, a, z = M.LIKE[n]; C = [r for r in json.loads((HERE / "cards" / f"{card}.json").read_text())["sections"] if r["from"] >= a - 1 and r["to"] <= z + 1]; X = dissect.main(out / f"{n}.ogg", "/dev/null")["sections"]; row = []
        for key, off in (("bright", 450), ("low_150", .15), ("mid_1k_5k", .1), ("wide", .2), ("punch", 3), ("low_hits", 1.6), ("snare_hits", 1.6), ("held_s", .35)):
            lo, hi = min(r[key] for r in C), max(r[key] for r in C); v = float(np.average([r[key] for r in X], weights=[r["to"] - r["from"] for r in X])); row.append(("" if lo - off <= v <= hi + off else "!!") + f"{key} {v:.2f} ({lo}..{hi})")
        print(f"  {n} against {card}: " + ", ".join(row))
def main(which, only=()):
    M = importlib.import_module(f"scores.{which}"); out = OUT / which; out.mkdir(parents=True, exist_ok=True); f = out / "score.json"; J = json.loads(f.read_text()) if f.exists() else {}; S = J.get("sounds", {}); wrong = 0
    for n in [*M.BEDS, *M.SCENES]:
        if only and n not in only: continue
        import metal; metal.DEEP[0] = .72 if n in M.BEDS and not hasattr(M, "finish") and n in getattr(M, "LIKE", {}) and n not in ("grove2", "grove3", "sky_calm") else .85 if n in M.BEDS and not hasattr(M, "finish") else 1.
        if n in M.BEDS: x = M.BEDS[n](); info = {"loop": True, "ticks": x.shape[1] // k.TICK}; aim = getattr(M, "AIM", {}).get(n, -26 if n == getattr(M, "PLACE", None) else -17)
        else: s = M.SCENES[n](); x = s.out(); info = {"ticks": s.n, "marks": sorted(s.marks)}; aim = getattr(M, "AIM", {}).get(n, -15)
        if hasattr(M, "finish"): x = M.finish(n, x, "loop" in info)          # a score that has its own desk
        if n in getattr(M, "DESK", {}): import dissect; x = dissect.match(x, *M.DESK[n], loop="loop" in info)
        p = out / f"{n}.ogg"; save(p, x * .8); lu, _ = loud(p); g = 10 ** ((aim - lu) / 20) * .8; y = x * g; y = np.where(np.abs(y) > .6, np.sign(y) * (.6 + .3 * np.tanh((np.abs(y) - .6) / .3)), y); save(p, y); info["lufs"], info["peak"] = loud(p);
        if info["peak"] > -.2: save(p, y * 10 ** (-(info["peak"] + .5) / 20)); info["lufs"], info["peak"] = loud(p)          # the coder makes dense music a little taller than it was
        info["seconds"] = round(x.shape[1] / k.SR, 2); info["kb"] = p.stat().st_size // 1024
        bad = check(n, load(p), info); wrong += len(bad); S[n] = info; print(("ok   " if not bad else "LOOK ") + f"{n:10} {info['seconds']:6.1f} s {info['kb']:5} KB {info['lufs']:6.1f} LUFS, phone {info['phone']}, punch {info['punch']}" + (f", seam {info['seam']}" if "seam" in info else "") + "".join("\n       " + q for q in bad), flush=True)
    if getattr(M, "LIKE", None): like(M, out, [n for n in M.LIKE if not only or n in only])
    f.write_text(json.dumps({"score": which, "when": M.WHEN, "place": getattr(M, "PLACE", None), "sounds": S}, indent=1) + "\n"); print(sum(v["kb"] for v in S.values()), "KB together;", "all as it should be" if not wrong else f"{wrong} to look at"); return wrong
if __name__ == "__main__": sys.exit(main(sys.argv[1], sys.argv[2:]) > 0)
