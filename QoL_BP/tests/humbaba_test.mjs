// Humbaba: the whole fight against made-up players, many times over (boss_lab.mjs). What it proves: every body, change and end is reached; nobody is hurt by what does not touch him; there are windows to strike. Not what it feels like.
import { lab, ok, finish, warned } from "./boss_lab.mjs";
import * as H from "./scripts/humbaba.js";
import { BODIES } from "./scripts/humbaba_data.js";
import { ARENA_Y } from "./scripts/babel_rooms.js";
import { weights, draw, near } from "./scripts/boss_brain.js";
const Y = ARENA_Y + 1, L = lab(H.kit, { y: Y, ring: 23, post: 9 }), { dim, go, mk, whole, line } = L;
const fresh = (id = "t") => () => { const g = H.start(dim, { x: 0, y: Y, z: 0 }, { id }); g.yaw = 0; H.hang(g); H.wake(g); return g; };
// ---- 1. the brain
{ const t = weights({ a: { at: [0, 5], w: 10 }, b: { at: [8, 12], w: 10 }, c: { at: [0, 5], w: 10, behind: true } }, { d: 3, behind: false }, {}, 0); ok(t.a === 10 && !t.b && !t.c, "distance and side decide what can be drawn"); const n = {}; for (let i = 0; i < 4000; i++) { const k = draw({ x: 3, y: 1 }); n[k] = (n[k] ?? 0) + 1; } ok(n.x / n.y > 2.5 && n.x / n.y < 3.6, "weights are shares"); ok(Math.abs(near([0, 0, 0], [2, 0, 0], [1, 1, -1], [1, 1, 1]).d - 1) < 1e-9, "distance of two limbs"); ok(weights({ a: { at: [0, 5], w: 10 } }, { d: 3 }, { ready: { a: 50 } }, 0).a < 1, "on cooldown: rare, not impossible"); }
// ---- 2. the summit, the offering, the opening
const site = { x: 0, z: 0, st: "done" }; L.props.set("qol:babelSites", JSON.stringify([site])); L.players = [mk("p", 0, 14)]; const P = L.players[0];
H.summitTick(); const f = H.fights.get("0,0"); ok(f?.stage === "hung" && f.e?.typeId === "qol:humbaba_0", "he hangs on his post when somebody comes near");
ok([...dim.blocks.entries()].filter(([, v]) => /log/.test(v)).length === 4 && dim.cmds.filter((c) => /stairs/.test(c)).length === 4, "the post grows to 13 with its own wood, foot of stone stairs");
const fires = [[5, 0], [-5, 0], [0, 5], [0, -5]], gifts = ["qol:dark_pact_b", "qol:kippa", "qol:mecca_block", "qol:communion_c"];
P.bag = [{ typeId: "x", amount: 1 }]; ok(H.offer(P, site, { x: 5, y: Y, z: 0 }, "minecraft:stick") === "no", "a stick is no offering");
gifts.forEach((g, i) => { const [x, z] = fires[i]; P.location = { x: x * 1.3, y: Y, z: z * 1.3 }; P.bag[0] = { typeId: g, amount: 2 }; const r = H.offer(P, site, { x, y: Y, z }, g); if (r !== "given" || P.bag[0].amount !== 1) ok(false, "gift " + g + " " + r); if (i === 0) ok(H.offer(P, site, { x: -5, y: Y, z: 0 }, "qol:dark_pact") === "again", "each gift once"); });
ok(dim.bolts.length === 4 && dim.cmds.filter((c) => /campfire/.test(c)).length === 4, "four gifts, four bolts, four fires"); ok(!P.struck, "who gives is not struck by the lightning that answers"); const t0 = L.tick; dim.bolts = [];
for (let i = 0; i < 60; i++) go(f); ok(f.stage === "eye" && f.e.props["qol:act"] === 1 && f.song === null, "the eye opens, the music stops"); while (f.ph === "0" && L.tick < t0 + 400) go(f); ok(f.ph === "1" && dim.bolts.at(-1)?.tick === L.tick, "bolt and flesh in the same tick"); ok(f.song === H.SONG[1], "first song"); while (f.stage !== "fight" && L.tick < t0 + 800) go(f); ok(f.stage === "fight", "he is off the post and fights");
// ---- 3. all of it, to the end, by each kind of player
const sum = {};
for (const k of ["greedy", "circler", "learner", "backer", "archer", "behind"]) {
  const r = sum[k] = whole(fresh(), k); console.log(line(k, r));
  ok(r.bodies.map((c) => c[0]).join() === "0,1,2,3,4,dying,erased,remains", `${k}: all bodies, in order`); ok(dim.items.map((i) => i.id).sort().join() === "qol:broken_hilt,qol:humbaba_eye", `${k}: hilt and eye lie there`);
  const w = dim.items[0].tick - dim.bolts.at(-1).tick; ok(dim.bolts.length === 5 && w >= 12 && w < 20, `${k}: five bolts, and hilt and eye fall when the last fire is out`); ok(!r.struck, `${k}: no bolt hurts anybody`); ok((r.mill ?? 0) < 12, `${k}: his legs never go while he stands (${r.mill ?? 0} ticks)`); ok(!r.far && !r.post, `${k}: he stays on his ground and goes round his post`); ok((r.same ?? 0) <= 3, `${k}: never the same move more than three times running (${r.same})`);
  ok(r.longest < 20 * 14, `${k}: an opening at least every 14 seconds (${(r.longest / 20).toFixed(1)})`);
}
{ const all = {}; let pant = 0; for (let i = 0; i < 12; i++) for (const k of ["circler", "learner", "backer", "archer", "behind"]) { const u = whole(fresh(), k).used; for (const [q, n] of Object.entries(u)) all[q] = (all[q] ?? 0) + n; } const want = Object.entries(H.MOVES).flatMap(([p, m]) => Object.keys(m).map((k) => p + k)).filter((k) => !all[k]); ok(!want.length, "every move is used by somebody" + (want.length ? ": not " + want : "")); for (const p of "1234") pant += all[p + "pant"] ? 1 : 0; ok(pant === 4, "each body gets out of breath, and shows it"); }
// ---- 4. blows hurt only what they touch, and they are fair
{ let wrong = 0, n = 0; for (const ph of ["1", "2", "3", "4"]) for (const [name, m] of Object.entries(BODIES[ph].acts)) for (const [i, s] of (m.hit ?? []).entries()) { if (name === "drop" || name === "burst") continue; L.clear(); const g = H.start(dim, { x: 0, y: Y, z: 0 }, {}); g.ph = ph; g.e = dim.spawnEntity(BODIES[ph].id, { x: 0, y: Y, z: 0 }); H.setAct(g, name); g.stage = "fight"; const spots = []; for (let x = -12; x <= 12; x++) for (let z = -12; z <= 12; z++) spots.push(mk(`${x}_${z}`, x, z)); L.players = spots; for (let t = s[0]; t <= s[1]; t++) { g.t = t; H.bite(g, s, i); } n++; const hit = spots.filter((p) => p.hits); if (!hit.length || hit.length > 200) { wrong++; console.log("     ", ph, name, i, hit.length); } } ok(!wrong, `each of ${n} blows touches somebody and nobody touches everybody`); }
{ const T = L.fairness(); console.log("     hit when standing / ways out of 12:", T.map((q) => `${q.ph}${q.name} ${Math.round(q.still * 100)}%/${q.ways}`).join(", ")); const lazy = T.filter((q) => q.still < 0.5).map((q) => q.ph + q.name), cruel = T.filter((q) => q.ways < 2).map((q) => q.ph + q.name); ok(!lazy.length, "who stands still is hit" + (lazy.length ? ": not by " + lazy : "")); ok(!cruel.length, "there is always a way out" + (cruel.length ? ": not from " + cruel : "")); }
// ---- 5. dying, leaving
{ const r = []; for (let i = 0; i < 5; i++) r.push(whole(fresh(), "greedy", { mortal: true })); console.log("     greedy with 20 half hearts, good armour and no food dies in body", r.map((q) => q.died ?? "never").join(" ")); }
{ L.clear(); L.players = [mk("p", 0, 10)]; const p = L.players[0], g = fresh("0,0")(); for (let i = 0; i < 2000 && g.stage !== "fight"; i++) go(g); p.hp = 0; for (let i = 0; i < 130; i++) go(g); ok(g.stage === "hung" && g.ph === "0" && H.towerState("0,0").o.length === 4, "you die: he hangs again, the gifts stay"); p.hp = 20; ok(H.offer(p, site, { x: 5, y: Y, z: 0 }, undefined) === "wake", "touch a fire and it starts again"); }
{ L.clear(); L.players = [mk("p", 0, 10)]; const g = H.fightHere(L.players[0], "3"); for (let i = 0; i < 400; i++) go(g, L.BOTS.greedy); ok(g.stage === "fight" && g.ph === "3", "Cheats: any body, anywhere"); ok(H.stopHere(L.players[0]) === 1 && !dim.ents.length, "and away again"); }
// ---- 6. he is carried when the game does not let itself be pushed
{ L.clear(); L.players = [mk("p", 0, 14)]; const g = H.fightHere(L.players[0], "1"); for (let i = 0; i < 700; i++) { H.step(g); g.e.v = { x: 0, y: 0, z: 0 }; } ok(g.carried, "impulses ignored: he is carried instead"); }
finish();
