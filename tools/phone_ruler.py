#!/usr/bin/env python3
"""Listens for a game that says `/script debugger connect <this computer> 19144` and keeps what it tells about itself: frames, render time, memory, tick times.
No installs, no internet: only this computer and the device, on the same network. Tried with the official server; on a phone nobody has yet (turn on Settings > Creator > Enable Client Diagnostics first). Speaks the protocol of github.com/Mojang/minecraft-debugger (nine characters of length, then JSON).
    python3 phone_ruler.py                      listen, print a line a second, table at the end
    python3 phone_ruler.py --start              also start the automatic test once connected (the player has to be in the world)
    python3 phone_ruler.py --raw out.jsonl      keep everything as well
    python3 phone_ruler.py --read photo.txt     no phone: what a picture of the board says. One line a row, as it stands there: MORE FACES: 28.1 40.2 64.0 45.1
The hall prints a mark at each row (`[lab] ...`), so every figure falls in its row."""
import argparse, json, re, socket, statistics, sys, time
from pathlib import Path
A = argparse.ArgumentParser(); A.add_argument("--port", type=int, default=19144); A.add_argument("--start", action="store_true"); A.add_argument("--raw"); A.add_argument("--seconds", type=float, default=1200); A.add_argument("--connect", help="host:port, for a server that listens"); A.add_argument("--read", help="a file with the figures of the board, or -"); A.add_argument("--json", action="store_true")
a = A.parse_args(); raw = open(a.raw, "w") if a.raw else None
def send(s, m): b = json.dumps(m).encode() + b"\n"; s.sendall(b"%08x\n" % len(b) + b)
def packets(s):
    buf = b""
    while True:
        while len(buf) >= 9 and len(buf) >= 9 + int(buf[:8], 16): n = int(buf[:8], 16); yield json.loads(buf[9:9 + n]); buf = buf[9 + n:]
        try: d = s.recv(65536)
        except socket.timeout: yield None; continue
        if not d: return
        buf += d
def leaves(stats, path=()):
    for x in stats or []:
        p = path + (x["name"],)
        if x.get("values"): yield p, x["values"]
        yield from leaves(x.get("children"), p)
KEEP = re.compile(r"client_frame_timings|server_tick_timings|client_memory|app_memory")
def main():
    if a.connect: h, p = a.connect.split(":"); s = socket.create_connection((h, int(p)), 20)
    else:
        l = socket.create_server(("", a.port)); me = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); me.connect(("192.0.2.1", 9)); ip = me.getsockname()[0]
        print(f"In the game's chat:  /script debugger connect {ip} {a.port}", flush=True); l.settimeout(a.seconds); s, who = l.accept(); print("connected", flush=True)
    s.settimeout(1); t0 = time.time(); row, rows, seen = "before", {}, set()
    for m in packets(s):
        if time.time() - t0 > a.seconds: break
        if not m: continue
        if raw: raw.write(json.dumps(m) + "\n")
        e = m.get("event", m); k = e.get("type")
        if k == "ProtocolEvent":
            print("protocol", e["version"], [q["name"] for q in e.get("plugins") or []], flush=True); q = e.get("plugins") or [{}]
            send(s, {"type": "protocol", "version": min(e["version"], 11), "target_module_uuid": q[0].get("module_uuid")}); send(s, {"type": "resume"})
            if a.start: send(s, {"type": "minecraftCommand", "command": "scriptevent qol:lab auto", "dimension_type": "overworld"})
        elif k in ("PrintEvent", "NotificationEvent"):
            t = str(e.get("message")); g = re.search(r"\[lab\] (.*)", t)
            if g: row = {"-": "between"}.get(g[1].strip(), g[1].strip()); print("row:", row, flush=True)
            if row == "done": break
        elif k == "StatEvent2":
            for p, v in leaves(e["stats"]):
                n = "/".join(p)
                if n not in seen: seen.add(n)
                if KEEP.search(n) and isinstance(v[-1], (int, float)): rows.setdefault(row, {}).setdefault(n, []).append(v[-1])
    names = sorted({n for r in rows.values() for n in r if re.search(r"fps|render|simtick|level_tick|script_tick", n)})
    print(len(seen), "figures seen;", "client: " + ("yes" if any("client_frame" in n for n in seen) else "NO, turn on Enable Client Diagnostics in Settings > Creator"))
    for r, d in rows.items(): print(f"{r:<22}", "  ".join(f"{n.split('/')[-1].replace('avg_', '')} {statistics.median(d[n]) / (1 if 'fps' in n else 1000):.2f}" for n in names if n in d))

