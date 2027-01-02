// THE PLAYER'S GUNS. Decisions: .synaptic/knowledge/game/guns.md; the overhaul: .synaptic/playgrounds/T52-guns/design.md. Numbers: design/gun_specs.json -> gun_data.js, never here.
// T52 (2026-12-31): a mix of the two shooters he likes. From the boomer shooter: no reload, no aiming down sights, every gun loud and simple, changing guns is faster than waiting (each KIND has its own pause), and who goes close is paid.
// From the hero shooter: one ability for each gun (the button on the screen, or crouch while you shoot), one trait for each metal, a light on the gun that says it is ready, a sign for hit, head and kill that cannot be mistaken.
// Kept from him: bursts of two, a nugget lasts, one pellet for all shotguns, two blasts up close worth what a rifle deals meanwhile, copper strongest, no jam, hitscan with one straight beam, cats.
// 2026-12-31, second round, his orders: the attack button is a blow with the off hand's weapon as a bayonet (gun_melee.js); the cats' abilities come on top of the ones of their gun; hanging from the chain, the strongest gun comes into the hand.
// The rays: lasers.js. The damage: gun_damage.js. Looks and sounds: gun_feel.js. NOT TESTED IN GAME.
import { world, system, ItemStack } from "@minecraft/server";
import { warnOnce, eyeOf } from "./util.js";
import { shoot, blast, beamAngles, bloom, look, normal, drawBeam } from "./lasers.js";
import { gunsSpeak, wound, isDown, initGunDamage, gunDamageTick } from "./gun_damage.js";
import { wire, KICK, SLAM, mark, scorch, chip, splash, burst, sound, ping, shake, feelForget } from "./gun_feel.js";
import { SPECS } from "./gun_data.js";
import { blow, after } from "./gun_melee.js";
import { atop } from "./gun_damage.js";
import { onGrab, crouchSpent } from "./chainsword.js";
import { legs, leaveNail, carry, beginCharge, endCharge, chargeOf, full, force, blowUp, nailgunTick, nailgunForget } from "./nailgun.js";
import { squirt, poopTick, initPoop } from "./poop.js";
import { stink } from "./stink.js";
import { isWet } from "./coat.js";
import { songShot, songTick, songForget } from "./hose_song.js";
import { along, beside, burn, SPELL } from "./spells.js";
import { inHand, marked, mark as harden } from "./exo.js";          // a gun with the Tantalum Upgrade in it: the same gun, a better ability

export const AMMO = "qol:tantalum_nugget";
export const OLD_BLASTER = "qol:laser_blaster";
export const CAT_SHOT = "qol:cat_shot";
export const GAP = SPECS.gap;
export const HEAD = SPECS.head;
export const PELLET = SPECS.pellet;
export const COOLS = 0.6;          // rounds of heat a barrel loses each tick it rests
export const GUNS = {};
for (const [m, v] of Object.entries(SPECS.metals)) for (const [kind, own] of Object.entries(SPECS.kinds)) {
  const base = own.like ?? kind, k = { ...SPECS.kinds[own.like], ...own }, trait = SPECS.traits[m], id = own.item ? `qol:${own.item}_${m}` : `qol:${kind.startsWith("postal") ? "postal" : "laser"}_${base}_${m}`;
  GUNS[id] = { ...k, kind, base, metal: m, ammo: k.ammo ?? AMMO, colour: k.colour ?? v.colour, damage: base === "shotgun" ? SPECS.pellet : v[base], ...(base === "shotgun" ? { pellets: v.pellets } : {}), ...(own.like || kind === "gun" || own.item ? {} : { withCat: `qol:postal_${kind}_${m}` }), trait, cools: COOLS * (trait.cools ?? 1) };
  if (trait.wait) Object.assign(GUNS[id], { wait: Math.round(k.wait * trait.wait), ...(k.cool ? { cool: Math.round(k.cool / trait.cools) } : {}), alt: { ...k.alt, cool: Math.round(k.alt.cool * trait.able) } });
}
export const GUN_WAIT = SPECS.kinds.gun.wait, SHOTGUN_WAIT = SPECS.kinds.shotgun.wait;
const CATS = new Set(["minecraft:cat", "minecraft:ocelot"]);
const GRAB_REACH = 3.5;
const ready = new Map();        // player + kind -> the tick from which that kind shoots again
const last = new Map();         // player -> { id, at }: the gun he shot last: another one needs a moment in the hand
const hush = new Map();         // player -> no gun of his shoots before this tick
const able = new Map();         // player + kind -> the tick from which its ability works again
const heat = new Map();         // player -> { v: rounds of heat, at, hot: too hot until this tick, n }
const open = new Map();         // player (+ poop) -> what is left of the nugget he opened last
const wild = new Map();         // player -> until when his rifle does not heat (Zoomies)
const cracked = new Map();      // target -> { n: blows of iron in a row, until }
const queued = new Map();       // player -> { player, id, until }: he pressed a moment too early: it still counts
const inventory = (p) => p.getComponent("minecraft:inventory").container;
const creative = (p) => { try { return String(p.getGameMode()).toLowerCase() === "creative"; } catch { return false; } };
const riding = (p) => { try { return !!p.getComponent("minecraft:riding")?.entityRidingOn; } catch { return false; } };

