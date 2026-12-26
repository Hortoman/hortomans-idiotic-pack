// 2.28.0 (script API 2.x): while the pack is loading the game refuses almost everything on `world`. Load it that way and see that nothing tries.
globalThis.__early = true;
const warns = []; const w = console.warn; console.warn = (...a) => warns.push(a.join(" "));
await import("./scripts/main.js");
globalThis.__early = false; console.warn = w;
const hits = globalThis.__earlyHits || [];
console.log((hits.length ? "FAIL " : "ok   ") + "nothing touches the world while loading " + [...new Set(hits)].join(", "));
console.log((warns.length ? "FAIL " : "ok   ") + "every module starts " + warns.join(" | "));
