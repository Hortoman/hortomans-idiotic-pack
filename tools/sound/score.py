"""What a score is made of: a palette (the knobs), scenes tied to a clip of the game, beds that loop.
A scene asks the clip itself when things happen (`s.at("roar")`). If a move is drawn again, the scene is made again and fits again: nobody types a time."""
import json, subprocess
from dataclasses import dataclass, replace
from functools import lru_cache
from pathlib import Path
import numpy as np
import kit as k
HERE = Path(__file__).parent
KEYS = {n: i for i, n in enumerate("C C# D Eb E F F# G Ab A Bb B".split())}
@lru_cache
def clips(boss): return json.loads(subprocess.run(["node", str(HERE / "game.mjs"), boss], capture_output=True, check=True, text=True).stdout)
@dataclass(frozen=True)
class Palette:
    root: int = 26            # the lowest note, midi (26 = D, 37 Hz)
    beat: int = 12            # ticks in a beat, always whole: 12 = 100 a minute, 10 = 120, 9 = 133, 8 = 150
    scale: tuple = (0, 1, 3, 5, 6, 8, 10)
    drive: float = 8.         # how filthy the guitars are
    dark: float = 4200.       # above this nothing shines
    space: float = 3.         # seconds the room rings
    @property
    def bar(s): return 4 * s.beat
    def note(s, d, up=0): return s.root + 12 * up + s.scale[d % len(s.scale)] + 12 * (d // len(s.scale))
    def but(s, **q): return replace(s, **q)
def from_cards(names, **q):
    """His songs, turned into knobs: the middle of all the cards. Speed goes to the nearest whole tick, halved if it is too fast to walk to"""
    C = [json.loads((HERE / "cards" / f"{n}.json").read_text()) for n in names]; bpm = float(np.median([c["bpm"] / (2 if c["bpm"] > 160 else 1) for c in C])); root = KEYS[C[0]["key"].split()[0]]; minor = "minor" in C[0]["key"]
    base = dict(root=24 + root if root > 1 else 36 + root, beat=int(np.clip(round(1200 / bpm), 7, 20)), scale=(0, 1, 3, 5, 6, 8, 10) if minor else (0, 1, 4, 5, 7, 8, 10), dark=float(np.clip(np.median([c["bright_hz"] for c in C]) * 2, 2200, 6500)), space=float(np.clip(1.5 + np.median([c["range_db"] for c in C]) * .2, 1.5, 6))); return Palette(**{**base, **q})

def _tom(f, s): import metal; return metal.tom(f, s)
# ---- gestures: what a thing that happens sounds like, by the name it has in the game files. A score may bring its own
def _hit(size):
    def g(b, p, t, v=1.):
        b.put(k.boom(1.2 + 1.6 * size, 33 + 8 * (1 - size)), t, .8 * v * (.5 + .5 * size), 0, .35); b.put(_tom(k.hz(p.root + 24), .8), t, .5 * v, -.25, .4); b.put(k.gong(k.hz(p.root + 25), 2 + 3 * size), t, .3 * v * size, .3, .6)
        if size > .7: [b.put(k.chord(p.note(0, 1), 3.2, p.drive, notes=(0, 6, 7, 12, 13), dark=p.dark), t, .42 * v, s, .3) for s in (-.75, .75)]
    return g
def _roar(b, p, t, v=1.): _hit(1.)(b, p, t, v); b.put(k.choir([p.root + 24, p.root + 25, p.root + 30, p.root + 31], 3.4, "o", "a", 3, attack=.03), t, .5 * v, 0, .7); b.put(k.throat(2.1, p.root + 14, 6), t, .5 * v, 0, .5)
def _creak(b, p, t, v=1.): b.put(k.bowed(p.root + 24 + k.rng.integers(0, 3), .95, 1.2, k.rng.uniform(1, 4), .12, 2600), t, .42 * v, k.rng.uniform(-.6, .6), .6)
def _clack(b, p, t, v=1.): b.put(k.bone(k.rng.uniform(800, 1150)), t, .4 * v, k.rng.uniform(-.7, .7), .35)
def _chain(b, p, t, v=1.): [b.put(k.link(1300 + 160 * i), t + i * 2, .28 * v, (-.5, .5)[i % 2], .4) for i in range(5)]
def _wet(b, p, t, v=1.): b.put(k.norm(k.lp(k.noise(int(.7 * k.SR)), 700) * (1 + np.sin(2 * np.pi * np.cumsum(k.wander(int(.7 * k.SR), 9, 5, 34)) / k.SR)) * np.exp(-k.T(.7) * 5)), t, .5 * v, 0, .3)
def _air(b, p, t, v=1.): b.put(k.breath(1.2), t, .5 * v, 0, .5)
GESTURE = {**{n: _hit(1.) for n in ("burst", "comes_down", "crash", "ground", "thud", "slam")}, **{n: _hit(.45) for n in ("hit", "ram", "lands", "body", "foot", "hand_down", "sword_down", "limb_falls", "sink")}, **{n: _roar for n in ("roar", "roars", "voice", "scream", "wail")}, **{n: _creak for n in ("creak", "strains", "heave", "tug", "pull", "grips")}, **{n: _clack for n in ("clack", "click", "crack", "clack_low")}, **{n: _chain for n in ("staples_head", "staples_neck", "laces")}, **{n: _wet for n in ("tear", "rips", "goop", "slump", "feast", "grind")}, **{n: _air for n in ("breath", "gasp", "inhale", "draws")}}
class Scene:
    """One clip of the game with its sound. `s.play()` lays a gesture on everything that happens; `s.toward(tick)` leads up to one of them; the rest is written by hand."""
    def __init__(s, boss, clip, p, tail=3., n=None): c = clips(boss)[clip]; s.p, s.ev, s.n, s.name = p, c["ev"], n or c["n"], clip; s.b = k.Bus(s.n, tail=tail); s.marks = []
    def at(s, what, i=0): return [t for t, w in s.ev if w == what][i]
    def all(s, what): return [t for t, w in s.ev if w == what]
    def play(s, skip=(), only=None, own={}, **loud):
        for t, w in s.ev:
            g = own.get(w) or GESTURE.get(w)
            if g and w not in skip and (only is None or w in only): g(s.b, s.p, t, loud.get(w, 1.)); s.mark(t, w)
        return s
    def mark(s, t, w): s.marks.append([t, w]) if w not in ("clack", "breath", "creak") else None
    def toward(s, t, ticks, gain=.5, rough=.5, up=12): ticks = min(ticks, t); import metal; s.b.put(metal.rise(ticks / 20, s.p.root + 24, up, rough), t - ticks, gain * 1.3, 0, .15); return s
    def hush(s, t, ticks): s.b.cut(t - ticks, t); return s
    def out(s, **q): return s.b.out(**{"space": s.p.space, "dark": s.p.dark, **q})