/** Take `n` nuggets from the inventory, all or nothing. */
export function takeAmmo(player, n, ammo = AMMO) {
  if (creative(player)) return true;
  const c = inventory(player), stacks = []; let have = 0;
  for (let i = 0; i < c.size && have < n; i++) { const it = c.getItem(i); if (it?.typeId === ammo) { stacks.push([i, it]); have += it.amount; } }
  if (have < n) return false;
  for (const [i, it] of stacks) { const k = Math.min(n, it.amount); n -= k; if (it.amount === k) c.setItem(i, undefined); else { it.amount -= k; c.setItem(i, it); } }
  return true;
}

// the cat that flies with a postal shot: only a picture, moved along the line a few blocks per tick
function flyCat(dim, from, to, arrive) {
  const g = beamAngles(from, to), steps = Math.max(1, Math.ceil(g.length / 3));
  let cat; try { cat = dim.spawnEntity(CAT_SHOT, from); cat.setRotation({ x: 0, y: g.yaw }); } catch (e) { warnOnce("cat-shot", e); arrive?.(); return; }
  const move = (i) => {
    try {
      if (i > steps) { cat.remove(); arrive?.(); return; }
      const k = i / steps;
      cat.teleport({ x: from.x + (to.x - from.x) * k, y: from.y + (to.y - from.y) * k, z: from.z + (to.z - from.z) * k }, { rotation: { x: 0, y: g.yaw } });
    } catch { return; }
    system.runTimeout(() => move(i + 1), 1);
  };
  move(1);
}

/** The cat or ocelot close in front of the player, if any. */
function catAhead(player) {
  try { const f = player.getEntitiesFromViewDirection({ maxDistance: GRAB_REACH })[0]; return f && CATS.has(f.entity.typeId) ? f.entity : undefined; } catch { return undefined; }
}
export function grabCat(player, cat) {
  const c = inventory(player), slot = player.selectedSlotIndex, gun = GUNS[c.getItem(slot)?.typeId];
  if (!gun?.withCat || !CATS.has(cat.typeId)) return false;
  const at = cat.location, old = c.getItem(slot);
  try { cat.remove(); } catch { return false; }
  { const n = new ItemStack(gun.withCat, 1); c.setItem(slot, along(old, marked(old) ? harden(n) : n)); }
  sound(player.dimension, "mob.cat.meow", at, 1, 1, 0);
  hush.set(player.id, system.currentTick + 10);   // the grabbing tap does not also fire
  return true;
}

