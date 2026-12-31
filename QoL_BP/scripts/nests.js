// Natural anthills. The world is cut into regions, some of them get one mound, raised on natural ground when a player first comes near enough for it
// to be loaded; its nest is then dug and filled by itself (anthill.js). The ant raid is a separate random event.
import { world, system } from "@minecraft/server";
import { digNest, seedAt, recordAt, nestRecords } from "./anthill.js";
import { nestDungeon, nestId, SIGN } from "./nest_plan.js";
import { registerDungeons } from "./dungeon_map.js";
import { REACH, buildMound, short } from "./mound.js";
import { warnOnce } from "./util.js";
import { timed } from "./ruler.js";

export const REGION = 320;       // at most one anthill per REGION x REGION blocks
export const SHARE = 0.6;        // how many regions have one
export const BUILD = 96;         // raised when a player is this close...
export const CLEAR = 20;         // ...but never this close (it must not pop up in front of you)
const MAX_RECORDS = 600, MIN_Y = 39;
const KEY = "qol:nests", SALT = "qol:nest_salt";
export const GROUND = /^(minecraft:)?(grass_block|podzol|coarse_dirt|dirt|mycelium|moss_block|sand|red_sand)$/;
// what may be on top around a mound without meaning somebody built here
export const WILD = /^(minecraft:)?(grass_block|podzol|coarse_dirt|dirt_with_roots|hardened_clay|deadbush|leaf_litter|bush|firefly_bush|short_dry_grass|tall_dry_grass|rooted_dirt|dirt|mycelium|moss_block|moss_carpet|mud|packed_mud|sand|red_sand|gravel|clay|stone|andesite|diorite|granite|sandstone|red_sandstone|snow|snow_layer|[a-z_]*terracotta|[a-z_]+_leaves|[a-z_]+_log|short_grass|tallgrass|tall_grass|fern|large_fern|double_plant|[a-z_]*flower|poppy|dandelion|[a-z_]*tulip|[a-z_]*orchid|allium|azure_bluet|oxeye_daisy|cornflower|lily_of_the_valley|lilac|rose_bush|peony|sunflower|dead_bush|sweet_berry_bush|brown_mushroom|red_mushroom|cactus|sugar_cane|pumpkin|melon_block|bamboo|vine)$/;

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
export const chance = (rx, rz, n) => { let h = (seedAt(rx, rz) ^ salt() ^ Math.imul(n, 0x27d4eb2d)) >>> 0; h = Math.imul(h ^ (h >>> 15), 0x85ebca6b) >>> 0; h = Math.imul(h ^ (h >>> 13), 0xc2b2ae35) >>> 0; return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
// the spot the region's anthill wants, or null
export function siteOf(rx, rz) {
  if (chance(rx, rz, 1) >= SHARE) return null;
  return { x: rx * REGION + 40 + Math.floor(chance(rx, rz, 2) * (REGION - 80)), z: rz * REGION + 40 + Math.floor(chance(rx, rz, 3) * (REGION - 80)) };
}

const TRIES = [[0, 0], [9, 3], [-7, 8], [4, -11], [-10, -6], [14, -2], [-3, 15]];
// the mound, its craters and its trail (buildMound) reach past the columns tested below: never raise half of one
function footprintLoaded(dim, x, y, z) {
  try { return [x - REACH - 1, x, x + REACH + 1].every((bx) => [z - REACH - 8, z, z + REACH + 8].every((bz) => !!dim.getBlock({ x: bx, y, z: bz })?.typeId)); } catch { return false; }
}
// raise the mound at or near (x, z): a record, "unloaded" (try again later) or null (no good ground here)
export function raise(dim, x, z) {
  let unloaded = false;
  for (const [ox, oz] of TRIES) {
    const cx = x + ox, cz = z + oz;
    let ok = true, y = 0;
    for (let dx = -4; dx <= 4 && ok; dx += 2) for (let dz = -4; dz <= 4 && ok; dz += 2) {
      // BUILD is farther than a phone's simulation distance: a column out there gives a block that throws once it is read.
      let top, type; try { top = dim.getTopmostBlock({ x: cx + dx, z: cz + dz }); type = top?.typeId; } catch { type = undefined; }
      if (!type) { unloaded = true; ok = false; }
      else if (!WILD.test(type)) ok = false;
      else if (!dx && !dz) { if (GROUND.test(type) && top.y + 1 >= MIN_Y) y = top.y + 1; else ok = false; }
    }
    // farther out, where craters, trail and other mouths go: nothing built there either (water is no matter)
    for (let dx = -28; dx <= 28 && ok; dx += 7) for (let dz = -28; dz <= 28 && ok; dz += 7) { let type; try { type = dim.getTopmostBlock({ x: cx + dx, z: cz + dz })?.typeId; } catch { type = undefined; } if (!type) { unloaded = true; ok = false; } else if (!WILD.test(type) && !/water|seagrass|kelp|lily|ice$/.test(type)) ok = false; }
    if (!ok) continue;
    if (!footprintLoaded(dim, cx, y, cz)) { unloaded = true; continue; }
    const m = buildMound(dim, cx, y, cz);
    if (m) return { s: 1, x: m.x, y: m.y, z: m.z, ...(m.tree ? { t: [m.tree.x, m.tree.y, m.tree.z] } : {}) };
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
      // s: 1 mound up, nest still to dig; 2 dug; 3 something built underneath (the mound stays empty); 0 no mound here
      if (n.s !== 1 || flat(p, n.x, n.z) > BUILD) continue;
      digNest(p.dimension, n, (r) => { if (r === "done" || r === "built") { n.s = r === "done" ? 2 : 3; save(); } });
    }
  }
  if (changed) save();
}

