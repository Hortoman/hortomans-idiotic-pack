// World-level Overworld spawn controller (persisted in world dynamic property "qol:spawns").
// Zero world.* access at import time so load_test.mjs passes.
import { world, system } from "@minecraft/server";
import { warnOnce } from "./util.js";
import { ecoOn, ecoPick, mayEnter, CEILING } from "./ecosystem.js";
import { directorOn, ceilingFor, resting, arrived, deal } from "./director.js";

export const SPAWN_FAMILIES = [
  {
    id: "megafauna",
    title: "Megafauna (previews)",
    sub: "Diprotodon, Megatherium, Thylacoleo, Whollydooleya, Palorchestes, Pangolin, Echidna",
    entities: [
      "qol:look_diprotodon_adult",
      "qol:look_megatherium_adult",
      "qol:look_thylacoleo_adult",
      "qol:look_whollydooleya_adult",
      "qol:look_palorchestes_adult",
      "qol:look_pangolin_adult",
      "qol:look_echidna_adult",
    ],
  },
  {
    id: "kings",
    title: "Kings & Icons",
    sub: "Therizinosaurus (Canon) & Baryonyx (Concept + Fossil)",
    entities: ["qol:look_therizinosaurus_canon", "qol:look_baryonyx_concept", "qol:look_baryonyx_fossil_mix"],
  },
  {
    id: "clawed",
    title: "Clawed Beasts & Predators",
    sub: "Deinocheirus, Gigantoraptor, Maip, Saurophaganax, Chupacabra, Komodo, Spitter, Shrew",
    entities: [
      "qol:deinocheirus",
      "qol:gigantoraptor",
      "qol:maip",
      "qol:saurophaganax",
      "qol:chupacabra",
      "qol:komodo",
      "qol:spitter",
      "qol:shrew",
    ],
  },
  {
    id: "arthropods",
    title: "Arthropods & Beetles",
    sub: "Mantis, Scorpion, Solifuge, Amblypygid, Uropygid, Trilobite & beetle previews",
    entities: [
      "qol:amblypygid",
      "qol:mantis",
      "qol:mantis_male",
      "qol:scorpion",
      "qol:solifuge",
      "qol:trilobite",
      "qol:uropygid",
      "qol:look_beetle_adult",
      "qol:look_rhino_male",
      "qol:look_rhino_female",
    ],
  },
  {
    id: "sea",
    title: "Sea & Swamp",
    sub: "Mosasaur, Elasmosaur, Anomalocaris, Jaekelopterus, Mixopterus, Devils Horse",
    entities: [
      "qol:mosasaur",
      "qol:elasmosaur",
      "qol:anomalocaris",
      "qol:jaekelopterus",
      "qol:mixopterus",
      "qol:devils_horse",
    ],
  },
  {
    id: "sky",
    title: "Sky & Gliders",
    sub: "Hatzegopteryx, Pelican, Frigatebird, Seagull, Microraptor, Sharovipteryx",
    entities: [
      "qol:hatzegopteryx",
      "qol:pelican",
      "qol:frigatebird",
      "qol:seagull",
      "qol:microraptor",
      "qol:sharovipteryx",
    ],
  },
  {
    id: "lurkers",
    title: "Lurkers & Marsupials",
    sub: "Tree Lurker, Rock Troll & Kangaroo",
    entities: ["qol:tree_lurker", "qol:rock_troll", "qol:kangaroo"],
  },
];

export const LEGACY_REPLACED_WILD = new Set(["qol:therizinosaurus", "qol:baryonyx"]);

export const rateOf = (cfg) => RATE_MULT[cfg.rate] ?? 1;
export const SPAWN_RATES = ["Rare (35%)", "Light (65%)", "Normal (100%)"];
const RATE_MULT = [0.35, 0.65, 1.0];
const KEY = "qol:spawns";
const DEFAULTS = { enabled: true, rate: 2, off: {} };

const ENTITY_TO_FAMILY = new Map();
for (const fam of SPAWN_FAMILIES) {
  for (const id of fam.entities) ENTITY_TO_FAMILY.set(id, fam.id);
}

let cached = null;
const eggGrace = []; // { x, y, z, dimId, exp }
export const spawnStats = { allowed: 0, blocked: 0, cleared: 0, assisted: 0, lastErr: "" };

export function familyOfEntity(typeId) {
  return ENTITY_TO_FAMILY.get(String(typeId ?? "")) ?? null;
}

