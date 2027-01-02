// THE ZOO (T25). Here: NATURE, the island of the dimension `qol:zoo` (zoo_land.js, zoo_island.js), built tile by tile so that no size is too big, and anew on the next visit when its layout changes. Past it the ground of four dimensions goes on for ever (zoo_terrain.js).
// And what every island with animals or figures uses: who stands where is filled as somebody comes near and emptied behind him (tend), signs, supply chests, moves, tame ones. The other islands: zoo_isles.js, built by zoo_isle.js. Only mock-tested.
import { world, system, ItemStack } from "@minecraft/server";
import { ZOO } from "./zoo_data.js";
import { warnOnce } from "./util.js";
import { MOUNTS, tame as tameMount } from "./mounts.js";
import { isleOf, isZoo } from "./zoo_isles.js";
import { HALF, FLOOR, CORE, plan as layout, land, design as buildings } from "./zoo_land.js";
import { country, wholeLand } from "./zoo_island.js";
import { tendSettlers } from "./zoo_mars.js";
import { terrainTick, forget, isDone } from "./zoo_terrain.js";
import { plain } from "./zoo_catalog.js";
import { STILLS } from "./zoo_stills.js";
import { rank, spotOf, rushing, rushJob, rushNeed, rushHeld } from "./rush.js";
import { startDiag, markStage, recordErr, finishDiag, getLastDiag } from "./zoo_diag.js";

export const ZOO_ID = "qol:zoo";
export { FLOOR };
let kept;                                // the list of buildings costs a phone a good part of a second: worked out once, not again for each tile
const buildingsOf = (p) => (kept?.key === signature() ? kept.ops : (kept = { key: signature(), ops: buildings(p) }).ops);
/** Everything at once, the land first: for tests and pictures. The game asks for one tile at a time. */
export const design = (p) => [...wholeLand(p), ...buildings(p)];
export const HOME_KEY = "qol:zoo_home", BUILT_KEY = "qol:zoo_built"; const SIZE_KEY = "qol:zoo_size", PENDING_KEY = "qol:zoo_pending", OLD_KEY = "qol:zoo_old_clear", TOTAL_KEY = "qol:zoo_stream_total", AREA = "qolzoo", LAYOUT = 27;
const TILE = 64, OFFSET = -32, CLEAR_TOP = FLOOR + 64, WAIT_Y = FLOOR + 70, MAX_FILL = 32768, SKY = 319, DEEP = -64;
const LOAD_MAX_TRIES = 120, STREAM_MAX_TRIES = 60;
const tagOf = (e) => e.tag ?? "qolzoo_" + e.id.split(":")[1] + (e.stage ? "_" + e.stage : "");
const LEFT = new Set(["qol_lab_wild", "qol_wave"]);                                // what the test hall let run free (lab_stage.js) and who came in a wave (zoo_waves.js), when hall and court still stood on this island
const exhibitTag = (t) => t.startsWith("qolzoo_") || LEFT.has(t);
const say = (p, t) => { try { p.sendMessage(t); } catch {} };
const bar = (p, t) => { try { p.onScreenDisplay.setActionBar(t); } catch {} };
const GEAR = ["minecraft:netherite_sword", "minecraft:netherite_pickaxe", "minecraft:netherite_axe", "minecraft:bow", "minecraft:crossbow", "minecraft:arrow", "minecraft:chest",
  "minecraft:soul_lantern", "minecraft:lead", "minecraft:name_tag", "minecraft:shears", "minecraft:water_bucket", "minecraft:golden_apple", "minecraft:elytra", "minecraft:firework_rocket",
  "minecraft:netherite_ingot", "minecraft:iron_chain", "minecraft:white_wool", "minecraft:totem_of_undying", "minecraft:redstone"];

// Every size of an animal has its own box (his order): young, teenage where there is one, grown.
const STAGE_NO = { young: 0, teen: 1, adult: 2 }, STAGE_NAME = { young: "young", teen: "teenage" };
export const exhibits = (data = ZOO) => [...data.mobs, ...(data.figures ?? [])].filter((m) => !m.away).flatMap((m) => [...(m.stages ?? []).map((s) => ({ ...m, stage: s, name: `${m.name} (${STAGE_NAME[s]})`, large: false, w: (m.w ?? 1) / 2, h: (m.h ?? 1) / 2 })), m]);
const layOut = (data) => layout({ ...data, mobs: exhibits(data) }), signOf = (data) => {
  const s = LAYOUT + JSON.stringify(data) + GEAR.join();
  let h = 0; for (let i = 0; i < s.length; i++) h = (Math.imul(h, 31) + s.charCodeAt(i)) | 0;
  return String(h);
};
let ours, oursSign;                      // our own zoo never changes while the game runs, and zooTick asks twice a second: worked out once. Read only, everybody shares it
export const plan = (data = ZOO) => (data === ZOO ? (ours ??= layOut(data)) : layOut(data));
/** What stands on the island of a dimension: { rooms, boxes, safari, plates }, or nothing. */
export const planIn = (dimId) => (dimId === ZOO_ID ? plan() : isleOf(dimId)?.plan?.());
export function supplies(data = ZOO) {
  return { "Mod items": data.items, "Mod blocks": data.blocks, "Spawn eggs": [...data.mobs.map((m) => m.id + "_spawn_egg"), "qol:hydra_spawn_egg"], "Food and lures": data.foods, "Gear": GEAR };
}
export const signature = (data = ZOO) => (data === ZOO ? (oursSign ??= signOf(data)) : signOf(data));

