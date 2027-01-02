// Tame One at the pedestals of the museum: the animal comes beside whoever asked, on land that is loaded, and the one from before stays until the new one is there.
// The ground is the one the builder lays; what the game does when it refuses a spawn or loses an animal is played by hand. Only mock-tested.
import { system } from "@minecraft/server";
import { World, mkPlayer } from "./world_mock.mjs";
let bad = 0; const ok = (c, t) => { if (!c) bad++; console.log((c ? "ok   " : "FAIL ") + t); };
const none = (name, l) => ok(!l.length, name + (l.length ? ": " + l.slice(0, 6).join("; ") + (l.length > 6 ? ` and ${l.length - 6} more` : "") : ""));
const Z = await import("./scripts/zoo.js"), I = await import("./scripts/zoo_isles.js");
const isle = I.isle("museum"), plan = Z.planIn(isle.dim), rooms = plan.rooms.filter((e) => e.house !== "gods"), gods = plan.rooms.filter((e) => e.house === "gods");
const named = (t) => rooms.find((e) => e.title.startsWith(t)), plaza = isle.arrive;

const grid = new Map(), key = (x, z) => (x >> 4) + "," + (z >> 4);
for (const o of isle.ops()) for (let a = o[0] >> 4; a <= o[3] >> 4; a++) for (let b = o[2] >> 4; b <= o[5] >> 4; b++) { const k = a + "," + b; (grid.get(k) ?? grid.set(k, []).get(k)).push(o); }
const laid = (x, y, z) => { const l = grid.get(key(x, z)) ?? []; for (let i = l.length - 1; i >= 0; i--) { const o = l[i]; if (x >= o[0] && x <= o[3] && y >= o[1] && y <= o[4] && z >= o[2] && z <= o[5]) return "minecraft:" + o[6].split(" ")[0].replace("minecraft:", ""); } return "minecraft:air"; };

let queue = [], now = 0; system.runTimeout = (f, n = 1) => { queue.push([now + Math.max(1, n), f]); }; system.run = (f) => system.runTimeout(f, 1);
const pass = (n = 20) => { for (const end = now + n; now < end;) { now++; const due = queue.filter(([t]) => t <= now); queue = queue.filter(([t]) => t > now); for (const [, f] of due) f(); } };

// reach: how far the land is loaded round the visitor. spawn: what the game does instead of giving an animal.
function museum({ base = laid, reach = 40 } = {}) {
  const w = new World(); w.id = isle.dim; w.ents = []; w.base = base; w.reads = 0; w.centre = { x: 0, z: 0 };
  const near = (l) => Math.hypot(l.x - w.centre.x, l.z - w.centre.z) <= reach, block = w.getBlock.bind(w), spawn = w.spawnEntity.bind(w);
  w.getBlock = (l) => { w.reads++; return near(l) ? block(l) : undefined; };
  w.spawnEntity = (id, l) => { w.refuse?.(id, l); if (!near(l)) throw new Error("LocationInUnloadedChunkError"); const m = spawn(id, l), mount = /mantis|gigatitan/.test(id); m.props = {}; m.setDynamicProperty = (k, v) => { m.props[k] = v; }; m.getDynamicProperty = (k) => m.props[k]; m.getProperty = () => undefined; m.addEffect = () => {}; m.calls = [];
    let his = false; m.getComponent = (n) => (!mount || w.mute ? undefined : n === "minecraft:tameable" ? { tame: () => (his = true) } : n === "minecraft:is_tamed" && his && m.events.includes("qol:tamed") ? {} : undefined); w.last = m; w.born?.(m); return m; };
  return w;
}
const visitor = (w, e, id = "me") => { const p = mkPlayer(id, w, 0, 0); p.typeId = "minecraft:player"; if (e) p.location = { x: e.button.x + (e.button.x < e.view.x ? 1.5 : e.button.x > e.view.x ? -0.5 : 0.5), y: 65, z: e.button.z + 0.5 }; if (e?.title.startsWith("Therizinosaurus")) p.location = { x: e.button.x + 0.5, y: 65, z: e.button.z - 0.5 }; w.centre = { ...p.location }; p.start = JSON.stringify(p.location); return p; };
const ask = (p, e) => Z.tameAt(p, p.dimension, e.button), said = (p) => p.msgs.map((t) => t.replace(/§./g, "")).join(" | "), dist = (a, b) => Math.hypot(a.x - b.x, a.z - b.z), here = (w, m) => w.ents.includes(m);
const first = (w, p, e) => { ask(p, e); pass(); const m = w.last; p.msgs.length = 0; w.last = undefined; return m; };

