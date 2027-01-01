// A zoo that an older version built changes by itself: after the rebuild every block is the one a fresh zoo has, and no figure of the old one is left.
// old_zoos.json: what layouts 22 and 23 had: their land, the box round everything they built in each tile, and every figure [tag, type, x, y, z].
import { readFileSync } from "node:fs";
import { World, mkPlayer } from "./world_mock.mjs";
import { world, system } from "@minecraft/server";
const Z = await import("./scripts/zoo.js");
const ok = (c, t) => console.log((c ? "ok   " : "FAIL ") + t);
const OLD = JSON.parse(readFileSync(`${process.env.QOL_BP}/tests/old_zoos.json`, "utf8"));
const R = 288, W = R * 2, LOW = -64, H = 384, STALE = 1;                     // the whole dimension round the island, a number for each kind of block
const names = ["air", "stale"], no = new Map([["air", 0]]), code = (t) => { if (!no.has(t)) { no.set(t, names.length); names.push(t); } return no.get(t); };
const grid = () => new Uint16Array(W * W * H), at = (x, y, z) => ((y - LOW) * W + z + R) * W + x + R;
const lay = (g, [x0, y0, z0, x1, y1, z1], n) => { for (let y = Math.max(y0, LOW); y <= Math.min(y1, LOW + H - 1); y++) for (let z = z0; z <= z1; z++) g.fill(n, at(x0, y, z), at(x1, y, z) + 1); };

/** Goes in by the menu, and lets every tile stream: the blocks that stand there in the end. */
function build(old) {
  const g = grid(), w = new World(), home = new World(); w.id = "qol:zoo"; w.base = () => "minecraft:air"; w.ents = [];
  const get = w.getBlock.bind(w); w.getBlock = (l) => { const b = get(l); if (b) b.getComponent = () => ({ container: { setItem() {}, clearAll() {} } }); return b; };
  if (old) { for (const b of old.built) lay(g, b, STALE); for (const [tag, id, x, y, z] of old.figures) w.spawnEntity(id, { x, y, z }).addTag(tag); }
  w.runCommand = (c) => { const m = /^fill (-?\d+) (-?\d+) (-?\d+) (-?\d+) (-?\d+) (-?\d+) (.+)$/.exec(c); if (m) lay(g, m.slice(1, 7).map(Number), code(m[7])); return { successCount: 1 }; };
  world.getDimension = (id) => (id.startsWith("qol:zoo") ? w : home);
  for (const k of ["built", "pending", "old_clear", "stream_total"]) world.setDynamicProperty("qol:zoo_" + k, undefined);
  world.setDynamicProperty("qol:zoo_size", old ? JSON.stringify(old.land.map(([x0, x1, z0, z1]) => ({ x0, x1, z0, z1 }))) : undefined);
  const q = mkPlayer("p" + Math.random(), home, 10, 10); q.addEffect = () => {}; q.teleport = (l, o) => { q.location = { ...l }; if (o?.dimension) q.dimension = o.dimension; };
  globalThis.__players = [q]; world.getAllPlayers = () => [q];
  Z.zooEnter(q); system.__flush();
  for (let i = 1; i < 200 && Z.zooPendingCount(); i++) { Z.zooTick(i * 10); system.__flush(); }
  return { g, w, q, left: Z.zooPendingCount() };
}
const p = Z.plan(), fresh = build(), figures = new Map(p.boxes.filter((b) => b.still).map((b) => [b.tag, b]));
ok(!fresh.left && fresh.g.some((n) => n > STALE), "a fresh zoo is built to its last tile");
const where = (i) => `${(i % W) - R} ${Math.floor(i / W / W) + LOW} ${(Math.floor(i / W) % W) - R}`;
const wrong = (w) => w.ents.filter((e) => { const t = e.getTags().find((n) => n.startsWith("qolzoo_still_")), b = figures.get(t); return t && !(b && b.id === e.typeId && Math.hypot(b.spot.x - e.location.x, b.y - e.location.y, b.spot.z - e.location.z) < 1.5); }).map((e) => `${e.typeId} ${e.getTags()}`);
for (const [n, old] of Object.entries(OLD)) {
  const { g, w, left } = build(old); let bad = 0, first = ""; for (let i = 0; i < g.length; i++) if (g[i] !== fresh.g[i]) { bad++; first ||= `${names[g[i]]} at ${where(i)}, should be ${names[fresh.g[i]]}`; }
  ok(!left && !bad, `layout ${n}: every block is the one a fresh zoo has ${bad} ${first}`);
  // some of its figures were asleep in chunks that the rebuild had already passed: they wake up afterwards
  const lost = [];
  for (const r of p.rooms) {
    w.ents.length = 0; for (const [tag, id, x, y, z] of old.figures) w.spawnEntity(id, { x, y, z }).addTag(tag);
    Z.tend(w, p, [{ x: (r.x0 + r.x1) / 2, y: r.y, z: (r.z0 + r.z1) / 2 }]); system.__flush();
    lost.push(...wrong(w)); if (!r.members.every((m) => w.ents.some((e) => e.typeId === m.id && e.hasTag(m.tag)))) lost.push(`${r.title} is not full`);
  }
  ok(!lost.length, `layout ${n}: none of its figures stands in a room of today ${lost.length} ${lost.slice(0, 3)}`);
}
