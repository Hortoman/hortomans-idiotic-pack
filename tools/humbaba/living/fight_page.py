"""One live page of whole fights against a warden, played with the files of the game. First write the fights down (from QoL_BP): REC=0 [CHAIN=1] OUT=/tmp/x sh tests/run_tests.sh boss_duel.mjs, or for a player with archers: LIVES=1 OUT=/tmp/p sh tests/run_tests.sh boss_party.mjs
    python3 fight_page.py OUT.html "One warden=/tmp/x_0.json" "Wardens until he falls=/tmp/y_3.json"
Only the moves and textures that happen are packed. The warden is a plain box figure of my own."""
import base64, gzip, io, json, os, re, sys
from pathlib import Path
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent)); import cast as CAST
R = Path(__file__).resolve().parents[3]; RP = R / "QoL_RP"; out = Path(sys.argv[1]); b64 = lambda b: base64.b64encode(b).decode(); pack = lambda o: b64(gzip.compress(json.dumps(o, separators=(",", ":")).encode(), mtime=0))
def webp(f, few=False):
    b = io.BytesIO(); im = Image.open(f).convert("RGBA")
    if few: a = im.getchannel("A"); im = im.convert("RGB").quantize(96, dither=Image.Dither.NONE).convert("RGBA"); im.putalpha(a)
    im.save(b, "WEBP", lossless=True, method=6, exact=False); return b64(b.getvalue())
fights = []; used = {}; clips = set()
WORD = {"armR": "sword arm", "a": "Loses the sword arm", "b": "Loses the other arm", "c": "Loses the right leg", "d": "Loses the left leg"}
for a in sys.argv[2:]:
    name, f = a.split("="); d = json.loads(Path(f).read_text()); rows, ev = d["rows"], d["ev"]; chain = any(e[1] == "next" for e in ev)
    for q in rows:
        if q[0] == "4" and q[19] == "change": q[12] = [100] * 4          # counted afresh from the moment body 4 fights
        for k, c in [(q[0], q[1])] + [(m[0], m[1]) for m in (q[14] or [])]:
            if c: used.setdefault(k, set()).add(c)
    chaps, was = [], ""
    for e in ev:
        if e[1] == "body":
            k = e[2]; new = set(k[1:]) - set(was[1:]) if k[0] == "4" and was[:1] == "4" else None; chaps.append((max(0, e[0] - (30 if k in ("1", "dying", "erased") else 0)), "On the post" if k == "0" else "First bolt: flesh" if k == "1" else WORD[min(new)] if new else f"Body {k[0]}" if k[0] in "234" else "Bolt: flesh off" if k == "dying" else "Last bolt: the eye")); was = k
        elif e[1] == "falls": chaps.append((max(0, e[0] - 15), "An archer falls"))
        elif e[1] == "dies": chaps.append((max(0, e[0] - 60), "The player loses his head" if e[3] else "The player dies"))
        elif e[1] == "next": chaps.append((e[0], f"Warden {e[2]}"))
    bolts = [e for e in ev if e[1] == "bolt"]
    chaps = [(max(0, bolts[-1][0] - 30), n) if n.startswith("Last bolt") else (max(0, bolts[-2][0] - 24), n) if n.startswith("Bolt:") else (t, n) for t, n in chaps]
    party = d.get("kind") == "party"; clips |= {(c[0], c[1]) for q in rows if party for c in q[22]}
    if d["win"] and not party: chaps.append((max(0, next(i for i, q in enumerate(rows) if q[9] == 3 and all(r[9] == 3 for r in rows[i:])) - 40), "The warden falls"))
    live = [i for i, q in enumerate(rows) if q[19] == "fight" and q[9] != 3]; hits = [e[0] for e in ev if e[1] == "hits"]; own = [i for i in hits if rows[i][19] == "fight"]; busy = sum(rows[i][21] for i in live) / len(live); mins = len(live) / 1200
    gap = run = 0; H = set(own); L = set(live)
    for i in range(len(rows)): run = 0 if i in H or i not in L else run + 1; gap = max(gap, run)
    s = f"<b>{len(own) / mins:.0f}</b> of his blows land a minute, attacking <b>{busy * 100:.0f} %</b> of the time, longest pause between hits <b>{gap / 20:.1f} s</b>. Red: he hits. Green: he is hit."; print(name, len(rows) / 20, "s;", re.sub("<.*?>", "", s), chaps)
    fights.append(dict(name=name, rows=rows, ev=ev, pole=d.get("pole"), health=d["health"], foeHp=d["foeHp"], chain=chain, sum=s, chaps=sorted(chaps), party=party))
models, shapes = {}, {}
for k, acts in used.items():
    n = k if k in ("dying", "erased", "skin", "torn", "remains") else "phase" + k; e = json.loads((RP / f"entity/humbaba_{n}.entity.json").read_text())["minecraft:client_entity"]["description"]; sh = e["geometry"]["default"].split("qol_humbaba_")[1]
    if sh not in shapes: shapes[sh] = dict(geo=pack(json.loads((RP / f"models/entity/humbaba_{sh}.geo.json").read_text())), coats=[webp(RP / (t + ".png"), bool(re.search(r"_[st]\d+$|dying|skin", t))) for t in (lambda v: v[::2] + v[-1:] if sh == "erased" else v)(list(e["textures"].values()))], every=2 if sh == "erased" else 1)
    A = json.loads((RP / f"animations/humbaba_{n}.animation.json").read_text())["animations"]; peel = A.get("animation.qol_humbaba_dying.peel"); [v["bones"].update({b: c for b, c in peel["bones"].items() if b not in v["bones"] or "position" not in v["bones"][b]}) for q, v in A.items() if peel and not q.endswith((".idle", ".peel"))]; models[k] = dict(shape=sh, anim=pack({c: v for c, v in ((q.split(".")[-1], v) for q, v in A.items()) if c in acts}))
for kind in sorted({c[0] for c in clips}):
    A = CAST.moves(kind); V = {k.split(".")[-1]: v for k, v in json.loads((RP / "animations/humbaba_victim.animation.json").read_text())["animations"].items()}; A |= {c: V[c] for k, c in clips if k == kind and c in V}; lost = {c for k, c in clips if k == kind} - set(A); assert not lost, lost
    shapes[kind] = dict(geo=pack(CAST.geo(kind)), coats=[b64(CAST.png(CAST.sheet()))], every=1); models[kind] = dict(shape=kind, anim=pack(A), scale=.9375 / 16)
src = (R / "tools/ik/live.html").read_text(); i, j = src.index("const turn="), src.index("let B=null"); p, q = src.index("function faces("), src.index("async function load("); maths = src[i:j] + src[p:q]
html = (Path(__file__).with_name("fight.html")).read_text().replace("Humbaba 2.0 against the warden", os.environ.get("TITLE", "Humbaba 2.0 against the warden")).replace("__MATHS__", maths).replace("__DATA__", json.dumps(dict(fights=fights, models=models, shapes=shapes), separators=(",", ":")).replace("<", "\\u003c")); out.write_text(html); print(out, f"{len(html) / 2 ** 20:.1f} MB", list(models))
