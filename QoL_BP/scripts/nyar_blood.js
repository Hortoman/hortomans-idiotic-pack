// THE BLOOD ACCOUNT of Nyarlathotep: who pays, who is healed, who grows. Pure rules, no game calls, so it can be played a thousand times a second (nyar_blood_test.mjs).
// His rules (2026-12-31): a worm costs him S when it comes out · leaps up to three times, fatter with each bite · then crawls home, the fatter the slower · home: +1.5 S · killed: another .5 S off
// THE SKULL'S ROUND, phase 4 (22:18 and 22:25, .synaptic/playgrounds/T36-nyarlathotep/skull-cycle.md). There is one skull. It is always in exactly one place:
//   in a tower (cooked some 2.5 s) -> spat out as a worm (step 1) -> each fed worm one step: the second body of tendrils only (2), the third of tendrils only (3), a new tower with the skull in it -> and so on. The towers stay
//   what it bites while it hangs on you after the throw is its first meal · beaten as body 2 or 3 it falls out, a helpless worm, and every living worm and tower comes to help: a worm feeds it, a tower takes it in and spits it out again
//   the first tower that falls leaves his skeleton: a desperate skull jumps into it and is body 3 at once
// Mine: one bite is enough · an empty worm brings nothing (but any worm may feed a helpless skull) · he sends none when nearly dead · the first time it is beaten as a worm it grows instead (his word of 13:00: everybody shall see it once) · numbers in PLAN and RULE
//   const A = account({ rnd, on })          on(what, worm | null, much): "out" "bite" "miss" "full" "home" "empty" "dead" "meal" "gone"
//     of the skull: "spat" (much: out of which) "step" (much: 2, 3) "down" "taken" (by which) "grown" (the new tower) "again" (a new one in a tower) "dead" without a worm · of the towers: "felled" the first · "fold" a grown one begins to fall · "husk" it has fallen, empty · "fallout" it has fallen and the skull lies there · "glut" no more room: the meal went to all of them · "rage"
//   auto: false: he does not send or spit by himself, A.due says how many are wanted (a move of his lets them out, one send() each), and A.spat() is called when the clip has got that far
//   A.phase(n) · A.send(kind?) -> worm | null · A.leapt(worm, hit) · A.arrived(worm) · A.killed(worm) · A.bitten() · A.taken(tower) · A.skinned() · A.hurt(who, much) · A.tick(dt seconds)
//   A.hp the first tower or the only body, 0..100 · A.him it, as an account · A.giants [{ hp, max }] the grown towers · A.skull { state: "none" | "in" | "small" | "dead", in: which tower, step, hp, max, down: lies helpless, skin: has the skeleton } · A.bones the skeleton lies there · A.goal(worm) -> "him" | "skull" | a giant | null · A.pace(worm) blocks a second · A.wild() it would jump into the bones · who in hurt(): "him" | "skull" | a giant
export const SPECIES = { earthworm: [1, 2, 3, 4], palelong: [1, 2, 3, 4], vein: [2, 3, 4], entrail: [2, 3, 4], rot: [3, 4], turd: [3, 4], arm: [4] };
export const PLAN = { 1: { cost: 1.6, size: [1, 2], every: 22, most: 3 }, 2: { cost: 1.2, size: [2, 3], every: 20, most: 5 }, 3: { cost: 0.9, size: [3, 4], every: 17, most: 8 }, 4: { cost: 0.7, size: [4, 6], every: 16, most: 10 } };
// towers: how many may STAND at once. Not a rule of the fight but of the telephone it is played on (each is some 2500 faces); how many may come one after the other has no end
// again: a new skull grows in a tower so long after the old one was killed · grow: between two meals · hp: of the skull at each step, skin: with the skeleton (34 is the 280 of the worm's own health)
export const RULE = { back: 1.5, death: 0.5, leaps: 3, enough: 1, stop: 12, hungry: 3.2, full: [2.6, 2.1, 1.7, 1.3], cook: 2.5, grow: 3.4, hp: [0, 34, 40, 50], skin: 62, body: 54, helpless: 7, fold: 3.3, again: 25, towers: 6, more: 0.5 };
export function account({ rnd = Math.random, on = () => {}, auto = true } = {}) {
  const him = { hp: 100, max: 100, him: true }, A = { ph: 1, him, giants: [], falling: [], worms: new Set(), skull: { state: "none", in: null, step: 0, hp: 0, max: 1, t: 0, soft: 0, down: false, skin: false, fed: 0, falls: 0 }, clock: 0, next: 6, due: 0, over: false, rage: null, grown: 0, meals: 0, bones: false }, K = A.skull;
  Object.defineProperty(A, "hp", { get: () => him.hp, set: (v) => { him.hp = v; } });
  const pick = (a) => a[Math.floor(rnd() * a.length)], out = () => K.state === "small", standing = () => [...(him.hp > 0 ? [him] : []), ...A.giants]; A.standing = standing;
  /** something takes health from a tower: a blow, or a worm of its own */
  function pay(T, n) {
    if (T.hp <= 0) return; T.hp = Math.max(0, T.hp - n); if (T.hp > 0) return; const had = K.state === "in" && K.in === T;
    if (T.him) { if (A.ph === 4) { A.bones = true; on("felled", null, 0); if (had) falls(T); } } else { A.giants = A.giants.filter((G) => G !== T); T.t = 0; A.falling.push(T); on("fold", null, T); } end();
  }
  function end() {
    if (A.over) return; if (A.ph < 4) { if (him.hp <= 0) { A.over = true; on("gone", null, 0); } return; }
    if (standing().length || A.falling.length || K.state !== "dead") { if (K.state === "dead" && !A.rage) { A.rage = "him"; on("rage", null, 0); } return; }
    A.over = true; A.worms.clear(); on("gone", null, 0);
  }
  const small = (more) => Object.assign(K, { state: "small", in: null, step: 1, hp: RULE.hp[1], max: RULE.hp[1], t: 0, soft: 0, down: false, skin: false, fed: 0, ...more });
  /** it lies there and can do nothing. Whatever of him lives comes */
  function falls(T) { small({ soft: RULE.helpless, down: true }); K.falls++; on(T ? "fallout" : "down", null, T); for (const w of A.worms) { w.back = w.home; w.home = w.help = true; } }
  const enough = () => { K.down = false; K.soft = 0; for (const w of A.worms) if (w.help) { w.help = false; w.home = w.back; } };
  function grow(n, skin = false) { enough(); const hp = skin ? RULE.skin : RULE.hp[n]; Object.assign(K, { step: n, skin, hp, max: hp, t: 0 }); A.seen = true; on("step", null, n); }
  function meal() {
    A.meals++; if (K.step < 3) return grow(K.step + 1); enough(); K.t = 0;
    if (standing().length >= RULE.towers) { for (const T of standing()) heal(T, 4); return on("glut", null, 0); }
    const G = { hp: RULE.body, max: RULE.body }; A.giants.push(G); A.grown++; Object.assign(K, { state: "in", in: G, step: 0, skin: false, fed: 0 }); on("grown", null, G);
  }
  A.spat = () => { if (K.state !== "in") return; const T = K.in; small(); on("spat", null, T); };
  A.taken = (T) => { if (!out() || !K.down || T.hp <= 0) return; enough(); Object.assign(K, { state: "in", in: T, step: 0, t: 0 }); on("taken", null, T); };
  A.bitten = () => { if (out() && K.step === 1 && !K.down) meal(); };
  A.wild = () => A.bones && out() && K.step === 1 && !K.down && (K.falls > 0 || K.hp < K.max / 2 || !standing().length);
  A.skinned = () => { if (!A.wild()) return; A.bones = false; grow(3, true); };
  A.phase = (n) => { A.ph = n; A.hp = 100; A.over = false; A.next = A.clock + 6; A.due = 0; A.since = A.clock; A.rage = null; A.seen = false; A.bones = false; if (n === 4) Object.assign(K, { state: "in", in: him, step: 0, t: 0 }); };
  A.goal = (w) => A.ph === 4 && out() ? "skull" : ((T) => !T ? null : T.him ? "him" : T)(standing().sort((a, b) => a.hp / a.max - b.hp / b.max)[0]);     // the skull is in a tower: the fed ones go to the one that needs it most
  A.pace = (w) => w.help ? RULE.hungry * (1 - 0.08 * w.fat) : w.leaps < RULE.leaps ? RULE.hungry : RULE.full[w.fat];
  A.send = (kind, from) => {
    from ??= him.hp > 0 ? him : A.giants[0]; const p = PLAN[A.ph]; if (A.over || !from || from.hp <= RULE.stop * from.max / 100 || A.worms.size >= p.most) return null;
    const w = { kind: kind ?? pick(Object.keys(SPECIES).filter((k) => SPECIES[k].includes(A.ph))), cost: p.cost, leaps: 0, fat: 0, home: false, from }; if (K.down) { w.back = false; w.home = w.help = true; } A.worms.add(w); on("out", w, -w.cost); pay(from, w.cost); return w;
  };
  A.leapt = (w, hit) => { if (!A.worms.has(w) || w.home && !w.help) return; w.leaps++; if (hit) w.fat++; on(hit ? "bite" : "miss", w, w.fat); if (w.leaps >= RULE.leaps) { w.home = w.back = true; on("full", w, w.fat); } };
  const heal = (T, n) => { const g = Math.min(T.max - T.hp, n); T.hp += g; return g; };
  A.arrived = (w) => {
    if (!A.worms.delete(w)) return; const to = A.goal(w); if (!to || w.fat < RULE.enough && !(to === "skull" && K.down)) return on("empty", w, 0);
    if (to !== "skull") return on("home", w, heal(to === "him" ? him : to, w.cost * RULE.back));
    on("meal", w, K.step); if (K.down || K.t >= RULE.grow) meal(); else K.fed = 1;                 // it swallows one after the other
  };
  A.killed = (w) => { if (!A.worms.delete(w)) return; const n = w.from.hp > 0 ? w.cost * RULE.death : 0; on("dead", w, -n); pay(w.from, n); };
  A.hurt = (who, much) => {
    if (who === "him") return pay(him, much); if (who !== "skull") return pay(who, much); if (!out()) return;
    K.hp -= much * (K.soft > 0 ? 1.6 : 1); if (K.hp > 0) return;
    if (K.step > 1) return falls(); if (!A.seen) return grow(2);
    enough(); K.state = "dead"; K.hp = 0; K.t = 0; on("dead", null, 0); end();
  };
  A.tick = (dt) => {
    A.clock += dt; if (A.over) return []; K.soft = Math.max(0, K.soft - dt); K.t += dt;
    if (A.ph === 4) {
      if (K.down && K.soft <= 0) enough(); if (K.fed && out() && K.t >= RULE.grow) { K.fed = 0; meal(); }
      if (K.state === "in" && K.in.hp > 0 && K.t >= RULE.cook + (auto ? 0 : 14)) A.spat();
      if (K.state === "dead" && K.t >= RULE.again && standing().length) { const T = pick(standing()); Object.assign(K, { state: "in", in: T, step: 0, t: 0, falls: 0 }); on("again", null, T); }
      for (const G of [...A.falling]) if ((G.t += dt) >= RULE.fold) { A.falling = A.falling.filter((x) => x !== G); if (K.state === "in" && K.in === G) falls(G); else { on("husk", null, G); end(); } }
    }
    const sent = []; if (A.clock >= A.next) { const T = standing().filter((x) => x.hp > RULE.stop * x.max / 100); if (T.length) { const p = PLAN[A.ph], n = Math.round((p.size[0] + Math.floor(rnd() * (p.size[1] - p.size[0] + 1))) * (1 + RULE.more * (T.length - 1))); if (!auto) A.due = Math.max(0, Math.min(n, p.most - A.worms.size)); else for (let i = 0; i < n; i++) { const w = A.send(undefined, T[i % T.length]); w && sent.push(w); } A.next = A.clock + p.every * (0.8 + 0.4 * rnd()); } }
    return sent;
  };
  return A;
}
