// THE REPORT CARD of a boss: stations 5 to 8 of the pipeline in one command.   BOSS=humbaba FIGHTS=6 sh tests/run_tests.sh boss_card.mjs
// The boss gives labStart(dim, middle): one fight, from the moment he is there. learner and backer are safe because they play well; greedy (against his belly), behind and archer because of a place: only those are judged by it.
// Not a test: it judges against the marks of boss-pipeline.md and says where to look. For every body and every kind of player: how often he is struck, the longest time in safety, how much is open, which moves never come.
import { lab } from "./boss_lab.mjs"; import { ARENA_Y } from "./scripts/babel_rooms.js";
const E = process.env, H = await import(`./scripts/${E.BOSS ?? "humbaba"}.js`), Y = ARENA_Y + 1, L = lab(H.kit, { y: Y, ring: 23 }), N = +(E.FIGHTS ?? 6), S = H.kit.S;
const T = {}, used = {}, bots = (E.BOTS ?? "greedy,circler,learner,backer,archer,behind").split(",");
for (const bot of bots) for (let i = 0; i < N; i++) {
  const from = {}; let ph, safe = 0; const r = L.whole(() => { return H.labStart(L.dim, { x: 0, y: Y, z: 0 }); }, bot);
  for (const q of r.rows) { if (!q || q.stage !== "fight") { ph = undefined; continue; } if (q.ph !== ph) { ph = q.ph; safe = 0; } const t = (T[ph] ??= {})[bot] ??= { n: 0, hits: 0, safe: 0, open: 0 }; t.n++; safe = q.hit ? 0 : safe + 1; t.safe = Math.max(t.safe, safe); if (q.hit) t.hits++; if (q.mode === "think" || q.act === "pant" || q.act === "stagger") t.open++; }
  for (const [k, n] of Object.entries(r.used)) used[k] = (used[k] ?? 0) + n;
}
const sad = []; console.log(`${E.BOSS ?? "humbaba"}, ${N} fights with each player. struck a minute / longest time in safety, seconds / open %`);
console.log("body".padEnd(6) + bots.map((b) => b.padEnd(18)).join(""));
for (const [ph, row] of Object.entries(T)) { console.log(ph.padEnd(6) + bots.map((b) => { const t = row[b]; if (!t) return "-".padEnd(18); const m = t.hits / t.n * 1200, s = t.safe / 20, o = t.open / t.n * 100; if (m < 2) sad.push(`body ${ph}: ${b} is struck only ${m.toFixed(1)} times a minute: a place or a habit that is safe`); if (m > 16) sad.push(`body ${ph}: ${b} is struck ${m.toFixed(1)} times a minute`); if (s > (b === "archer" ? 90 : 45) && ["greedy", "behind", "archer"].includes(b)) sad.push(`body ${ph}: ${b} once stood ${s.toFixed(0)} s in safety`); if (o < 24) sad.push(`body ${ph}: open only ${o.toFixed(0)} % for ${b}`); return `${m.toFixed(1)} / ${s.toFixed(0)} / ${o.toFixed(0)}`.padEnd(18); }).join("")); }
for (const [ph, m] of Object.entries(S.moves)) { const all = Object.keys(m).reduce((n, k) => n + (used[ph + k] ?? 0), 0), never = Object.keys(m).filter((k) => !used[ph + k]), much = Object.keys(m).filter((k) => (used[ph + k] ?? 0) > all * 0.22); if (never.length) sad.push(`body ${ph}: never seen: ${never.join(", ")}`); if (much.length) sad.push(`body ${ph}: more than a fifth of everything: ${much.join(", ")}`); }
const F = L.fairness(); for (const q of F) { if (q.still < 0.5) sad.push(`${q.ph}${q.name}: who stands still is often missed (${Math.round(q.still * 100)} %)`); if (q.ways < 2) sad.push(`${q.ph}${q.name}: only ${q.ways} of 12 ways out`); }
console.log(sad.length ? "LOOK AT\n  " + sad.join("\n  ") : "Nothing stands out."); process.exit(0);
