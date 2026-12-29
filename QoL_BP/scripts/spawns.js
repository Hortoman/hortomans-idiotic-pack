// World-level Overworld spawn controller (persisted in world dynamic property "qol:spawns").
// Zero world.* access at import time so load_test.mjs passes.
import { world, system } from "@minecraft/server";
import { warnOnce } from "./util.js";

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
    sub: "Therizinosaurus & Baryonyx",
    entities: ["qol:therizinosaurus", "qol:baryonyx"],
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
export const spawnStats = { allowed: 0, blocked: 0, cleared: 0 };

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
}

function isProtectedEntity(entity) {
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
      if ((entity.dimension?.id ?? "") !== "minecraft:overworld") return;
      if (!isWildCause(e.cause)) return;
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
