// THE VOICES OF THE BOSSES. One mouth for each body: it says one thing at a time, a small cry never talks over a great one, and the same cry never comes twice running.
//   cry(f, kind, { at, pitch, who, over }) -> true when it was said.   kind: a key of CRIES without the throat ("hurt", "blow", "roar"...)
//   chatter(f, kinds, every)               what he says to himself while nothing happens; call it every tick
// The sounds: tools/sound/cries.py. Why they are what they are: .synaptic/knowledge/building/boss-voices.md
import { CRIES } from "./voice_data.js";
import { sound } from "./boss_kit.js";
const RANK = { breath: 0, mutter: 0, words: 0, listen: 0, sniff: 0, laugh: 1, beg: 1, gasp: 1, hurt: 2, blow: 2, heave: 2, inhale: 3, heavy: 3, wail: 3, scream: 4, grab: 5, fuck: 7, guts: 7, worm: 7, look: 7, back: 5, roar: 6, call: 6, death: 9 };
const throat = (f, who) => who ?? "h" + f.ph[0], held = (n) => n * 0.72;          // the last quarter of a cry is the room, not the throat
/** which of them: never the last one, and without touching the dice the fight is played with */
function which(f, id, n) { const M = f.mouth, was = M.last[id]; M.n = (M.n * 5 + 3 + f.clock) % 9973; let k = M.n % n; if (n > 1 && k === was) k = (k + 1) % n; M.last[id] = k; return k; }
export function cry(f, kind, { at, pitch = 1, who, over = false } = {}) {
  const id = `${throat(f, who)}.${kind}`, L = CRIES[id], rank = RANK[kind] ?? 2; if (!L) return false; const M = f.mouth ??= { until: -1, rank: -1, last: {}, n: 1 };
  if (!over && f.clock < M.until && rank <= M.rank && !(rank === M.rank && rank > 1 && f.clock > M.until - M.long * 0.4)) return false;
  const k = which(f, id, L.length), p = pitch * (0.96 + (M.n % 9) * 0.01), long = held(L[k]) / p; M.until = f.clock + long; M.long = long; M.rank = rank; M.kind = kind; M.at = f.clock; M.next = f.clock + long + 40; sound(f, `qol.boss.${id}${k + 1}`, at ?? { x: f.loc.x, y: f.loc.y + 2.5, z: f.loc.z }, p, 1); return true;
}
/** What Humbaba says in words (his order, 2026-12-31: three lines his, two mine). Seldom, or it is worth nothing: seven seconds between any two, half a minute before the same one again */
export const WORDS = { fuck: "FUCK YOU!", guts: "I'LL EAT YOUR GUTS! HAHAHAHA!", worm: "WORM!", look: "LOOK AT ME!", back: "COME BACK HERE!" };
export function speak(f, line) { const M = f.spoken ??= {}; if (f.ph[0] < "3" || f.ph[0] > "4" || f.clock - (M.any ?? -999) < 140 || f.clock - (M[line] ?? -9999) < 600 || !cry(f, line, { over: line !== "back" })) return false; M.any = M[line] = f.clock; return true; }
export function chatter(f, kinds, every = 170, o) { if (f.stage !== "fight" || f.held) return; const M = f.mouth ??= { until: -1, rank: -1, last: {}, n: 1 }; if (M.next === undefined) M.next = f.clock + every; if (f.clock < M.next) return; M.n = (M.n * 7 + 1) % 9973; cry(f, kinds[M.n % kinds.length], o); M.next = f.clock + every * (0.7 + (M.n % 7) * 0.1); }