const bar = (p, t) => { try { p.onScreenDisplay.setActionBar(t); } catch {} };
const isDead = (p) => { try { return p.isValid === false || p.getComponent("minecraft:health")?.currentValue <= 0; } catch { return true; } };
/** Your mount and everything tamed: the ray goes on behind them. */
export function isFriend(player, e) {
  try { if (player.getComponent("minecraft:riding")?.entityRidingOn?.id === e.id) return true; } catch {}
  try { return !!e.getComponent("minecraft:is_tamed") || !!e.getComponent("minecraft:type_family")?.hasTypeFamily("qol_tamed"); } catch { return false; }
}
// Thumbs on glass, or a stick: a shot that would just miss a monster (2.5 degrees or less) is turned onto it. Whoever has a mouse aims alone.
export const HELP = 2.5, HELP_RANGE = 32;
const PEACE = ["minecraft:enderman", "minecraft:zombie_pigman"];   // they do nothing until they are hit: nobody is helped into that
export function helped(player, dim, h, v, skip) {
  let how; try { how = player.inputInfo?.lastInputModeUsed; } catch {}
  if (how !== "Touch" && how !== "Gamepad") return v;
  try {
    if (look(dim, h, v, HELP_RANGE, player, skip).hit) return v;
    let best = HELP, out = v;
    for (const e of dim.getEntities({ families: ["monster"], location: h, maxDistance: HELP_RANGE })) {
      if (skip(e) || PEACE.includes(e.typeId)) continue;
      const a = e.location, top = e.getHeadLocation().y, d = { x: a.x - h.x, y: a.y + (top - a.y) * 0.7 - h.y, z: a.z - h.z }, n = Math.hypot(d.x, d.y, d.z) || 1, dir = { x: d.x / n, y: d.y / n, z: d.z / n };
      const off = Math.acos(Math.min(1, dir.x * v.x + dir.y * v.y + dir.z * v.z)) * 180 / Math.PI - Math.atan(0.3 / n) * 180 / Math.PI;
      if (off < best && look(dim, h, dir, HELP_RANGE, player, skip).hit?.id === e.id) { best = off; out = dir; }
    }
    return out;
  } catch (e) { warnOnce("gun-help", e); return v; }
}
/** The heat of his rifle now: it cools by itself while he does not shoot. */
function warm(player, gun, now) {
  const w = heat.get(player.id) ?? { v: 0, at: now, hot: 0, n: 0 }; heat.set(player.id, w);
  if (w.hot && now >= w.hot) { w.hot = 0; w.v = 0; w.at = now; }
  if (!w.hot) { const rest = Math.max(0, now - w.at - gun.wait - 1); if (rest) { w.v = Math.max(0, w.v - rest * gun.cools); w.at = now - gun.wait - 1; } }
  return w;
}
/** A burst costs so much of a nugget. What is left of an opened one is kept for the next. */
const purse = (player, gun) => player.id + (gun.ammo === AMMO ? "" : gun.ammo);
function feed(player, cost, gun) {
  const k = purse(player, gun), left = open.get(k) ?? 0; if (left >= cost - 1e-6) { open.set(k, left - cost); return true; }
  const n = Math.ceil(cost - left - 1e-6); if (!takeAmmo(player, n, gun.ammo)) return false; open.set(k, left + n - cost); return true;
}
function starving(player, cost, gun) {
  const need = Math.ceil(cost); hush.set(player.id, system.currentTick + 20); ping(player, "random.click", 0.7);
  bar(player, gun.ammo === AMMO ? `§cNeeds ${need} tantalum nugget${need > 1 ? "s" : ""}` : "§cNeeds poop. §7Break a turd: everybody leaves them, you too"); return "empty";
}
const barrel = (player, gun) => {
  const h = eyeOf(player), v = player.getViewDirection(), [fwd, right, down] = gun.muzzle, side = Math.hypot(v.x, v.z) || 1;   // the gun is in the right hand
  let vel = { x: 0, y: 0, z: 0 }; try { vel = player.getVelocity(); } catch {}      // while moving, the server's idea of you is a couple of ticks behind your screen
  return { h, v, start: { x: h.x + v.x * fwd - (v.z / side) * right + vel.x * 2, y: h.y + v.y * fwd - down + vel.y * 2, z: h.z + v.z * fwd + (v.x / side) * right + vel.z * 2 } };
};
// ---- what each metal is good at. Gold (his idea): shoots, cools and is ready again sooner; that is in the numbers above
/** Iron hammers: each blow on the same body makes the next one worth a tenth more, up to half, until it is left alone for three seconds. For what is big and does not die */
const boostOf = (gun) => (gun.trait.step ? (e) => { const c = cracked.get(e.id); return c && system.currentTick < c.until ? 1 + Math.min(gun.trait.most, gun.trait.step * c.n) : 1; } : undefined);
function hammer(gun, hits) { if (gun.trait.step) for (const x of hits) { const now = system.currentTick, c = cracked.get(x.e.id); cracked.set(x.e.id, { n: c && now < c.until ? c.n + 1 : 1, until: now + gun.trait.keep }); } }
/** Copper conducts: part of what hits one monster jumps to the nearest other one. Twice as far where it is wet. Only to monsters, never to what is tame or peaceful */
function conduct(player, gun, dim, hits) {
  const t = gun.trait; if (!t.share) return;
  for (const x of hits.slice(0, 2)) {
    const reach = t.reach * (!x.e.struck && isWet(dim, x.e) ? t.wet : 1); let best, near = reach;
    try { for (const e of dim.getEntities({ families: ["monster"], location: x.at, maxDistance: reach + 1 })) { if (hits.some((h) => h.e.id === e.id) || PEACE.includes(e.typeId) || isFriend(player, e) || isDown(e)) continue; const l = e.location, d = Math.hypot(l.x - x.at.x, l.y + 0.9 - x.at.y, l.z - x.at.z); if (d < near) { near = d; best = e; } } } catch (e) { warnOnce("gun-arc", e); }
    if (!best) continue;
    const l = best.location, to = { x: l.x, y: l.y + 0.9, z: l.z }; wound(best, x.damage * t.share, player); drawBeam(dim, x.at, to, gun.colour, 0.025); splash(dim, to, gun.colour);
    if (isDown(best)) { burst(dim, to, gun.colour); ping(player, "qol.gun.kill", 1.15, 0.7); }
  }
}
/** One sign for him, whatever he hit: a kill beats a head, a head beats a hit. And who kills close by is paid: part of a nugget, and his ability sooner */
function confirm(player, gun, h, v, hits, dim) {
  if (!hits.length) return;
  if (gun.flame) burn(hits);
  hammer(gun, hits); conduct(player, gun, dim, hits);
  const kills = hits.filter((x) => x.kill), kind = kills.length ? 2 : hits.some((x) => x.crit) ? 1 : 0, d = Math.min(...hits.map((x) => x.dist ?? x.distance));
  mark(player, h, v, d, kind); ping(player, ["qol.gun.hit", "qol.gun.head", "qol.gun.kill"][kind], 1, kind ? 0.9 : 0.6, kind === 2 ? 0 : 1);
  for (const x of hits) splash(dim, x.at, gun.colour, x.crit);
  for (const x of kills) { burst(dim, x.at, gun.colour); if ((x.dist ?? x.distance) <= SPECS.close) salvage(player, gun); }
}
function salvage(player, gun) {
  const purseOf = purse(player, gun); open.set(purseOf, Math.min(2, (open.get(purseOf) ?? 0) + SPECS.salvage.nugget)); const k = player.id + gun.kind, t = able.get(k) ?? 0, now = system.currentTick;
  if (t > now) recharge(player, gun, Math.max(1, t - now - SPECS.salvage.sooner));
  ping(player, "qol.gun.salvage", 1, 0.5, 4);
}
/** the ability sleeps for so long; the light on the gun goes out and comes back by itself */
function recharge(player, gun, ticks) {
  const k = player.id + gun.kind, until = system.currentTick + ticks; able.set(k, until); wire(player, "able_" + gun.kind, ticks);
  system.runTimeout(() => { try { if (able.get(k) !== until || isDead(player)) return; if (GUNS[inventory(player).getItem(player.selectedSlotIndex)?.typeId]?.kind === gun.kind) ping(player, "qol.gun.ready", 1, 0.5); } catch { /* he left */ } }, ticks);
}
/** may its ability be used now? */
export function altReady(player, id) {
  const gun = inHand(player, GUNS[id]), now = system.currentTick; if (!gun?.alt || now < (able.get(player.id + gun.kind) ?? 0)) return false;
  if (gun.alt.heat) { const w = warm(player, gun, now); return !!w.hot || w.v > 0; }        // any heat will do; how much there is decides what it is worth
  return true;
}
/** Crouching also steadies a rifle, so a crouch vents only what is worth it: a third of the heat, or too hot. The button vents whatever there is */
const worthACrouch = (player, gun, now) => { if (!gun.alt.heat) return true; const w = warm(player, gun, now); return !!w.hot || w.v >= gun.shots / 3; };
/** Pull the trigger. Crouching, the ability goes first if it is ready. Returns "shot", "alt", "empty", "cat", "hot" or "no". */
export function fire(player, id, wantAlt = false, pulled = false) {
  const gun = inHand(player, GUNS[id]), now = system.currentTick, key = player.id + gun?.kind;
  if (!gun || now < (hush.get(player.id) ?? 0)) return "no";
  const load = chargeOf(player); if (load) { if (load.id !== id || !load.tap || !(wantAlt || pulled)) return "charging"; endCharge(player); railNails(load, full(load, now)); return "alt"; }      // begun with a tap: the next pull lets go
  const was = last.get(player.id); if (was && was.id !== id && now < was.at + SPECS.swap) return "no";
  if ((wantAlt || player.isSneaking && !crouchSpent(player) && worthACrouch(player, gun, now)) && !riding(player) && altReady(player, id) && (now >= (ready.get(key) ?? 0) || gun.alt.heat || gun.alt.full)) return gun.alt.full ? charge(player, gun, id, wantAlt) : ability(player, gun, id, key, now);
  if (wantAlt || now < (ready.get(key) ?? 0)) return "no";
  if (gun.withCat) { const cat = catAhead(player); if (cat) return grabCat(player, cat) ? "cat" : "no"; }
  const hot = gun.shots ? warm(player, gun, now) : undefined;
  if (hot?.hot) return "hot";
  if (!(gun.free && Math.random() < gun.free) && !feed(player, gun.cost, gun)) return starving(player, gun.cost, gun);
  ready.set(key, now + gun.wait); last.set(player.id, { id, at: now }); gunsSpeak();
  wire(player, "on", 1200); round(player, gun, now, hot, false); if (gun.single) return "shot";
  system.runTimeout(() => { try { if (!isDead(player) && !(hot?.hot) && inventory(player).getItem(player.selectedSlotIndex)?.typeId === id) round(player, gun, now, hot, true); } catch (e) { warnOnce("gun-second", e); } }, GAP);
  return "shot";
}
function round(player, gun, began, hot, second) {
  const { h, v, start } = barrel(player, gun), dim = player.dimension, now = system.currentTick, skip = (e) => isFriend(player, e), aim = helped(player, dim, h, v, skip), base = { shooter: player, damage: gun.damage, colour: gun.colour, start, skip, boost: boostOf(gun) };
  let hits;
  wire(player, "kick", KICK);
  if (gun.base === "shotgun") {
    const r = blast(dim, h, aim, { ...base, pellets: gun.pellets, spread: gun.spread, range: gun.range, falloff: gun.falloff, pierce: gun.pierce, twist: second ? Math.PI / gun.pellets : 0 });
    hits = r.hits; r.marks.slice(0, 5).forEach((m) => scorch(dim, m.at, normal(m.face), gun.colour, 0.7));
    for (const x of r.hits) shove(x.e, v, 1.1 - x.distance / 10, 0.3, x.distance < 6);
    sound(dim, "qol.gun.shotgun", h, second ? 0.94 : 1, 1);
    if (gun.kind === "postal") { sound(dim, "mob.cat.hit", h, second ? 1.25 : 1); if (!second) flyCat(dim, start, r.end); }
    if (second) system.runTimeout(() => { if (!isDead(player)) ping(player, "qol.gun.pump", 1, 0.6); }, 8);
  } else {
    let dir = aim, k = 0;
    if (hot) { const [cold, wide] = gun.spread; k = hot.v / gun.shots; dir = bloom(aim, (cold + (wide - cold) * k) * (player.isSneaking ? 0.5 : 1)); }
    const r = shoot(dim, h, dir, { ...base, pierce: gun.pierce ?? 1, head: gun.head ?? HEAD, range: gun.range, wide: gun.base === "nailgun" ? 0.025 : gun.base === "hose" ? 0.11 : undefined }); hits = r.hits;
    if (gun.base === "hose") { squirt(dim, start, r.end); for (const x of hits) stink(x.e, 1, player); songShot(player); }
    else if (gun.base === "nailgun") { for (const x of hits) legs(x, dim); if (r.face) leaveNail(dim, r.end, dir); }
    if (r.face && (gun.base === "nailgun" || gun.base === "hose")) chip(dim, r.end, normal(r.face), gun.colour); else if (r.face) scorch(dim, r.end, normal(r.face), gun.colour, gun.base === "gun" ? 1.2 : 0.8);
    if (hot) heatUp(player, gun, hot, began, h, dim);
    sound(dim, { rifle: "qol.gun.rifle", nailgun: "qol.gun.nail", hose: "qol.gun.squirt" }[gun.base] ?? "qol.gun.handgun", h, 1 + k * 0.22, gun.base === "hose" ? 0.45 : hot ? 0.8 : 1);
    if (gun.kind === "postal_rifle") { if (hot.n % 3 === 1) sound(dim, "mob.cat.hit", h, 0.9 + k * 0.9, 0.8); if (hot.n % 10 === 1) flyCat(dim, start, r.end); }   // the hotter, the higher the cat
  }
  if (gun.rays) for (const d of beside(aim)) { const r = shoot(dim, h, d, { ...base, damage: gun.damage * (gun.base === "shotgun" ? SPELL.pelletRays : SPELL.rays), range: gun.range, wide: 0.025 }); if (r.face) chip(dim, r.end, normal(r.face), gun.colour, 0.7); hits = hits.concat(r.hits); }          // Multishot
  confirm(player, gun, h, aim, hits, dim);
  if (!hot || hot.n % 2) shake(player, gun.kick.shake);
}
/** The bar over the hotbar, as before T52: only until he has seen the bars on the gun itself move. Then this goes (T52.9) */
const BACKUP = true;
function heatUp(player, gun, hot, began, h, dim) {
  hot.n++; if (system.currentTick < (wild.get(player.id) ?? 0)) return;
  hot.v += 1; hot.at = began;
  const n = Math.floor(hot.v / gun.shots * 6); if (BACKUP && n && hot.v < gun.shots && n !== Math.floor((hot.v - 1) / gun.shots * 6)) bar(player, `${n > 4 ? "§c" : n > 2 ? "§6" : "§e"}${"▮".repeat(n)}§8${"▮".repeat(6 - n)}`);
  if (hot.v < gun.shots) { wire(player, "heat", hot.v / gun.cools); return; }
  hot.hot = system.currentTick + gun.cool; wire(player, "heat", gun.cool); wire(player, "rest", gun.cool);
  sound(dim, "qol.gun.hot", h); if (gun.kind === "postal_rifle") sound(dim, "mob.cat.hiss", h); bar(player, gun.base === "hose" ? "§cClogged§7, flush it with its ability" : "§cToo hot§7, use its ability to vent");
}
function shove(e, v, k, up, yes = true) { if (!yes || k <= 0) return; try { const n = Math.hypot(v.x, v.z) || 1; e.applyKnockback({ x: (v.x / n) * k, z: (v.z / n) * k }, up); } catch { /* it does not move */ } }