export function getSpawnCfg() {
  if (cached) return cached;
  const c = { enabled: DEFAULTS.enabled, rate: DEFAULTS.rate, off: {} };
  try {
    const raw = world.getDynamicProperty(KEY);
    if (typeof raw === "string" && raw) {
      const saved = JSON.parse(raw);
      if (typeof saved.enabled === "boolean") c.enabled = saved.enabled;
      if (Number.isInteger(saved.rate) && saved.rate >= 0 && saved.rate < SPAWN_RATES.length) c.rate = saved.rate;
      if (saved.off && typeof saved.off === "object") {
        for (const [k, v] of Object.entries(saved.off)) {
          if (v) c.off[k] = true;
        }
      }
    }
  } catch {}
  cached = c;
  return cached;
}

export function saveSpawnCfg(next = null) {
  if (next) {
    cached = {
      enabled: Boolean(next.enabled),
      rate: Math.min(SPAWN_RATES.length - 1, Math.max(0, Number(next.rate) || 0)),
      off: {},
    };
    if (next.off && typeof next.off === "object") {
      for (const [k, v] of Object.entries(next.off)) {
        if (v) cached.off[k] = true;
      }
    }
  }
  const c = cached ?? getSpawnCfg();
  try { world.setDynamicProperty(KEY, JSON.stringify(c)); } catch (e) { warnOnce("spawns-save", e); }
  return c;
}

export function setFamilySpawn(familyId, on) {
  const c = getSpawnCfg();
  if (on) delete c.off[familyId];
  else c.off[familyId] = true;
  return saveSpawnCfg(c);
}

export function spawnsReset() {
  cached = null;
  eggGrace.length = 0;
  spawnStats.allowed = 0;
  spawnStats.blocked = 0;
  spawnStats.cleared = 0;
  spawnStats.assisted = 0;
  spawnStats.lastErr = "";
}

export function isProtectedEntity(entity) {
  try {
    if (entity.nameTag && String(entity.nameTag).length > 0) return true;
  } catch {}
  try {
    if (entity.getComponent?.("minecraft:is_tamed")) return true;
  } catch {}
  try {
    const tags = typeof entity.getTags === "function" ? entity.getTags() : [];
    for (const t of tags) {
      if (t === "qol_manual" || t === "qol_event" || String(t).startsWith("qolzoo_")) return true;
    }
  } catch {}
  try {
    if (entity.hasTag?.("qol_manual") || entity.hasTag?.("qol_event")) return true;
  } catch {}
  return false;
}

function hasEggGrace(entity) {
  const now = system.currentTick;
  while (eggGrace.length && eggGrace[0].exp < now) eggGrace.shift();
  if (!eggGrace.length) return false;
  const dimId = entity.dimension?.id ?? "minecraft:overworld";
  const loc = entity.location;
  if (!loc) return false;
  for (const g of eggGrace) {
    if (g.dimId !== dimId) continue;
    const dx = loc.x - g.x;
    const dy = (loc.y ?? g.y) - g.y;
    const dz = loc.z - g.z;
    if (Math.hypot(dx, dy, dz) <= 6) return true;
  }
  return false;
}

function noteEgg(player, itemStack, block) {
  const id = String(itemStack?.typeId ?? "");
  if (!id.startsWith("qol:") || !id.endsWith("_spawn_egg")) return;
  const loc = block?.location ?? player?.location;
  if (!loc) return;
  eggGrace.push({
    x: loc.x,
    y: loc.y ?? 64,
    z: loc.z,
    dimId: player?.dimension?.id ?? "minecraft:overworld",
    exp: system.currentTick + 4,
  });
}

function isWildCause(cause) {
  return cause === "Spawned" || cause === 1;
}

