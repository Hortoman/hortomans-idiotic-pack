// THE EXAM: one body of a boss against one kind of player for SECS seconds, neither can die. Same exam for an old and a new fight.   BOSS=humbaba SECS=60 ONLY=1,4 BOTS=human,runner sh tests/run_tests.sh boss_exam.mjs
// struck/min: how often he hits; share: of the blows he struck, how many landed; idle: longest time (s) in which nothing threatened the player; free: share of the player's own blows that cost him nothing; warn: ticks from the start of a move to its first blow (median)
import { lab } from "./boss_lab.mjs"; import { ARENA_Y } from "./scripts/babel_rooms.js";
const E = process.env, H = await import(`./scripts/${E.BOSS ?? "humbaba"}.js`), Y = ARENA_Y + 1, L = lab(H.kit, { y: Y, ring: 23 }), secs = +(E.SECS ?? 60), K = H.kit, B = K.S.bodies, bodies = (E.ONLY ?? "1,2,3,4").split(","), bots = (E.BOTS ?? "human,runner,jumper,learner,hugger,pillar,turret,sniper,turtle").split(",");
const med = (a) => [...a].sort((x, y) => x - y)[a.length >> 1] ?? 0, tot = {};
console.log("body   " + bots.map((b) => b.padEnd(17)).join("")); console.log("       " + bots.map(() => "/min share idle ".padEnd(17)).join(""));
for (const k of bodies) { const row = [];
  for (const b of bots) { let hits = 0, blows = 0, idle = 0, warn = [], dmg = 0, blocked = 0;
    for (let round = 0; round < 3; round++) { L.clear(); const p = L.mk("p", 0, 9); L.players = [p]; const g = H.fightHere(p, k), lose = K.S.on.lose; for (let i = 0; i < 600 && g.stage !== "fight"; i++) L.go(g); K.S.on.lose = undefined; p.hits = p.taken = 0; let dry = 0, was, w0, seen = new Set();
      for (let i = 0; i < secs * 20 / 3; i++) { if (g.e?.isValid) g.e.hp = B[g.ph].health * 0.8; g.parts = {}; p.hp = 20; const h0 = p.hits + (p.blocked ?? 0) + (p.struck ?? 0); L.go(g, L.BOTS[b]); const a = B[g.ph].acts[g.act], m = K.S.moves[g.ph]?.[g.act], S = m?.danger ? [m.danger] : m?.strikes?.length ? m.strikes : a?.hit ?? [];
        if (g.act !== was || g.t <= 1) { was = g.act; seen = new Set(); if (g.mode === "act" && S.length) warn.push(S[0][0]); } const live = g.mode === "act" && S.findIndex(([x, y]) => g.t > x && g.t <= y + 1); if (g.held) dry = 0; if (live !== false && live >= 0) { if (!seen.has(live)) { seen.add(live); blows++; } dry = 0; } else idle = Math.max(idle, ++dry); if (p.hits + (p.blocked ?? 0) + (p.struck ?? 0) > h0) dry = 0; }
      hits += p.hits; dmg += p.taken; blocked += p.blocked ?? 0; K.S.on.lose = lose; }
    row.push(`${(hits / secs * 60).toFixed(0).padStart(3)} ${String(Math.round(100 * Math.min(1, hits / Math.max(1, blows)))).padStart(4)}% ${(idle / 20).toFixed(1).padStart(5)}${blocked ? " b" + blocked : ""}`.padEnd(17)); (tot[k] ??= []).push(...warn); }
  console.log(k.padEnd(7) + row.join("") + ` warn ${med(tot[k])}`); }
process.exit(0);