// ---- the abilities
function ability(player, gun, id, key, now) {
  const a = gun.alt; if (a.cost && !feed(player, a.cost, gun)) return starving(player, a.cost, gun);
  ready.set(key, now + gun.wait); last.set(player.id, { id, at: now }); gunsSpeak(); wire(player, "on", 1200); wire(player, "slam", SLAM);
  ABILITY[gun.kind](player, gun, a, barrel(player, gun), now); recharge(player, gun, a.cool); shake(player, [0.5, 0.25]);
  return "alt";
}
/** nailgun: the nails go in when the charge begins; what comes out is decided when he lets go */
function charge(player, gun, id, tap) {
  if (!feed(player, gun.alt.cost, gun)) return starving(player, gun.alt.cost, gun);
  wire(player, "on", 1200); beginCharge(player, id, tap, gun.exo ? GUNS[id].alt.full / gun.alt.full : 1); if (tap) bar(player, "§bCharging§7: tap again, or shoot, to let go"); return "charge";
}
/** Three nails, one after the other, each through everything in its way; the fuller, the harder and the farther */
function railNails({ player, id }, k) {
  const gun = inHand(player, GUNS[id]), a = gun.alt, now = system.currentTick, n = force(k) * (gun.power ?? 1), far = a.carry[0] + (a.carry[1] - a.carry[0]) * k; ready.set(player.id + gun.kind, now + a.nails * a.every + gun.wait); last.set(player.id, { id, at: now }); recharge(player, gun, a.cool);
  const one = (i) => {
    if (isDead(player)) return; const { h, v, start } = barrel(player, gun), dim = player.dimension, skip = (e) => isFriend(player, e), aim = helped(player, dim, h, v, skip); gunsSpeak(); wire(player, "on", 1200); wire(player, "slam", SLAM);
    const r = shoot(dim, h, aim, { shooter: player, damage: n, colour: gun.colour, start, skip, boost: boostOf(gun), pierce: a.pierce, wide: 0.03 + 0.04 * a.width * k });
    for (const x of r.hits) carry(x.e, dim, aim, far); if (r.face) leaveNail(dim, r.end, aim, 2.2);
    sound(dim, "qol.gun.rail", h, 1.25 - 0.4 * k, 1); shake(player, [0.15 + 0.5 * k, 0.2]); confirm(player, gun, h, aim, r.hits, dim); if (i < a.nails) system.runTimeout(() => { try { one(i + 1); } catch (e) { warnOnce("gun-rail", e); } }, a.every);
  };
  one(1);
}
const RAIL = { hand: (p) => inventory(p).getItem(p.selectedSlotIndex)?.typeId, held: (p) => held.has(p.id), dead: (p) => isDead(p), shoot: railNails, lost: (c) => { recharge(c.player, GUNS[c.id], 20); }, blown: (c) => { const g = GUNS[c.id]; held.delete(c.player.id); hush.set(c.player.id, system.currentTick + 20); recharge(c.player, g, g.alt.cool); blowUp(c.player, g.colour); } };
const ABILITY = {
  /** handgun: one thick ray through everything in its way, with the force of three rounds */
  gun(player, gun, a, { h, v, start }) {
    const dim = player.dimension, skip = (e) => isFriend(player, e), aim = helped(player, dim, h, v, skip), r = shoot(dim, h, aim, { shooter: player, damage: gun.damage * a.times, colour: gun.colour, start, skip, boost: boostOf(gun), head: HEAD, pierce: a.pierce, wide: 0.05 * a.width });
    if (r.face) scorch(dim, r.end, normal(r.face), gun.colour, 3); sound(dim, "qol.gun.lance", h); confirm(player, gun, h, aim, r.hits, dim);
  },
  /** shotgun: the two blasts at the same moment. No more damage than a burst: it throws, them and you. Down at your feet it is a jump */
  shotgun(player, gun, a, { h, v, start }) {
    const dim = player.dimension, skip = (e) => isFriend(player, e), sum = new Map();
    for (const twist of [0, Math.PI / gun.pellets]) { const r = blast(dim, h, v, { shooter: player, damage: gun.damage, pellets: gun.pellets, spread: gun.spread, range: gun.range, falloff: gun.falloff, twist, colour: gun.colour, start, skip, boost: boostOf(gun) }); for (const x of r.hits) { const t = sum.get(x.e.id); sum.set(x.e.id, { ...x, damage: x.damage + (t?.damage ?? 0), kill: x.kill || !!t?.kill }); } r.marks.slice(0, 4).forEach((m) => scorch(dim, m.at, normal(m.face), gun.colour, 1)); }
    for (const x of sum.values()) shove(x.e, v, a.throw * (1 - x.distance / 14), 0.45);
    const [flat, up] = a.push, n = Math.hypot(v.x, v.z) || 1, level = Math.hypot(v.x, v.z); try { player.applyKnockback({ x: (-v.x / n) * flat * level, z: (-v.z / n) * flat * level }, v.y < -0.25 ? up * -v.y : 0.12); } catch (e) { warnOnce("gun-jump", e); }
    burst(dim, start, gun.colour, 1.6); sound(dim, "qol.gun.both", h); confirm(player, gun, h, v, [...sum.values()], dim);
  },
  /** rifle: throw the heat out of the front. The hotter, the harder; and a rifle that is too hot shoots again at once */
  rifle(player, gun, a, { h, v, start }, now) {
    const dim = player.dimension, w = warm(player, gun, now), k = w.hot ? 1 : Math.min(1, w.v / gun.shots), hits = [], least = Math.cos(a.cone * Math.PI / 180), reach = a.reach * (0.5 + 0.5 * k);
    for (const e of dim.getEntities({ location: h, maxDistance: reach + 2 })) {
      if (e.id === player.id || !e.getComponent("minecraft:health") || isFriend(player, e)) continue;
      const o = e.location, d = { x: o.x - h.x, y: o.y + 0.8 - h.y, z: o.z - h.z }, n = Math.hypot(d.x, d.y, d.z) || 1, dir = { x: d.x / n, y: d.y / n, z: d.z / n };
      if (n > reach || (n > 1.5 && dir.x * v.x + dir.y * v.y + dir.z * v.z < least) || look(dim, h, dir, n, player, (q) => q.id === e.id || isFriend(player, q)).face) continue;
      const n2 = Math.max(1, a.damage * k) * (boostOf(gun)?.(e) ?? 1); wound(e, n2, player); shove(e, v, a.throw * k, 0.35); if (gun.base === "hose") stink(e, 2, player); hits.push({ e, damage: n2, at: { x: o.x, y: o.y + 1, z: o.z }, dist: n, kill: isDown(e) });
    }
    Object.assign(w, { v: 0, hot: 0, at: now }); wire(player, "heat", 0); wire(player, "rest", 0); burst(dim, start, gun.colour, 1 + k); sound(dim, "qol.gun.vent", h); if (gun.base === "hose") { sound(dim, "mob.slime.big", h, 0.5, 1.5); for (let i = 1; i < 5; i++) squirt(dim, start, { x: h.x + v.x * reach * i / 4, y: h.y + v.y * reach * i / 4, z: h.z + v.z * reach * i / 4 }); } confirm(player, gun, h, v, hits, dim); return k;
  },
  /** hose: the same with what is in it */
  hose(player, gun, a, from, now) { return ABILITY.rifle(player, gun, a, from, now); },
  /** the shotgun with the cat: both barrels, and in the same moment the cat goes with them. It stays on whoever it lands on and does what cats do. It is back in the barrel at once; do not ask */
  postal(player, gun, a, from, now) { const goal = fetch(player, gun, a, from); ABILITY.shotgun(player, gun, a, from, now); goal(); },
  /** the rifle with the cat: the heat goes out of the front, and then it is three in the morning. Nothing heats and you run, five seconds after a full vent, less after a smaller one. Every vent, and nothing but a vent (his word, 2026-12-31) */
  postal_rifle(player, gun, a, from, now) {
    const lasts = Math.round(Math.max(a.least, a.lasts * ABILITY.rifle(player, gun, a, from, now))); wild.set(player.id, now + lasts);
    try { player.addEffect("speed", lasts, { amplifier: 1, showParticles: false }); } catch (e) { warnOnce("gun-zoomies", e); }
    sound(player.dimension, "mob.cat.meow", from.h, 1.5); bar(player, "§6Zoomies");
  },
};
/** Where the cat will land is seen before the blast throws everybody about; the flight begins with it */
function fetch(player, gun, a, { h, v, start }) {
    const dim = player.dimension, skip = (e) => isFriend(player, e), aim = helped(player, dim, h, v, skip), { dist, hit } = look(dim, h, aim, a.reach, player, skip), at = { x: h.x + aim.x * dist, y: h.y + aim.y * dist, z: h.z + aim.z * dist };
    sound(dim, "mob.cat.hiss", h); if (!hit) return () => flyCat(dim, start, at);
    return () => flyCat(dim, start, at, () => {
      if (!hit.struck && isDown(hit)) return;
      try { hit.addEffect?.("slowness", a.slow, { amplifier: 2, showParticles: false }); } catch { /* it cannot be slowed */ }
      const claw = (i) => { if (isDead(player) || (!hit.struck && isDown(hit))) return; gunsSpeak(); let spot = at; try { spot = hit.location ? { x: hit.location.x, y: hit.location.y + 1, z: hit.location.z } : at; } catch { return; } if (hit.struck) hit.struck(a.claw, player, spot); else wound(hit, a.claw, player);
        sound(dim, i % 2 ? "mob.cat.hit" : "mob.cat.hiss", spot, 1.2); splash(dim, spot, "cat"); if (isDown(hit)) { ping(player, "qol.gun.kill", 1, 0.9); burst(dim, spot, "cat"); return; } if (i < a.claws) system.runTimeout(() => claw(i + 1), a.every); };
      claw(1);
    });
}

