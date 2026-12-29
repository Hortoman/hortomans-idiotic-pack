"""How much a head goes its own way while the body moves. One rule for every animal, a few numbers for each kind and each action.
A hen's head does not shake: it stays still in the world while the body walks on under it, then darts forward to the next place (hold, thrust). Here:
  hold    0..1  how much of the step the head refuses to follow the body. 0 rides with it, 1 a hen
  thrust  0..1  the share of the step spent darting forward: small is a jerk, large a glide
  at      0..1  when in the step it darts: near the foot fall when walking, about the middle of the support when running (measured in quail)
  still   0..1  how much of the body's pitch and bounce the neck takes out
  tilt, side    degrees of lean and of turn that the head picks anew at each dart, out of step with the feet
The numbers are ours, chosen by eye; only the pattern comes from birds."""
import math
import numpy as np
P = lambda hold, thrust, at, still, tilt, side: dict(hold=hold, thrust=thrust, at=at, still=still, tilt=tilt, side=side)
RIGID = P(0, 1, 0, 0, 0, 0); HEN = P(1, .28, .9, 1, 7, 9)
PROFILES = {
    "baryonyx": dict(walk=P(.26, .5, .9, .8, 0, 0), stalk=P(.5, .4, .9, .9, 2.5, 0), run=P(.1, .5, .5, .75, 3, 3), swim=P(0, 1, 0, .8, 0, 3)),
    "therizinosaurus": dict(walk=P(.32, .45, .9, .8, 0, 0), run=P(.22, .5, .5, .7, 3, 3), warn=P(0, 1, 0, .4, 0, 0)),
    # proposals, not drawn yet: big heads on short necks hardly part from the body
    "megatherium": dict(walk=P(0, 1, 0, .35, 2, 3)), "diprotodon": dict(walk=P(0, 1, 0, .3, 0, 2)), "thylacoleo": dict(stalk=P(0, 1, 0, 1, 0, 0), run=P(0, 1, 0, .85, 0, 2)), "palorchestes": dict(walk=P(0, 1, 0, .4, 3, 4)),
}
TILT, SIDE = (1, -.55, .35, -.9), (.5, -1, .9, -.35)          # four steps, so that a clip of two strides closes
ease = lambda t: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, t)))
def head(u, stride, p):
    """u: strides walked; stride: ground covered by one. Gives (forward of its place in the body, lean, turn)"""
    s = 2 * u - p["at"]; n = math.floor(s); f = s - n; g = ease(f / p["thrust"]); lerp = lambda q: q[(n - 1) % 4] + (q[n % 4] - q[(n - 1) % 4]) * g
    return p["hold"] * (g - f - (.5 - p["thrust"] / 2)) * stride / 2, p["tilt"] * lerp(TILT), p["side"] * lerp(SIDE)
def reach(pts, goal, n=24):
    """bends a chain so that its end gets to the goal. The root stays, the bones keep their length, the curve changes as little as it can (FABRIK)"""
    P_ = [np.array(p, float) for p in pts]; L = [np.linalg.norm(b - a) for a, b in zip(P_, P_[1:])]; r = P_[0].copy(); v = np.array(goal, float) - r; d = np.linalg.norm(v); goal = r + v * min(1, .985 * sum(L) / max(d, 1e-6))
    for _ in range(n):
        P_[-1] = goal.copy()
        for i in range(len(L) - 1, -1, -1): q = P_[i] - P_[i + 1]; P_[i] = P_[i + 1] + q * L[i] / np.linalg.norm(q)
        P_[0] = r.copy()
        for i in range(len(L)): q = P_[i + 1] - P_[i]; P_[i + 1] = P_[i] + q * L[i] / np.linalg.norm(q)
    return P_
# ---- second version: subtler, and it starts low. The neck is a spring: the base gives first, the head arrives a little late and settles
GIVE = (1.0, .9, 1.0, 1.15, .95, .6, .4)             # how easily each hinge bends, from the chest up
def spring(u, stride, p, f0=1.9, damp=.42, n=128):
    """as head(), but passed through a damped spring, over the four steps of the cycle: no dead stop, no jerk, a slight swing past and back"""
    X = np.array([head(4 * i / n / 2, stride, p) for i in range(n)]); f = np.fft.rfftfreq(n, 4 / n) / f0; Y = np.fft.irfft(np.fft.rfft(X, axis=0) * (1 / (1 - f ** 2 + 2j * damp * f))[:, None], n, axis=0); i = (2 * u % 4) / 4 * n; a = int(i) % n; w = i - int(i); return tuple((1 - w) * Y[a] + w * Y[(a + 1) % n])
def _turn(v, ax, a): c, s = math.cos(a), math.sin(a); return v * c + np.cross(ax, v) * s + ax * (v @ ax) * (1 - c)
def flex(pts, goal, chest=(0, -4, 9), give=GIVE, n=12):
    """bends the neck so that its end gets to the goal, from the chest up. The first hinge is inside the trunk, `chest` away from the root of the neck, so the root itself gives a little. Bones keep their length"""
    P_ = [np.array(pts[0], float) + np.array(chest, float)] + [np.array(p, float) for p in pts]; goal = np.array(goal, float); W = np.repeat(np.array(give[:len(P_) - 1]) ** 2, 2); A = (np.array((1., 0, 0)), np.array((0, 1., 0)))
    for _ in range(n):
        e = goal - P_[-1]
        if np.linalg.norm(e) < .02: break
        J = np.stack([np.cross(ax, P_[-1] - P_[i]) for i in range(len(P_) - 1) for ax in A], 1); q = W * (J.T @ np.linalg.solve((J * W) @ J.T + .5 * np.eye(3), e)); q *= min(1, .25 / max(np.abs(q).max(), 1e-9))
        for i in range(len(P_) - 1):
            for k, ax in enumerate(A):
                for j in range(i + 1, len(P_)): P_[j] = P_[i] + _turn(P_[j] - P_[i], ax, q[2 * i + k])
    return P_[1:]
# ---- the mind: the head is the one that thinks. It keeps its aim in the world while the body walks, and now and then, at a beat that is not the step's, it darts to a new look and holds it
def look(i, marks, dart=4.0):
    """marks: (picture, *values). Each value is held until the next mark, then reached in `dart` pictures with a small swing past"""
    v = np.array(marks[0][1:], float)
    for m in marks[1:]:
        if i < m[0]: break
        s = (i - m[0]) / dart; g = 1.0 if s > 3 else 1 - math.exp(-2.6 * s) * (math.cos(2.4 * s) + .9 * math.sin(2.4 * s)); v = v + (np.array(m[1:], float) - v) * g
    return v
