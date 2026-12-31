"""Every cry of every boss: who screams, how much slower, what lies under it. Who plays whom and why: .synaptic/knowledge/building/boss-voices.md
    python3 cries.py [OUT=out/voices] [only]      writes OUT/<name>.wav and a sheet of numbers
    python3 cries.py pack                         then into the pack"""
import sys, json, zlib, re; from pathlib import Path
import numpy as np, scipy.io.wavfile as wav
from beast import *
CAST = json.loads((HERE / "cards/cast.json").read_text()); CRY = {}
def cry(name, n=1):
    def d(fn): [CRY.__setitem__(f"{name}{i + 1}", (fn, i)) for i in range(n)]; return fn
    return d
def plays(role, i, slower=1., end=None, start=None, back=False): f, a, b, r = CAST[role][i % len(CAST[role])]; x = actor(f, a, b); return tape(x[::-1] if back else x, r * slower, end, start)
def fit(x, n):
    """as long as the one on top: cut, or let end by itself"""
    return fades(x[:n], .004, min(.25, n / SR / 3)) if len(x) > n else x
# throat: colour, how much valve, how much spit, room
T = {"h1": (lambda: colour("cleric", "orphan") + np.array([16, 16, 9, 2, 0, 0, 0]), 1.9, .30, .14), "h2": (lambda: colour("amelia") + np.array([12, 12, 4, 0, 1, 4, 3]), 1.4, .22, .12), "h3": (lambda: colour("fiddle"), 1.7, .30, .05), "h4": (lambda: colour("orphan") + np.array([14, 14, 8, 1, 0, 1, 2]), 2.2, .34, .18), "hy": (lambda: colour("amelia") + np.array([8, 8, 2, 0, 1, 3, 3]), 1.3, .24, .24), "ny": (lambda: colour("fiddle", "amelia"), 1.2, .2, .3)}
def throat_(who, x, loud=-13., wet=None, much=.4): c, g, a, w = T[who]; x = air(tame(x), a); x = drive(x, g, .12); return finish(room(tint(x, c(), much), .8 if who != "ny" else 1.3, w if wet is None else wet), loud)
def two(who, top, under=None, g=.5, late=0., loud=-13., wet=None): L = [(top, 1, 0)] + ([(fit(drive(under, 2.2), len(top)), g, late)] if under is not None else []); return throat_(who, mix(*L), loud, wet)
PIG = (("1-260640-A-2", .3, 1.4), ("3-233151-A-2", 0, 1.3), ("1-260640-C-2", 1.2, 2.3), ("4-133047-B-5", 1.18, 1.95))          # stuck pigs and a mad cat: they scream for themselves
# ---------- HUMBABA 1, a wild thing: one actor who snarls; under him, low and torn, another who only growls
@cry("h1.hurt", 4)
def _(i): x = plays("h1.hurt", i, .92, .7); return throat_("h1", mix((x, 1, 0), (fit(tape(wild(*PIG[i]), .72), len(x)), .5, .01), (fit(plays("h1.low", i, .8), len(x)), .15, 0)))
@cry("h1.blow", 4)
def _(i): return two("h1", plays("h1.blow", i, .8), plays("h1.low", i + 1, .75), .35, loud=-14.5)
@cry("h1.heavy", 3)
def _(i): return two("h1", plays("h1.heavy", i, .85, .75), plays("h1.low", i + 2, .7), .32)
@cry("h1.roar", 2)
def _(i): x = plays("h1.roar", i, .88, .6); return two("h1", mix((x, 1, 0), (fit(tape(wild(*(("1-260640-B-2", 1.2, 4.4), ("1-260640-A-2", 1.6, 4.4))[i]), .8, .6), len(x)), .5, .1)), tape(wild(*(("1-202111-A-3", .56, 1.95), ("5-194899-D-3", 0, 2.25))[i]), (.62, .8)[i]), .4, .04, -11.5, .2)
@cry("h1.breath", 2)
def _(i): return throat_("h1", tape(wild(*(("4-205526-B-23", .2, 1.4), ("5-238492-A-23", .1, 1.2))[i]), .62), -20, .06, .2)
@cry("h1.grab")
def _(i): return two("h1", plays("h1.grab", 0, .9), plays("h1.low", 1, .8, back=True), .6)
# ---------- HUMBABA 2, worn out: an old man's groans, his cough, and he begs
@cry("h2.hurt", 3)
def _(i): return two("h2", plays("h2.hurt", i, .88, .8), loud=-14)
@cry("h2.blow", 3)
def _(i): return two("h2", plays("h2.blow", i, .85), tape(wild(*(("1-63679-A-24", 0, .7), ("4-154443-A-24", .02, .75), ("5-184871-A-24", .13, .8))[i]), .7), .5, loud=-15)
@cry("h2.heavy", 3)
def _(i): return two("h2", plays("h2.heavy", i, .82, .7), plays("h2.blow", i + 1, .6), .35, .05, -13.5)
@cry("h2.roar", 2)
def _(i): x = plays("h2.roar", i, .85, .6); c = tape(wild(*(("2-87799-A-24", .38, 1.7), ("5-184871-A-24", 3.38, 4.35))[i]), .66); return throat_("h2", mix((x, 1, 0), (c, .5, len(x) / SR * .84)), -12.5, .18)          # the roar gives out and becomes a cough
@cry("h2.breath", 2)
def _(i): return throat_("h2", mix((tape(wild(*(("2-54961-A-23", 0, 1.6), ("5-238492-A-23", .9, 2.3))[i]), .7), 1, 0), (tape(wild("2-52001-A-28", 0, 1.05), .7), .4, .1)), -20, .05, .2)
@cry("h2.beg", 2)
def _(i): return two("h2", plays("h2.beg", i, .85, .8), loud=-16)
@cry("h2.grab")
def _(i): return two("h2", plays("h2.grab", 0, .9), plays("h2.blow", 0, .7, back=True), .5)
# ---------- HUMBABA 3, sinister: the voices of the people he took, glued together, each at the wrong speed; and the wood he is made of creaks in between
CREAK = (("1-51805-A-33", 2., 3.2), ("1-51805-C-33", .03, 1.2), ("4-107122-A-33", .2, 1.6), ("5-191497-A-33", 0, 1.3))
def glued(parts, gap=.03, wood=0):
    """bits of strangers one after the other, and none of them finishes. No sum, no filter: only the scissors"""
    L, t = [], 0.
    for j, (role, i, s, keep) in enumerate(parts): x = plays(role, i, s); x = fades(x[:int(len(x) * keep)], .003, .012); L.append((x, 1., t)); t += len(x) / SR + gap * (j % 3)
    L.append((tape(wild(*CREAK[wood % 4]), .8), .22, .05)); return mix(*L)