// ---- the blow with the gun
/** The attack button met somebody. The game has dealt the bare hand's 1; the weapon under the barrel (or the butt) deals the rest */
export function onBlow(player, target) {
  const id = inventory(player).getItem(player.selectedSlotIndex)?.typeId, gun = GUNS[id]; if (!gun || riding(player) || !target?.getComponent("minecraft:health") || isFriend(player, target)) return undefined;
  const b = blow(player, target), dim = player.dimension, o = target.location, n = b.total * (boostOf(gun)?.(target) ?? 1), h = player.getHeadLocation(), at = { x: o.x, y: Math.min(h.y, o.y + 1.2), z: o.z }; gunsSpeak(); atop(target, n, b.base, player);
  after(player, target, b.blade, creative(player)); sound(dim, b.blade ? "qol.gun.stab" : "qol.gun.butt", h);
  confirm(player, gun, h, player.getViewDirection(), [{ e: target, crit: false, kill: isDown(target), dist: 1.5, damage: n, at }], dim); return n;
}
/** the arm moves: the gun in the hand thrusts */
export function onSwing(e) { const p = e.player; if (e.swingSource && !["Attack", "None"].includes(String(e.swingSource))) return; if (GUNS[inventory(p).getItem(p.selectedSlotIndex)?.typeId]) wire(p, "stab", STAB); }
export const STAB = 7;