// ---- building
/** A fill as commands of at most MAX_FILL blocks each (the game's limit). */
export function commands([x0, y0, z0, x1, y1, z1, type]) {
  const out = [], tall = y1 - y0 + 1, wide = z1 - z0 + 1;
  const step = Math.max(1, Math.floor(MAX_FILL / (tall * wide)));
  for (let x = x0; x <= x1; x += step) out.push(`fill ${x} ${y0} ${z0} ${Math.min(x1, x + step - 1)} ${y1} ${z1} ${type}`);
  return out;
}
// The game only fills loaded blocks and allows few ticking areas, so the zoo is built one tile at a time: any size works.
/** The tiles [x0, z0] that any of these rectangles touch, center-aligned so [-32,-32] holds the entire hub. */
export function tiles(rects) {
  const out = new Map();
  for (const r of rects)
    for (let ix = Math.floor((r.x0 - OFFSET) / TILE); ix <= Math.floor((r.x1 - OFFSET) / TILE); ix++)
      for (let iz = Math.floor((r.z0 - OFFSET) / TILE); iz <= Math.floor((r.z1 - OFFSET) / TILE); iz++)
        out.set(`${ix},${iz}`, [ix * TILE + OFFSET, iz * TILE + OFFSET]);
  return [...out.values()];
}
/** The part of a fill inside a tile, or null. */
export function clip([x0, y0, z0, x1, y1, z1, type], [tx, tz]) {
  const a = Math.max(x0, tx), b = Math.min(x1, tx + TILE - 1), c = Math.max(z0, tz), d = Math.min(z1, tz + TILE - 1);
  return a > b || c > d ? null : [a, y0, c, b, y1, d, type];
}
function* buildTile(dim, tile, p, ops, old, onProgress) {
  // only the island itself, the lands round it stay. An arm may grow into them, so past the central square it is cleared to the sky
  // (that square was CORE until 2.81.0: the copied lands may already lie on the ring round it)
  const [tx, tz] = tile, ring = tx < -CORE || tx + TILE > CORE || tz < -CORE || tz + TILE > CORE;
  const clear = old.map((r) => [r.x0, ring ? DEEP : 0, r.z0, r.x1, ring ? SKY : CLEAR_TOP, r.z1, "air"]);
  const cmds = [], grown = [];
  for (const op of country(p, tile)) { if (op) grown.push(op); else yield; }
  for (const op of [...clear, ...grown, ...ops]) {
    const part = clip(op, tile);
    if (part) for (const c of commands(part)) cmds.push(c);
  }
  const total = cmds.length;
  let done = 0, fail = 0, firstErr = "";
  for (const c of cmds) {
    const r = cmdResult(dim, c, "build");
    done++;
    if (!r.ok) { fail++; if (!firstErr) firstErr = r.err; }
    if (done === 1 || done % 25 === 0 || done === total) onProgress?.(done, total, fail, firstErr);
    yield;
  }
  return { done, total, fail, firstErr };
}
/** How far the island reaches, as stored: older versions saved only its east end. */
function oldLand() {
  const v = world.getDynamicProperty(SIZE_KEY);
  if (typeof v === "number") return [{ x0: -36, x1: v + 4, z0: -100, z1: 99 }];
  try { return JSON.parse(v ?? "[]"); } catch { return []; }
}
const loadedAt = (dim, x, z) => { try { return !!dim.getBlock({ x, y: FLOOR, z }); } catch { return false; } };
function cornersState(dim, points) { return points.map(([x, z]) => (loadedAt(dim, x, z) ? 1 : 0)); }
export function whenLoaded(dim, points, then, fail, opts = {}, tries = 0) {
  const cs = cornersState(dim, points);
  opts.onPoll?.(cs, tries);
  if (cs.every((v) => v === 1)) then(cs, tries);
  else if (tries >= (opts.maxTries ?? LOAD_MAX_TRIES)) fail(cs, tries);
  else system.runTimeout(() => whenLoaded(dim, points, then, fail, opts, tries + 1), 5);
}

// Track active ticking areas created via TickingAreaManager (when available) so unload cleans them too.
const mgrAreas = new Set();
export const addArea = (dim, x0, z0, x1, z1, name, stage) => {
  let mode = "cmd";
  let mgrErr = "";
  try {
    const mgr = world.tickingAreaManager;
    if (mgr && typeof mgr.createTickingArea === "function") {
      mode = "taMgr+cmd";
      mgrAreas.add(name);
      Promise.resolve(mgr.createTickingArea(name, {
        dimension: dim,
        from: { x: x0, y: FLOOR, z: z0 },
        to: { x: x1, y: FLOOR, z: z1 },
      })).catch((e) => {
        mgrAreas.delete(name);
        recordErr(stage + ":taMgr", e);
      });
    }
  } catch (e) {
    mgrErr = String(e?.message ?? e);
    recordErr(stage + ":taMgr", e);
  }
  let res = cmdResult(dim, `tickingarea add ${x0} ${FLOOR} ${z0} ${x1} ${FLOOR} ${z1} ${name} true`, stage);
  if (res.ok) {
    mode = mode === "taMgr+cmd" ? "taMgr+hover+preload" : "hover+preload";
  } else {
    const firstErr = res.err;
    res = cmdResult(dim, `tickingarea add ${x0} ${FLOOR} ${z0} ${x1} ${FLOOR} ${z1} ${name}`, stage + ":nopreload");
    if (res.ok) mode = mode === "taMgr+cmd" ? "taMgr+hover+cmd" : "hover+cmd";
    else res = { ...res, err: firstErr || res.err || mgrErr };
  }
  return { ...res, mode };
};

function restoreHome(player, dim) {
  if (!player || player.dimension.id !== ZOO_ID) return;
  let h; try { h = JSON.parse(player.getDynamicProperty(HOME_KEY)); } catch {}
  if (!h || isZoo(h.d)) return;
  let backDim, to;
  try { backDim = world.getDimension(String(h.d).replace("minecraft:", "")); to = { x: h.x, y: h.y, z: h.z }; } catch {}
  if (!backDim) return;
  try {
    player.teleport(to, { dimension: backDim });
    player.addEffect("slow_falling", 100, { showParticles: false });
  } catch (e) { warnOnce("zoo-rollback", e); }
}

function readJsonProp(key, fallback) {
  try {
    const v = world.getDynamicProperty(key);
    return typeof v === "string" ? JSON.parse(v) : fallback;
  } catch { return fallback; }
}
function getPendingTiles() {
  const list = readJsonProp(PENDING_KEY, []);
  return Array.isArray(list) ? list : [];
}
/** A piece of Nature stands as it is to be today. */
export const zooStands = (tile) => !building && world.getDynamicProperty(BUILT_KEY) === signature() && !getPendingTiles().some((t) => `${t}` === `${tile}`);
export function zooPendingCount() { return getPendingTiles().length; }

function tileDistSq([tx, tz], x, z) {
  const dx = tx + TILE / 2 - x, dz = tz + TILE / 2 - z;
  return dx * dx + dz * dz;
}

/** What a broken-off fight of Humbaba still wants to put back (humbaba.js) is not put back into ground that is laid anew. */
export function forgetStones(id, half = Infinity) {
  const all = readJsonProp("qol:humbaba_undo", {}); if (!all[id]) return;
  const left = all[id].filter(([x, , z]) => Math.abs(x) > half || Math.abs(z) > half); if (left.length) all[id] = left; else delete all[id];
  world.setDynamicProperty("qol:humbaba_undo", JSON.stringify(all));
}