@cry("h3.words", 5)
def _(i): W = [[(0, .8, .6), (3, 1.1, .7), (6, .62, .9)], [(1, 1., .5), (1, 1., .5), (4, .7, .8), (9, .95, .9)], [(5, .75, .8), (2, .66, .7), (8, 1.15, .6), (7, .7, 1.)], [(10, .9, .5), (10, .78, .5), (10, .66, 1.)], [(11, .8, .7), (4, 1.2, .5), (0, .55, 1.)]][i]; return throat_("h3", glued([("h3.words", *q) for q in W], .03, i), -14.5)
@cry("h3.laugh", 3)
def _(i): x = plays("h3.laugh", i, .92, .6); return throat_("h3", mix((x, 1, 0), (fit(plays("h3.laugh", i + 1, .55), len(x)), .4, .06)), -13.5)
@cry("h3.hurt", 3)
def _(i): return throat_("h3", mix((plays("h3.hurt", i, .9), 1, 0), (tape(wild(*CREAK[i]), 1.), .3, 0)), -14)
@cry("h3.blow", 3)
def _(i): return throat_("h3", mix((plays("h3.blow", i, .8), 1, 0), (tape(wild(*CREAK[i + 1]), .7)[:int(.45 * SR)], .35, 0)), -15.5)
@cry("h3.heavy", 3)
def _(i): return throat_("h3", glued([("h3.words", i * 3, .7, .5), ("h3.heavy", i, .9, 1.)], .02, i), -13)
@cry("h3.roar", 2)
def _(i): return throat_("h3", glued([("h3.words", 3 + i, .7, .6), ("h3.roar", i, .85, .8), ("h3.hurt", i, 1.05, .9)], .02, 2 + i), -11.5, .1)
@cry("h3.breath", 2)
def _(i): return throat_("h3", mix((tape(wild("3-112557-A-23", 2.5, 3.6), (.6, .5)[i]), 1, 0), (tape(wild(*CREAK[3 - i]), .6), .3, .2)), -21, .03, .2)
@cry("h3.grab")
def _(i): return throat_("h3", mix((plays("h3.grab", 0, .9), 1, 0), (plays("h3.laugh", 0, .8, back=True)[-int(1. * SR):], .5, 0)), -13)
# ---------- HUMBABA 4, the affront: the best screamer of all, and other heads that come in too early or too late
@cry("h4.hurt", 5)
def _(i): return two("h4", plays("h4.hurt", i, .95, .6), plays("h4.under", i, .8), .18)
@cry("h4.blow", 5)
def _(i): return two("h4", plays("h4.blow", i, .8), plays("h4.under", i + 2, .7), .3, loud=-14)
@cry("h4.heavy", 4)
def _(i): return two("h4", plays("h4.heavy", i, .9, .6), plays("h4.under", i + 4, .7), .28, .05, -12.5)
@cry("h4.roar", 3)
def _(i): a = plays("h4.roar", i, .92, .5); b = plays("h4.heavy", i + 1, .8, .6); c = plays("h4.under", (4, 1, 6)[i], .65, .7); return throat_("h4", mix((a, 1, 0), (b, .45, len(a) / SR * .5), (c, .28, .05)), -11, .24)
@cry("h4.mutter", 3)
def _(i): return throat_("h4", mix((plays("h4.mutter", 2 * i, .75), 1, 0), (plays("h4.mutter", 2 * i + 1, .7), .8, .45)), -18.5, .1)
@cry("h4.breath", 2)
def _(i): return throat_("h4", mix((tape(wild("4-205526-B-23", (.2, 2.2)[i], (1.4, 3.3)[i]), .55), 1, 0), (tape(wild("5-238492-A-23", .1, 1.), .8), .5, .5)), -19, .08, .2)
@cry("h4.grab")
def _(i): return two("h4", plays("h4.grab", 0, .9), plays("h4.under", 1, .8, back=True), .5)
@cry("h4.death")
def _(i): L = [(plays("h4.roar", 0, .85, .4), 1, 0), (plays("h4.under", 4, .6, .5), .6, .1), (plays("h4.heavy", 3, .8, .5), .8, 1.7), (plays("h2.beg", 0, .8, .6), .7, 2.6), (plays("h4.mutter", 5, .62, .5), .5, 3.4)]; return throat_("h4", mix(*L), -12.5, .3)          # one head after the other falls silent
# ---------- THE PALE HYDRA, hunger with two throats: two women who wail, a third under them. Clear, high, hollow
@cry("hy.hurt", 5)
def _(i): return two("hy", plays("hy.hurt", i, .92, .7), plays("hy.under", i, .8), .22)
@cry("hy.blow", 4)
def _(i): return two("hy", plays("hy.blow", i, .8), plays("hy.under", i + 1, .75), .4, loud=-15)
@cry("hy.roar", 3)
def _(i): a = plays("hy.roar", i, .85, .6); return two("hy", a, plays("hy.wail", i + 1, .7), .5, .12, -11.5, .3)
@cry("hy.wail", 3)
def _(i): a = plays("hy.wail", i, .85, .7, .7); return two("hy", a, plays("hy.wail", i + 1, .75, .7, .7), .55, .2, -13, .34)
@cry("hy.scream", 2)
def _(i): return two("hy", plays("hy.scream", i, .92, .5), plays("hy.under", i + 2, 1.), .25, 0, -12, .28)
@cry("hy.gasp", 2)
def _(i): return throat_("hy", mix((plays("hy.hurt", i, .6, back=True), .6, 0), (tape(wild("5-238492-A-23", (.1, 1.2)[i], (.8, 1.9)[i]), .8), 1, 0)), -17, .14)
@cry("hy.breath", 2)
def _(i): return throat_("hy", tape(wild(*(("4-205526-B-23", 1.2, 2.4), ("2-54961-A-23", 0, 1.5))[i]), .6), -20, .1, .2)
@cry("hy.inhale")
def _(i): a = plays("hy.wail", 0, .8, back=True); return throat_("hy", mix((a, .8, 0), (fades(tape(wild("4-205526-B-23", 2., 4.), .9), 1.2, .03)[:len(a)], 1, 0)), -14, .14)
@cry("hy.death")
def _(i): return throat_("hy", mix((plays("hy.roar", 1, .8, .5), 1, 0), (plays("hy.wail", 2, .62, .4), .8, 1.3), (tape(wild("2-52001-A-28", 0, 1.05), .55), .35, 3.2)), -12.5, .36)
# ---------- NYARLATHOTEP, everybody he ever ate: he does not roar, he calls, seldom, and a whole crowd comes out of him
@cry("ny.call", 2)
def _(i): r = np.random.default_rng(i); L = [(plays("ny.call", j + 7 * i, (.8, .92, .7, 1., .6, .85, .75)[j], .7, .6), 1. / (1 + .22 * j), float(r.uniform(0, .5)) * (j > 0)) for j in range(7)]; return throat_("ny", mix(*L), -11.5, .4)
@cry("ny.sniff", 2)
def _(i): return throat_("ny", fades(tape(wild("3-112557-A-23", 2.5, 3.6), (.8, .65)[i])[::-1], .3, .03), -18, .2, .2)
@cry("ny.listen", 2)
def _(i): return throat_("ny", mix(*[(plays("ny.listen", 4 * i + j, .75, .9, .8), .9 - .15 * j, .22 * j) for j in range(4)]), -18, .3)
@cry("ny.heave", 3)
def _(i): return two("ny", plays("ny.heave", i, .75), plays("ny.heave", i + 1, .55), .6, .03, -15, .16)
@cry("ny.grab")
def _(i): return throat_("ny", mix(*[(plays("ny.grab", j, .85), (1, .7, .5)[j], .06 * j) for j in range(3)]), -13.5, .16)
# ---------- his few words (words.py): only bodies 3 and 4 still know how to talk
for _k, _L in json.loads((HERE / "cards/words.json").read_text()).items(): CRY.update({f"{_k}{_i + 1}": ((lambda i, k=_k: __import__("words").made(*k.split("."), i)), _i) for _i in range(len(_L))})
def main(out=HERE / "out/voices", only=""):
    out = Path(out); out.mkdir(parents=True, exist_ok=True); from throat import one; rows = {}
    for n, (fn, i) in CRY.items():
        if only and not n.startswith(only): continue
        x = fn(i); wav.write(out / f"{n}.wav", SR, (np.clip(x, -1, 1) * 32767).astype(np.int16)); rows[n] = one(half(x)); rows[n]["peak"] = round(float(np.abs(x).max()), 2); print(n.ljust(11), rows[n], flush=True)
    return rows
