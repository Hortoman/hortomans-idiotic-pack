// WHAT IT COSTS: health lost per minute by a player of each kind in full enchanted armour (which lets 7 % through) and without any, and how many of his blows a shield took. Nobody heals here.   BOSS=humbaba SECS=120 ONLY=1 BOTS=human
import { lab } from "./boss_lab.mjs"; import { ARENA_Y } from "./scripts/babel_rooms.js";
const E = process.env, H = await import(`./scripts/${E.BOSS ?? "humbaba"}.js`), Y = ARENA_Y + 1, L = lab(H.kit, { y: Y, ring: 23 }), K = H.kit, B = K.S.bodies, secs = +(E.SECS ?? 120), bots = (E.BOTS ?? "human,runner,learner,hugger,turtle").split(",");
console.log("lost per minute, enchanted / bare      " + bots.join("  "));
for (const k of (E.ONLY ?? "1,2,3,4").split(",")) { const row = [];
  for (const b of bots) { const out = [];
    for (const armor of [0.07, 1]) { L.clear(); const p = L.mk("p", 0, 9); L.players = [p]; p.armor = armor; const g = H.fightHere(p, k), lose = K.S.on.lose; for (let i = 0; i < 600 && g.stage !== "fight"; i++) L.go(g); K.S.on.lose = undefined; p.hits = p.taken = p.pierced = 0; let lost = 0;
      for (let i = 0; i < secs * 20; i++) { g.e.hp = B[g.ph].health * 0.8; g.parts = {}; p.hp = 20; p.mortal = true; L.go(g, L.BOTS[b]); lost += Math.min(20, Math.max(0, 20 - p.hp)); if (g.held?.doomed) { lost += 20; K.freeHeld(g); p.hp = 20; } }
      out.push((lost / secs * 60).toFixed(0)); K.S.on.lose = lose; }
    row.push(out.join("/")); }
  console.log(k.padEnd(39) + row.join("   ")); }
process.exit(0);
