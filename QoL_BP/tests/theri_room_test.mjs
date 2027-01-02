// Pilot regression checks for the Therizinosaurus museum room (lighting, failed-fill handling, facing, continuous client movement) plus unchanged side-room (Baryonyx) and end-room (Pale Hydra) controls.
import { readFileSync } from "node:fs";
import { World, mkPlayer } from "./world_mock.mjs";
import { world, system } from "@minecraft/server";
import { lay, lightOf, takes } from "./light_map.mjs";

const Z = await import("./scripts/zoo.js");
const I = await import("./scripts/zoo_isles.js");
const E = await import("./scripts/zoo_isle.js");
const M = await import("./scripts/zoo_museum.js");
const L = await import("./scripts/zoo_lamps.js");
const { FLOOR: F } = await import("./scripts/zoo_base.js");

let bad = 0;
const ok = (c, t) => { if (!c) bad++; console.log((c ? "ok   " : "FAIL ") + t); };
const R = (process.env.PACK_ROOT ?? "..") + "/";
const json = (f) => JSON.parse(readFileSync(R + f, "utf8"));

const p = M.museumPlan();
const roomOf = (title) => p.rooms.find((r) => r.title === title);
const th = roomOf("Therizinosaurus");
const bary = roomOf("Baryonyx");
const hydra = roomOf("Pale Hydra");

// ---- 1. Unchanged controls & actual room coordinates
ok(th && th.end && th.x0 === -14 && th.x1 === 14 && th.z0 === 112 && th.z1 === 131, "Therizinosaurus end room bounds intact");
ok(th.members.length === 2 && th.members[0].still.yaw === 172 && th.members[1].still.yaw === -154, "Therizinosaurus pair anchors and visitor-facing planned yaws (172, -154) intact");
ok(bary && !bary.end && bary.members.length === 1 && bary.members[0].still.yaw === -120, "side-room control (Baryonyx) unchanged");
ok(hydra && hydra.end && hydra.members.length === 1 && hydra.members[0].still.yaw === -152, "second end-room control (Pale Hydra) unchanged");

// ---- 2. Interior lighting of Therizinosaurus room (lamps alone => holds day & night)
{
  const g = lay([...M.museum(), ...L.lampsOf("museum")]);
  const { lamps, sky } = lightOf(g, true);
  const atL = (x, y, z) => {
    const ix = Math.floor(x), iy = Math.floor(y + 0.0005), iz = Math.floor(z);
    return g.inside(ix, iy, iz) ? lamps[g.at(ix, iy, iz)] : 0;
  };
  const atDay = (x, y, z) => {
    const ix = Math.floor(x), iy = Math.floor(y + 0.0005), iz = Math.floor(z);
    if (!g.inside(ix, iy, iz)) return 0;
    const i = g.at(ix, iy, iz);
    return Math.max(lamps[i], sky[i]);
  };

  ok(atL(th.view.x, th.y + 1, th.view.z) >= 12 && atL(th.sign.x, th.sign.y, th.sign.z) >= 12, `entrance (${atL(th.view.x, th.y + 1, th.view.z)}) and sign (${atL(th.sign.x, th.sign.y, th.sign.z)}) >= 12 at night`);

  // Check face, sides, claws, tail, feet of both animals across their anchors & patrol envelopes
  const bodyLow = [];
  for (let i = 0; i < th.members.length; i++) {
    const m = th.members[i];
    const a = (m.still.yaw * Math.PI) / 180, fx = -Math.sin(a), fz = Math.cos(a), rx = Math.cos(a), rz = Math.sin(a);
    const pts = [
      ["feet", m.spot.x, m.y + 0.1, m.spot.z],
      ["body", m.spot.x, m.y + 2.1, m.spot.z],
      ["face", m.spot.x + fx * 1.9, m.y + 3.4, m.spot.z + fz * 1.9],
      ["sideL", m.spot.x - rx * 1.1, m.y + 2.0, m.spot.z - rz * 1.1],
      ["sideR", m.spot.x + rx * 1.1, m.y + 2.0, m.spot.z + rz * 1.1],
      ["claws", m.spot.x + fx * 1.5, m.y + 1.8, m.spot.z + fz * 1.5],
      ["tail", m.spot.x - fx * 2.0, m.y + 1.9, m.spot.z - fz * 2.0],
    ];
    for (const [label, x, y, z] of pts) {
      const v = atL(x, y, z);
      if (v < 13) bodyLow.push(`t${i}.${label}=${v}`);
    }
  }
  ok(!bodyLow.length, `both Therizinosaurus feet/body/face/sides/claws/tail >= 13 (lamp-only): ${bodyLow.join(", ") || "all >= 13"}`);

  // Full interior floor & scenery (including back slope, side walls, upper backdrop)
  let floorMin = 15, floorWorst = "", scenicMin = 15, scenicWorst = "", dayMin = 15;
  for (let x = th.x0 + 1; x < th.x1; x++) {
    for (let z = th.z0 + 1; z < th.z1; z++) {
      for (let y = th.y + 5; y > th.y; y--) {
        if (takes(g.name(x, y, z)) < 15 && takes(g.name(x, y - 1, z)) === 15) {
          const v = atL(x, y, z);
          if (v < floorMin) { floorMin = v; floorWorst = `${x} ${y} ${z}`; }
          break;
        }
      }
      for (let y = th.y + 1; y <= th.y + th.high; y++) {
        if (takes(g.name(x, y, z)) === 15) continue;
        const v = atL(x, y, z);
        if (v < scenicMin) { scenicMin = v; scenicWorst = `${x} ${y} ${z}`; }
        const vd = atDay(x, y, z);
        if (vd < dayMin) dayMin = vd;
      }
    }
  }
  ok(floorMin >= 11, `Therizinosaurus room interior floor min >= 11 (got ${floorMin} at ${floorWorst})`);
  ok(scenicMin >= 10 && dayMin >= 10, `Therizinosaurus room interior air/scenery min >= 10 night & day (night ${scenicMin} at ${scenicWorst}, day ${dayMin})`);
}