export function initSpawns() {
  world.afterEvents.itemUseOn?.subscribe?.((e) => {
    try { noteEgg(e.source, e.itemStack, e.block); } catch (err) { warnOnce("spawns-egg-on", err); }
  });
  world.afterEvents.itemUse?.subscribe?.((e) => {
    try { noteEgg(e.source, e.itemStack, null); } catch (err) { warnOnce("spawns-egg", err); }
  });
  world.afterEvents.entitySpawn?.subscribe?.((e) => {
    try {
      const entity = e?.entity;
      if (!entity) return;
      const typeId = String(entity.typeId ?? "");
      if (!typeId.startsWith("qol:")) return;
      // Another listener may have removed it, or its chunk unloaded, before this event ran: only id and typeId stay readable.
      if (entity.isValid === false) return;
      if ((entity.dimension?.id ?? "") !== "minecraft:overworld") return;
      if (!isWildCause(e.cause)) return;
      if (entity.hasTag?.("qol_herd") || entity.hasTag?.("qol_guard")) return;   // herds.js and guards.js have asked already
      if (LEGACY_REPLACED_WILD.has(typeId)) {
        if (isProtectedEntity(entity)) {
          spawnStats.allowed++;
          return;
        }
        if (hasEggGrace(entity)) {
          try { entity.addTag?.("qol_manual"); } catch {}
          spawnStats.allowed++;
          return;
        }
        spawnStats.blocked++;
        system.run(() => {
          try {
            if (entity.isValid !== false && !isProtectedEntity(entity)) entity.remove();
          } catch (err) { warnOnce("spawns-remove", err); }
        });
        return;
      }
      const famId = familyOfEntity(typeId);
      if (!famId) return;
      if (isProtectedEntity(entity)) {
        spawnStats.allowed++;
        return;
      }
      if (hasEggGrace(entity)) {
        try { entity.addTag?.("qol_manual"); } catch {}
        spawnStats.allowed++;
        return;
      }
      const cfg = getSpawnCfg();
      const mult = RATE_MULT[cfg.rate] ?? 1.0;
      const blocked = !cfg.enabled || Boolean(cfg.off[famId]) || (mult < 1.0 && Math.random() >= mult);
      if (!blocked) {
        spawnStats.allowed++;
        return;
      }
      spawnStats.blocked++;
      system.run(() => {
        try {
          if (entity.isValid !== false && !isProtectedEntity(entity)) entity.remove();
        } catch (err) { warnOnce("spawns-remove", err); }
      });
    } catch (err) { warnOnce("spawns-ev", err); }
  });
}

export function nearbyEcosystem(player, range = 64) {
  const byFamily = {};
  for (const fam of SPAWN_FAMILIES) byFamily[fam.id] = 0;
  let total = 0;
  let wild = 0;
  let prot = 0;
  try {
    const dim = player?.dimension;
    const loc = player?.location;
    if (dim && loc && typeof dim.getEntities === "function") {
      const ents = dim.getEntities({ location: loc, maxDistance: range }) ?? [];
      for (const e of ents) {
        const famId = familyOfEntity(e?.typeId);
        if (!famId) continue;
        byFamily[famId]++;
        total++;
        if (isProtectedEntity(e)) prot++;
        else wild++;
      }
    }
  } catch (err) { warnOnce("spawns-nearby", err); }
  const cfg = getSpawnCfg();
  const activeFamilies = cfg.enabled ? SPAWN_FAMILIES.filter((f) => !cfg.off[f.id]).length : 0;
  return {
    total,
    wild,
    protected: prot,
    byFamily,
    activeFamilies,
    totalFamilies: SPAWN_FAMILIES.length,
    range,
  };
}

export function clearDisabledWild(player, range = 96, onlyFamily = null) {
  let removed = 0;
  try {
    const dim = player?.dimension;
    const loc = player?.location;
    if (!dim || !loc || typeof dim.getEntities !== "function") return 0;
    const cfg = getSpawnCfg();
    const ents = dim.getEntities({ location: loc, maxDistance: range }) ?? [];
    for (const e of ents) {
      const famId = familyOfEntity(e?.typeId);
      if (!famId) continue;
      if (onlyFamily) {
        if (famId !== onlyFamily) continue;
      } else {
        if (cfg.enabled && !cfg.off[famId]) continue;
      }
      if (isProtectedEntity(e)) continue;
      try {
        if (e.isValid !== false) {
          e.remove();
          removed++;
          spawnStats.cleared++;
        }
      } catch (err) { warnOnce("spawns-clear-one", err); }
    }
  } catch (err) { warnOnce("spawns-clear", err); }
  return removed;
}