/** Builds ONLY the Hub tile [-32,-32] first so the player enters fast; outer tiles stream sequentially in zooTick. */
function buildHubFirst(dim, p, player, done, fail) {
  const ops = buildingsOf(p), now = land(p).map(({ x0, x1, z0, z1 }) => ({ x0, x1, z0, z1 })), all = [...now, ...oldLand()];
  const queue = tiles(all).sort((a, b) => tileDistSq(a, 0, 0) - tileDistSq(b, 0, 0));
  const hubTile = queue[0]; forgetStones(ZOO_ID, HALF);
  const rest = queue.slice(1);
  world.setDynamicProperty(SIZE_KEY, JSON.stringify(all));          // if the game closes halfway, the next build still clears all of it
  world.setDynamicProperty(OLD_KEY, JSON.stringify(all));
  world.setDynamicProperty(PENDING_KEY, JSON.stringify(rest));
  world.setDynamicProperty(TOTAL_KEY, queue.length); world.setDynamicProperty("qol:isle_zoo_light", undefined);      // its lamps come after the ground again (zoo_isle.js)
  unload(dim);
  const [x, z] = hubTile, far = [x + TILE - 1, z + TILE - 1];
  const hx = x + TILE / 2 + 0.5, hz = z + TILE / 2 + 0.5;
  buildHover = { player, dim, x: hx, y: WAIT_Y + 1, z: hz, tileIdx: 1, tileTotal: queue.length, phase: "loading hub", detail: "0/4 · 0s", startTick: system.currentTick };
  try { player.teleport({ x: hx, y: WAIT_Y + 1, z: hz }, { dimension: dim }); } catch (e) { recordErr("hover-tp", e); }
  try { player.addEffect("slow_falling", 200, { showParticles: false }); } catch {}
  bar(player, `§bZoo §fhub 1/${queue.length} §7· loading (0/4 · 0s)`);
  const area = addArea(dim, x, z, far[0], far[1], AREA, "tile-ta");
  markStage("tile-load", {
    loadMode: area.mode,
    tile: { i: 1, n: queue.length, x, z, farX: far[0], farZ: far[1], corners: [0, 0, 0, 0], tries: 0, elapsed: 0, taOk: area.ok, taErr: area.ok ? "" : area.err },
  });
  const pts = [[x, z], [far[0], z], [x, far[1]], far];
  whenLoaded(dim, pts, () => {
    if (!building) return;
    system.runTimeout(() => {   // a moment for saved animals to load
      if (!building) return;
      markStage("tile-build");
      if (buildHover) { buildHover.phase = "placing hub"; buildHover.detail = "preparing"; }
      try {
        for (const m of dim.getEntities({})) if (m.location.x >= x && m.location.x < x + TILE && m.location.z >= z && m.location.z < z + TILE && m.getTags().some(exhibitTag)) m.remove();
      } catch (e) { warnOnce("zoo-old-animals", e); recordErr("old-animals", e); }
      rushJob((function* () {
        laying = hubTile; lift();
        try {
          const onProg = (dCount, tot, fCount, fErr) => {
            markStage("tile-build", { build: { done: dCount, total: tot, fail: fCount, firstErr: fErr } });
            if (buildHover) buildHover.detail = `${dCount}/${tot}`;
            bar(player, `§bZoo §fhub §7· placing ${dCount}/${tot}`);
          };
          yield* buildTile(dim, hubTile, p, ops, all, onProg);
          unload(dim);
          if (!rest.length) {
            forget(all.filter((r) => !now.some((n) => r.x0 >= n.x0 && r.x1 <= n.x1 && r.z0 >= n.z0 && r.z1 <= n.z1)));
            world.setDynamicProperty(SIZE_KEY, JSON.stringify(now));
            world.setDynamicProperty(OLD_KEY, "");
            world.setDynamicProperty(PENDING_KEY, "[]");
          }
          setDown(dim); done(rest.length);
        } catch (e) { fail("tile-build", e); }
      })());
    }, 20);
  }, (cs, tries) => {
    const sec = Math.round((tries * 5) / 20);
    markStage("tile-load", { tile: { corners: cs, tries, elapsed: sec } });
    fail("tile-load", `hub tile (${x},${z}) did not load (${cs.filter(Boolean).length}/4 corners after ${sec}s)`);
  }, {
    maxTries: LOAD_MAX_TRIES,
    onPoll: (cs, tries) => {
      const sec = Math.round((tries * 5) / 20);
      const cnt = cs.filter(Boolean).length;
      markStage("tile-load", { tile: { corners: cs, tries, elapsed: sec } });
      if (buildHover) buildHover.detail = `${cnt}/4 · ${sec}s`;
    },
  });
}

// ---- nobody falls or is walled in where the ground is laid anew
let laying;                              // the tile whose ground is open just now
const lifted = new Map();                // player id -> { player, x, z }: who stood or walked there. He hovers over it until he can be set down again
const inTile = ([x, z], l, more = 0) => l.x >= x - more && l.x < x + TILE + more && l.z >= z - more && l.z < z + TILE + more;
function lift() {
  if (!laying) return;
  for (const q of world.getAllPlayers()) try { if (q.dimension.id === ZOO_ID && !lifted.has(q.id) && !q.isFlying && q.id !== buildHover?.player?.id && inTile(laying, q.location, 1)) { lifted.set(q.id, { player: q, x: q.location.x, z: q.location.z }); say(q, "§bThe ground here is laid anew. §7You hover over it for a moment."); } } catch {}
  for (const [id, h] of lifted) try { if (!h.player.isValid) { lifted.delete(id); continue; } h.player.teleport({ x: h.x, y: WAIT_Y + 1, z: h.z }); } catch { lifted.delete(id); }
}
function setDown(dim) {
  laying = undefined;
  for (const [id, h] of lifted) { lifted.delete(id); try { let y = WAIT_Y; while (y > FLOOR - 20 && free(dim.getBlock({ x: Math.floor(h.x), y, z: Math.floor(h.z) }))) y--; if (h.player.isValid) { h.player.teleport(y > FLOOR - 20 ? { x: h.x, y: y + 1, z: h.z } : SPOTS.hall, { dimension: dim }); h.player.addEffect("slow_falling", 60, { showParticles: false }); } } catch (e) { warnOnce("zoo-set-down", e); } }
}
const free = (b) => !b || b.isAir || b.isLiquid || /light_block|sign|torch|lantern|chain|vine|grass|fern|bush|leaves|flower|carpet|button|ladder|scaffolding/.test(b.typeId);
/** He came back to ground that is another one now: his head is in a block, or under his feet there is nothing for a long way. */
export function misplaced(p) {
  if (p.isFlying || p.isGliding) return false;
  const l = p.location, at = (dy) => p.dimension.getBlock({ x: Math.floor(l.x), y: Math.floor(l.y + dy), z: Math.floor(l.z) });
  return !free(at(1.5)) || [-0.1, -1, -2, -3, -4].every((dy) => { const b = at(dy); return free(b) && !b?.isLiquid; });
}
const sound = new Map();                 // player id -> the zoo of today in which he was found to stand well
function settle(inside, pending) {
  for (const id of sound.keys()) if (!inside.some((q) => q.id === id)) sound.delete(id);
  for (const q of inside) try {
    if (sound.get(q.id) === signature() || lifted.has(q.id) || pending.some((t) => inTile(t, q.location)) || !loadedAt(q.dimension, Math.floor(q.location.x), Math.floor(q.location.z))) continue;
    sound.set(q.id, signature()); if (misplaced(q)) { goTo(q, q.dimension, "hall"); say(q, "§7The zoo was built anew while you were away: here is its plaza."); }
  } catch (e) { warnOnce("zoo-settle", e); }
}