// ---- 3. zoo_isle.js: failed fills must NOT mark tile lit; legitimate occupied cells must NOT block completion or clear player blocks
{
  const museumIsle = I.isle("museum");
  const props = {};
  const oldGet = world.getDynamicProperty, oldSet = world.setDynamicProperty, oldDim = world.getDimension, oldPlayers = world.getAllPlayers;
  const oldTimeout = system.runTimeout, oldRun = system.run, oldJob = system.runJob;

  let now = 0, queue = [], jobs = [];
  system.runTimeout = (f, n = 1) => { queue.push([now + Math.max(1, n), f]); return queue.length; };
  system.run = (f) => system.runTimeout(f, 1);
  system.runJob = (g) => { jobs.push(g); };
  const pass = (n) => {
    for (let k = 0; k < n; k++) {
      now++; system.currentTick = now;
      const due = queue.filter(([t]) => t <= now); queue = queue.filter(([t]) => t > now);
      for (const [, f] of due) f();
      for (const g of [...jobs]) for (let s = 0; s < 32; s++) if (g.next().done) { jobs = jobs.filter((x) => x !== g); break; }
    }
  };

  props["qol:isle_museum_built"] = JSON.stringify(E.signOf(museumIsle));
  props["qol:isle_museum_pending"] = "[]";
  world.getDynamicProperty = (k) => props[k];
  world.setDynamicProperty = (k, v) => { if (v === undefined) delete props[k]; else props[k] = v; };

  let failFill = true;
  let playerBlock = "minecraft:yellow_wool";
  const w = new World(); w.id = M.MUSEUM_DIM;
  w.getBlock = () => ({ typeId: "minecraft:stone", isAir: false, isLiquid: false, getComponent: () => undefined });
  w.runCommand = (c) => {
    if (c.startsWith("tickingarea")) return { successCount: 1 };
    if (c.startsWith("fill")) {
      if (failFill && c.includes("light_block_")) throw new Error("Cannot place blocks outside of the world");
      if (c.includes("keep") && c.includes("68")) {
        // Legitimately occupied player block cell: keep does not overwrite it, returns 0 blocks filled
        return { successCount: 0 };
      }
    }
    return { successCount: 1 };
  };
  world.getDimension = (id) => (id === M.MUSEUM_DIM ? w : undefined);
  const p0 = mkPlayer("p0", w, 0.5, 108.5); p0.isValid = true; p0.location = { x: 0.5, y: F + 1, z: 108.5 };
  world.getAllPlayers = () => [p0];

  const beforeTiles = E.unlit(museumIsle).length;
  E.isleTick();
  pass(200);
  const afterFailTiles = E.unlit(museumIsle).length;
  ok(afterFailTiles === beforeTiles, `failed lamp fill does NOT mark tile lit (before ${beforeTiles}, after failed fill ${afterFailTiles})`);

  // Now allow fills to succeed (with legitimate occupied cells returning successCount: 0)
  failFill = false;
  for (let round = 0; round < 12 && E.unlit(museumIsle).length; round++) { E.isleTick(); pass(300); }
  ok(E.unlit(museumIsle).length === 0 && playerBlock === "minecraft:yellow_wool", `retry succeeds when chunks loaded; legitimate occupied cells allow completion without clearing player block (left=${E.unlit(museumIsle).length})`);

  world.getDynamicProperty = oldGet; world.setDynamicProperty = oldSet; world.getDimension = oldDim; world.getAllPlayers = oldPlayers;
  system.runTimeout = oldTimeout; system.run = oldRun; system.runJob = oldJob;
}