# ---- what a picture of the board says
# BIG SHEET and FIGURES went out after 2.91.102 for HEAVY CLIPS and BUSHES; pictures of that build are still read
CHANGES = ("MORE FACES", "MORE BOXES", "MORE BONES", "BONES STILL", "HOLES", "SOLID SKIN", "BIG SHEET")      # rows of the plain body, in the order they run: 40 plain, 40 changed, 80 changed, 80 plain
CROWDS = {"BARE THINGS": 80, "GROUPS": 35, "FIGURES": 35}                                                    # old, new, new, old, the same number each time
HALLS = ("MAP ON", "BUSHES")                                                                                 # a cost of the whole hall, not of each thing in it
JOLT = 80                                                                                                    # ms: a frame this long comes by itself now and then, a phone of 2.71.0 had one in seven counts; only longer ones speak of the arrival
SURE, WORTH, NEAR, RESTLESS = 3, .1, 1.06, .05                                                                             # times the noise; part of the cost that is worth a decision; how close to the ceiling is still the ceiling; more noise than this, and nothing is said about what comes first
def counted(name):
    for p in (Path(__file__).resolve().parents[1] / "QoL_RP/models/entity").glob("*.geo.json"):
        t = p.read_text()
        if f'"geometry.{name}"' in t:
            for g in json.loads(t)["minecraft:geometry"]:
                if g["description"]["identifier"] == f"geometry.{name}": c = [q for b in g["bones"] for q in b.get("cubes", [])]; return {"faces": sum(len(q["uv"]) if isinstance(q["uv"], dict) else 6 for q in c), "boxes": len(c), "bones": len(g["bones"])}
def boards(text):
    out = [("", {})]
    for l in text.splitlines():
        if l.startswith("=="): out.append((l.strip("= "), {})); continue
        k, _, v = l.rpartition(":"); q = v.split()
        if k and len(q) == 4: out[-1][1][k.strip().upper()] = [float(x) if re.fullmatch(r"[\d.]+", x) else None for x in q]
    return [b for b in out if b[1]]