let ahead;                               // the tile after this one, already loading: { tile, name }
export const dropArea = (dim, name) => { try { world.tickingAreaManager?.removeTickingArea?.(name); } catch {} mgrAreas.delete(name); try { dim.runCommand(`tickingarea remove ${name}`); } catch {} };
function streamNextTile(dim, inside, p, pending) {
  const spots = inside.map((pl) => spotOf(pl)), score = (t) => Math.min(...spots.map((s) => rank(t[0], t[1], TILE, s)));
  const inOrder = pending.map((t) => [score(t), t]).sort((a, b) => a[0] - b[0]).map((e) => e[1]), tile = inOrder[0], next = inOrder[1];
  const [x, z] = tile, far = [x + TILE - 1, z + TILE - 1];
  const ops = buildingsOf(p);
  const now = land(p).map(({ x0, x1, z0, z1 }) => ({ x0, x1, z0, z1 }));
  const old = readJsonProp(OLD_KEY, now);
  const total = Number(world.getDynamicProperty(TOTAL_KEY)) || pending.length;
  streamBusy = true;
  streamTile = tile;
  if (ahead && `${ahead.tile}` !== `${tile}`) { dropArea(dim, ahead.name); ahead = undefined; }
  const waiting = !!ahead, areaName = ahead?.name ?? `${AREA}2`; ahead = undefined;
  const cleanup = () => {
    if (laying) setDown(dim);
    dropArea(dim, areaName);
    streamBusy = false;
    streamTile = null;
  };
  if (!waiting) addArea(dim, x, z, far[0], far[1], areaName, "stream-ta");
  const pts = [[x, z], [far[0], z], [x, far[1]], far];
  whenLoaded(dim, pts, () => {
    if (!streamBusy) return;
    if (rushing() && next) { ahead = { tile: next, name: areaName === `${AREA}2` ? `${AREA}3` : `${AREA}2` }; addArea(dim, next[0], next[1], next[0] + TILE - 1, next[1] + TILE - 1, ahead.name, "stream-ta-ahead"); }   // the game loads the next one meanwhile
    rushJob((function* () {
      laying = tile; lift();
      try {
        try {
          for (const m of dim.getEntities({})) if (m.location.x >= x && m.location.x < x + TILE && m.location.z >= z && m.location.z < z + TILE && m.getTags().some(exhibitTag)) m.remove();
        } catch (e) { recordErr("stream-old-animals", e); }
        yield* buildTile(dim, tile, p, ops, Array.isArray(old) && old.length ? old : now);
        const left = getPendingTiles().filter(([tx, tz]) => !(tx === x && tz === z));
        world.setDynamicProperty(PENDING_KEY, JSON.stringify(left));
        if (!left.length) {
          forget((Array.isArray(old) ? old : []).filter((r) => !now.some((n) => r.x0 >= n.x0 && r.x1 <= n.x1 && r.z0 >= n.z0 && r.z1 <= n.z1)));
          world.setDynamicProperty(SIZE_KEY, JSON.stringify(now));
          world.setDynamicProperty(OLD_KEY, "");
          for (const pl of world.getAllPlayers().filter((q) => q.dimension.id === ZOO_ID)) say(pl, "§aZoo island complete!");
        }
        cleanup();
      } catch (e) {
        recordErr("stream-build", e);
        cleanup();
      }
    })());
  }, (cs, tries) => {
    recordErr("stream-load", `tile (${x},${z}) timeout (${cs.filter(Boolean).length}/4 after ${Math.round((tries * 5) / 20)}s)`);
    cleanup();
  }, { maxTries: STREAM_MAX_TRIES });
}

/** The supply chests of an island, emptied and filled again on every visit. */
export function stock(dim, spots) {
  let at = 0; const missing = [];
  for (const ids of Object.values(supplies())) {
    for (let i = 0; i < ids.length; i += 27) {
      const spot = spots[at++];
      if (!spot) { warnOnce("zoo-chests", "more supplies than chests"); break; }
      const b = dim.getBlock(spot);
      if (!b) continue;
      if (b.typeId !== "minecraft:chest") b.setType("minecraft:chest");
      const c = b.getComponent("minecraft:inventory")?.container;
      if (!c) continue;
      c.clearAll?.();
      ids.slice(i, i + 27).forEach((id, slot) => {
        try {
          const item = new ItemStack(id, 1);
          item.amount = item.maxAmount ?? 1;
          c.setItem(slot, item);
        } catch { missing.push(id); }
      });
    }
  }
  if (missing.length) warnOnce("zoo-items", "not an item: " + missing.join(", "));
  return missing;
}