// ---- at every pedestal, near and far, on the ground as it is built
{ const wrong = [], far = [], cost = [];
  for (const e of rooms) { const w = museum(), p = visitor(w, e); w.reads = 0; ask(p, e); cost.push(w.reads); pass(); const m = w.last, { w: wide, h: high } = e.members[0], t = (why) => wrong.push(`${e.title}: ${why}`);
    if (!m) { t("no animal, " + said(p)); continue; }
    far.push(dist(m.location, p.location)); const l = m.location, r = wide / 2;
    if (dist(l, p.location) > 9) t(`${Math.round(dist(l, p.location))} blocks away`); if (dist(l, p.location) < r + 0.3) t("on top of the visitor"); if (m.dimension !== w || p.start !== JSON.stringify(p.location)) t("somebody was moved");
    for (let x = Math.floor(l.x - r); x <= Math.floor(l.x + r); x++) for (let z = Math.floor(l.z - r); z <= Math.floor(l.z + r); z++) { const under = laid(x, l.y - 1, z); if (/air$|light_block|water|slab|stairs|carpet|button|sign/.test(under)) t("under it " + under); for (let y = l.y; y < l.y + high; y++) if (!/air$|light_block/.test(laid(x, y, z))) t(`${laid(x, y, z)} in its body`); }
    const inside = plan.rooms.find((q) => Math.abs(l.y - q.y) < 5 && l.x + r > q.x0 && l.x - r < q.x1 && l.z + r > q.z0 && l.z - r < q.z1); if (inside) t("in the scene of " + inside.title);
    if (!/beside you|is yours/.test(said(p)) || /square/.test(said(p))) t("says " + said(p)); }
  none(`beside the visitor, on firm ground, with room for its body, at all ${rooms.length} pedestals`, [...new Set(wrong)]); ok(rooms.length === 15 && far.length === 15, `${far.length} animals, ${Math.min(...far).toFixed(1)} to ${Math.max(...far).toFixed(1)} blocks away, at most ${Math.max(...cost)} blocks read`); }

// ---- the insect house, with the plaza out of reach of what is loaded
const mantis = named("Mantis"), titan = named("Gigatitan"), beetle = named("Rhinoceros"), dipro = named("Diprotodon");
{ const w = museum({ reach: 30 }), p = visitor(w, mantis); ok(!w.getBlock(plaza) && dist(plaza, p.location) > 40, `the plaza is not loaded, ${Math.round(dist(plaza, p.location))} blocks away`);
  const old = first(w, p, mantis); ok(old && here(w, old) && /Mantis/.test(old.nameTag), "a mantis comes all the same"); ok(old?.props["qol:owner"] === "me" && old.events.includes("qol:tamed"), "tame, and his");
  ask(p, titan); pass(); ok(w.last && w.last !== old && here(w, w.last) && !here(w, old) && w.ents.length === 1, "the next one takes the place of that very one"); }

// ---- nothing comes: the one from before stays, the same one
function kept(name, { spoil, at = beetle, next = titan, text, base }) { const w = museum({ base, reach: 200 }), p = visitor(w, at), old = first(w, p, at), tags = old && [...old.tags].sort().join(); if (!old) return ok(false, name + ": there was none to begin with");
  spoil(w, p); let threw; try { ask(p, next); pass(60); } catch (e) { threw = e; } ok(!threw && here(w, old) && old.isValid, `${name}: the old one is still there` + (threw ? ", but it threw " + threw.message : "")); ok(w.ents.length === 1 && [...old.tags].sort().join() === tags, `${name}: and alone, as it was (${w.ents.length})`);
  const word = said(p).split(" | ").pop(); ok(text.test(word) && !/is yours|square/.test(word) && /last one stays/.test(word), `${name}: says so: ${word}`); ok(JSON.stringify(p.location) === p.start, `${name}: nobody is moved`); return [w, p, old]; }
