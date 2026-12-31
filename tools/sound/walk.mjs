// One walk up the tower for listening to in one go: [seconds, floor, enemies near him, what happens]. The conductor does the rest.
import { readFileSync } from "fs"; import { tower } from "./conductor.js"; const score = JSON.parse(readFileSync(new URL("./out/babel/score.json", import.meta.url)));
const WAY = [[0, 1, 0, "Into the pit"], [18, 2, 2, "The first two"], [36, 3, 5, "A room full"], [66, 4, 10, "A horde"], [100, 5, 3, "Mopping up"], [112, 5, 0, "Quiet"],
  [128, 13, 0, "Into the mazes"], [142, 14, 2, "Footsteps"], [158, 16, 6, "Ambush"], [194, 19, 11, "They keep coming"], [232, 20, 0, "Quiet"],
  [250, 28, 0, "Above the clouds"], [268, 29, 2, "Something up here"], [290, 31, 5, "The guard"], [324, 33, 12, "All of them"], [366, 35, 0, "The last stair"], [386, 35, 0, ""]];
const c = tower(score), orders = [], N = WAY.at(-1)[0] * 20; let i = 0; for (let t = 0; t < N; t++) { while (WAY[i + 1] && WAY[i + 1][0] * 20 <= t) i++; for (const o of c.step(t, WAY[i][2], WAY[i][1])) orders.push([t, o]); }
console.log(JSON.stringify({ ticks: N, orders, way: WAY.slice(0, -1).map(([s, floor, foes, name]) => ({ t: s * 20, floor, foes, name })) }));