const failed = new Map();   // id -> why the game refused to spawn it
const centre = (e) => ({ x: e.spot.x, y: e.y, z: e.spot.z });
const CALM = "qolzoo_calm", TAME = "qolzoo_tame";
/** Exhibits hurt nobody, not each other and not a visitor. */
function calm(m) {
  try { m.addTag(CALM); } catch {}
  for (const fx of ["resistance", "weakness"]) try { m.addEffect(fx, 1000000, { amplifier: 255, showParticles: false }); } catch {}
}
// a sign takes about fifteen letters a line: a long name goes on two
const onSign = (title) => (/[\n§]/.test(title) || title.length < 14 ? plain(title) : plain(title).replace(/ (?=\S+$)/, "\n"));
function label(dim, x) {
  try { dim.getBlock(x.sign)?.getComponent("minecraft:sign")?.setText?.(onSign(x.title)); } catch (e) { warnOnce("zoo-sign", e); }
}
const loadedBoxes = (dim, boxes) => boxes.filter((e) => { const c = centre(e); return loadedAt(dim, Math.floor(c.x), Math.floor(c.z)); });
/** Says which loaded boxes are still empty, so he can pass it on. */
export function report(player, dim, p = plan(), boxes = p.boxes) {
  const loaded = loadedBoxes(dim, boxes);
  const empty = loaded.filter((e) => { try { return !dim.getEntities({ type: e.id, tags: [tagOf(e)] }).length; } catch { return true; } });
  const firstFailed = empty.find((e) => failed.has(e.id));
  markStage("mobs", {
    mobs: {
      total: p.boxes.length,
      loaded: loaded.length,
      empty: empty.map((e) => e.id),
      firstErr: firstFailed ? `${firstFailed.name}: ${failed.get(firstFailed.id)}` : "",
    },
  });
  if (!empty.length) return empty;
  let peaceful = false; try { peaceful = String(world.getDifficulty()) === "Peaceful"; } catch {}
  say(player, `§eEmpty boxes (${empty.length}): ${empty.map((e) => e.name).join(", ")}.`);
  if (peaceful) say(player, "§eThe world is on Peaceful, which removes hostile animals. Switch to Easy and open the zoo again.");
  if (firstFailed) say(player, `§7First error (${firstFailed.name}): ${failed.get(firstFailed.id)}`);
  return empty;
}
/** A new one, or a young one that has grown up, is put to its box's size. */
function resize(m, stage = "adult") {
  try { const now = m.getProperty("qol:stage"); if (now !== undefined && now !== STAGE_NO[stage]) m.triggerEvent("qol:" + stage); } catch {}
}
const placed = new Map(), moving = new Set();                                  // entity id -> how a figure was put; the tags of those that play their moves
const facingTag = (e) => `qol_facing:${e.still.yaw}`;
const yawOff = (m, yaw) => { try { const r = m.getRotation?.(); return r ? Math.abs((((r.y - yaw + 540) % 360) - 180)) > 1 : false; } catch { return false; } };
/** A diorama's figure: its pose, coat and size, turned the way the scene wants it. Written once; it moves by itself on the screen of whoever stands near. */
function setStill(m, e) {
  const s = e.still, as = [s.pose, s.coat, s.age, s.yaw].join();
  try {
    if (!moving.has(tagOf(e)) && m.getProperty("qol:show")) m.setProperty("qol:show", 0);      // the game was closed in the middle of a move
    if (placed.get(m.id) === as && !yawOff(m, s.yaw)) return;
    m.setProperty("qol:pose", s.pose); m.setProperty("qol:coat", s.coat); if (s.age) m.triggerEvent("qol:" + s.age); m.setRotation({ x: 0, y: s.yaw });
    if (placed.size > 500) placed.clear();
    placed.set(m.id, as);
  } catch (err) { warnOnce("zoo-still", err); }
}
/** The star of a room plays its moves one after another, then rests again. false: no figure there, or it is at it already. */
export function seeMove(dim, e) {
  const star = e.members[0], tag = tagOf(star), secs = e.still && STILLS[star.id.replace("qol:still_", "")].show;
  if (!secs || moving.has(tag)) return false;
  let m; try { m = dim.getEntities({ type: star.id, tags: [tag] })[0]; } catch {}
  if (!m) return false;
  moving.add(tag);
  const step = (i) => {
    const more = i < secs.length;
    try { if (!m.isValid) return moving.delete(tag); m.setProperty("qol:show", more ? i + 1 : 0); } catch (err) { moving.delete(tag); return warnOnce("zoo-move", err); }
    if (more) system.runTimeout(() => step(i + 1), Math.round(secs[i] * 20)); else moving.delete(tag);
  };
  step(0);
  return true;
}
/** Every box has its animal: missing ones are spawned (named, so they never despawn), extra ones removed. */
export function populate(dim, p = plan(), boxes = loadedBoxes(dim, p.boxes)) {
  for (const x of [...p.rooms, ...p.rooms.flatMap((r) => r.labels ?? []), ...p.safari, ...p.plates]) label(dim, x);
  for (const e of boxes) {
    const tag = tagOf(e);
    let have = []; try { have = dim.getEntities({ type: e.id, tags: [tag] }); } catch {}
    for (const extra of have.slice(1)) { try { extra.remove(); } catch {} }
    if (have.length) {
      if (e.still) {
        const fTag = facingTag(e);
        if (have[0].hasTag?.(fTag) !== false) { setStill(have[0], e); continue; }
        try { have[0].remove(); } catch {}                                      // pre-fix figure spawned without initialRotation: respawn once facing the visitor
      } else { calm(have[0]); resize(have[0], e.stage); continue; }
    }
    try {
      const m = e.still ? dim.spawnEntity(e.id, centre(e), { initialRotation: e.still.yaw }) : dim.spawnEntity(e.id, centre(e));
      m.addTag(tag); m.nameTag = e.name;
      if (e.still) { m.addTag(facingTag(e)); system.run(() => setStill(m, e)); continue; }
      calm(m);
      system.run(() => resize(m, e.stage));
    } catch (err) { failed.set(e.id, String(err?.message ?? err)); warnOnce("zoo-spawn-" + e.id, err); recordErr("spawn", err); }
  }
}

// Only the animals near somebody exist (his idea, 2026-12-29): an exhibit fills as you come close and empties when everyone is far.
export const NEAR_IN = 26, NEAR_OUT = 40;
const gap = (e, q) => Math.hypot(Math.max(e.x0 - q.x, 0, q.x - e.x1), Math.max(e.z0 - q.z, 0, q.z - e.z1), e.y - q.y);
/** The boxes of every exhibit within `range` blocks of any of these places. */
export const nearBoxes = (p, places, range = NEAR_IN) => [...p.rooms, ...p.safari].filter((e) => places.some((q) => gap(e, q) < range)).flatMap((e) => e.members);
const OTHERS = /^qolzoo_(calm|tame|settler_.*)$/;      // tags of what is not an exhibit: each has its own keeper
/** Fills the near ones, empties the far ones. The band between the two ranges stays as it is. */
export function tend(dim, p, places, open = () => true) {
  const keep = new Set(nearBoxes(p, places, NEAR_OUT).map(tagOf)), mine = new Map(p.boxes.map((e) => [tagOf(e), e]));
  // gone as well: what an older zoo put up and this one does not know. It can come back with its chunk after the rebuild has passed, and stood there for ever
  const old = (t) => LEFT.has(t) || (t.startsWith("qolzoo_") && !mine.has(t) && !OTHERS.test(t) && !p.keeps?.includes(t));
  // a figure's tag is its room and number: the room may have changed hands since, or its floor moved
  const stray = (m, e) => e.still && (m.typeId !== e.id || Math.hypot(m.location.x - e.spot.x, m.location.y - e.y, m.location.z - e.spot.z) > 1.5);
  try { for (const m of dim.getEntities({})) if (m.getTags().some((t) => (mine.has(t) && (!keep.has(t) || stray(m, mine.get(t)))) || old(t))) m.remove(); } catch (e) { warnOnce("zoo-far", e); }
  populate(dim, p, loadedBoxes(dim, nearBoxes(p, places)).filter(open));
}

// ---- going in and out
const busy = new Set();
let building = false;
let buildHover = null;
let streamBusy = false;
let streamTile = null;
const dimension = () => { try { return world.getDimension(ZOO_ID); } catch { return undefined; } };
const cmdResult = (dim, c, stage = "cmd") => {
  try {
    const res = dim.runCommand(c);
    return { ok: true, count: res?.successCount ?? 1, err: "" };
  } catch (e) {
    const msg = String(e?.message ?? e);
    warnOnce("zoo-command-" + stage, e);
    recordErr(stage, msg);
    return { ok: false, count: 0, err: msg };
  }
};
const cmd = (dim, c) => cmdResult(dim, c, "zoo-command");
const SPOTS = { hall: { x: 0.5, y: FLOOR + 1, z: 0.5 }, yard: { x: 29.5, y: FLOOR + 1, z: 29.5 } };
function goTo(player, dim, where) {
  player.teleport(SPOTS[where], { dimension: dim });
}
const VISITS = ["visit0", "visit1", "visit2"];
const unload = (dim) => {
  ahead = undefined;
  for (const name of [...mgrAreas]) {
    if (!name.startsWith(AREA) || VISITS.some((v) => name === AREA + v)) continue;   // another island's (zoo_isle.js), or somebody is on the way there
    try { world.tickingAreaManager?.removeTickingArea?.(name); } catch {}
    mgrAreas.delete(name);
  }
  for (const n of ["", 0, 1, 2, 3, 4, 5, "probe"]) { try { dim.runCommand(`tickingarea remove ${AREA}${n}`); } catch {} }
};
/** While someone visits, the plaza stays ticking; the rest is loaded by whoever walks there. */
const keepHub = (dim) => {
  unload(dim);
  const a0 = addArea(dim, -24, -24, 23, 23, `${AREA}0`, "hub-ta0");
  markStage("hub-load", { loadMode: a0.mode, hub: { ta0Err: a0.ok ? "" : a0.err } });
};

