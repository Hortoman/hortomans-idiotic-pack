// The trades of the floor side by side: what one leaves on the ground the others must read rightly. Each alone has its own test.
import { world, system } from "@minecraft/server";
import { mkPlayer } from "./world_mock.mjs";
import { wood, ticks, jobs, loops } from "./floor_wood.mjs";
const F = await import("./scripts/floor.js"), { FIRE } = await import("./scripts/floor_fire.js"), { CARCASS } = await import("./scripts/floor_grave.js"), N = await import("./scripts/nests.js");
let bad = 0; const ok = (c, m) => { if (!c) bad++; console.log((c ? "ok   " : "FAIL ") + m); };
const warned = []; console.warn = (t) => warned.push(t);
world.setDynamicProperty("qol:nest_salt", 7);
const nests = {}; for (let i = -4; i <= 4; i++) for (let j = -4; j <= 4; j++) nests[`${i},${j}`] = { s: 0 };
let day = 10, w = wood(); const p = mkPlayer("p", w, 48, 48); p.applyDamage = () => {}; p.teleport = (l) => { p.location = { ...l }; };
world.getAllPlayers = () => [p]; world.getDay = () => day; world.getDimension = () => w; const clock = (h) => { globalThis.__tod = h * 1000; };
const TRUNK = (x, z) => ((x % 9) + 9) % 9 === 4 && ((z % 9) + 9) % 9 === 4;
const scene = (trunks = true) => {
  F.setFloor(false); jobs.length = 0; w.ents.length = 0; w = wood(); day = 10; clock(6); w.spawnParticle = () => {};
  const flat = w.base; w.base = (x, y, z) => (trunks && y >= 64 && y < 69 && TRUNK(x, z) ? "minecraft:spruce_log" : y === 63 ? "minecraft:podzol" : flat.call(w, x, y, z));
  p.dimension = w; p.location = { x: 48, y: 64, z: 48 }; world.setDynamicProperty("qol:nests", JSON.stringify(nests)); N.forgetNests(); F.setFloor(true);
};
const looks = (n = 1) => { for (let i = 0; i < n; i++) { F.floorStep(); ticks(100); } };
const wander = (n = 20) => { for (let i = 0; i < n; i++) { p.location = { x: 48 + 40 * Math.cos(i), y: 64, z: 48 + 40 * Math.sin(i) }; p.getViewDirection = () => ({ x: Math.cos(i * 2), y: 0, z: Math.sin(i * 2) }); looks(); } };
const rabbit = (x, z) => { const m = w.spawnEntity("minecraft:rabbit", { x: x + .5, y: 64, z: z + .5 }); m.nameTag = ""; m.getComponent = () => undefined; m.getDynamicProperty = () => undefined; globalThis.__fire("after", "entityDie", { deadEntity: m }); m.remove(); m.isValid = true; ticks(70); };
const all = () => Object.values(F.records()), fires = () => all().filter((r) => r.fire?.[3] >= 0), graves = () => all().flatMap((r) => (r.grave ?? []).map((g) => [r, g]));
const back = (x, z) => { p.location = { x: x + 25, y: 64, z }; p.getViewDirection = () => ({ x: 1, y: 0, z: 0 }); };
F.initFloor(); ticks(3);

// ---- a small body in the way of the fire is no house
let r; for (let t = 0; t < 30 && !r; t++) { scene(); wander(); r = fires()[0]; }
back(r.fire[0], r.fire[2]); looks(3); const where = r.fire.slice(0, 4).join();
let body; for (let t = 0; t < 12 && !body; t++) { rabbit(r.fire[0] + (t % 5) - 2, r.fire[2] + (t % 3) - 1); ticks(400); body = graves()[0]?.[1]; }
ok(!!body, `a rabbit dies in the deep litter: a body at ${body?.slice(2, 5)}`);
p.location = { x: r.fire[0] - 1, y: 64, z: r.fire[2] }; FIRE.goTo(p); looks(16);      // from beside it: 25 blocks off, a neighbour's stretch may be nearer and burn instead
const ash = [...w.m].filter(([k, t]) => t === F.SIGN && !k.includes("#") && ["ash", "open_cone"].includes(w.perm(...k.split(",").map(Number)).getState("qol:mark"))).length;
ok(r.fire.slice(0, 4).join() === where && r.f === day && ash > 60, `the fire keeps its stretch and burns it: ${ash} black`);
ok(w.typeAt(body[2], body[3], body[4]) === CARCASS, "and goes round the body");

// ---- bark on the ground beside a body is no house either
scene(false); { const keep = FIRE.look; FIRE.look = () => false; rabbit(40, 40); const [r2, g2] = graves()[0]; w.getBlock({ x: g2[2] + 2, y: g2[3], z: g2[4] }).setType("qol:bark_slab"); back(g2[2], g2[4]); r2.d = day = 11; looks(2); ok(graves()[0]?.[1][0] === 13, "a slab of bark beside it: the grave goes on"); FIRE.look = keep; }

// ---- a grave opens a hole in the litter, so the fire comes later
scene(false); const burn = FIRE.look; FIRE.look = () => false; rabbit(40, 40); const [g, one] = graves()[0]; g.l = 4; g.d = day; back(one[2], one[4]); clock(6); day = 11; g.d = 11; looks(2);
ok(one[0] === 13 && g.l === 3, `the ring takes one step of litter: ${g.l}`); looks(4); ok(g.l === 3, "once");
FIRE.look = burn;

// ---- a log is never laid where the fire has its stretch
let laid = 0, near = 0; for (let t = 0; t < 25; t++) {
  scene(false); for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) F.touch(i, j).fire = [i * 96 + 48, 64, j * 96 + 48, 0, 7, 99, 0];
  wander(12); for (const o of all()) if (o.log) { laid++; if (Math.hypot(o.log[3] - o.fire[0], o.log[5] - o.fire[2]) < 22) near++; }
}
ok(laid >= 5 && !near, `${laid} logs laid, ${near} in or beside the fire's stretch`);

F.setFloor(false); ok(loops() === 0 && !F.floorOn(), "off"); ok(!warned.length, `no warning in all this: ${warned.slice(0, 3)}`);
console.log(bad ? `${bad} wrong` : "all right");
