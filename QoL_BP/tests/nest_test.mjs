import { World, mkPlayer } from "./world_mock.mjs";
const A = await import("./scripts/anthill.js");
let bad = 0; const ok = (c, m) => { if (!c) { bad++; console.log("FAIL", m); } };
const NB = [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]];
for (const [ex, ez, seed] of [[0, 0, 1], [37, -21, 2], [-120, 85, 3], [5, 5, 4]]) {
  const plan = A.planNest(ex, 64, ez, -64, A.seedAt(ex, ez) + seed);
  ok(!!plan, "plan exists");
  const sp = plan.spiral, key = (x, y, z) => `${x},${y},${z}`, air = plan.air;
  console.log(`nest @${ex},${ez}: depth ${sp.steps} cells ${sp.cells} air ${air.size} floor ${plan.floor.size} rooms ${plan.rooms.map((r) => r.type[0] + r.y).join(" ")} box ${plan.box.join(",")}`);
  ok(plan.queenY === 0, "queen floor at y 0"); ok(plan.box[4] <= 66, "only the mouth of the stair is above the ground: top y " + plan.box[4]);
  for (let j = 2; j <= A.STAIR; j++) ok(plan.air.has(`${ex},${58 + j - 1},${ez - j}`) && plan.floor.has(`${ex},${58 + j - 2},${ez - j}`), "stair step " + j);
  // 1. the centre line: every cell and every point between consecutive cells lies in air; steps are at most 1 block (diagonal-free except ring corners)
  const path = A.nestPath(sp); ok(path.length === sp.cells + 1, "path length");
  let maxStep = 0, outside = 0;
  for (let i = 0; i < path.length; i++) {
    const [x, y, z] = path[i]; for (const dy of [0, 1, 2]) if (!air.has(key(x, y + dy, z))) outside++;
    if (i) { const [px, py, pz] = path[i - 1]; maxStep = Math.max(maxStep, Math.abs(x - px) + Math.abs(z - pz), Math.abs(y - py)); for (let t = 1; t <= 4; t++) { const f = t / 5, mx = Math.floor(px + (x - px) * f + 0.5), mz = Math.floor(pz + (z - pz) * f + 0.5), my = Math.floor(py + (y - py) * f); if (!air.has(key(mx, my + 1, mz)) || !air.has(key(mx, my + 2, mz))) outside++; } }
  }
  ok(outside === 0, "centre line sits in air with 3 free blocks above the floor: " + outside + " misses"); ok(maxStep <= 2, "no jumps along the path: " + maxStep);
  ok(path[0][1] === 61 && path[path.length - 1][1] === 0, "path runs from y 61 to y 0: " + path[0][1] + " -> " + path[path.length - 1][1]);
  // 2. the corridor is 3 wide and 4 tall: at a mid path cell the 3x3 column footprint is air for 4 blocks
  const mid = path[Math.floor(path.length / 2)]; let w3 = 0; for (let ox = -1; ox <= 1; ox++) for (let oz = -1; oz <= 1; oz++) for (let dy = 0; dy < 4; dy++) if (air.has(key(mid[0] + ox, mid[1] + dy, mid[2] + oz))) w3++;
  ok(w3 === 36, "corridor is 3 x 3 x 4 around a mid cell: " + w3);
  // 3. connectivity + room reachability by flood fill over air
  const seen = new Set([key(...path[0])]); const q = [path[0]];
  while (q.length) { const [x, y, z] = q.pop(); for (const [dx, dy, dz] of NB) { const nk = key(x + dx, y + dy, z + dz); if (air.has(nk) && !seen.has(nk)) { seen.add(nk); q.push([x + dx, y + dy, z + dz]); } } }
  ok(seen.size === air.size, `one connected cave: ${seen.size} of ${air.size}`);
  for (const r of plan.rooms) ok(seen.has(key(r.x, r.y, r.z)), r.type + " room centre reachable");
  ok(plan.rooms.filter((r) => r.type === "larva").length >= 3 && plan.rooms.at(-1).type === "queen", "3+ larva rooms and the queen last");
  const lv = plan.rooms.filter((r) => r.type === "larva").map((r) => r.y).sort((a, b) => b - a); for (let i = 1; i < lv.length; i++) ok(lv[i - 1] - lv[i] >= 9, "larva rooms >= 9 levels apart");
  // 4. rooms are big enough: larva >= 13 x 9, queen >= 21 x 15 at the widest, 8 tall at the middle
  const q0 = plan.rooms.at(-1); let qw = 0, qh = 0; for (let x = q0.x - 14; x <= q0.x + 14; x++) { let h = 0; while (air.has(key(x, q0.y + h, q0.z))) h++; if (h) qw++; qh = Math.max(qh, h); }
  ok(qw >= 21 && qh >= 8, `queen chamber ${qw} wide on one axis, ${qh} tall`);
}
// 5. the dig: everything walled in dirt, nothing above the surface touched, how many writes
{
  const w = new World(); globalThis.__dim = w; const p = mkPlayer("p", w, 0, 0); globalThis.__shown = [];
  A.buildMound(w, 0, 64, 0); A.digNest(w, { x: 0, y: 64, z: 0 });
  const rec = A.recordAt("minecraft:overworld", 0, 64, 0); ok(!!rec, "nest recorded"); console.log("dig writes:", w.writes);
  const sp = rec.spiral; ok(sp.R === 4 && sp.cells > 150 && Array.isArray(rec.rooms) && rec.rooms.every((r) => r.k >= 0), "record holds the spiral parameters and room attachments");
  const path = A.nestPath(sp); const re = JSON.stringify(rec).length; console.log("record size", re, "bytes; 12 records =", re * 12);
  ok(re * 12 < 30000, "the 12-record property stays under 30 KB");
  let surf = 0; for (const [k, v] of w.m) { const [x, y, z] = k.split(",").map(Number); if (y >= 64 && v !== "minecraft:air" && !/dirt|packed_mud|moss_carpet|larval_cell/.test(v)) surf++; } ok(surf === 0, "only earth above ground: " + surf);
  ok(w.typeAt(0, 64, -A.STAIR) === "minecraft:air", "the mouth is open");
  for (const [cx, cz] of A.CRATERS) ok(w.typeAt(cx, 63, cz) === "minecraft:air" && w.typeAt(cx + 2, 64, cz) !== "minecraft:air", "a crater with a rim at " + cx + "," + cz);
  const WALL = /^minecraft:(dirt|coarse_dirt|rooted_dirt)$/; let badWall = 0;
  const air = new Set(); for (const [k, v] of w.m) if (v === "minecraft:air") air.add(k);
  for (const k of air) { const [x, y, z] = k.split(",").map(Number); for (const [dx, dy, dz] of NB) { const nk = `${x + dx},${y + dy},${z + dz}`; if (air.has(nk) || y + dy >= 63) continue; const t = w.typeAt(x + dx, y + dy, z + dz); if (!WALL.test(t) && t !== "minecraft:bedrock" && !/larval_cell/.test(t)) { badWall++; } } }
  ok(badWall === 0, "every wall of the dug nest is dirt: " + badWall + " other blocks");
}
console.log(bad ? bad + " FAILURES" : "ALL NEST V2 CHECKS PASSED");
