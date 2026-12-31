"""Clips and sheets: keys out of order or after the end, numbers that cannot be meant, clips without a length, faces that read outside their sheet.
    python3 tools/check/clip_lint.py [pack root] [--far 2000] [--only mantis] [--all]      no dependencies; one line a clip and kind
It reports, it does not judge: a clip may throw a piece far away on purpose to hide it. --all prints every line, not the first 60."""
import argparse, collections, json, math, re, sys
from pathlib import Path

def load(p): return json.loads(re.sub(r"^\s*//.*$", "", p.read_text(encoding="utf-8"), flags=re.M))
def numbers(v):
    for q in ([v.get("pre"), v.get("post")] if isinstance(v, dict) else [v]):
        yield from (x for x in (q if isinstance(q, list) else [q]) if isinstance(x, (int, float)))

def lint(R, far):
    found = collections.defaultdict(list); clips = 0
    for p in sorted(R.glob("animations/**/*.json")):
        for name, c in load(p)["animations"].items():
            clips += 1; end = c.get("animation_length"); timed = False
            for bone, channels in c.get("bones", {}).items():
                for kind, ch in channels.items():
                    if not isinstance(ch, dict): continue
                    keys = []
                    for t, v in ch.items():
                        try: keys.append(float(t))
                        except ValueError: continue
                        for x in numbers(v):
                            if not math.isfinite(x): found[name, "not a number"].append(f"{bone}.{kind} at {t}")
                            elif abs(x) > far: found[name, f"over {far:g}"].append(f"{bone}.{kind} at {t}: {x:g}")
                    timed |= bool(keys)
                    if keys != sorted(keys): found[name, "keys out of order"].append(f"{bone}.{kind}")
                    if end and keys and max(keys) > end + 1e-3: found[name, f"keys after the end ({end}s)"].append(f"{bone}.{kind} at {max(keys):g}")
            if timed and end is None and c.get("loop") is not True and "anim_time_update" not in c: found[name, "no length"].append("plays once, as long as its last key")
    for p in sorted(R.glob("models/**/*.json")):
        for g in load(p).get("minecraft:geometry", []):
            d = g["description"]; W, H = d.get("texture_width", 64), d.get("texture_height", 64)
            for b in g.get("bones", []):
                for i, c in enumerate(b.get("cubes", [])):
                    for side, f in (c["uv"].items() if isinstance(c.get("uv"), dict) else ()):
                        (u, v), (w, h) = f["uv"], f.get("uv_size", (0, 0))
                        if min(u, u + w) < -.01 or max(u, u + w) > W + .01 or min(v, v + h) < -.01 or max(v, v + h) > H + .01: found[d["identifier"], "faces off the sheet"].append(f"{b['name']} box {i} {side}")
    return clips, found

if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument("root", nargs="?", default=Path(__file__).resolve().parents[2]); a.add_argument("--far", type=float, default=2000); a.add_argument("--only", default=""); a.add_argument("--all", action="store_true"); a = a.parse_args()
    clips, found = lint(Path(a.root) / "QoL_RP", a.far); found = {k: v for k, v in found.items() if a.only in k[0]}
    print(f"{clips} clips;", ", ".join(f"{n} with {k}" for k, n in collections.Counter(re.sub(r" \(.*", "", k) for _, k in found).most_common()) or "nothing found")
    rows = [f"  {n}: {k}, {len(v)} times, first {v[0]}" for (n, k), v in found.items()]
    print(*rows[:None if a.all else 60], *([f"  ... and {len(rows) - 60} more: --all"] if len(rows) > 60 and not a.all else []), sep="\n")
    sys.exit(bool(found))
