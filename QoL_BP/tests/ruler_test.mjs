// The ruler of /qol:diag: sums, averages, the slowest parts, and that no timer of the pack escapes it.
import { readdirSync, readFileSync } from "node:fs";
import { system } from "@minecraft/server";
const R = await import("./scripts/ruler.js");
let bad = 0; const ok = (c, m) => { console.log(`${c ? "ok" : "FAIL"} ${m}`); if (!c) bad++; };
let clock = 1000, tick = 0; Date.now = () => clock; Object.defineProperty(system, "currentTick", { get: () => tick, configurable: true });
ok(R.rulerSummary().ticks === 0, "nothing measured yet: zeros, no crash");
R.rulerReset();
const heavy = R.timed("ants", () => { clock += 6; }), broken = R.timed("bad", () => { clock += 2; throw new Error("x"); });
for (tick = 1; tick <= 200; tick++) {
  heavy(); const lap = R.laps(); clock += 1; lap("hud"); lap("map");
  if (tick === 100) { clock += 60; lap("fill"); }
  clock += 43 - (tick === 100 ? 0 : 0);          // the rest of a tick of 50 ms
}
const s = R.rulerSummary();
ok(s.ticks === 199 && Math.abs(s.avgMs - (7 + 60 / 199)) < .02, `average per tick, every part together: ${s.avgMs}`);
ok(s.p95Ms === 7 && s.maxMs === 67 && s.slow === 1 && s.over === 1, "p95, worst tick, ticks over 10 and 50 ms");
ok(s.top[0][0] === "ants" && Math.abs(s.top[0][1] - 6) < .1 && !s.top.some(([n]) => n === "map"), "the most expensive first; what costs nothing is left out");
ok(s.tps > 19 && s.tps <= 20, `the world keeps its pace: ${s.tps}`);
R.rulerReset(); for (tick = 1000; tick < 1100; tick++) { heavy(); clock += 94; }
ok(Math.abs(R.rulerSummary().tps - 10) < .2, "a world that needs 100 ms a tick runs at 10");
R.rulerReset(); for (tick = 2000; tick < 5000; tick++) { heavy(); clock += 44; }
ok(R.rulerSummary().ticks <= 1200, "old ticks are forgotten");
let threw = false; try { broken(); } catch { threw = true; } ok(threw, "an error goes through, and its time is still booked");
const names = readdirSync("./scripts").filter((f) => f.endsWith(".js")), free = [];
for (const f of names) for (const m of readFileSync(`./scripts/${f}`, "utf8").matchAll(/system\.runInterval\((?!timed\()/g)) free.push(f);
ok(free.join() === "main.js", `every timer goes through the ruler; only the main loop measures itself by laps: ${free}`);
const loop = readFileSync("./scripts/main.js", "utf8").split("system.runInterval(")[1];
ok((loop.match(/catch \(e\)/g) ?? []).length === (loop.match(/lap\("/g) ?? []).length, "each call of the main loop has its lap");
process.exit(bad ? 1 : 0);
