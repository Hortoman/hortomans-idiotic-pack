// A zoo that an older version built changes by itself: after the rebuild every block is the one a fresh zoo has, and no figure of the old one is left.
// old_zoos.json: what layouts 22 to 25 had: their land, the box round everything they built in each tile, and every figure [tag, type, x, y, z].
import { readFileSync } from "node:fs";
import { World, mkPlayer } from "./world_mock.mjs";
import { world, system } from "@minecraft/server";
const Z = await import("./scripts/zoo.js");
const ok = (c, t) => console.log((c ? "ok   " : "FAIL ") + t);
const OLD = JSON.parse(readFileSync(`${process.env.QOL_BP}/tests/old_zoos.json`, "utf8"));
const F = 64, R = 288, W = R * 2, LOW = -64, H = 384, STALE = 1;                     // the whole dimension round the island, a number for each kind of block
const names = ["air", "stale"], no = new Map([["air", 0]]), code = (t) => { if (!no.has(t)) { no.set(t, names.length); names.push(t); } return no.get(t); };
const grid = () => new Uint16Array(W * W * H), at = (x, y, z) => ((y - LOW) * W + z + R) * W + x + R;
const lay = (g, [x0, y0, z0, x1, y1, z1], n) => { for (let y = Math.max(y0, LOW); y <= Math.min(y1, LOW + H - 1); y++) for (let z = z0; z <= z1; z++) g.fill(n, at(x0, y, z), at(x1, y, z) + 1); };