// ---- for the button on the screen (hud_buttons.js) and for the chain
/** the gun in his hand: { kind, ready } or undefined */
export function gunInHand(player, slot = player.selectedSlotIndex) { try { const id = inventory(player).getItem(slot)?.typeId, gun = GUNS[id]; return gun && { kind: gun.kind, ready: altReady(player, id), id }; } catch { return undefined; } }   // the wheel and the HUD ask: a bag that cannot be read must not close them
/** from the button: the hand was on slot 8 for a moment; wait until the gun is in it again, four ticks at most */
export function pressAbility(player, tries = 4) { if (gunInHand(player)) return useAbility(player); if (tries > 0) system.runTimeout(() => { try { pressAbility(player, tries - 1); } catch { /* he left */ } }, 1); return "no"; }
export function useAbility(player) { const g = gunInHand(player); if (!g) return "no"; const r = fire(player, g.id, true); if (r === "no") ping(player, "random.click", 1.2, 0.5); return r; }
/** what a gun deals in a second to one body ten blocks away: from the chain nobody is at arm's length */
export const strength = (g) => (g.pellets ? g.damage * g.pellets * 0.45 : g.damage) * (g.single ? 1 : 2) / g.wait * 20;
const fed = (player, gun) => { if (creative(player) || (open.get(purse(player, gun)) ?? 0) >= 0.5) return true; const c = inventory(player); for (let i = 0; i < c.size; i++) if (c.getItem(i)?.typeId === gun.ammo) return true; return false; };
/** He begins to swing: the strongest gun of the hotbar comes into the hand, if there is something to shoot. A gun he chose himself stays */
export function drawStrongest(player) {
  const c = inventory(player); if (GUNS[c.getItem(player.selectedSlotIndex)?.typeId]) return undefined;
  let best, most = 0; for (let i = 0; i < 9; i++) { const g = GUNS[c.getItem(i)?.typeId]; if (g && strength(g) > most && fed(player, g)) { most = strength(g); best = i; } }
  if (best !== undefined) player.selectedSlotIndex = best; return best;
}

