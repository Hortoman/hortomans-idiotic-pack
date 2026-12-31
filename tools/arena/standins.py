"""Stand-ins for the game's own thuds, steps, bones and bolts, for the arena page only: Mojang's sounds may not be put on a page. Real recordings, CC0 (ESC-50) and the CC0 drums of the music (tools/sound/fetch.sh). Never for the pack.
    python3 tools/arena/standins.py OUT"""
import subprocess, sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "sound"))
import numpy as np, scipy.io.wavfile as wav; from beast import load, LAB, SR, sos, drive, room
from scipy.ndimage import uniform_filter1d
DRUM = Path.home() / "lab/big-rusty-drums/Samples"
def hits(f, n, secs, ratio=1., lead=.01):
    """the n strongest single strokes of a recording"""
    x = load(LAB / f"{f}.wav") if isinstance(f, str) else load(f); e = uniform_filter1d(np.abs(x), 400); up = np.maximum(0, np.diff(uniform_filter1d(e, 200), prepend=0)); out = []
    for _ in range(n):
        i = int(np.argmax(up)); 
        if up[i] <= 0: break
        a = max(0, i - int(lead * SR)); y = x[a:a + int(secs * SR * ratio)]; up[max(0, i - int(.2 * SR)):i + int(secs * SR * .7)] = 0; y = np.interp(np.arange(int(len(y) / ratio)) * ratio, np.arange(len(y)), y); out.append(y * np.minimum(1, np.arange(len(y)) / 60) * np.linspace(1, 0, len(y)) ** .7)
    return out
def lay(*L): n = max(map(len, L)); return sum(np.pad(q, (0, n - len(q))) for q in L)
def norm(x, top): return x / (np.abs(x).max() + 1e-9) * top
def main(out):
    out = Path(out); out.mkdir(parents=True, exist_ok=True); k = sorted((DRUM / "kick_24/kick/oh").glob("k_vl1*_rr*.flac")); t = sorted((DRUM / "tom_22/center/oh").glob("*.flac")); K = lambda i, r, s: hits(k[i], 1, s, r)[0]; T = lambda i, r, s: hits(t[i], 1, s, r)[0]; S = {}
    wood, bone = hits("2-133889-A-30", 4, .5, .7), hits("1-103999-A-30", 4, .16, 1.) or []; wet = hits("3-164592-A-15", 1, .5, .55) + hits("3-164594-A-15", 1, .5, .5) + hits("3-164593-A-15", 1, .5, .6); crack = hits("2-123712-A-33", 3, .4, .6)
    S["slam"] = [norm(room(drive(lay(norm(K(i, .55, .9), 1), norm(T(i, .5, .9), .8), norm(wood[i % len(wood)], .4)), 2.), .7, .12), .85) for i in range(2)]; S["step"] = [norm(lay(norm(K(i, .8, .35), 1), norm(sos("lowpass", 1500, wood[i % len(wood)]), .5)), .5) for i in range(3)]
    S["boom"] = [norm(drive(lay(norm(hits("5-156999-A-19", 1, 2.2, .7)[0], .7), norm(K(1, .4, 1.4), 1)), 2.), .85)]; S["thunder"] = [norm(hits(f, 1, 3., .85)[0], .85) for f in ("5-156999-B-19", "4-161519-A-19")]; S["bone"] = [norm(sos("highpass", 250, b), .4) for b in bone[:3]]; S["wet"] = [norm(b, .5) for b in wet[:3]]; S["crack"] = [norm(b, .55) for b in crack[:3]]
    r = np.random.default_rng(3); n = int(.38 * SR); u = np.arange(n) / n; w = load(LAB / "5-117773-A-16.wav"); S["swoosh"] = [norm(np.interp(np.cumsum(np.interp(u, [0, .5, 1], [1.2, 2.6, 1.])) + 9000 * j, np.arange(len(w)), w) * np.sin(np.pi * u) ** 2, .4) for j in (1, 4)]
    S["chain"] = [norm(h, .4) for h in hits("3-147342-A-34", 2, .35, .8)]; S["glass"] = [norm(hits("2-141563-A-39", 1, 1., .9)[0], .5)]; S["bite"] = [norm(lay(norm(c, .8), norm(b, .7)), .5) for c, b in zip(crack, wet)]; b = norm(K(0, .6, .3), 1); S["heart"] = [norm(np.concatenate([b, np.zeros(int(.05 * SR)), .7 * b]), .6)]
    for q, L in S.items():
        for i, x in enumerate(L): p = out / f"s_{q}{i + 1}.wav"; wav.write(p, SR, (np.clip(x, -1, 1) * 32767).astype(np.int16)); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(p), "-ac", "1", "-c:a", "libvorbis", "-q:a", "2", str(p.with_suffix(".ogg"))], check=True); p.unlink()
    return {q: len(L) for q, L in S.items()}
if __name__ == "__main__": print(main(sys.argv[1]))