/** Goes in by the menu, and lets every tile stream: the blocks that stand there in the end. */
function build(old, people = []) {
  const g = grid(), w = new World(), home = new World(); w.id = "qol:zoo"; w.base = (x, y, z) => "minecraft:" + (Math.abs(x + 0.5) < R && Math.abs(z + 0.5) < R && y >= LOW && y < LOW + H ? names[g[at(x, y, z)]] : "air"); w.ents = [];
  const get = w.getBlock.bind(w); w.getBlock = (l) => { const b = get(l); if (b) b.getComponent = () => ({ container: { setItem() {}, clearAll() {} } }); return b; };
  if (old) { for (const b of old.built) lay(g, b, STALE); for (const [tag, id, x, y, z] of old.figures) w.spawnEntity(id, { x, y, z }).addTag(tag); for (const [id, tag] of EXTRA) { const e = w.spawnEntity(id, { x: 60.5, y: 66, z: 40.5 }); if (tag) e.addTag(tag); } }
  w.runCommand = (c) => { const m = /^fill (-?\d+) (-?\d+) (-?\d+) (-?\d+) (-?\d+) (-?\d+) (.+)$/.exec(c); if (m) lay(g, m.slice(1, 7).map(Number), code(m[7])); return { successCount: 1 }; };
  world.getDimension = (id) => (id.startsWith("qol:zoo") ? w : home);
  for (const k of ["built", "pending", "old_clear", "stream_total"]) world.setDynamicProperty("qol:zoo_" + k, undefined);
  world.setDynamicProperty("qol:zoo_size", old ? JSON.stringify(old.land.map(([x0, x1, z0, z1]) => ({ x0, x1, z0, z1 }))) : undefined);
  const q = mkPlayer("p" + Math.random(), home, 10, 10); q.addEffect = () => {}; q.teleport = (l, o) => { q.location = { ...l }; if (o?.dimension) q.dimension = o.dimension; };
  const others = people.map(([name, x, y, z]) => { const o = mkPlayer(name, w, x, z); o.location = { x, y, z }; o.isValid = true; o.addEffect = () => {}; o.seen = []; o.teleport = (l, a) => { o.location = { ...l }; if (a?.dimension) o.dimension = a.dimension; }; return o; });
  globalThis.__players = [q, ...others]; world.getAllPlayers = () => [q, ...others];
  Z.zooEnter(q); system.__flush();
  for (let i = 1; i < 200 && Z.zooPendingCount(); i++) { Z.zooTick(i * 10); system.__flush(); }
  return { g, w, q, others, left: Z.zooPendingCount() };
}
// what else the old zoo left standing about: its map, a wave and a fight broken off
const EXTRA = [["qol:zoo_mural", "qolzoo_mural"], ["qol:mantis", "qol_wave"], ["qol:mantis", "qolzoo_fight"]];
const p = Z.plan(), fresh = build();
ok(!fresh.left && fresh.g.some((n) => n > STALE), "a fresh zoo is built to its last tile");
const where = (i) => `${(i % W) - R} ${Math.floor(i / W / W) + LOW} ${(Math.floor(i / W) % W) - R}`;
// who stands well: room for body and head, and ground or water within a harmless drop under him
const well = (g, q) => { const X = Math.floor(q.location.x), Y = Math.floor(q.location.y), zz = Math.floor(q.location.z), n = (dy) => names[g[at(X, Y + dy, zz)]], open = /^(air|light_block.*|water|.*(grass|fern|flower|sign|carpet|bluet|poppy|dandelion).*)$/; return q.dimension.id !== "qol:zoo" || (open.test(n(0)) && open.test(n(1)) && [-1, -2, -3, -4].some((dy) => !/^(air|light_block.*)$/.test(n(dy)))); };
const PEOPLE = [["upstairs", 30.5, 76, 5.5], ["in the basement", 3.5, 55, 12.5], ["in the insects' cellar", 56.5, 56, 165.5], ["in the gods' cavern", -109.5, 50, 200.5], ["on the race track", 82.5, 65, 75.5], ["on the stands", 47.5, 70, 58.5], ["at home's old door", 0.5, 65, -19.5]];
const figure = (e) => e.isValid !== false && e.alive !== false && e.getTags().some((n) => /^(qolzoo_still_|qolzoo_mural|qolzoo_fight|qol_wave)/.test(n));
for (const [n, old] of Object.entries(OLD)) {
  const { g, w, others, left } = build(old, PEOPLE); let bad = 0, first = ""; for (let i = 0; i < g.length; i++) if (g[i] !== fresh.g[i]) { bad++; first ||= `${names[g[i]]} at ${where(i)}, should be ${names[fresh.g[i]]}`; }
  ok(!left && !bad, `layout ${n}: every block is the one a fresh zoo has ${bad} ${first}`);
  ok(!w.ents.some(figure), `layout ${n}: no figure, map, wave or fighter of it is left (${old.figures.length + EXTRA.length} stood there): ${w.ents.filter(figure).slice(0, 4).map((e) => `${e.typeId} ${e.getTags()}`)}`);
  ok(others.every((o) => well(g, o)), `layout ${n}: whoever stood in it while it was laid anew stands well: ${others.filter((o) => !well(g, o)).map((o) => `${o.id} ${JSON.stringify(o.location)}`)}`);
  // he logged out in the old zoo and comes back into the new one
  for (const [i, o] of others.entries()) { world.getAllPlayers = () => []; Z.zooTick(4000 + i * 100); const [, x, y, z] = PEOPLE[i]; Z.zooForget?.(o.id); o.id += ` back in ${n}`; o.location = { x, y, z }; world.getAllPlayers = () => [o]; for (let k = 1; k < 9; k++) { Z.zooTick(4000 + i * 100 + k * 10); system.__flush(); } }
  ok(others.every((o) => well(g, o)), `layout ${n}: and so does one who comes back later: ${others.filter((o) => !well(g, o)).map((o) => `${o.id} ${JSON.stringify(o.location)}`)}`);
  // some of its figures were asleep in chunks that the rebuild had already passed: they wake up afterwards
  w.ents.length = 0; for (const [tag, id, x, y, z] of old.figures) w.spawnEntity(id, { x, y, z }).addTag(tag);
  for (let x = -192; x <= 192; x += 32) for (let z = -192; z <= 192; z += 32) for (const y of [F + 1, F - 8, F + 11]) Z.tend(w, p, [{ x, y, z }]); system.__flush();
  ok(!w.ents.some(figure), `layout ${n}: nor one that wakes up later: ${w.ents.filter(figure).length} ${w.ents.filter(figure).slice(0, 3).map((e) => `${e.typeId} ${JSON.stringify(e.location)}`)}`);
}
process.exit(0);