const cell = (w, p) => { const c = { x: Math.floor(p.location.x), z: Math.floor(p.location.z) }; w.base = (x, y, z) => (y < 65 ? "minecraft:stone" : x === c.x && z === c.z ? "minecraft:air" : "minecraft:glass"); };
kept("walled in", { spoil: cell, text: /no room/i });
kept("a ledge over nothing", { spoil: (w, p) => { const c = Math.floor(p.location.x); w.base = (x, y) => (y < 65 && Math.abs(x - c) < 1 ? "minecraft:stone" : "minecraft:air"); }, text: /no room/i });
kept("a low ceiling", { at: beetle, next: mantis, spoil: (w) => { w.base = (x, y) => (y < 65 || y > 66 ? "minecraft:stone" : "minecraft:air"); }, text: /no room/i });
kept("only the block under him loaded", { spoil: (w, p) => { const g = w.getBlock; w.getBlock = (l) => (dist(l, p.location) < 1 ? g(l) : undefined); }, text: /no room/i });
kept("behind glass is not beside him", { spoil: (w, p) => { const c = { x: Math.floor(p.location.x), z: Math.floor(p.location.z) }; w.base = (x, y, z) => (y < 65 ? "minecraft:stone" : Math.max(Math.abs(x - c.x), Math.abs(z - c.z)) === 1 ? "minecraft:glass" : "minecraft:air"); }, text: /no room/i });
kept("nothing known of the air above", { spoil: (w) => { const g = w.getBlock; w.getBlock = (l) => (l.y >= 66 ? undefined : g(l)); }, text: /no room/i });
kept("light is no floor", { spoil: (w) => { w.base = (x, y) => (y === 64 ? "minecraft:light_block_15" : "minecraft:air"); }, text: /no room/i });
{ const wrong = []; for (const e of rooms) { const w = museum({ base: (x, y) => (y < 65 ? "minecraft:stone" : "minecraft:air") }), p = visitor(w, e); ask(p, e); const l = w.last?.location, r = e.members[0].w / 2; if (!l || plan.rooms.some((q) => Math.abs(l.y - q.y) < 5 && l.x + r > q.x0 && l.x - r < q.x1 && l.z + r > q.z0 && l.z - r < q.z1)) wrong.push(e.title); } none("with no edge nor plant in the way either, it keeps out of the scenes", wrong); }
{ const r = kept("the game refuses the spawn", { spoil: (w) => { w.refuse = () => { throw new Error("refused"); }; }, text: /could not/i }); if (r) { const [w, p, old] = r; w.refuse = undefined; ask(p, titan); pass(); ok(w.last && !here(w, old) && here(w, w.last), "and the next press works again"); } }
kept("gone before it is ready", { spoil: (w) => { w.born = (m) => m.remove(); }, text: /could not/i });
kept("gone while it is made tame", { spoil: (w) => { w.born = (m) => { m.triggerEvent = () => m.remove(); }; }, text: /could not/i });
kept("a mount that cannot be made tame", { spoil: (w) => { w.mute = true; }, text: /could not/i });
kept("a mount that stays wild", { spoil: (w) => { w.born = (m) => { const g = m.getComponent; m.getComponent = (n) => (n === "minecraft:is_tamed" ? undefined : g(n)); }; }, text: /could not/i });
kept("it cannot be marked", { spoil: (w) => { w.born = (m) => { m.addTag = () => { throw new Error("no tags"); }; }; }, text: /could not/i });

{ const w = museum(), p = visitor(w, mantis); let asked = 0; w.born = (m) => { const g = m.getComponent; m.getComponent = (n) => (n === "minecraft:tameable" && asked++ < 3 ? undefined : g(n)); }; ask(p, mantis); pass(); ok(here(w, w.last) && w.last.events.includes("qol:tamed") && !/could not/.test(said(p)), "one that takes a few ticks to be ready is waited for"); }

// ---- whose is whose
{ const w = museum(), a = visitor(w, beetle, "a"), b = visitor(w, beetle, "b"), his = first(w, a, beetle), hers = first(w, b, beetle); ok(here(w, his) && here(w, hers), "two visitors, an animal each");
  const figure = w.spawnEntity(beetle.members[0].id, beetle.members[0].spot ? { ...beetle.members[0].spot, y: beetle.y } : a.location); figure.addTag(beetle.members[0].tag); const before = w.spawnEntity("qol:look_echidna_adult", a.location); before.addTag("qolzoo_tame"); before.nameTag = "Echidna (yours)";
  ask(a, titan); pass(); const now1 = w.last; ok(here(w, now1) && !here(w, his), "his is replaced"); ok(here(w, hers), "hers stays"); ok(here(w, figure), "the exhibits stay"); ok(here(w, before), "one from before the change, which says not whose it is, stays");
  for (let i = 0; i < 4; i++) { ask(a, [mantis, beetle][i % 2]); pass(); } ok(w.ents.length === 4 && here(w, hers), `four more presses: still one for him (${w.ents.length} in all)`);
  Z.tend(w, plan, [a.location]); ok(here(w, hers) && here(w, w.ents.find((m) => /Rhinoceros.*yours/.test(m.nameTag))) && w.ents.filter((m) => /yours/.test(m.nameTag)).length === 3, "whoever keeps the exhibits leaves all of them alone"); }
{ const w = museum(), p = visitor(w, beetle), old = first(w, p, beetle); ask(p, titan); const one = w.last; ask(p, mantis); const two = w.last; ok(here(w, old), "pressed twice at once: the old one waits"); pass(); ok(here(w, two) && !here(w, one) && !here(w, old) && w.ents.length === 1, "and the last press counts"); }
{ const w = museum(), p = visitor(w, beetle), old = first(w, p, beetle); ask(p, titan); const one = w.last; w.born = (m) => m.remove(); ask(p, mantis); pass(); ok(here(w, one) && w.ents.length === 1 && !here(w, old), "the second of two fails: the first is kept"); }
{ const w = museum(), p = visitor(w, beetle), m = first(w, p, beetle); ok(m?.tags.has("qolzoo_calm") && /cannot be tamed/.test((ask(p, beetle), pass(), said(p))) && !/square/.test(said(p)), "a kind that cannot be tamed is harmless, and that is said: " + said(p)); }
{ const w = museum(), p = visitor(w, beetle), old = first(w, p, beetle); none("nobody in the house of gods answers, and nothing is touched", gods.filter((e) => ask(p, e) || (pass(), w.ents.length !== 1 || !here(w, old))).map((e) => e.title)); }
process.exit(bad ? 1 : 0);
