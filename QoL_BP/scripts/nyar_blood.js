// THE BLOOD ACCOUNT of Nyarlathotep: who pays, who is healed, who grows. Pure rules, no game calls, so it can be played a thousand times a second (nyar_blood_test.mjs).
// His rules (2026-12-31): a worm costs him S when it comes out · leaps up to three times, fatter with each bite · then crawls home, the fatter the slower · home: +1.5 S · killed: another .5 S off
//                         phase 4 (18:35): every fed worm goes to the skull worm; fed enough it becomes ANOTHER TOWER, which stays, and a new skull worm comes. Left alone the towers go on coming without end. A grown tower that is beaten falls, and its skull crawls out helpless
// Mine: one bite is enough · an empty worm brings nothing · he sends none when nearly dead · numbers in PLAN
//   const A = account({ rnd, on })          on(what, worm | null, much): "out" "bite" "miss" "full" "home" "empty" "dead" "meal" "bloom" "grown" "fold" "small" "gone"
//   auto: false: he does not send by himself, A.due says how many are wanted (a move of his lets them out, one send() each)
//   A.phase(n) · A.send(kind?) -> worm | null · A.leapt(worm, hit) · A.arrived(worm) · A.killed(worm) · A.hurt(who, much) · A.tick(dt seconds)
//   A.hp the first tower or the only body, 0..100 · A.giants [{ hp, max }] the grown towers · A.skull { state: "none" | "small" | "bloom" | "dead", hp, meals } the one small skull worm there may be · A.goal(worm) -> "him" | "skull" | a giant | null · A.pace(worm) blocks a second · who in hurt(): "him" | "skull" | a giant
//   also told: "felled" the first tower · "fold" a giant (much: which) · "husk" a fallen giant whose skull stays dead · "glut" no more room: the meal went to all towers
export const SPECIES = { earthworm: [1, 2, 3, 4], palelong: [1, 2, 3, 4], vein: [2, 3, 4], entrail: [2, 3, 4], rot: [3, 4], turd: [3, 4], arm: [4] };
export const PLAN = { 1: { cost: 1.6, size: [1, 2], every: 22, most: 3 }, 2: { cost: 1.2, size: [2, 3], every: 20, most: 5 }, 3: { cost: 0.9, size: [3, 4], every: 17, most: 8 }, 4: { cost: 0.7, size: [4, 6], every: 16, most: 10 } };
// towers: how many may STAND at once. Not a rule of the fight but of the telephone it is played on (each is some 2500 faces); how many may come one after the other has no end
export const RULE = { back: 1.5, death: 0.5, leaps: 3, enough: 1, stop: 12, hungry: 3.2, full: [2.6, 2.1, 1.7, 1.3], meals: 3, bloom: 4.3, fold: 3.3, small: 34, meal: 3, body: 45, helpless: 3, late: 12, next: 9, again: 25, towers: 6, more: 0.5 };
export function account({ rnd = Math.random, on = () => {}, auto = true } = {}) {
  const him = { hp: 100, max: 100, him: true }, A = { ph: 1, him, giants: [], falling: [], worms: new Set(), skull: { state: "none", hp: 0, meals: 0, t: 0, soft: 0 }, clock: 0, next: 6, due: 0, over: false, rage: null, grown: 0 }, K = A.skull;
  Object.defineProperty(A, "hp", { get: () => him.hp, set: (v) => { him.hp = v; } });
  const pick = (a) => a[Math.floor(rnd() * a.length)], small = () => K.state === "small" || K.state === "bloom", standing = () => [...(him.hp > 0 ? [him] : []), ...A.giants]; A.standing = standing;
  /** something takes health from a tower: a blow, or a worm of its own */
  function pay(T, n) {
    if (T.hp <= 0) return; T.hp = Math.max(0, T.hp - n); if (T.hp > 0) return;
    if (T.him) { if (A.ph === 4) on("felled", null, 0); } else { A.giants = A.giants.filter((G) => G !== T); T.t = 0; A.falling.push(T); on("fold", null, T); } end();
  }
  function end() {
    if (A.over) return; if (A.ph < 4) { if (him.hp <= 0) { A.over = true; on("gone", null, 0); } return; }
    if (standing().length || A.falling.length || small()) { if (K.state === "dead" && !A.rage) { A.rage = "him"; on("rage", null, 0); } return; }
    if (K.state === "none") return wake();                                                          // the last tower fell while a new skull worm was on its way: it comes now
    A.over = true; A.worms.clear(); on("gone", null, 0);
  }
  const bloom = () => { K.state = "bloom"; K.t = 0; on("bloom", null, 0); };
  const wake = (from) => { Object.assign(K, { state: "small", hp: RULE.small, meals: 0, t: 0, soft: RULE.helpless }); on("small", null, from); };
  A.phase = (n) => { A.ph = n; A.hp = 100; A.over = false; A.next = A.clock + 6; A.due = 0; A.since = A.clock; A.rage = null; A.seen = false; };
  A.goal = (w) => A.ph === 4 && small() ? "skull" : ((T) => !T ? null : T.him ? "him" : T)(standing().sort((a, b) => a.hp / a.max - b.hp / b.max)[0]);     // no small one about: the fed ones go to the tower that needs it most
  A.pace = (w) => w.leaps < RULE.leaps ? RULE.hungry : RULE.full[w.fat];
  A.send = (kind, from) => {
    from ??= him.hp > 0 ? him : A.giants[0]; const p = PLAN[A.ph]; if (A.over || !from || from.hp <= RULE.stop * from.max / 100 || A.worms.size >= p.most) return null;
    const w = { kind: kind ?? pick(Object.keys(SPECIES).filter((k) => SPECIES[k].includes(A.ph))), cost: p.cost, leaps: 0, fat: 0, home: false, from }; A.worms.add(w); on("out", w, -w.cost); pay(from, w.cost); return w;
  };
  A.leapt = (w, hit) => { if (!A.worms.has(w) || w.home) return; w.leaps++; if (hit) w.fat++; on(hit ? "bite" : "miss", w, w.fat); if (w.leaps >= RULE.leaps) { w.home = true; on("full", w, w.fat); } };
  const heal = (T, n) => { const g = Math.min(T.max - T.hp, n); T.hp += g; return g; };
  A.arrived = (w) => {
    if (!A.worms.delete(w)) return; const to = A.goal(w); if (w.fat < RULE.enough || !to) return on("empty", w, 0);
    if (to !== "skull") return on("home", w, heal(to === "him" ? him : to, w.cost * RULE.back));
    K.meals++; K.hp += RULE.meal; on("meal", w, K.meals); if (K.state !== "small" || K.meals < RULE.meals) return;
    if (standing().length < RULE.towers) return bloom(); K.meals = 0; for (const T of standing()) heal(T, w.cost * RULE.back * RULE.meals); on("glut", w, 0);
  };
  A.killed = (w) => { if (!A.worms.delete(w)) return; const n = w.from.hp > 0 ? w.cost * RULE.death : 0; on("dead", w, -n); pay(w.from, n); };
  A.hurt = (who, much) => {
    if (who === "him") return pay(him, much); if (who !== "skull") return pay(who, much); if (!small()) return;
    if (K.state === "bloom" && !A.seen) return;                                                    // the first time nothing stops it
    K.hp -= much * (K.state === "bloom" || K.soft > 0 ? 2 : 1); if (K.hp > 0) return;
    if (!A.seen) { K.hp = 1; return bloom(); }                                                      // his word (2026-12-31, 13:00): beaten small for the first time it grows instead of dying, so that everybody sees it once
    K.state = "dead"; K.hp = 0; K.t = 0; on("dead", null, 0); end();
  };
  A.tick = (dt) => {
    A.clock += dt; K.soft = Math.max(0, K.soft - dt); if (A.over) return []; K.t += dt;
    if (A.ph === 4) {
      if (K.state === "none" ? A.grown ? K.t >= RULE.next : A.clock - A.since >= RULE.late || A.hp <= 90 : K.state === "dead" && K.t >= RULE.again && standing().length) wake();
      if (K.state === "bloom" && K.t >= RULE.bloom) { const G = { hp: 0, max: RULE.body + K.meals * RULE.meal }; G.hp = G.max; A.giants.push(G); A.grown++; A.seen = true; Object.assign(K, { state: "none", meals: 0, hp: 0, t: 0 }); on("grown", null, G); }
      for (const G of [...A.falling]) if ((G.t += dt) >= RULE.fold) { A.falling = A.falling.filter((x) => x !== G); if (small()) { on("husk", null, G); end(); } else wake(G); }
    }
    const out = []; if (A.clock >= A.next) { const T = standing().filter((x) => x.hp > RULE.stop * x.max / 100); if (T.length) { const p = PLAN[A.ph], n = Math.round((p.size[0] + Math.floor(rnd() * (p.size[1] - p.size[0] + 1))) * (1 + RULE.more * (T.length - 1))); if (!auto) A.due = Math.max(0, Math.min(n, p.most - A.worms.size)); else for (let i = 0; i < n; i++) { const w = A.send(undefined, T[i % T.length]); w && out.push(w); } A.next = A.clock + p.every * (0.8 + 0.4 * rnd()); } }
    return out;
  };
  return A;
}
