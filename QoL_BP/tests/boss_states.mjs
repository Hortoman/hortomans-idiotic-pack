// Crippled states of a boss, each fought for itself:  BOSS=humbaba sh tests/run_tests.sh boss_states.mjs [SECS=60]. Per state: struck a minute by each kind of player, open %, moves used. A look, not a test.
import { lab } from "./boss_lab.mjs"; import { ARENA_Y } from "./scripts/babel_rooms.js";
const E = process.env, H = await import(`./scripts/${E.BOSS ?? "humbaba"}.js`), Y = ARENA_Y + 1, L = lab(H.kit, { y: Y, ring: 23 }), secs = +(E.SECS ?? 60), bots = ["greedy", "circler", "learner", "backer", "archer", "behind"];
for (const k of (E.ONLY ?? ["1", "2", "3", "4", ...H.STATES].join()).split(",")) {
  const used = {}, out = [];
  for (const b of bots) { L.clear(); L.players = [L.mk("p", 0, 10)]; const g = H.fightHere(L.players[0], k); let open = 0, n = 0, was, h0 = 0; for (let i = 0; i < 600 && g.stage !== "fight"; i++) L.go(g); h0 = L.players[0].hits; const lost0 = H.kit.S.on.lose; H.kit.S.on.lose = undefined; for (let i = 0; i < secs * 20; i++) { g.e.hp = 700; g.parts = {}; L.go(g, L.BOTS[b]); n++; if (g.mode === "think" || g.act === "pant") open++; if (g.move && g.mode === "act" && (g.move !== was || g.t <= 1)) { if (g.t <= 1) used[g.move] = (used[g.move] ?? 0) + 1; } was = g.move; } H.kit.S.on.lose = lost0; out.push(`${((L.players[0].hits - h0) / secs * 60).toFixed(0)}/${Math.round(open / n * 100)}`); }
  const never = Object.keys(H.MOVES[k]).filter((m) => !used[m]); console.log(k.padEnd(6), out.map((x) => x.padEnd(7)).join(""), never.length ? "never: " + never.join(" ") : "", Object.entries(used).sort((a, b) => b[1] - a[1]).slice(0, 6).map(([m, n]) => m + n).join(" "));
}
process.exit(0);
