// What happens in every clip of a boss, tick by tick, straight from the game files: node game.mjs hydra > clips/hydra.json
import { readFileSync, writeFileSync, mkdtempSync } from "fs"; import { tmpdir } from "os"; import { join, dirname } from "path"; import { fileURLToPath } from "url";
const boss = process.argv[2], here = dirname(fileURLToPath(import.meta.url)), t = join(mkdtempSync(join(tmpdir(), "clips-")), "d.mjs");
writeFileSync(t, readFileSync(join(here, `../../QoL_BP/scripts/${boss}_data.js`))); const { BODIES } = await import("file://" + t), out = {};
for (const [b, x] of Object.entries(BODIES)) for (const [a, y] of Object.entries(x.acts ?? {})) out[`${b}:${a}`] = { n: y.n, ev: (y.ev ?? []).map((e) => [e[0], e[1]]), hit: (y.hit ?? []).map((h) => [h[0], h[1]]) };
console.log(JSON.stringify(out));