export const isZooBuilding = () => building;
/** On the way in. */
export const isEntering = (id) => busy.has(id);
export const zooStatus = () => ({
  building,
  busyCount: busy.size,
  built: world.getDynamicProperty(BUILT_KEY) === signature(),
  pending: getPendingTiles().length,
  streaming: streamBusy,
  lastDiag: getLastDiag(),
});

export function cancelZooBuild(player) {
  const had = building || busy.size > 0 || streamBusy;
  const dim = dimension();
  const hoverPlayer = buildHover?.player ?? player;
  building = false; if (laying && dim) setDown(dim);
  buildHover = null;
  streamBusy = false;
  streamTile = null;
  busy.clear();
  if (dim) {
    unload(dim);
    try { dim.runCommand(`fill -2 ${WAIT_Y} -2 2 ${WAIT_Y} 2 air`); } catch {}
  }
  if (hoverPlayer) restoreHome(hoverPlayer, dim);
  finishDiag(false, "cancelled by user");
  if (player) say(player, had ? "§eZoo build cancelled and reset." : "§7No zoo build is running.");
  return had;
}

export function runZooProbe(player, onDone) {
  const dim = dimension();
  startDiag(player, dim, { stage: "probe-init" });
  if (!dim) {
    finishDiag(false, "dimension qol:zoo missing (needs 26.50+)");
    say(player, "§cProbe failed: dimension qol:zoo missing.");
    onDone?.();
    return false;
  }
  let taList = "";
  try {
    const r = dim.runCommand("tickingarea list all-dimensions");
    taList = String(r?.statusMessage ?? `ok(${r?.successCount ?? 0})`);
  } catch (e) {
    taList = "err: " + String(e?.message ?? e).slice(0, 120);
    recordErr("probe-list", e);
  }
  markStage("probe-area", { taList });
  bar(player, "§bZoo probe §7· checking 1 chunk...");
  const area = addArea(dim, 0, 0, 15, 15, `${AREA}probe`, "probe-ta");
  markStage("probe-wait", {
    loadMode: area.mode,
    tile: { i: 1, n: 1, x: 0, z: 0, farX: 15, farZ: 15, corners: [0, 0, 0, 0], tries: 0, elapsed: 0, taOk: area.ok, taErr: area.ok ? "" : area.err },
  });
  whenLoaded(dim, [[0, 0]], (cs, tries) => {
    const sec = Math.round((tries * 5) / 20);
    try { dim.runCommand(`tickingarea remove ${AREA}probe`); } catch {}
    mgrAreas.delete(`${AREA}probe`);
    markStage("probe-done", { tile: { corners: [cs[0], 0, 0, 0], tries, elapsed: sec } });
    finishDiag(true, `probe loaded chunk in ${sec}s (${area.mode})`);
    say(player, `§aZoo probe OK §7(${sec}s, mode=${area.mode}).`);
    onDone?.();
  }, (cs, tries) => {
    const sec = Math.round((tries * 5) / 20);
    try { dim.runCommand(`tickingarea remove ${AREA}probe`); } catch {}
    mgrAreas.delete(`${AREA}probe`);
    markStage("probe-timeout", { tile: { corners: [cs[0], 0, 0, 0], tries, elapsed: sec } });
    finishDiag(false, `probe chunk did not load in ${sec}s (${area.ok ? "ta ok" : "ta err: " + area.err})`);
    say(player, `§cZoo probe failed §7(${sec}s). Open Diagnostics for JSON.`);
    onDone?.();
  }, { maxTries: 20 });
  return true;
}