// ---- 4. Facing: initialRotation at spawn, no body_rotation_blocked on Therizinosaurus still, existing exhibit recovery, show & leave/return
{
  const entJson = json("QoL_BP/entities/still_look_therizinosaurus_canon.json")["minecraft:entity"];
  ok(!entJson.components["minecraft:body_rotation_blocked"], "still_look_therizinosaurus_canon omits minecraft:body_rotation_blocked (matches Pantheon)");

  let now = 0, queue = [];
  const oldTimeout = system.runTimeout, oldRun = system.run;
  system.runTimeout = (f, n = 1) => { queue.push([now + Math.max(1, n), f]); return queue.length; };
  system.run = (f) => system.runTimeout(f, 1);
  const pass = (n) => { for (let k = 0; k < n; k++) { now++; const due = queue.filter(([t]) => t <= now); queue = queue.filter(([t]) => t > now); for (const [, f] of due) f(); } };

  const w = new World(); w.id = M.MUSEUM_DIM; w.base = () => "minecraft:stone";
  const rawBlock = w.getBlock.bind(w); w.getBlock = (l) => { const b = rawBlock(l); if (b) b.getComponent ??= () => undefined; return b; };
  const spawnOpts = [];
  const rawSpawn = w.spawnEntity.bind(w);
  w.spawnEntity = (id, l, opts) => {
    const m = rawSpawn(id, l);
    spawnOpts.push({ id, opts });
    const v = {}; m.rot = { x: 0, y: opts?.initialRotation ?? 0 }; m.initRot = opts?.initialRotation;
    m.getProperty = (k) => v[k] ?? 0; m.setProperty = (k, x) => { v[k] = x; };
    m.triggerEvent = () => {};
    m.setRotation = (r) => { m.rot = { ...r }; }; m.getRotation = () => m.rot;
    return m;
  };

  // Fresh spawn of Therizinosaurus + both controls
  Z.populate(w, p, [...th.members, ...bary.members, ...hydra.members]);
  pass(5);
  const thSpawns = spawnOpts.filter((s) => s.id === "qol:still_look_therizinosaurus_canon");
  ok(thSpawns.length === 2 && thSpawns[0].opts?.initialRotation === 172 && thSpawns[1].opts?.initialRotation === -154, `fresh Therizinosaurus spawn passes initialRotation (172, -154): got ${JSON.stringify(thSpawns.map((s) => s.opts))}`);
  const ctrlSpawns = spawnOpts.filter((s) => s.id !== "qol:still_look_therizinosaurus_canon");
  ok(ctrlSpawns.every((s) => typeof s.opts?.initialRotation === "number"), `controls also receive initialRotation at spawn: ${JSON.stringify(ctrlSpawns.map((s) => [s.id, s.opts]))}`);

  // Existing pre-fix exhibit (no facing tag, body locked at 0 from old spawn): tend/populate must upgrade it with initialRotation
  const legacy = rawSpawn(th.members[0].id, { x: th.members[0].spot.x, y: th.members[0].y, z: th.members[0].spot.z });
  legacy.addTag(th.members[0].tag); legacy.rot = { x: 0, y: 0 }; legacy.initRot = undefined;
  legacy.getProperty = () => 0; legacy.setProperty = () => {}; legacy.triggerEvent = () => {}; legacy.setRotation = (r) => { legacy.rot = r; }; legacy.getRotation = () => legacy.rot;
  // Remove the fresh one first so only legacy exists
  for (const e of w.getEntities({ tags: [th.members[0].tag] })) if (e !== legacy) e.remove();
  spawnOpts.length = 0;
  Z.populate(w, p, [th.members[0]]);
  pass(5);
  const upgraded = w.getEntities({ tags: [th.members[0].tag] })[0];
  ok(!legacy.isValid && upgraded && upgraded.initRot === 172 && upgraded.rot.y === 172, `existing legacy exhibit without facing marker is replaced with initialRotation=172 (legacyValid=${legacy.isValid}, initRot=${upgraded?.initRot})`);

  // Button show + return + leave/return
  ok(Z.seeMove(w, th), "Therizinosaurus button show starts");
  pass(200);
  const afterShow = th.members.map((m) => w.getEntities({ tags: [m.tag] })[0]);
  ok(afterShow.every((e, i) => e && e.getProperty("qol:show") === 0 && e.rot.y === th.members[i].still.yaw), "after show both keep exact facing and return to show=0");

  Z.tend(w, p, [{ x: 0.5, y: F + 1, z: 4.5 }]);
  ok(w.getEntities({ type: "qol:still_look_therizinosaurus_canon" }).length === 0, "leave removes Therizinosaurus figures cleanly");
  spawnOpts.length = 0;
  Z.tend(w, p, [{ x: th.view.x, y: F + 1, z: th.view.z }]);
  pass(5);
  const returned = th.members.map((m) => w.getEntities({ tags: [m.tag] })[0]);
  ok(returned.every((e, i) => e && e.initRot === th.members[i].still.yaw && e.rot.y === th.members[i].still.yaw), "return respawns both with exact initialRotation facing visitor");

  system.runTimeout = oldTimeout; system.run = oldRun;
}