def pack(out=HERE / "out/voices"):
    """into the pack: small mono files (the game only places mono in the world), their names, and their lengths for the script that chooses"""
    import subprocess, math; R = HERE.parents[1]; D = R / "QoL_RP/sounds/qol/boss"; D.mkdir(parents=True, exist_ok=True); [p.unlink() for p in D.glob("*.ogg")]; J = R / "QoL_RP/sounds/sound_definitions.json"; end = "\n" * J.read_text().endswith("\n"); q = json.loads(J.read_text()); S = q["sound_definitions"]; [S.pop(k) for k in [k for k in S if k.startswith("qol.boss.")]]; L = {}
    for n in sorted(CRY):
        w = Path(out) / f"{n}.wav"; k = n.replace(".", "_"); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(w), "-ac", "1", "-c:a", "libvorbis", "-q:a", "3", "-map_metadata", "-1", "-fflags", "+bitexact", "-flags", "+bitexact", str(D / f"{k}.ogg")], check=True); far = re.search(r"roar|wail|scream|death|call|fuck|guts|worm|look|back", n); S["qol.boss." + n] = {"category": "hostile", "min_distance": 10.0 if far else 6.0, "max_distance": 72.0 if far else 44.0, "sounds": [{"name": f"sounds/qol/boss/{k}", "volume": 1.0}]}
        s, x = wav.read(w); L.setdefault(n.rstrip("0123456789"), []).append(math.ceil(len(x) / s * 20))
    J.write_text(json.dumps(q, indent=2, ensure_ascii=False) + end); (R / "QoL_BP/scripts/voice_data.js").write_text("// GENERATED by tools/sound/cries.py: how many cries of each kind there are (qol.boss.<kind><1..n>), and how long each is, in ticks\nexport const CRIES = " + json.dumps(L, separators=(",", ":")) + ";\n"); print(len(CRY), "cries", round(sum(p.stat().st_size for p in D.glob("*.ogg")) / 2 ** 20, 2), "MB")
if __name__ == "__main__": pack() if sys.argv[1:] == ["pack"] else main(*sys.argv[1:])