export function zooEnter(player, where = "hall", rebuild = false) {
  const dim = dimension();
  if (!dim) {
    startDiag(player, null, { stage: "dim" });
    finishDiag(false, "dimension qol:zoo missing (needs 26.50+)");
    say(player, "§cThe zoo needs Minecraft 26.50 or newer.");
    return false;
  }
  if (busy.has(player.id)) return false;
  if (building) { say(player, "§7The zoo is being built, try again in a moment (or Menu > Zoo > Cancel Stuck Build)."); return false; }
  const p = plan(), sig = signature(), fresh = rebuild || world.getDynamicProperty(BUILT_KEY) !== sig;
  if (!fresh && player.dimension.id === ZOO_ID) { goTo(player, dim, where); return true; }
  busy.add(player.id);
  startDiag(player, dim, { stage: fresh ? "enter-build" : "enter-open" });
  // remember the way back, once, before the first step inside
  if (!isZoo(player.dimension.id)) { const l = player.location; player.setDynamicProperty(HOME_KEY, JSON.stringify({ d: player.dimension.id, x: l.x, y: l.y, z: l.z })); }
  say(player, fresh ? "§7Building the zoo, please stay put (hovering above each part)..." : "§7Opening the zoo...");
  const fail = (stage, e) => {
    const reason = String(e?.message ?? e ?? "unknown error");
    building = false; if (laying) setDown(dim);
    buildHover = null;
    busy.delete(player.id);
    unload(dim);
    try { dim.runCommand(`fill -2 ${WAIT_Y} -2 2 ${WAIT_Y} 2 air`); } catch {}
    recordErr(stage, reason);
    markStage(stage);
    finishDiag(false, reason);
    restoreHome(player, dim);
    warnOnce("zoo-build", `${stage}: ${reason}`);
    say(player, `§cZoo failed [${stage}]: ${reason}. §7Open §eMenu > Zoo > Diagnostics §7to view or copy JSON.`);
  };
  const arrive = () => {
    try {
      markStage("arrive");
      goTo(player, dim, where);
      system.runTimeout(() => {
        try { tend(dim, p, [SPOTS[where]]); } catch (e) { warnOnce("zoo-populate", e); recordErr("populate", e); }
        busy.delete(player.id);
        system.runTimeout(() => {
          if (player.dimension.id === ZOO_ID) {
            const empty = report(player, dim, p, nearBoxes(p, [player.location]));
            finishDiag(true, empty.length ? `loaded with ${empty.length} empty boxes` : "ok");
          } else {
            finishDiag(true, "loaded");
          }
        }, 60);
      }, 60);   // wait for the saved animals to load first
      say(player, "§a§oWelcome to Nature. §r§7The pavilion on the plaza leads down to the living animals. Mountain and cliffs lie north-east, the woods north-west, the lake south-west, and past the island: Overworld north-west, Nether south-west, Mars north-east, End south-east. Every other place: Zoo Map.");
    } catch (e) { fail("arrive", e); }
  };
  const open = () => {
    keepHub(dim);
    whenLoaded(dim, [[0, 0], [-11, 9], [11, -9]], () => {
      markStage("hub-load", { hub: { corners: [1, 1, 1] } });
      arrive();
    }, (cs, tries) => {
      const sec = Math.round((tries * 5) / 20);
      markStage("hub-load", { hub: { corners: cs, tries } });
      fail("hub-load", `the hub did not load (${cs.filter(Boolean).length}/3 corners after ${sec}s)`);
    }, {
      maxTries: LOAD_MAX_TRIES,
      onPoll: (cs, tries) => markStage("hub-load", { hub: { corners: cs, tries } }),
    });
  };
  if (!fresh) { open(); return true; }
  building = true;
  // inside already (a rebuild): wait on a glass pad above everything that is cleared
  if (player.dimension.id === ZOO_ID) { cmd(dim, `fill -2 ${WAIT_Y} -2 2 ${WAIT_Y} 2 glass`); try { player.teleport({ x: 0.5, y: WAIT_Y + 1, z: 0.5 }, { dimension: dim }); } catch {} }
  system.runTimeout(() => buildHubFirst(dim, p, player, (leftCount) => {
    building = false;
    buildHover = null;
    world.setDynamicProperty(BUILT_KEY, sig);
    if (leftCount > 0) say(player, `§bZoo hub ready! §7The other ${leftCount} island tile(s) will build sequentially as you explore.`);
    open();
    system.runTimeout(() => cmd(dim, `fill -2 ${WAIT_Y} -2 2 ${WAIT_Y} 2 air`), 100);
  }, fail), 5);
  return true;
}
/** The nearest place to `to` where somebody can stand: firm below, free for feet and head, in no room. */
function footing(dim, to, p) {
  const free = (b) => b && (b.isAir || /light_block/.test(b.typeId)), x0 = Math.floor(to.x), z0 = Math.floor(to.z), spots = [];
  for (let x = -2; x <= 2; x++) for (let z = -2; z <= 2; z++) for (let y = -2; y <= 2; y++) spots.push([x, y, z]);
  for (const [x, y, z] of spots.sort((a, b) => Math.hypot(...a) - Math.hypot(...b))) {
    const l = { x: x0 + x + 0.5, y: to.y + y, z: z0 + z + 0.5 }, under = dim.getBlock({ ...l, y: l.y - 1 });
    if (!under || free(under) || under.isLiquid || !free(dim.getBlock(l)) || !free(dim.getBlock({ ...l, y: l.y + 1 }))) continue;
    if (!p.rooms.some((e) => Math.abs(l.y - e.y) < 5 && l.x > e.x0 && l.x < e.x1 && l.z > e.z0 && l.z < e.z1)) return x || z ? l : { ...l, x: to.x, z: to.z };
  }
}
const visits = new Set();                                                       // who is on the way
const trips = new Map();                                                        // slot -> { dim, over }: the land at the end of each trip, over all islands
/** Loads the land at the end of a trip, under a name of its own. Gives what lets go of it once he is there (call it once), or nothing while every slot is somebody else's trip: ask again. */
export function tripHold(dim, x0, z0, x1, z1) {
  const slot = VISITS.find((v) => !trips.has(v)) ?? VISITS.find((v) => trips.get(v).over); if (!slot) return;
  if (trips.has(slot)) dropArea(trips.get(slot).dim, AREA + slot);
  dropArea(dim, AREA + slot);                                                   // a game closed on the way keeps its areas
  const t = { dim }; trips.set(slot, t); addArea(dim, x0, z0, x1, z1, AREA + slot, "trip-ta");
  return () => { t.over = true; system.runTimeout(() => { if (trips.get(slot) !== t) return; trips.delete(slot); dropArea(dim, AREA + slot); }, 100); };   // his own view keeps the land by then
}
/** Takes a visitor to a place of the zoo and turns them to `look`, as soon as the land there is loaded; until then they stay where they are. done(why): undefined when they have arrived, else "building", "busy" or "lost". */
export function zooVisit(player, { to, look }, done) {
  const dim = dimension();
  if (!dim || player.dimension.id !== ZOO_ID) return done("lost");
  if (building || getPendingTiles().some(([x, z]) => to.x >= x && to.x < x + TILE && to.z >= z && to.z < z + TILE)) return done("building");
  if (busy.has(player.id) || visits.has(player.id)) return done("busy");
  const near = [-6, 6].flatMap((x) => [-6, 6].map((z) => [Math.floor(to.x) + x, Math.floor(to.z) + z])), here = near.every(([x, z]) => loadedAt(dim, x, z));
  const letGo = here ? () => {} : tripHold(dim, near[0][0], near[0][1], near[3][0], near[3][1]); if (!letGo) return done("busy");
  visits.add(player.id);
  const end = (why) => { visits.delete(player.id); letGo(); done(why); };
  whenLoaded(dim, near, () => {
    try {
      if (!player.isValid || player.dimension.id !== ZOO_ID) return end("lost");
      const at = footing(dim, to, plan()); if (!at) return end("lost");
      const dx = look.x - at.x, dy = look.y - at.y - 1.62, dz = look.z - at.z;
      player.teleport(at, { dimension: dim, rotation: { x: -Math.atan2(dy, Math.hypot(dx, dz)) * 180 / Math.PI, y: Math.atan2(-dx, dz) * 180 / Math.PI } });
      end();
    } catch (e) { warnOnce("zoo-visit", e); end("lost"); }
  }, () => end("lost"));
}
export function zooLeave(player) {
  if (!isZoo(player.dimension.id)) { say(player, "§7You are not in the zoo."); return false; }
  let h; try { h = JSON.parse(player.getDynamicProperty(HOME_KEY)); } catch {}
  let dim, to;
  try { if (h) { dim = world.getDimension(h.d.replace("minecraft:", "")); to = { x: h.x, y: h.y, z: h.z }; } } catch {}
  if (!dim) { dim = world.getDimension("overworld"); const s = world.getDefaultSpawnLocation(); to = { x: s.x + 0.5, y: s.y > 320 ? 100 : s.y, z: s.z + 0.5 }; }
  try { player.teleport(to, { dimension: dim }); } catch (e) { warnOnce("zoo-leave", e); return false; }
  return true;
}
/** While someone builds, keeps them hovering and refreshes the progress bar. Streams pending outer tiles sequentially, then terrain. */
export function zooTick(tick) {
  if (tick % 4 === 0) lift();
  if (building && buildHover) {
    const h = buildHover;
    rushHeld(h.player.id); rushNeed(getPendingTiles().length + 1, "the zoo", 99);
    if (tick % 4 === 0) {
      try { h.player.teleport({ x: h.x, y: h.y, z: h.z }, { dimension: h.dim }); } catch {}
    }
    if (tick % 20 === 0) {
      try { h.player.addEffect("slow_falling", 120, { showParticles: false }); } catch {}
    }
    if (tick % 10 === 0) {
      bar(h.player, `§bZoo §f${h.tileIdx}/${h.tileTotal} §7· ${h.phase} (${h.detail})`);
    }
    return;
  }
  if ((tick % 10 !== 0 && !rushing()) || busy.size || building) return;
  const dim = dimension();
  if (!dim) return;
  const inside = world.getAllPlayers().filter((p) => p.dimension.id === ZOO_ID);
  if (!inside.length) { unload(dim); return; }
  if (world.getDynamicProperty(BUILT_KEY) !== signature()) return;
  const p = plan();
  const pending = getPendingTiles();
  settle(inside, pending);
  if (pending.length) {
    rushNeed(pending.length, "the zoo", pending.length * 16);
    const total = Number(world.getDynamicProperty(TOTAL_KEY)) || pending.length;
    const doneCount = Math.max(0, total - pending.length);
    if (tick % 40 === 0) tend(dim, p, inside.map((q) => q.location), (e) => { const c = centre(e); return !pending.some(([x, z]) => c.x >= x && c.x < x + TILE && c.z >= z && c.z < z + TILE); });   // animals where the ground is finished
    if (streamBusy) {
      if (tick % 20 === 0 && !rushing()) {
        for (const pl of inside) bar(pl, `§bZoo §7expanding island (${doneCount}/${total})`);
      }
      return;
    }
    streamNextTile(dim, inside, p, pending);
    return;
  }
  try { terrainTick(dim, inside, p); } catch (e) { warnOnce("zoo-terrain", e); }
  if (tick % 40 !== 0) return;
  tend(dim, p, inside.map((q) => q.location));
  try { tendSettlers(dim, inside.map((q) => q.location), NEAR_IN, NEAR_OUT, (x, z) => isDone(Math.floor(x / 64), Math.floor(z / 64))); } catch (e) { warnOnce("zoo-settlers", e); }
}
export const zooForget = (id) => {
  lifted.delete(id); sound.delete(id);
  busy.delete(id);
  if (buildHover?.player?.id === id) buildHover = null;
};

