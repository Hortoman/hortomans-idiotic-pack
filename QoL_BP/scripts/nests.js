// Natural anthills (2.25.0). The mounds are not crafted: the world is cut into regions, some of them get one mound, raised on natural ground when a
// player first comes near enough for it to be loaded. Walking up to a wild mound starts My ANTagonist from its mouth. Digging it is anthill.js.
import { world, system } from "@minecraft/server";
import { buildMound, seedAt } from "./anthill.js";
import { startEvent } from "./events.js";
import { getCfg } from "./config.js";
import { warnOnce } from "./util.js";

export const REGION = 320;       // at most one anthill per REGION x REGION blocks
export const SHARE = 0.6;        // how many regions have one
export const BUILD = 96;         // raised when a player is this close...
export const CLEAR = 20;         // ...but never this close (it must not pop up in front of you)
export const FOUND = 14;         // walking this close starts the event
const MAX_RECORDS = 600, MIN_Y = 39;
const KEY = "qol:nests", SALT = "qol:nest_salt";
const GROUND = /^(minecraft:)?(grass_block|podzol|coarse_dirt|dirt|mycelium|moss_block|sand|red_sand)$/;
// what may be on top around a mound without meaning somebody built here
const WILD = /^(minecraft:)?(grass_block|podzol|coarse_dirt|rooted_dirt|dirt|mycelium|moss_block|moss_carpet|mud|sand|red_sand|gravel|clay|stone|andesite|diorite|granite|sandstone|red_sandstone|snow|snow_layer|[a-z_]*terracotta|[a-z_]+_leaves|[a-z_]+_log|short_grass|tallgrass|tall_grass|fern|large_fern|double_plant|[a-z_]*flower|poppy|dandelion|[a-z_]*tulip|[a-z_]*orchid|allium|azure_bluet|oxeye_daisy|cornflower|lily_of_the_valley|lilac|rose_bush|peony|sunflower|dead_bush|sweet_berry_bush|brown_mushroom|red_mushroom|cactus|sugar_cane|pumpkin|melon_block|bamboo|vine)$/;

