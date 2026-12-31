// THE BLOOD ACCOUNT of Nyarlathotep: who pays, who is healed, who grows. Pure rules, no game calls, so it can be played a thousand times a second (nyar_blood_test.mjs).
// His rules (2026-12-31): a worm costs him S when it comes out · leaps up to three times, fatter with each bite · then crawls home, the fatter the slower · home: +1.5 S · killed: another .5 S off
//                         phase 4: every fed worm goes to the skull worm; fed enough it grows into another mouth giant, and falls again, for ever if nobody looks after it
// Mine: one bite is enough · an empty worm brings nothing · he sends none when nearly dead · numbers in PLAN
//   const A = account({ rnd, on })          on(what, worm | null, much): "out" "bite" "miss" "full" "home" "empty" "dead" "meal" "bloom" "grown" "fold" "small" "gone"
//   auto: false: he does not send by himself, A.due says how many are wanted (a move of his lets them out, one send() each)
//   A.phase(n) · A.send(kind?) -> worm | null · A.leapt(worm, hit) · A.arrived(worm) · A.killed(worm) · A.hurt(who, much) · A.tick(dt seconds)
//   A.hp the tower or the only body, 0..100 · A.skull { state: "none" | "small" | "bloom" | "giant" | "fold" | "dead", hp, meals } · A.goal(worm) -> "him" | "skull" | null · A.pace(worm) blocks a second
export const SPECIES = { earthworm: [1, 2, 3, 4], palelong: [1, 2, 3, 4], vein: [2, 3, 4], entrail: [2, 3, 4], rot: [3, 4], turd: [3, 4], arm: [4] };
export const PLAN = { 1: { cost: 1.6, size: [1, 2], every: 22, most: 3 }, 2: { cost: 1.2, size: [2, 3], every: 18, most: 5 }, 3: { cost: 0.9, size: [2, 4], every: 14, most: 8 }, 4: { cost: 0.7, size: [3, 5], every: 12, most: 10 } };
export const RULE = { back: 1.5, death: 0.5, leaps: 3, enough: 1, stop: 12, hungry: 2.6, full: [1.9, 1.5, 1.15, 0.85], meals: 3, bloom: 4.3, giant: 40, fold: 3.3, small: 34, meal: 3, body: 45, helpless: 3, late: 12 };
export function account({ rnd = Math.random, on = () => {}, auto = true } = {}) {
  const A = { ph: 1, hp: 100, worms: new Set(), skull: { state: "none", hp: 0, meals: 0, t: 0, soft: 0 }, clock: 0, next: 6, due: 0, over: false, rage: null }, K = A.skull;
  const pay = (n) => { A.hp = Math.max(0, A.hp - n); end(); }, pick = (a) => a[Math.floor(rnd() * a.length)];
  const alive = () => K.state !== "none" && K.state !== "dead";
  function end() {                                                                                  // phase 4 ends when both are dead; the one that is left rages, once
    if (A.over || A.hp > 0 && !(A.ph === 4 && K.state === "dead")) return;
    if (A.ph < 4) { A.over = true; return on("gone", null, 0); }
    if (A.hp <= 0 && K.state === "none") wake();
    if (A.hp <= 0 && K.state === "dead") { A.over = true; for (const w of A.worms) A.worms.delete(w); return on("gone", null, 0); }
    const left = A.hp <= 0 ? "skull" : "him"; if (!A.rage) { A.rage = left; on("rage", null, 0); if (left === "skull" && K.state === "small") bloom(); }     // the rage of the skull worm is that it grows, fed or not: so everybody sees it once
  }
  const bloom = () => { K.state = "bloom"; K.t = 0; on("bloom", null, 0); };
  const wake = () => { Object.assign(K, { state: "small", hp: RULE.small, meals: 0, t: 0, soft: RULE.helpless }); on("small", null, 0); };
  A.phase = (n) => { A.ph = n; A.hp = 100; A.over = false; A.next = A.clock + 6; A.due = 0; A.since = A.clock; A.rage = null; A.seen = false; };
  A.goal = (w) => A.ph === 4 && ["small", "bloom"].includes(K.state) ? "skull" : A.hp > 0 ? "him" : null;     // while the skull is a giant the fed ones go to the tower again
  A.pace = (w) => w.leaps < RULE.leaps ? RULE.hungry : RULE.full[w.fat];
  A.send = (kind) => {
    const p = PLAN[A.ph]; if (A.over || A.hp <= RULE.stop || A.worms.size >= p.most) return null;
    const w = { kind: kind ?? pick(Object.keys(SPECIES).filter((k) => SPECIES[k].includes(A.ph))), cost: p.cost, leaps: 0, fat: 0, home: false }; A.worms.add(w); on("out", w, -w.cost); pay(w.cost); return w;
  };
  A.leapt = (w, hit) => { if (!A.worms.has(w) || w.home) return; w.leaps++; if (hit) w.fat++; on(hit ? "bite" : "miss", w, w.fat); if (w.leaps >= RULE.leaps) { w.home = true; on("full", w, w.fat); } };
  A.arrived = (w) => {
    if (!A.worms.delete(w)) return; const to = A.goal(w); if (w.fat < RULE.enough || !to) return on("empty", w, 0);
    if (to === "him") { const g = Math.min(100 - A.hp, w.cost * RULE.back); A.hp += g; return on("home", w, g); }
    K.meals++; K.hp += RULE.meal; on("meal", w, K.meals); if (K.state === "small" && K.meals >= RULE.meals) bloom();
  };
  A.killed = (w) => { if (!A.worms.delete(w)) return; if (A.hp > 0) { on("dead", w, -w.cost * RULE.death); pay(w.cost * RULE.death); } else on("dead", w, 0); };
  A.hurt = (who, much) => {
    if (who === "him") { if (A.hp > 0) pay(much); return; } if (!alive()) return;
    if (K.state === "bloom" && !A.seen) return;                                                    // the first time nothing stops it
    K.hp -= much * (K.state === "bloom" || K.soft > 0 ? 2 : 1); if (K.hp > 0) return;
    if (K.state === "giant") { K.state = "fold"; K.t = 0; return on("fold", null, 0); }             // beaten as a giant it is only small again
    if (K.state === "fold") return;
    if (K.state === "small" && !A.seen) { K.hp = 1; return bloom(); }                                // his word (2026-12-31, 13:00): beaten small for the first time it grows instead of dying, so that everybody sees the giant once
    K.state = "dead"; K.hp = 0; on("dead", null, 0); end();
  };
  A.tick = (dt) => {
    A.clock += dt; K.soft = Math.max(0, K.soft - dt); if (A.over) return [];
    if (A.ph === 4 && K.state === "none" && (A.clock - A.since >= RULE.late || A.hp <= 90)) wake();
    if (alive()) { K.t += dt;
      if (K.state === "bloom" && K.t >= RULE.bloom) { K.state = "giant"; A.seen = true; K.hp = RULE.body + K.meals * RULE.meal; K.meals = 0; K.t = 0; on("grown", null, K.hp); }
      else if (K.state === "giant" && K.t >= RULE.giant) { K.state = "fold"; K.t = 0; on("fold", null, 0); }
      else if (K.state === "fold" && K.t >= RULE.fold) wake(); }
    const out = []; if (A.clock >= A.next && A.hp > RULE.stop) { const p = PLAN[A.ph], n = p.size[0] + Math.floor(rnd() * (p.size[1] - p.size[0] + 1)); if (!auto) A.due = Math.min(n, p.most - A.worms.size); else for (let i = 0; i < n; i++) { const w = A.send(); w && out.push(w); } A.next = A.clock + p.every * (0.8 + 0.4 * rnd()); }
    return out;
  };
  return A;
}