def reading(b):
    """Every row on its own: old, new, new, old, so that heat weighs the same on both sides. A figure at the ceiling (60 frames a second) says nothing but "at most this"."""
    ramp = b.get("0 10 20 40") or [None] * 4; top = ramp[0] or min((x for v in b.values() for x in v if x), default=16.7); lim = top * NEAR; pushed = lambda x: x is not None and x > lim; med = statistics.median
    walk = [b[r] for r in CHANGES if r in b]; off = []                                                       # the noise: how far each plain reading lies from its neighbours in time
    for k in (0, 3):
        line = [v[k] for v in walk]; off += [abs(y - (x + z) / 2) / y / 1.225 for x, y, z in zip(line, line[1:], line[2:]) if all(map(pushed, (x, y, z)))]
    noise = max(.006, 1.4826 * med(off)) if len(off) > 2 else .03
    own = [(v[3] - v[0]) / 40 for v in walk if pushed(v[0]) and pushed(v[3])] or [(v[3] - top) / 80 for v in walk if pushed(v[3])]; plain = med(own) if own else 0
    def pair(old, new, n):
        """(ms for each thing, its error, is it only a bound)"""
        if old is None or new is None or not (pushed(old) or pushed(new)): return None
        return ((new - old) / n, noise * (old ** 2 + new ** 2) ** .5 / n, not (pushed(old) and pushed(new)))
    def judge(v, n, whole):
        ps = [p for p in (pair(v[0], v[1], n[0]), pair(v[3], v[2], n[1])) if p]; full = [(p, m) for p, m in zip((pair(v[0], v[1], n[0]), pair(v[3], v[2], n[1])), n) if p and not p[2]]
        if len(full) == 2: k = sum(m for _, m in full); e = sum(p[0] * m for p, m in full) / k; s = sum((p[1] * m) ** 2 for p, m in full) ** .5 / k; bound = False
        elif full: (e, s, _), _ = full[0]; s *= 1.5; bound = False                                          # one pair alone: the heat between its two readings is not cancelled
        elif ps: e, s, bound = max(ps, key=lambda p: abs(p[0])); s *= 1.5
        else: return dict(say="cannot tell", why="at the ceiling", ms=None, part=None)
        part = e / whole if whole > 0 else 0; d = dict(ms=e, err=s, part=part, bound=bound); fight = len(full) == 2 and full[0][0][0] * full[1][0][0] < 0 and all(abs(p[0]) > SURE * p[1] for p, _ in full)
        if fight: return dict(d, say="cannot tell", why="its two halves say the opposite: something else was going on")
        if abs(e) > SURE * s and abs(part) >= WORTH: return dict(d, say="more" if e > 0 else "less", why="at least" if bound else "")
        if not bound and abs(e) + 2 * s < 2.5 * WORTH * whole: return dict(d, say="same", why="")
        return dict(d, say="cannot tell", why="the change is smaller than the noise")
    rows = {}; base = med([2 * v[0] - v[3] for v in walk if pushed(v[0]) and pushed(v[3])] or [top])          # what the hall costs without anybody in it
    for r, v in b.items():
        if r in CHANGES: rows[r] = judge(v, (40, 80), plain)
        elif r == "BARE THINGS": rows[r] = judge(v, (80, 80), plain)
        elif r in CROWDS: rows[r] = judge(v, (35, 35), max(plain / 10, ((v[0] + v[3]) / 2 - base - 40 * plain) / 35) if v[0] and v[3] else 0)      # they stand beside 40 plain bodies
        elif r in ("FAR BODY", "HEAVY CLIPS"): rows[r] = judge(v, (40, 80), max(1e-6, v[3] - v[0]) / 40 if v[0] and v[3] else 0)
        elif r in HALLS: rows[r] = judge(v, (1, 1), 10)                                                           # of a hall: a millisecond a frame is worth a look
        elif r == "ARRIVAL": rows[r] = dict(ms=None, part=None, why="") | (dict(say="cannot tell", why="not measured") if None in v else dict(say="at once is worse", why=f"{min(v[0], v[3]):.0f} ms against {max(v[1], v[2]):.0f}") if min(v[0], v[3]) > max(JOLT, 2 * max(v[1], v[2])) else dict(say="nothing that shows"))      # single frames: only a wide gap counts
    # one whole animal, put together from the parts: does it come out as measured?
    first = None; shares = {}; king = b.get("MAP ON"); whole = (king[3] - king[0]) / 20 if king and pushed(king[0]) and pushed(king[3]) else None
    val = lambda r: rows[r]["ms"] if r in rows and rows[r]["say"] in ("more", "less") else 0
    if plain and all(rows.get(r, {}).get("ms") is not None for r in CHANGES[:4]):
        P, C, K = counted("qol_cost_base"), {k: counted(f"qol_cost_{k}") for k in ("faces", "boxes", "bones")}, counted("qol_look_baryonyx_concept")
        rate = {"faces": val("MORE FACES") / (C["faces"]["faces"] - P["faces"]), "boxes": val("MORE BOXES") / (C["boxes"]["boxes"] - P["boxes"]), "bones": val("BONES STILL") / (C["bones"]["bones"] - P["bones"])}
        move = (val("MORE BONES") - val("BONES STILL")) / (C["bones"]["bones"] - P["bones"]); rate = {k: max(0, x) for k, x in rate.items()}; move = max(0, move); there = max(0, val("BARE THINGS"))
        skin = max(0, plain - there - sum(rate[k] * P[k] for k in rate) - move * (P["bones"] - 1))
        shares = {"faces": rate["faces"] * K["faces"], "boxes": rate["boxes"] * K["boxes"], "still bones": rate["bones"] * K["bones"], "moving bones": move * (K["bones"] - 1), "being there": there, "skin" if any(rows.get(q, {}).get("say") == w for q, w in (("SOLID SKIN", "less"), ("HOLES", "more"))) else "the rest": skin}
        s = sorted(shares.values(), reverse=True); full = sum(s)
        best = max(shares, key=shares.get); part_of = {"faces": ("MORE FACES", K["faces"] / (C["faces"]["faces"] - P["faces"])), "boxes": ("MORE BOXES", K["boxes"] / (C["boxes"]["boxes"] - P["boxes"])), "still bones": ("BONES STILL", K["bones"] / (C["bones"]["bones"] - P["bones"])), "moving bones": ("MORE BONES", K["bones"] / (C["bones"]["bones"] - P["bones"])), "being there": ("BARE THINGS", 1)}
        might = max([(max(0, rows[q]["ms"]) + 2 * rows[q]["err"]) * k for w, (q, k) in part_of.items() if w != best and rows.get(q, {}).get("say") == "cannot tell" and rows[q]["ms"] is not None] or [0])      # what an unsure row could still turn out to be
        if full and noise < RESTLESS and s[0] > 1.3 * max(s[1], might) and s[0] > .3 * full: first = best
    t = [f"ceiling {top:.1f} ms, noise {noise * 100:.1f} %, a plain body " + (f"{plain:.3f} ms" if plain else "costs nothing that shows: this phone was not pushed, no verdict")]
    for r, d in rows.items():
        size = "" if d["ms"] is None or d["why"] not in ("", "at least") else (f"{d['part'] * 100:+.0f} %  " if r not in HALLS else "") + f"({d['ms']:+.3f} ms{'' if r in HALLS else ' each'}, give or take {2 * d['err']:.3f})"
        t.append(f"{r:<12} {d['say']:<18} {d['why']} {size}".rstrip())
    if shares and sum(shares.values()): t.append("a Baryonyx, put together: " + ", ".join(f"{k} {x / sum(shares.values()) * 100:.0f} %" for k, x in sorted(shares.items(), key=lambda q: -q[1]) if x) + f"; {sum(shares.values()):.2f} ms" + (f", measured {whole:.2f}" if whole else "")); t.append(f"comes first: {first or ('no answer, too restless: once more' if noise >= RESTLESS else 'no single one')}")
    return dict(rows=rows, first=first, shares=shares, noise=noise, plain=plain, text="\n".join(t))
def read():
    found = [(n, reading(b)) for n, b in boards(sys.stdin.read() if a.read == "-" else Path(a.read).read_text())]
    print(json.dumps([r for _, r in found]) if a.json else "\n\n".join((f"== {n}\n" if n else "") + r["text"] for n, r in found))
if __name__ == "__main__": read() if a.read else main()