let cache;
export function loadNests() {
  if (cache) return cache;
  try { cache = JSON.parse(world.getDynamicProperty(KEY) ?? "{}"); } catch { cache = {}; }
  return cache;
}
function save() {
  const keys = Object.keys(cache);
  for (let i = 0; i < keys.length - MAX_RECORDS; i++) delete cache[keys[i]];
  try { world.setDynamicProperty(KEY, JSON.stringify(cache)); } catch (e) { warnOnce("nests-save", e); }
}
export function forgetNests() { cache = undefined; }
// scripts cannot read the world seed: a random number kept in the world makes each world different
function salt() {
  let s = world.getDynamicProperty(SALT);
  if (typeof s !== "number") { s = Math.floor(Math.random() * 1e9); try { world.setDynamicProperty(SALT, s); } catch { /* */ } }
  return s;
}
const hash = (rx, rz, n) => { let h = (seedAt(rx, rz) ^ salt() ^ Math.imul(n, 0x27d4eb2d)) >>> 0; h = Math.imul(h ^ (h >>> 15), 0x85ebca6b) >>> 0; h = Math.imul(h ^ (h >>> 13), 0xc2b2ae35) >>> 0; return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
// the spot the region's anthill wants, or null
export function siteOf(rx, rz) {
  if (hash(rx, rz, 1) >= SHARE) return null;
  return { x: rx * REGION + 40 + Math.floor(hash(rx, rz, 2) * (REGION - 80)), z: rz * REGION + 40 + Math.floor(hash(rx, rz, 3) * (REGION - 80)) };
}

const TRIES = [[0, 0], [9, 3], [-7, 8], [4, -11], [-10, -6], [14, -2], [-3, 15]];
// raise the mound at or near (x, z): a record, "unloaded" (try again later) or null (no good ground here)
export function raise(dim, x, z) {
  let unloaded = false;
  for (const [ox, oz] of TRIES) {
    const cx = x + ox, cz = z + oz;
    let ok = true, y = 0;
    for (let dx = -4; dx <= 4 && ok; dx += 2) for (let dz = -4; dz <= 4 && ok; dz += 2) {
      let top; try { top = dim.getTopmostBlock({ x: cx + dx, z: cz + dz }); } catch { top = undefined; }
      if (!top) { unloaded = true; ok = false; }
      else if (!WILD.test(top.typeId)) ok = false;
      else if (!dx && !dz) { if (GROUND.test(top.typeId) && top.y + 1 >= MIN_Y) y = top.y + 1; else ok = false; }
    }
    if (!ok) continue;
    const m = buildMound(dim, cx, y, cz);
    if (m) return { s: 1, x: m.x, y: m.y, z: m.z, o: m.open };
  }
  return unloaded ? "unloaded" : null;
}

const overworld = () => world.getAllPlayers().filter((p) => p.dimension.id === "minecraft:overworld");
const flat = (p, x, z) => Math.hypot(p.location.x - x, p.location.z - z);
export function nestStep() {
  const players = overworld();
  if (!players.length) return;
  const nests = loadNests();
  let changed = false;
  for (const p of players) {
    const px = Math.floor(p.location.x / REGION), pz = Math.floor(p.location.z / REGION);
    for (let rx = px - 1; rx <= px + 1; rx++) for (let rz = pz - 1; rz <= pz + 1; rz++) {
      const k = `${rx},${rz}`;
      let n = nests[k];
      if (!n) {
        const s = siteOf(rx, rz);
        if (!s || flat(p, s.x, s.z) > BUILD || players.some((q) => flat(q, s.x, s.z) < CLEAR)) continue;
        const r = raise(p.dimension, s.x, s.z);
        if (r === "unloaded") continue;
        n = nests[k] = r ?? { s: 0 }; changed = true;
      }
      // s: 1 wild, 2 found, 0 nothing here
      if (n.s !== 1 || flat(p, n.x, n.z) > FOUND || Math.abs(p.location.y - n.y) > 10) continue;
      if (getCfg(p).eventOff?.my_antagonist) continue;
      let top; try { top = p.dimension.getBlock({ x: n.x, y: n.y, z: n.z }); } catch { top = undefined; }
      if (!top) continue;
      if (top.typeId !== "qol:anthill_entrance") { n.s = 0; changed = true; continue; }   // somebody broke it
      if (startEvent(p, "my_antagonist", { auto: true, spot: { x: n.x, y: n.y, z: n.z, open: n.o } })) { n.s = 2; changed = true; }
    }
  }
  if (changed) save();
}

// the closest anthill that has not been found yet: a raised one, or a region that wants one (not yet raised)
export function nearestNest(x, z, reach = 6) {
  const nests = loadNests(), px = Math.floor(x / REGION), pz = Math.floor(z / REGION);
  let best = null;
  for (let rx = px - reach; rx <= px + reach; rx++) for (let rz = pz - reach; rz <= pz + reach; rz++) {
    const n = nests[`${rx},${rz}`];
    const s = n ? (n.s === 1 ? { x: n.x, z: n.z, raised: true } : null) : siteOf(rx, rz);
    if (!s) continue;
    const d = Math.hypot(s.x - x, s.z - z);
    if (!best || d < best.d) best = { x: s.x, z: s.z, d, raised: !!s.raised };
  }
  return best;
}
export function tellNearest(player) {
  const n = player.dimension.id === "minecraft:overworld" ? nearestNest(player.location.x, player.location.z) : null;
  if (!n) { player.sendMessage("§7No anthill to report (overworld only)."); return; }
  player.sendMessage(`§6Nearest anthill: §fx ${n.x}, z ${n.z} §7(${Math.round(n.d)} blocks)${n.raised ? "" : " §8It rises when you get close; bad ground can mean there is none."}`);
}

export function initNests() { system.runInterval(() => { try { nestStep(); } catch (e) { warnOnce("nests", e); } }, 40); }