const VANILLA_ANIMALS = /^minecraft:(cow|sheep|pig|chicken|horse|donkey|mule|rabbit|goat|llama|wolf|fox|ocelot|cat|panda|polar_bear|armadillo|camel|sniffer|turtle|frog|mooshroom|bee)$/;
const DESERT_POOL = ["qol:look_beetle_adult", "qol:look_diprotodon_adult", "qol:look_echidna_adult", "qol:kangaroo", "qol:komodo"];
const HIGHLAND_POOL = ["qol:look_whollydooleya_adult", "qol:look_palorchestes_adult", "qol:look_echidna_adult", "qol:rock_troll"];
const GREEN_DAY_POOL = [
  "qol:look_diprotodon_adult", "qol:look_megatherium_adult", "qol:look_thylacoleo_adult",
  "qol:look_palorchestes_adult", "qol:look_pangolin_adult", "qol:look_echidna_adult",
  "qol:look_rhino_male", "qol:look_rhino_female",
  "qol:microraptor", "qol:sharovipteryx", "qol:shrew", "qol:pelican",
];
// The owner's order (2026-12-31): the big arachnids and the mantises are never put on the open land of everywhere. This helper only works on the surface, so it knows them only at home;
// their caves are in spawn_rules/ (make_spawns.py, narrow), the dungeons in guards.js.
// The Therizinosaurus hits back, so it keeps to the woods of its rule file (the biomes with the tag `forest`, which the flower forest lacks), on green ground,
// and is a card of the pool one time in three: the same cut as its weight, 6 to 2.
const WOODS = /(^|:)(?!flower_)\w*(forest|taiga)|extreme_hills_plus_trees/;
// The two Baryonyx fish: rivers, swamps and mangroves, the land of their rule files, and there a card like any other. Never a frozen river.
// `bank`: a river biome is nearly all water, and the bank one sees bears the name of its neighbour. So green land with the river biome 12 blocks off, in one of four directions, is home too, save in jungle, taiga and snow.
const RIVER = /(^|:)river$/;
const WETLANDS = /(^|:)(river$|\w*swamp)/;
const NO_BANK = /jungle|taiga|frozen|cold|snow|(^|:)(ice_|grove|jagged_peaks)/;
const BANK_POINTS = [[12, 0], [-12, 0], [0, 12], [0, -12]];
function onBank(dim, x, y, z, biome) {
  if (!biome || NO_BANK.test(biome)) return false;
  return BANK_POINTS.some(([dx, dz]) => { try { return RIVER.test(dim.getBiome({ x: x + dx, y, z: z + dz })?.id ?? ""); } catch { return false; } });
}
const NARROW = { "qol:look_therizinosaurus_canon": { biome: WOODS, day: true, green: true, share: 1 / 3 },
  "qol:look_baryonyx_concept": { biome: WETLANDS, bank: true, day: true, green: true }, "qol:look_baryonyx_fossil_mix": { biome: WETLANDS, bank: true, day: true, green: true },
  "qol:solifuge": { biome: /(^|:)desert/, day: true }, "qol:scorpion": { biome: /(^|:)desert/, day: false }, "qol:amblypygid": null, "qol:uropygid": null, "qol:mantis": null, "qol:mantis_male": null };
const NIGHT_POOL = ["qol:tree_lurker", "qol:komodo", "qol:spitter", "qol:chupacabra"];
const BAD_GROUND = /leaves|water|lava|cactus|fire|magma|ice|lily|air$/;

export function countVanillaAnimals(player, range = 64) {
  let n = 0;
  try {
    const dim = player?.dimension;
    const loc = player?.location;
    if (!dim || !loc || typeof dim.getEntities !== "function") return 0;
    for (const e of dim.getEntities({ location: loc, maxDistance: range }) ?? []) {
      if (VANILLA_ANIMALS.test(String(e?.typeId ?? ""))) n++;
    }
  } catch {}
  return n;
}

function pickHabitatEntity(groundId, y, isDay, cfg, player, biome = "", bankHere = () => false) {
  const short = String(groundId ?? "").replace("minecraft:", "");
  let pool, green = false;
  if (/^(red_)?sand$|terracotta|hardened_clay/.test(short)) pool = DESERT_POOL;
  else if (y >= 92 || /^(stone|snow|gravel|powder_snow|calcite)$/.test(short)) pool = HIGHLAND_POOL;
  else { green = true; pool = isDay ? GREEN_DAY_POOL : [...GREEN_DAY_POOL, ...NIGHT_POOL]; }
  let bank;
  pool = [...pool, ...Object.keys(NARROW).filter((id) => {
    const at = NARROW[id];
    if (!at || (!at.day && isDay) || (!green && at.green)) return false;
    if (!at.biome.test(biome) && !(at.bank && !cfg.off[familyOfEntity(id)] && (bank ??= bankHere()))) return false;
    return !at.share || Math.random() < at.share;
  })];

  const allowed = pool.filter((id) => {
    const famId = familyOfEntity(id);
    return famId && !cfg.off[famId];
  });
  if (allowed.length) return directorOn() ? deal(allowed, player) : ecoPick(allowed, player);

  const fallback = [];
  for (const fam of SPAWN_FAMILIES) {
    if (cfg.off[fam.id] || fam.id === "sea") continue;
    fallback.push(...fam.entities.filter((id) => !(id in NARROW)));
  }
  return fallback.length ? fallback[Math.floor(Math.random() * fallback.length)] : null;
}