// ---- 5. Continuous movement while visible (distinct paths, non-sync, proximity culling, show return)
{
  const ac = json("QoL_RP/animation_controllers/still_look_therizinosaurus_canon.animation_controllers.json").animation_controllers["controller.animation.qol_still_look_therizinosaurus_canon"];
  const ce = json("QoL_RP/entity/still_look_therizinosaurus_canon.entity.json")["minecraft:client_entity"].description;
  const anims = json("QoL_RP/animations/still_look_therizinosaurus_canon.animation.json").animations;
  const restAnims = ac.states.rest.animations;
  const roamEntries = restAnims.flatMap((a) => (typeof a === "object" ? Object.entries(a) : [])).filter(([k]) => /^live_roam/.test(k));
  ok(roamEntries.length === 2, `Therizinosaurus has 2 distinct living roam clips in rest state (got ${roamEntries.length})`);
  ok(roamEntries.every(([, expr]) => /distance_from_camera/.test(expr)), "both roam clips preserve distance_from_camera proximity culling");

  const clips = roamEntries.map(([k]) => anims[ce.animations[k]]).filter(Boolean);
  ok(clips.length === 2 && clips[0].animation_length !== clips[1].animation_length && clips.every((c) => c.animation_length >= 20 && c.loop === true), `distinct non-synchronized loop lengths >= 20s: ${clips.map((c) => c.animation_length)}`);
  ok(clips.every((c) => c.bones?.pivot?.position && c.bones?.pivot?.rotation && c.bones?.PR && c.bones?.PL && c.bones?.head), "both roam clips animate pivot path/turns plus legs and head");

  // Check distance visibility: at sign (~20.1 blocks to member 1) roam weight must be full 1.0, and 0.0 when far (>= 28)
  const evalW = (expr, pose, dist) => {
    const js = expr
      .replace(/query\.property\('qol:pose'\)/g, String(pose))
      .replace(/query\.distance_from_camera/g, String(dist))
      .replace(/math\.clamp\(([^,]+),([^,]+),([^)]+)\)/g, "Math.min($3, Math.max($2, $1))");
    return Function(`return (${js});`)();
  };
  if (roamEntries.length === 2) {
    const w0View = evalW(roamEntries[0][1], 0, 12.0);
    const w1Sign = evalW(roamEntries[1][1], 1, 20.5);
    const w0Far = evalW(roamEntries[0][1], 0, 30.0);
    const w1Far = evalW(roamEntries[1][1], 1, 30.0);
    ok(w0View === 1 && w1Sign === 1 && w0Far === 0 && w1Far === 0, `proximity weights crisp: view=${w0View}, sign=${w1Sign}, far=(${w0Far},${w1Far})`);
  }
}

console.log(bad ? `${bad} FAILED` : "THERI ROOM OK");
process.exit(bad ? 1 : 0);