/** The room of this dimension whose pedestal has its button here. */
export const roomAt = (at, dimId) => planIn(dimId)?.rooms.find((e) => e.button.x === at.x && e.button.y === at.y && e.button.z === at.z);
// ---- a tame one of the animal of a room, beside whoever asks, replacing the last one they had
const HIS = "qol_tame_of:";                                                     // + player id. Not "qolzoo_": tend() sweeps every such tag it does not know
const REACH = 7, AROUND = [];                                                   // steps from the visitor, nearest first
for (let x = -REACH; x <= REACH; x++) for (let z = -REACH; z <= REACH; z++) if (Math.hypot(x, z) <= REACH) AROUND.push([x, z]);
AROUND.sort((a, b) => Math.hypot(...a) - Math.hypot(...b));
const PARTIAL = /slab|stairs|fence|wall|pane|bars|carpet|button|sign|plate|lantern|torch|chain|candle|door|ladder|rail|leaves|sapling|bush|fern|flower|(short|tall|dry)_grass|mushroom$|lily|cactus|magma|fire|barrier|snow_layer/;
/** A place beside a visitor for a body this wide and high: loaded, in sight of them, whole blocks under all of it, in no room. Nothing is loaded for it. whistle.js spotFor looks at one column only, too little for the big ones. */
function beside(p, wide, high, rooms) {
  const at = (x, y, z) => { try { return p.dimension.getBlock({ x, y, z }); } catch { return undefined; } }, free = (b) => !!b && (b.isAir || /light_block/.test(b.typeId));
  const firm = (b) => !!b && !free(b) && !b.isLiquid && b.isSolid !== false && !PARTIAL.test(b.typeId);
  const l = p.location, x0 = Math.floor(l.x), y0 = Math.floor(l.y + 0.01), z0 = Math.floor(l.z), half = wide / 2 + 0.1;
  for (const [dx, dz] of AROUND) for (const y of [y0, y0 - 1, y0 + 1, y0 - 2]) {
    const x = x0 + dx + 0.5, z = z0 + dz + 0.5, far = Math.hypot(x - l.x, z - l.z);
    if (far < half * Math.SQRT2 + 0.5 || !free(at(x, y, z)) || !firm(at(x, y - 1, z))) continue;
    if (rooms.some((e) => Math.abs(y - e.y) < 5 && x + half > e.x0 && x - half < e.x1 && z + half > e.z0 && z - half < e.z1)) continue;
    let fits = true;
    for (let a = Math.floor(x - half); fits && a <= Math.floor(x + half); a++) for (let b = Math.floor(z - half); fits && b <= Math.floor(z + half); b++) { fits = firm(at(a, y - 1, b)); for (let h = 0; fits && h < high; h++) fits = free(at(a, y + h, b)); }
    for (let t = 0.5; fits && t < far; t += 0.5) fits = free(at(l.x + (x - l.x) * t / far, Math.max(y, y0) + 1, l.z + (z - l.z) * t / far));
    if (fits) return { x, y, z };
  }
}
/** The last one goes only when the new one is there, alive and tame. True when an animal is on its way. */
export function tameAt(player, dim, at) {
  const x = roomAt(at, dim.id);
  if (!x || x.house === "gods") return false;                                        // nothing of that house ever wakes
  const star = x.members.find((m) => !m.stage) ?? x.members[0], pick = x.still ? { id: x.members[0].alive, name: plain(x.title) } : star, body = x.still ? x.members[0] : star;
  const his = HIS + player.id, mine = () => dim.getEntities({ tags: [his] }), keeps = () => { try { return mine().length ? " Your last one stays." : ""; } catch { return ""; } };
  const spot = beside(player, body.w ?? 1, body.h ?? 2, planIn(dim.id).rooms);
  if (!spot) { say(player, `§7No room for ${pick.name} beside you: stand on open ground and ask again.${keeps()}`); return false; }
  let m;
  const fail = (e) => { warnOnce("zoo-tame", e); try { m?.remove(); } catch {} say(player, `§c${pick.name} could not come: ${e?.message ?? e}.${keeps()}`); return false; };
  try { m = dim.spawnEntity(pick.id, spot); m.addTag(TAME); m.nameTag = `${pick.name} (yours)`; } catch (e) { return fail(e); }
  const there = () => { if (!m.isValid) throw new Error("it was gone at once"); }, mount = !!MOUNTS[pick.id];
  const wake = (tries) => system.run(() => {
    let tamed = false;
    try {
      there(); resize(m, "adult");
      const t = m.getComponent("minecraft:tameable");                                // comes with an event of its own: it may take a tick or two
      if (mount && !t && tries) return wake(tries - 1);
      if (mount && !t) throw new Error("it cannot be made tame");
      if (!mount && t) { t.tame(player); m.triggerEvent("qol:tamed"); tamed = true; }
      if (!mount && !tamed) calm(m);
    } catch (e) { return fail(e); }
    if (mount) tameMount(m, player);
    system.runTimeout(() => {                                                       // what an event changes in an animal shows some ticks later
      try {
        there(); if (mount && !m.getComponent("minecraft:is_tamed")) throw new Error("it did not become tame");
        const last = mine(); m.addTag(his);
        for (const old of last) try { old.remove(); } catch (e) { warnOnce("zoo-tame-old", e); }
      } catch (e) { return fail(e); }
      if (!mount) say(player, tamed ? `§a${pick.name} is yours, here beside you.` : `§7${pick.name} cannot be tamed: here is a harmless one beside you.`);
    }, 10);
  });
  wake(5);
  return true;
}
