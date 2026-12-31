// What is heard in the arena. The music follows the orders the conductor gave during the fight ("mus"), the voices and thuds what the bosses' scripts asked for ("snd"). While it sounds, the sound's clock leads the picture.
import { SCORES, HEARD, STAND, ON } from "./scores.js";
const S = 1 / 20, AHEAD = 5, MUSIC = { ...SCORES.babel.sounds, ...SCORES.humbaba.sounds };
/** the game's own noises may not be put on a page: what stands in for them. [what, stand-in, how loud] */
const LIKE = [[/heavy_smash/, "slam", 1], [/explode|sonic_boom/, "boom", .8], [/thunder/, "thunder", .7], [/ravager\.step|hand_down/, "step", .8], [/bone_block|skeleton/, "bone", .7], [/slime|splat|spit/, "wet", .6], [/woodbreak|dig\.wood|hit\.wood|shield/, "crack", .6], [/swoop|trident\.(throw|return)|flap/, "swoosh", .6], [/chain/, "chain", .5], [/glass|break/, "glass", .5], [/bite|eat/, "bite", .7], [/heartbeat/, "heart", .9], [/dig|gravel|stone|fangs/, "step", .6]];
export const VOICES = Object.keys(HEARD).filter((k) => k.startsWith("qol.boss."));
export function sounds(told) {
  let ctx, out, bus = {}, vol = { music: .8, voice: 1, rest: .55 }, F = [], segs = [], bed, base = 0, c0 = 0, going = false, cur = 0, live = [], played = new Map(), busy = {}, one;
  const raw = {}, buf = {}, shelf = (k) => raw[k] ??= fetch(`snd/${k}.json`).then((r) => { if (!r.ok) throw new Error(k); return r.json(); }).then((o) => { for (const n in o) o[n] = Uint8Array.from(atob(o[n]), (c) => c.charCodeAt(0)).buffer; return o; }).catch((e) => { delete raw[k]; throw e; }), get = (n) => shelf(ON[n]).then((o) => o[n]), open = (n) => buf[n] ??= { p: get(n).then((a) => ctx.decodeAudioData(a.slice(0))).then((b) => { if (buf[n]) buf[n].b = b; return b; }).catch(() => { delete buf[n]; }) };
  const now = () => ctx.currentTime, at = (t) => c0 + (t - base) * S, name = (id) => id.replace("qol.boss.", "");
  function put(n, when, off, { to, gain = 1, pan = 0, rate = 1, loop = false, up = .004 }) {
    const b = buf[n]?.b; if (!b) return; if (loop) off %= b.duration; else if (off >= b.duration - .02) return; const s = ctx.createBufferSource(), g = ctx.createGain(); s.buffer = b; s.loop = loop; s.playbackRate.value = rate; when = Math.max(when, now()); g.gain.setValueAtTime(0, when); g.gain.linearRampToValueAtTime(gain, when + up);
    if (pan) { const p = ctx.createStereoPanner(); p.pan.value = pan; s.connect(g).connect(p).connect(to); } else s.connect(g).connect(to); s.start(when, off); const o = { s, g, gain, end: 0 }; live.push(o); s.onended = () => { const i = live.indexOf(o); if (i >= 0) live.splice(i, 1); }; return o;
  }
  function fade(o, when, secs) { if (!o || o.end) return; o.end = 1; when = Math.max(when, now()); try { o.g.gain.cancelScheduledValues(when); o.g.gain.setValueAtTime(o.gain, when); o.g.gain.linearRampToValueAtTime(0, when + secs); o.s.stop(when + secs + .02); } catch {} }
  function halt() { if (!going) return; going = false; for (const o of [...live]) fade(o, now(), .04); for (const s of segs) s.o = s.done = undefined; }
  function start(T) { going = true; base = T; c0 = now() + .06; cur = Math.ceil(T); for (const s of segs) s.o = s.done = undefined; busy = {}; for (let k = Math.max(0, cur - 90); k < cur; k++) for (const e of F[k] ?? []) if (e[0] === "snd" && HEARD[e[1]]) say(e, k, (T - k) * S); }
  let ear = { d: () => 10, pan: () => 0 };
  function say(e, k, late = 0) {
    const [, id, x, y, z, pitch, v] = e, h = HEARD[id]; let n, gain, far, to, rate = pitch;
    if (h) { n = h.f[h.f.length > 1 ? (k * 7 + 3) % h.f.length : 0]; const d = ear.d(x, y, z); gain = h.v * Math.max(0, Math.min(1, 1 - (d - h.a) / (h.z - h.a))); to = id.startsWith("qol.boss.") ? bus.voice : bus.rest; if (!late && id.startsWith("qol.boss.")) told("voice", name(id), (at(k) - now()) * 1000); }
    else { if (late) return; const m = LIKE.find(([q]) => q.test(id)); if (!m || (busy[m[1]] ?? -9) > k - 2) return; busy[m[1]] = k; n = `s_${m[1]}${1 + (k * 5 + 1) % STAND[m[1]]}`; far = 16 * Math.max(1, v); gain = m[2] * Math.min(1, v) * Math.max(0, 1 - Math.max(0, ear.d(x, y, z) - 2) / far); to = bus.rest; rate = Math.max(.75, Math.min(1.35, Math.sqrt(pitch))); }
    if (gain < .02) return; const go = () => { if (going && F[k]?.includes(e)) { const l = Math.max(late, now() - at(k)); if (l < 9) put(n, at(k), Math.max(0, l) * rate, { to, gain, pan: ear.pan(x, z), rate, up: late ? .05 : .004 }); } }; buf[n]?.b ? go() : open(n).p.then(go);
  }
  return {
    get on() { return !!ctx && ctx.state === "running"; }, get going() { return going; }, vol,
    /** must come from a finger on the screen */
    wake() { if (!ctx) { ctx = new (window.AudioContext || window.webkitAudioContext)(); out = ctx.createDynamicsCompressor(); out.threshold.value = -9; out.knee.value = 8; out.ratio.value = 6; out.attack.value = .004; out.release.value = .18; out.connect(ctx.destination); for (const k in vol) { bus[k] = ctx.createGain(); bus[k].gain.value = vol[k]; bus[k].connect(out); } for (const k in STAND) for (let i = 1; i <= STAND[k]; i++) open(`s_${k}${i}`); } ctx.resume(); },
    sleep() { halt(); ctx?.suspend(); }, level(k, v) { vol[k] = v; if (bus[k]) bus[k].gain.setTargetAtTime(v, now(), .03); },
    clear() { halt(); F = []; segs = []; bed = undefined; one?.stop(); },
    /** frame k of the fight has been worked out */
    feed(k, E) { F[k] = E.filter((e) => e[0] === "snd"); for (const e of E) if (e[0] === "mus") { const o = e[1]; if ("bed" in o && bed) { bed.b = k; bed = undefined; } if (o.bed) segs.push(bed = { n: o.bed, a: k, b: Infinity, loop: true }); const s = o.scene ?? o.over; if (s) segs.push({ n: s, a: k, b: k + MUSIC[s].ticks + (MUSIC[s].rings ?? 40), over: !!o.over }); if (o.cut) { const q = segs.findLast((v) => v.n === o.cut); if (q) { q.b = k; q.cut = true; } } } },
    /** where the picture is now, or undefined while nothing sounds */
    clock() { return going ? base + Math.max(0, now() - c0) / S : undefined; }, halt,
    pump(T, ears) {
      if (!ctx || ctx.state !== "running") return; ear = ears; if (!going) start(T); const to = T + AHEAD;
      for (const s of segs) { if (s.a < T + 300 && s.b > T - 10 && MUSIC[s.n]) open("m_" + s.n); if (s.done) continue; if (s.a <= to && s.b > T) { if (!s.o && buf["m_" + s.n]?.b) { const late = Math.max(0, now() - at(s.a)); s.o = put("m_" + s.n, at(s.a), late, { to: bus.music, loop: s.loop, up: late > .1 ? .15 : s.loop ? .03 : .004 }); if (!s.o) s.done = 1; } } if (s.o && s.b <= to) { fade(s.o, at(s.b), s.loop ? .3 : s.cut ? .08 : .3); s.done = 1; } }
      const near = new Set(segs.filter((s) => s.a < T + 320 && s.b > T - 200).map((s) => "m_" + s.n)); for (const n in buf) if (n.startsWith("m_") && buf[n].b && !near.has(n)) delete buf[n];          // a loop unpacked is 15 MB: only what is near is kept
      for (; cur <= to && cur < F.length; cur++) for (const e of F[cur]) say(e, cur); const m = segs.findLast((s) => !s.over && s.a <= T && s.b > T); if (m?.n !== played.get("m")) { played.set("m", m?.n); told("music", m?.n ?? ""); }
    },
    /** one cry, alone */
    async solo(id) { this.wake(); one?.stop(); const h = HEARD[id], b = await open(h.f[0]).p, s = ctx.createBufferSource(); s.buffer = b; s.connect(bus.voice); s.start(); one = { stop() { try { s.stop(); } catch {} one = undefined; } }; return b.duration; },
    state: () => ({ going, live: live.length, segs: segs.map((s) => [s.n, s.a, s.b, !!s.o]), bufs: Object.keys(buf).length, ctx: ctx?.state }),
  };
}
