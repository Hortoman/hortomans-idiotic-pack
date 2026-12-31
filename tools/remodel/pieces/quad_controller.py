"""The controller of an animal, written from a small table, and a player of its states that needs no game.

    python quad_controller.py <animal>                 the controller, and the lines its entity file needs, to the screen
    python quad_controller.py <animal> <folder>        the same as two files in that folder (never inside the pack)
    python quad_controller.py same                     with everything new switched off: is it, state by state, what the pack has today?
    python quad_controller.py arrows <animal> [old]    walks every arrow, cuts moves short, and runs the check over the blends. old: today's clips under today's controller
    python quad_controller.py day <animal>             sheets/quad_<animal>_day.webp: a day of it, 20 to 30 seconds, with the blends of the controller
    python quad_controller.py export <animal>          export/clips/<animal>/: every clip and the controller, for the bridge to the pack
How it thinks. Every clip belongs to a posture: "stand", a way of lying, or the head down in the grass. Inside one posture states change by a blend. From one posture to another there is always a clip that goes there and a clip that comes back; both play once and nothing cuts them short.
A move that takes the feet away from home, or strikes, also plays once and to its end; then the animal stands (or lies) for one turn of its quiet clip, where a new wish is answered at once, and the move comes again.
Fields and where they are explained: SOURCES, below."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
PACK = os.path.dirname(os.path.abspath(__file__)) + "/../../../QoL_RP/"
SOURCES = {"blend_transition": "creator/documents/animations/animationcontroller", "on_entry": "creator/reference/content/visualreference/actor_animation_controller.v1.10.0", "loop: hold_on_last_frame": "creator/reference/content/visualreference/actor_animation.v1.8.0",
           "query.all_animations_finished, query.any_animation_finished": "creator/reference/content/molangreference/examples/molangconcepts/queryfunctions", "query.property, query.modified_move_speed": "creator/reference/content/molangreference/", "math.mod(value, denominator)": "creator/reference/content/molangreference/examples/molangconcepts/mathfunctions"}
# moves: clip of move 1, 2, 3 ... as the game counts them · lying: posture -> (clip that goes down, clip that comes up, quiet clip there) · in_: clip -> posture, "stand" if not named · whole: clips that are never cut short
# stride: blocks of one stride of the walk · blend: seconds to leave a state, by clip
START = .16          # as in quad.py: where in the stride the first one begins
LAG = .026          # blocks gone in the one picture between setting off and the change of state
BLEND = dict(idle=.1, walk=.12, whole=.1, change=.1, loop=.15)
TABLE = {
    "thylacoleo": dict(moves=("drop", "climb", "eat", "sleep", "bite", "grab"), lying={"belly": ("down", "up", "sleep")}, in_={"eat": "belly", "sleep": "belly"}, whole=("drop", "climb", "bite", "grab"), stride=.9),
    "diprotodon": dict(moves=("charge", "plug", "bath", "eat", "sleep"), lying={"belly": ("down", "up", "sleep"), "low": ("stoop", "rise", "eat")}, in_={"bath": "belly", "sleep": "belly", "eat": "low"}, whole=("charge", "plug", "bath"), stride=1.9),
    # the five that follow: postures as their moves of today ask for them; `needs` says which clips are still to be made
    "megatherium": dict(moves=("attack", "harvest", "eat", "sleep"), lying={"belly": ("down", "up", "sleep")}, in_={"sleep": "belly"}, whole=("attack", "harvest"), stride=None),
    "palorchestes": dict(moves=("bury", "rake", "dig", "eat", "sleep"), lying={"belly": ("down", "up", "sleep")}, in_={"sleep": "belly"}, whole=("bury", "rake", "dig"), stride=None),
    "whollydooleya": dict(moves=("attack", "brawl", "scream", "eat", "sleep"), lying={"belly": ("down", "up", "sleep")}, in_={"sleep": "belly"}, whole=("attack", "brawl", "scream"), stride=None),
    "pangolin": dict(moves=("tongue", "eat", "sleep", "rise", "close"), lying={"ball": ("curl", "uncurl", "sleep")}, in_={"sleep": "ball"}, whole=("rise", "close"), stride=None),
    "echidna": dict(moves=("trunk", "eat", "sleep", "sink"), lying={"belly": ("down", "up", "sleep")}, in_={"sleep": "belly"}, whole=("trunk", "sink"), stride=None),
}
MOVE, SPEED, DONE, ANY = "query.property('qol:look_move')", "query.modified_move_speed > 0.02", "query.all_animations_finished", "query.any_animation_finished"
WAIT = dict(halt=2., change=3., whole=8.)          # seconds after which a state that waits for the end of its clip goes on anyway: no page says how the query counts clips that are held or weighted, and without this the animal would stay stuck there. `export` checks that no clip lasts longer
def over(kind): return f"({DONE} || query.life_time > variable.since + {WAIT[kind]})"
SINCE = "variable.since = query.life_time;"
def row(a):
    """the row of an animal: ROW in its pilot, quad_<animal>.py, or else the one above"""
    import importlib, importlib.util
    return getattr(importlib.import_module(f"quad_{a}"), "ROW", TABLE[a]) if importlib.util.find_spec(f"quad_{a}") else TABLE[a]
def plain(a):
    """the table with everything new switched off: one clip a state, all cut short by a blend of .3"""
    return dict(moves=TABLE[a]["moves"], lying={}, in_={}, whole=(), stride=None, life=False, blend={k: .3 for k in BLEND})
def controller(a, T=None, halts=None):
    """-> the file, as a dict. halts: halts() of the pilot: the places of the stride that have a clip which brings the feet home; without it the walk stops by a blend, as today"""
    T = T or row(a); B = {**BLEND, **T.get("blend", {})}; M = T["moves"]; life = ["life"] if T.get("life", True) else []; post = lambda k: T["in_"].get(M[k - 1], "stand"); S = {}
    def go(here, when="", but=None, still="calm"):
        """transitions from a posture to whatever the game asks. when: a condition that has to hold as well"""
        w = when and when + " && "; o = []; seen = set()
        def to(s, c): o.append({s: w + c}) if s not in seen else None; seen.add(s)
        if here == "stand":
            if still != "calm" or but != "calm": to("calm", f"{MOVE} == 0 && !({SPEED})")
            if but != "walk": to("walk", f"{MOVE} == 0 && {SPEED}")
            for k in range(1, len(M) + 1):
                if but == f"m{k}": continue
                if post(k) == "stand": o.append({f"m{k}": w + f"{MOVE} == {k}"})
            for p, (dn, *_ ) in T["lying"].items(): c = [f"{MOVE} == {k}" for k in range(1, len(M) + 1) if post(k) == p]; o.append({dn: w + (c[0] if len(c) == 1 else "(" + " || ".join(c) + ")")}) if c else None
        else:
            mine = [k for k in range(1, len(M) + 1) if post(k) == here]; o += [{f"m{k}": w + f"{MOVE} == {k}"} for k in mine if but != f"m{k}"]
            o.append({T["lying"][here][1]: w + " && ".join(f"{MOVE} != {k}" for k in mine)})
        return o
    def state(n, clips, tr, blend, **more): S[n] = {"animations": clips, **more, "transitions": tr, "blend_transition": blend}
    state("calm", ["idle"] + life, go("stand", but="calm"), B["idle"])
    if halts:          # the stride is cut where it is: two clips, made for the places before and after it, are mixed and take the feet home. `awake` holds the face, open, as one short still picture: `life` would do, but the query waits until every clip of the state has been through once, and life lasts 11 seconds
        S_ = T["stride"]; halt = f"!({MOVE} == 0 && {SPEED})"; ph = f"math.mod(variable.step, {S_})"; num = lambda u: round(S_ * u, 4)          # it stands still, or is asked for a move: either way the feet come home first
        cuts = lambda kind: [(f"{kind}{i}{'abcd'[j]}", f"{kind}{i}{'abcd'[j + 1]}", p[j], p[j + 1]) for i, p in enumerate(halts[kind]) for j in range(len(p) - 1)]; W, E = cuts("stop"), cuts("early")
        tr = [{f"{x}_{y[-1]}": f"{halt} && variable.step < {num(b)}"} for x, y, a, b in E] + [{f"{x}_{y[-1]}": halt + (f" && {ph} < {num(b)}" if b < .9999 else "")} for x, y, a, b in W]
        # the first stride and the walk in one state, one at a time: from one to the other there is no blend, and none is needed, because the last picture of go is the first of walk
        state("walk", [{"go": f"variable.step < {S_}"}, {"walk": f"variable.step >= {S_}"}] + life, tr, B["walk"], on_entry=[f"variable.step = {round(S_ * START + LAG, 4)};"])
        for x, y, a, b in E + W: state(f"{x}_{y[-1]}", [{x: "1.0 - variable.halt"}, {y: "variable.halt"}, "awake"], go("stand", over("halt")), B["change"], on_entry=[SINCE, f"variable.halt = ({ph} - {num(a)}) / {num(b - a)};"])
    else: state("walk", ["walk"] + life, go("stand", but="walk"), B["walk"])
    for p, (dn, up, _) in T["lying"].items(): state(dn, [dn], go(p, over("change")), B["change"], on_entry=[SINCE]); state(up, [up], go("stand", over("change")), B["change"], on_entry=[SINCE])
    for k, c in enumerate(M, 1):
        p = post(k)
        if c in T["whole"]:
            quiet = ["idle"] + life if p == "stand" else [T["lying"][p][2]]
            state(f"m{k}", [c], [{f"m{k}_rest": f"{over('whole')} && {MOVE} == {k}"}] + go(p, over("whole"), but=f"m{k}"), B["whole"], on_entry=[SINCE]); state(f"m{k}_rest", quiet, go(p, but=f"m{k}") + [{f"m{k}": ANY}], B["idle"] if p == "stand" else B["loop"])
        else: state(f"m{k}", [c], go(p, but=f"m{k}"), B["loop"])
    return {"format_version": "1.10.0", "animation_controllers": {f"controller.animation.qol_look_{a}_adult": {"initial_state": "calm", "states": S}}}
names = lambda s: [next(iter(c)) if isinstance(c, dict) else c for c in s["animations"]]
def clips_of(ctl): return sorted({c for s in states(ctl).values() for c in names(s)})
def states(ctl): return next(iter(ctl["animation_controllers"].values()))["states"]
def entity(a, ctl):
    """the lines "animations" of the entity file, with the clips of this controller"""
    i = f"qol_look_{a}_adult"; return {**{c: f"animation.{i}.{c}" for c in clips_of(ctl)}, "look": f"controller.animation.{i}"}
def today(a): return json.load(open(f"{PACK}animation_controllers/look_{a}_adult.animation_controllers.json"))
def needs(a, ctl): have = {k.split(".")[-1] for k in json.load(open(f"{PACK}animations/look_{a}_adult.animation.json"))["animations"]}; return [c for c in clips_of(ctl) if c not in have]
# ---- the player ---------------------------------------------------------------------------------------------------------------------------------
MATH = type("M", (), dict(mod=staticmethod(math.fmod)))
class Player:
    """plays a controller as Microsoft's pages say: states, transitions in the order they are written, the time of a blend from the state that is left, a straight line between the two states, each axis by its value
    wish(t): number the game asks for · speed(t): blocks a second over the ground · frozen: the state that is left stops its clock during the blend. The pages do not say which of the two the game does: both are tried"""
    def __init__(s, m, clips, ctl, wish, speed=lambda t: 0., frozen=False, dt=1 / 60, tail=(), stride=None):
        s.m, s.c, s.S, s.frozen, s.stride = m, clips, states(ctl), frozen, stride; s.wish, s.speed, s.dt = wish, speed, dt; s.t = 0.; s.step = 0.; s.now = dict(name="calm", t0=0., left=None, before=None, blend=0., halt=0.); s.halt = 0.; s.log = [(0., "calm")]; s.steps = [0.]; s.ground = [0.]; s.nodes = [s.now]; s.age = [s.clock(s.now)]
    def clock(s, n): return s.t - n["t0"]
    def test(s, text, n):
        import re
        e = s.clock(n); long = [(e, s.c[c].sec) for c in names(s.S[n["name"]]) if c not in ("go", "walk")]; done = [a >= b - 1e-6 for a, b in long]
        q = text.replace(MOVE, str(s.wish(s.t))).replace("query.modified_move_speed", f"{s.speed(s.t):.4f}").replace("query.life_time", f"{s.t:.6f}").replace("variable.since", f"{n['t0']:.6f}").replace(DONE, str(all(done))).replace(ANY, str(any(done))).replace("variable.step", f"{s.step:.6f}").replace("&&", " and ").replace("||", " or ")
        q = re.sub(r"!(?!=)", " not ", q); return bool(eval(q, {"math": MATH}))
    def tick(s):
        s.t += s.dt; s.step += s.speed(s.t) * s.dt; n = s.now
        for tr in s.S[n["name"]]["transitions"]:
            (to, text), = tr.items()
            if s.test(text, n):
                n["left"] = s.t; n["left_step"] = s.step; ent = s.S[to].get("on_entry", []); b = s.S[n["name"]]["blend_transition"]
                for x in ent:
                    if x == SINCE: continue
                    k, v = x.rstrip(";").split(" = "); v = eval(v.replace("variable.step", f"{s.step:.6f}"), {"math": MATH}); s.halt, s.step = (v, s.step) if k == "variable.halt" else (s.halt, v)
                s.now = dict(name=to, t0=s.t, left=None, before=n, blend=b, halt=s.halt); s.log.append((s.t, to)); break
        s.steps.append(s.step); s.ground.append(s.ground[-1] + s.speed(s.t) * s.dt)
    def raw(s, n, i):
        """a state by itself at tick i"""
        import quad as Q
        t = i * s.dt; q = s.steps[i]
        if n["left"] is not None and t > n["left"] - 1e-9: q = n["left_step"]; t = n["left"] if s.frozen else t
        o = {}
        for c in s.S[n["name"]]["animations"]:
            w = 1.
            if isinstance(c, dict): (c, text), = c.items(); w = float(eval(text.replace("variable.halt", f"{n['halt']:.6f}").replace("variable.step", f"{q:.6f}")))
            if w == 0: continue
            k = s.c[c]; P = k.at((q - k.begin) / k.step * k.sec if k.step else t - n["t0"]); P = Q.faded(P, w) if w != 1 else P
            o = Q.wear(s.m, o, P) if o else P
        return o
    def pose(s, n, i):
        import quad as Q
        P = s.raw(n, i); w = (i * s.dt - n["t0"]) / n["blend"] if n["before"] and n["blend"] else 1.
        return P if w >= 1 else Q.mix(s.m, s.pose(n["before"], i), P, max(0., w))
    def play(s, sec):
        """-> poses, 60 a second, and the ground gone over, units"""
        o = [s.pose(s.now, 0)]
        for i in range(1, round(sec / s.dt) + 1): s.tick(); o.append(s.pose(s.now, i))
        return o
class Reel:
    """what a player played, in the form the check reads"""
    def __init__(s, name, frames, ground, dt, strike=False): s.name, s.f, s.g, s.dt, s.sec, s.strike, s.once, s.face, s.step, s.allow, s.tracks = name, frames, ground, dt, (len(frames) - 1) * dt, strike, True, True, None, {}, {}
    def at(s, t, wrap=None): return s.f[min(len(s.f) - 1, max(0, round(t / s.dt)))]
    def travel(s, t): return s.g[min(len(s.g) - 1, max(0, round(t / s.dt)))]
    def keys(s): return 0
def until(ctl, clips, m, wish, speed, sec, frozen, unit=32):
    p = Player(m, clips, ctl, wish, speed, frozen); f = p.play(sec); return p, f, [g * unit for g in p.ground]
FIRST = ("slide", "under", "air", "inhead", "inbelly", "twist", "step", "kink")
def _draw(a): M, g, n = _A[a[0], "rig"]; o = M.clips(g, *a[1]); [(setattr(c, "travel", None), setattr(c, "props", None)) for c in o.values()]; return o
def drawn(animal, M, g):
    """all clips of a pilot, four at a time; the ground under them stays behind, because here the player moves it"""
    from multiprocessing import get_context
    _A[animal, "rig"] = M, g, 0; ks = clips_of(controller(animal, halts=M.halts(g)))
    with get_context("fork").Pool(4) as q: return {k: c for o in q.imap(_draw, [(animal, (k,)) for k in ks]) for k, c in o.items()}
_A = {}
def scene(animal, old=False):
    """what every arrow needs: animal, clips, controller, and the list of arrows as (name, wish, speed, seconds)"""
    import importlib, quad_check as C
    M = importlib.import_module(f"quad_{animal}"); g = M.rig(); clips = C.old(g, animal) if old else drawn(animal, M, g); T = plain(animal) if old else row(animal); ctl = controller(animal, T, None if old else M.halts(g)); n = len(T["moves"]); U = T.get("stride") or C.STEP[animal]; v = U / clips["walk"].sec; still = lambda t: 0.; long = lambda k: clips[T["moves"][k - 1]].sec; J = []
    for k in range(1, n + 1): J.append((f"0 > {k} > 0", lambda t, k=k: k if .5 <= t < .5 + max(1.2, long(k) * .5) else 0, still, .5 + long(k) + 5.2))
    J += [(f"{a} > {c}", lambda t, a=a, c=c: a if t < 2.3 + .45 * long(a) else c, still, 2.3 + long(a) + 5.) for a in range(1, n + 1) for c in range(1, n + 1) if a != c]
    for i in range(1, 9): t1 = 1. + (i - .5) / 8 * U / v; J.append((f"first step, stop {i}/8", lambda t: 0, lambda t, t1=t1: v if 1. <= t < t1 else 0., t1 + 1.6))
    for i in range(8): t1 = 1. + (2 + i / 8) * U / v; J.append((f"walk, stop at {i}/8", lambda t: 0, lambda t, t1=t1: v if 1. <= t < t1 else 0., t1 + 1.6))
    J.append(("walk > 1", lambda t: 0 if t < 2.4 else 1, lambda t: v if 1. <= t < 2.4 else 0., 5.)); J.append(("many wishes at once", lambda t: 0 if t < .5 else min(n, int((t - .5) / .3) + 1) if t < 6 else 0, still, 11.)); return M, g, C.Body(g), clips, ctl, J
def _arrow(a):
    """one arrow under one reading of the page"""
    animal, old, i, frozen = a
    if (animal, old) not in _A: _A[animal, old] = scene(animal, old)
    import quad_check as C
    M, g, b, clips, ctl, J = _A[animal, old]; S = states(ctl); name, wish, speed, sec = J[i]; p, f, gr = until(ctl, clips, g.m, wish, speed, sec, frozen, g.unit); o = C.measure(b, Reel(name, f, gr, p.dt), brief=True); lim = {}
    for c in {c for _, s in p.log for c in names(S[s])}:
        for k, x in C.limits(clips[c]).items(): lim[k] = max(lim.get(k, 0), x)
    lim["slide"] += g.unit * max(b_ - a_ for a_, b_ in zip(p.ground, p.ground[1:]))          # the game sees the speed one picture after the animal has set off: that much ground goes by under standing feet, and no controller can help it
    return {k: (o[k], o.get(k + "_at", ""), lim[k]) for k in FIRST}, p.log
def arrows(animal, old=False, only=None):
    """every arrow, and moves cut short: one line each, the worse of the two readings of the page"""
    from multiprocessing import get_context
    _A[animal, old] = scene(animal, old); *_, clips, ctl, J = _A[animal, old]; pick = [i for i, j in enumerate(J) if not only or only in j[0]]; bad = 0
    print(f"{animal}{', the pack today' if old else ''}: {len(states(ctl))} states, {len(clips_of(ctl))} clips\n{'arrow':22s}" + " ".join(f"{k:>7s}" for k in FIRST))
    with get_context("fork").Pool(4) as q:
        R = q.imap(_arrow, [(animal, old, i, z) for i in pick for z in (False, True)])
        for i in pick: (x, log), (y, _) = next(R), next(R); w = {k: max(x[k], y[k]) for k in FIRST}; no = [k for k in FIRST if w[k][0] > w[k][2]]; bad += bool(no); print(f"{J[i][0]:22s}" + " ".join(f"{w[k][0]:7.2f}" for k in FIRST) + "  " + (" ".join(f"{k}({w[k][1]})" for k in no) or "pass") + ("   " + " ".join(s for _, s in log) if "-v" in sys.argv else ""), flush=True)
    print("all arrows pass" if not bad else f"{bad} of {len(pick)} arrows do not pass"); return bad
# ---- a day, as the game would show it ------------------------------------------------------------------------------------------------------------
def _shot(a):
    """one picture of the day; W, H of the page"""
    import quad as Q
    i, size = a; M, g, f, gr, n, cam, thing = _A["day"]; j = round(i * 60 / 20); return Q.np.asarray(Q.picture(g.m, f[j], gr[j], W=size[0], H=size[1], extra=thing(g, f[j], gr[j] - gr[-1], n[j][0], j / 60 - n[j][1]) if thing else (), **cam))
def day(animal, path=None, size=(720, 450)):
    """the film of a day: states, blends and ground from the player, one camera. The pilot says in DAY what is asked and when. -> pictures, 20 a second"""
    import importlib; from multiprocessing import get_context; from PIL import Image
    M = importlib.import_module(f"quad_{animal}"); g = M.rig(); d = M.DAY; clips = drawn(animal, M, g); ctl = controller(animal, halts=M.halts(g)); v = clips["walk"].step / clips["walk"].sec
    wish = lambda t: next(k for a, k in reversed(d["wish"]) if t >= a); p, f, gr = until(ctl, clips, g.m, wish, lambda t: v if d["walk"][0] <= t < d["walk"][1] else 0., d["sec"], False, g.unit); n = [next((s, a) for a, s in reversed(p.log) if a <= i / 60 + 1e-6) for i in range(len(f))]
    _A["day"] = M, g, f, gr, n, d["cam"], d.get("thing"); N = round(d["sec"] * 20)
    with get_context("fork").Pool(4) as q: fr = [Image.fromarray(x) for x in q.imap(_shot, [(i, size) for i in range(N)], chunksize=4)]
    if path: fr[0].save(path, save_all=True, append_images=fr[1:], duration=50, loop=0, quality=72, method=3)
    print(animal, f"{d['sec']} s:", " ".join(f"{s}@{t:.2f}" for t, s in p.log)); return fr
def export(animal):
    """the two files the bridge to the pack asks for, in export/clips/<animal>/. It stops if a state has no lids, or has them in more than one clip"""
    import importlib, quad as Q
    M = importlib.import_module(f"quad_{animal}"); g = M.rig(); ctl = controller(animal, halts=M.halts(g)); clips = drawn(animal, M, g); d = f"{os.path.dirname(os.path.abspath(__file__))}/export/clips/{animal}"; os.makedirs(d, exist_ok=True); out = Q.written(g, clips.values(), f"qol_look_{animal}_adult"); has = {k.rsplit(".", 1)[1]: v["bones"] for k, v in out["animations"].items()}
    for n, s in states(ctl).items():
        if SINCE in s.get("on_entry", []):
            lim = WAIT["halt" if "variable.halt" in str(s) else "whole" if n[0] == "m" and n[1:].isdigit() else "change"]; long = max(clips[c].sec for c in names(s))
            if long > lim - .3: sys.exit(f"{animal}: state {n} lasts {long:.2f} s and is let go at {lim}: raise WAIT")
        for b in ("lidL", "lidR", "pupilL", "pupilR"):
            k = [c for c in names(s) if "scale" in has[c].get(b, {})]
            if k != names(s)[-1:]: sys.exit(f"{animal}: state {n}: {b} is written by {k or 'no clip'}, and it has to be the last one alone")
    json.dump(out, open(f"{d}/{animal}.animation.json", "w"), separators=(",", ":")); json.dump(ctl, open(f"{d}/look_{animal}_adult.animation_controllers.json", "w"), separators=(",", ":")); print(d, len(has), "clips,", len(states(ctl)), "states")
if __name__ == "__main__":
    what, *more = sys.argv[1:] + [""] * (len(sys.argv) < 2)
    if what == "same":
        for a in TABLE: x, y = states(controller(a, plain(a))), states(today(a)); print(f"{a:14s}", "the same as today" if x == y else "NOT the same: " + ", ".join(k for k in {**x, **y} if x.get(k) != y.get(k)))
    elif what == "export": [export(a) for a in more]
    elif what == "day": [day(a, f"{os.path.dirname(os.path.abspath(__file__))}/sheets/quad_{a}_day.webp") for a in more]
    elif what == "arrows": sys.exit(bool(arrows(more[0], "old" in more, next((m[1:] for m in more if m.startswith("=")), None))))
    else:
        import importlib.util
        h = None
        if importlib.util.find_spec(f"quad_{what}"): M = importlib.import_module(f"quad_{what}"); h = M.halts(M.rig())
        c = controller(what, halts=h); e = entity(what, c)
        if more and more[0]:
            if "QoL_RP" in os.path.abspath(more[0]): sys.exit("not into the clone")
            json.dump(c, open(f"{more[0]}/look_{what}_adult.animation_controllers.json", "w"), separators=(",", ":")); json.dump({"animations": e}, open(f"{more[0]}/look_{what}_adult.entity_animations.json", "w"), indent=1)
        else: print(json.dumps(c, indent=1)); print(json.dumps({"animations": e}, indent=1))
        print(f"{what}: {len(states(c))} states; clips the pack does not have yet: {', '.join(needs(what, c)) or 'none'}", file=sys.stderr)