// ---- the leaves (the megafauna notes: "Ants carry leaves, fungus grows", "Ants strip leaves ... Fewer ants, flowers and saplings recover")
// Every half minute near a player: with a living colony one leaf goes from the tree at the end of the trail and a mushroom comes up in a garden; with hardly an ant left a leaf grows back.
// n.t the tree, n.b the leaves taken [x, y, z, block], at most TAKEN: a tree is thinned, never bare. Nothing here needs the pangolin or the Palorchestes; they only change how many ants there are.
export const TAKEN = 24;
export function forageStep(luck = Math.random) {
  if (world.gameRules?.mobGriefing === false) return;
  const nests = loadNests(); let changed = false;
  for (const p of overworld()) for (const n of Object.values(nests)) {
    if (n.s !== 2 || !n.t || flat(p, n.x, n.z) > 64) continue;
    const dim = p.dimension; let ants = 0; try { ants = dim.getEntities({ families: ["qol_ant"], location: { x: n.x, y: n.y - 20, z: n.z }, maxDistance: 60 }).length; } catch { continue; }
    n.b ??= [];
    try {
      if (ants >= 5 && n.b.length < TAKEN) {
        for (let i = 0; i < 14; i++) {
          const at = { x: n.t[0] + Math.floor(luck() * 9) - 4, y: n.t[1] + 2 + Math.floor(luck() * 8), z: n.t[2] + Math.floor(luck() * 9) - 4 }, b = dim.getBlock(at); if (!b || !/leaves/.test(b.typeId)) continue;
          n.b.push([at.x, at.y, at.z, short(b.typeId)]); b.setType("minecraft:air"); changed = true; grow(dim, n, luck); break;
        }
      } else if (ants < 3 && n.b.length) { const [x, y, z, id] = n.b.pop(), b = dim.getBlock({ x, y, z }); if (b && /air$/.test(b.typeId)) b.setType("minecraft:" + id); changed = true; }
    } catch (e) { warnOnce("forage", e); }
  }
  if (changed) save();
}
function grow(dim, n, luck) {
  const gardens = (recordAt(dim.id, n.x, n.y, n.z)?.rooms ?? []).filter((r) => r.type === "garden"), r = gardens[Math.floor(luck() * gardens.length)]; if (!r) return;
  const x = r.x + Math.round((luck() - 0.5) * 9), z = r.z + Math.round((luck() - 0.5) * 9), b = dim.getBlock({ x, y: r.y, z }), under = dim.getBlock({ x, y: r.y - 1, z });
  if (b && under && /air$/.test(b.typeId) && /mycelium|podzol/.test(under.typeId)) b.setType(luck() < 0.7 ? "minecraft:brown_mushroom" : "minecraft:red_mushroom");
}

// the closest anthill: a raised one, or a region that wants one (not yet raised)
export function nearestNest(x, z, reach = 6) {
  const nests = loadNests(), px = Math.floor(x / REGION), pz = Math.floor(z / REGION);
  let best = null;
  for (let rx = px - reach; rx <= px + reach; rx++) for (let rz = pz - reach; rz <= pz + reach; rz++) {
    const n = nests[`${rx},${rz}`];
    const s = n ? (n.s ? { x: n.x, z: n.z, raised: true } : null) : siteOf(rx, rz);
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

// testing (Cheats): a mound and its nest about 20 blocks in front of you, toward +z so the way in faces you
export function nestHere(player) {
  const say = (t) => { try { player.sendMessage(t); } catch {} };
  if (player.dimension.id !== "minecraft:overworld") return say("§cAnthills only grow in the overworld.");
  const r = raise(player.dimension, Math.floor(player.location.x), Math.floor(player.location.z) + 20);
  if (!r || r === "unloaded") return say("§cNo good ground 20 blocks south of you: try open grass, dirt or sand.");
  say(`§7Anthill raised at ${r.x} ${r.y} ${r.z}. Digging…`);
  digNest(player.dimension, r, (res) => say(res === "done" ? "§aThe nest is dug." : res === "built" ? "§cSomething built is underneath: no nest." : "§cThe nest could not be dug here."));
}

// Every nest that was dug and is still on record has its map.
let listed, listedFrom;
const nestPlaces = () => { const all = nestRecords(); if (all !== listedFrom) { listedFrom = all; listed = all.map((r) => ({ id: nestId(r), dim: r.dim, box: r.box, build: () => nestDungeon(r) })); } return listed; };

export function initNests() {
  registerDungeons(nestPlaces, Object.values(SIGN));
  system.runInterval(timed("nests", () => { try { nestStep(); } catch (e) { warnOnce("nests", e); } }), 40);
  system.runInterval(timed("forage", () => { try { forageStep(); } catch (e) { warnOnce("forage", e); } }), 600);
  system.afterEvents.scriptEventReceive.subscribe((e) => {
    try { if (e.id === "qol:anthill" && e.sourceEntity?.typeId === "minecraft:player") nestHere(e.sourceEntity); } catch (err) { warnOnce("anthill-script", err); }
  });
}