let spawnCursor = 0;

export function tryAmbientSpawn(player, force = false) {
  if (!player?.dimension || player.dimension.id !== "minecraft:overworld") {
    return { ok: false, reason: "overworld only" };
  }
  const cfg = getSpawnCfg();
  if (!cfg.enabled) return { ok: false, reason: "world spawns OFF" };
  const enabledFams = SPAWN_FAMILIES.filter((f) => !cfg.off[f.id]);
  if (!enabledFams.length) return { ok: false, reason: "all families OFF" };

  if (!force && resting(player)) return { ok: false, reason: "the land rests" };
  const remembers = ecoOn() || directorOn();
  const rep = remembers ? null : nearbyEcosystem(player, 64);
  if (rep?.wild >= 6) return { ok: false, reason: `wild cap reached (${rep.wild}/6)` };

  if (!force) {
    const mult = RATE_MULT[cfg.rate] ?? 1.0;
    if (mult < 1.0 && Math.random() >= mult) return { ok: false, reason: "rate skip" };
  }

  let used = 0;
  const dim = player.dimension;
  const loc = player.location;
  const minD = force ? 12 : 26;
  const maxD = force ? 24 : 48;
  let tod = 6000;
  try { tod = Number(world.getTimeOfDay?.() ?? 6000); } catch {}
  const isDay = tod < 12500 || tod >= 23000;

  for (let i = 0; i < 6; i++) {
    const a = Math.random() * Math.PI * 2;
    const dist = minD + Math.random() * (maxD - minD);
    const x = Math.floor(loc.x + Math.cos(a) * dist);
    const z = Math.floor(loc.z + Math.sin(a) * dist);
    let top;
    try { top = dim.getTopmostBlock?.({ x, z }); } catch { continue; }
    if (!top) continue;
    const tid = String(top.typeId ?? "");
    if (top.isAir || top.isLiquid || BAD_GROUND.test(tid)) continue;
    try {
      const b1 = dim.getBlock?.({ x, y: top.y + 1, z });
      const b2 = dim.getBlock?.({ x, y: top.y + 2, z });
      if (!b1 || !b2 || !b1.isAir || !b2.isAir) continue;
    } catch { continue; }
    let biome = ""; try { biome = String(dim.getBiome?.({ x, y: top.y + 1, z })?.id ?? ""); } catch { /* its land has just gone */ }
    const entityId = pickHabitatEntity(tid, top.y, isDay, cfg, player, biome, () => onBank(dim, x, top.y + 1, z, biome));
    if (!entityId) return { ok: false, reason: "no enabled entity" };
    if (remembers) {
      const room = mayEnter(entityId, player, ceilingFor(player, CEILING));
      if (!room.ok) return { ok: false, reason: `budget full (${room.used}/${room.ceiling})` };
      used = room.used;
    }
    try {
      dim.spawnEntity(entityId, { x: x + 0.5, y: top.y + 1, z: z + 0.5 });
      spawnStats.assisted++;
      arrived(entityId, player, used);
      spawnStats.lastErr = "";
      return { ok: true, id: entityId, x, y: top.y + 1, z };
    } catch (err) {
      spawnStats.lastErr = String(err?.message ?? err).replace(/\s+/g, " ").trim().slice(0, 100);
      return { ok: false, reason: spawnStats.lastErr };
    }
  }
  return { ok: false, reason: "no clear surface spot" };
}

export function spawnsTick(tick) {
  if (tick % 200 !== 0) return;
  try {
    const players = world.getAllPlayers?.() ?? [];
    if (!players.length) return;
    const p = players[spawnCursor++ % players.length];
    tryAmbientSpawn(p, false);
  } catch (err) {
    spawnStats.lastErr = String(err?.message ?? err).replace(/\s+/g, " ").trim().slice(0, 100);
    warnOnce("spawns-tick", err);
  }
}