// 2.20.0: full auto. While the use button is held the gun fires again by itself; switching to another item stops it.
const held = new Map();
/** An Alien Blaster from before 2.22.0 becomes the iron gun. */
export function swapOld(player) {
  const c = inventory(player), slot = player.selectedSlotIndex;
  if (c.getItem(slot)?.typeId !== OLD_BLASTER) return false;
  c.setItem(slot, new ItemStack("qol:laser_gun_iron", 1)); return true;
}
export function laserGunTick() {
  gunDamageTick(); nailgunTick(RAIL); poopTick(); songTick();
  if (system.currentTick % 200 === 0) for (const [id, c] of cracked) if (system.currentTick > c.until) cracked.delete(id);
  if (system.currentTick % 10 === 0) for (const p of world.getAllPlayers()) { try { swapOld(p); } catch {} }
  for (const [key, q] of queued) {
    if (system.currentTick > q.until) { queued.delete(key); continue; }
    try { if (inventory(q.player).getItem(q.player.selectedSlotIndex)?.typeId !== q.id || isDead(q.player)) queued.delete(key); else if (fire(q.player, q.id) !== "no") queued.delete(key); } catch (e) { queued.delete(key); warnOnce("gun-queued", e); }
  }
  for (const [key, h] of held) {
    let now; try { now = inventory(h.player).getItem(h.player.selectedSlotIndex)?.typeId; } catch { held.delete(key); continue; }
    if (now !== h.id || isDead(h.player)) { held.delete(key); continue; }
    try { fire(h.player, h.id); } catch (e) { warnOnce("gun-auto", e); }
  }
}
/** a press: it shoots, or it is remembered if it came only a moment too early */
export function press(player, id) {
  const r = fire(player, id, false, true); if (r === "charging" || r === "charge") return r; const wait = (ready.get(player.id + GUNS[id].kind) ?? 0) - system.currentTick;
  if (r === "no" && wait > 0 && wait <= SPECS.buffer && !held.has(player.id)) queued.set(player.id, { player, id, until: system.currentTick + SPECS.buffer + 1 });
  return r;
}
export function laserGunForget(id) { for (const m of [heat, held, open, last, hush, wild, queued]) m.delete(id); for (const m of [ready, able]) for (const k of m.keys()) if (k.startsWith(id)) m.delete(k); for (const k of open.keys()) if (k.startsWith(id)) open.delete(k); feelForget(id); nailgunForget(id); songForget(id); }
export function initLaserGuns() {
  initGunDamage(); initPoop(); onGrab.push(drawStrongest);
  world.afterEvents.entityHitEntity.subscribe((ev) => { try { if (ev.damagingEntity?.typeId === "minecraft:player") onBlow(ev.damagingEntity, ev.hitEntity); } catch (e) { warnOnce("gun-blow", e); } });
  world.afterEvents.itemUse.subscribe((ev) => { try { const id = ev.itemStack?.typeId; if (GUNS[id]) press(ev.source, id); } catch (e) { warnOnce("gun-use", e); } });
  world.afterEvents.itemStartUse.subscribe((ev) => { try { const id = ev.itemStack?.typeId; if (GUNS[id]) held.set(ev.source.id, { player: ev.source, id }); } catch (e) { warnOnce("gun-hold", e); } });
  world.afterEvents.itemStopUse.subscribe((ev) => { try { held.delete(ev.source.id); } catch (e) { warnOnce("gun-release", e); } });
  try { world.afterEvents.playerSwingStart.subscribe((ev) => { try { onSwing(ev); } catch (e) { warnOnce("gun-swing", e); } }); } catch (e) { warnOnce("gun-noswing", e); }
  world.beforeEvents.playerInteractWithEntity.subscribe((e) => {
    try {
      if (!GUNS[e.itemStack?.typeId]?.withCat || !CATS.has(e.target?.typeId)) return;
      e.cancel = true;
      const player = e.player, cat = e.target;
      system.run(() => { try { grabCat(player, cat); } catch (err) { warnOnce("cat-grab", err); } });
    } catch (err) { warnOnce("cat-grab", err); }
  });
}
