// The museum's figures are alive without a mind: what they play exists, they come back to rest, nothing of them can hurt, be hurt, walk or leave. The pedestal before each room opens the page of its animal; inside the zoo the book is the museum's copy and the visitor's own stays as it was.
import { readFileSync, readdirSync } from "node:fs";
import { World, mkPlayer } from "./world_mock.mjs";
import { world, system } from "@minecraft/server";
const Z = await import("./scripts/zoo.js"), D = await import("./scripts/zoo_dioramas.js"), T = await import("./scripts/tome.js"), G = await import("./scripts/zoo_guide.js"), P = await import("./scripts/zoo_pedestal.js"), { STILLS, TONES } = await import("./scripts/zoo_stills.js"), { ANIMALS } = await import("./scripts/tome_data.js");
let bad = 0; const ok = (c, t) => { if (!c) bad++; console.log((c ? "ok   " : "FAIL ") + t); };
const none = (name, l) => ok(!l.length, name + (l.length ? ": " + l.slice(0, 6).join("; ") : ""));
const R = (process.env.PACK_ROOT ?? "..") + "/", json = (f) => JSON.parse(readFileSync(R + f, "utf8"));
const M = await import("./scripts/zoo_museum.js"), p = M.museumPlan(); G.usePlan(Z.planIn); const rooms = p.rooms, of = (t) => rooms.find((e) => e.title === t);

// ---- the files
const clips = new Set(); for (const f of readdirSync(R + "QoL_RP/animations")) if (f.endsWith(".json")) for (const k of Object.keys(json("QoL_RP/animations/" + f).animations)) clips.add(k);
const lost = [], dull = [], far = [], loops = [], alive = [], wild = [];
for (const [mob, s] of Object.entries(STILLS)) {
  const c = json(`QoL_RP/entity/still_${mob}.entity.json`)["minecraft:client_entity"].description, k = json(`QoL_RP/animation_controllers/still_${mob}.animation_controllers.json`).animation_controllers[c.animations.scene], said = (st) => st.animations.flatMap((a) => (typeof a === "string" ? [a] : Object.keys(a)));
  for (const [name, id] of Object.entries(c.animations)) if (!id.startsWith("controller.") && !clips.has(id)) lost.push(`${mob}: ${id}`);
  for (const st of Object.values(k.states)) for (const a of said(st)) if (!c.animations[a]) lost.push(`${mob}: ${a}`);
  if (c.scripts.animate.join() !== "scene") loops.push(mob);
  if (s.show.length < 1 || s.show.length > 3 || s.show.reduce((a, b) => a + b, 0) > 15 || Object.keys(k.states).length !== s.show.length + 1) dull.push(`${mob} ${s.show}`);
  for (const [n, st] of Object.entries(k.states)) if (n !== k.initial_state && !st.transitions.some((t) => t[k.initial_state])) loops.push(`${mob}: no way back from ${n}`);
  for (const a of k.states[k.initial_state].animations) if (typeof a === "object") for (const [name, w] of Object.entries(a)) if (/^(live|work)/.test(name) && !/distance_from_camera/.test(w)) far.push(`${mob}: ${name}`);
  const e = json(`QoL_BP/entities/still_${mob}.json`)["minecraft:entity"], parts = { ...e.components, ...Object.assign({}, ...Object.values(e.component_groups ?? {})) };
  for (const q of Object.keys(parts)) if (/^minecraft:(behavior\.|movement|navigation|attack|projectile|shooter|area_attack|leashable|rideable|interact|inventory|loot|experience|breedable|tameable)/.test(q) && !(q === "minecraft:movement" && !parts[q].value)) wild.push(`${mob}: ${q}`);
  if (e.components["minecraft:damage_sensor"]?.triggers?.deals_damage !== "no" && JSON.stringify(e.components["minecraft:damage_sensor"]).indexOf('"deals_damage":false') < 0 && JSON.stringify(e.components["minecraft:damage_sensor"]).indexOf('"no"') < 0) alive.push(`${mob}: can be hurt`);
  if (e.components["minecraft:pushable"]?.is_pushable !== false) alive.push(`${mob}: can be pushed`);
  if (!e.description.properties["qol:show"]?.client_sync) alive.push(`${mob}: no qol:show`);
}
none("every clip a figure plays is in a file", lost); none("the moves behind the button: one to three, 15 seconds at most", dull);
none("one controller each, and from every move there is a way back to rest", loops); none("away from the eye nothing moves", far);
none("no figure can walk, attack, be ridden or give anything", wild); none("none can be hurt or pushed", alive);

// ---- in the zoo
const w = new World(); w.id = M.MUSEUM_DIM; w.base = () => "minecraft:stone"; world.getDimension = () => w; let now = 0, queue = [], sets = 0;
system.runTimeout = (f, n = 1) => { queue.push([now + Math.max(1, n), f]); return queue.length; }; system.run = (f) => system.runTimeout(f, 1);
const pass = (n) => { for (const end = now + n; now < end;) { now++; const due = queue.filter(([t]) => t <= now); queue = queue.filter(([t]) => t > now); for (const [, f] of due) f(); } };
const block = w.getBlock.bind(w); w.getBlock = (l) => { const b = block(l); if (b) b.getComponent ??= () => undefined; return b; };
const spawn = w.spawnEntity.bind(w); w.spawnEntity = (id, l) => { const m = spawn(id, l), v = {}; m.getProperty = (k) => v[k]; m.setProperty = (k, x) => { sets++; v[k] = x; }; m.triggerEvent = () => { sets++; }; m.setRotation = () => { sets++; }; return m; };
const K = of("Mantis"), star = K.members[0];
Z.populate(w, p, K.members); pass(5); const m = w.getEntities({ type: star.id, tags: [star.tag] })[0]; ok(m && m.getProperty("qol:pose") === star.still.pose, "a figure is put in its pose");
sets = 0; for (let i = 0; i < 20; i++) { Z.populate(w, p, K.members); pass(40); } ok(sets === 0, "at rest the script writes nothing: " + sets);
const seconds = STILLS[star.id.replace("qol:still_", "")].show; ok(Z.seeMove(w, K) && m.getProperty("qol:show") === 1, "the button starts the first move"); ok(!Z.seeMove(w, K), "a second visitor pressing at once changes nothing");
Z.populate(w, p, K.members); ok(m.getProperty("qol:show") === 1, "and the keeper of the rooms leaves it alone"); pass(Math.round(seconds[0] * 20) + 1); ok(m.getProperty("qol:show") === (seconds.length > 1 ? 2 : 0), "the next follows");
pass(400); ok(m.getProperty("qol:show") === 0 && m.location.x === star.spot.x && m.location.z === star.spot.z, "then it rests, where it stood"); ok(Z.seeMove(w, K), "and can be asked again"); pass(400);
m.setProperty("qol:show", 2); Z.populate(w, p, K.members); ok(m.getProperty("qol:show") === 0, "a move the closing game cut off is ended");
Z.seeMove(w, K); m.isValid = false; pass(400); m.isValid = true; ok(Z.seeMove(w, K), "one that was unloaded in the middle is not stuck"); pass(400);

// ---- the pedestal
const push = (e) => globalThis.__fire("after", "buttonPush", e), tap = (e) => globalThis.__fire("before", "playerInteractWithBlock", e);
P.initPedestal(); const me = mkPlayer("me", w, 0, 0), said = []; Object.assign(me, { isValid: true, typeId: "minecraft:player", sendMessage: (t) => said.push(t), getGameMode: () => "Survival", playSound() {}, getViewDirection: () => ({ x: 0, y: 0, z: 1 }) }); globalThis.__players = [me];
const turn = async () => { for (let i = 0; i < 12; i++) await Promise.resolve(); }, pick = (label) => (f) => { const i = f.buttons.findIndex((b) => b.includes(label)); return i < 0 ? { canceled: true } : { canceled: false, selection: i }; };
const press = async (e, ...answers) => { globalThis.__shown = []; globalThis.__answers = answers; push({ source: me, dimension: w, block: { location: e.button } }); await turn(); return globalThis.__shown; };
const wrong = [], without = [];
for (const e of rooms) { const s = e.members[0].alive, a = ANIMALS.find((q) => q.id === T.alias(s)), [f] = await press(e); if (!f) { wrong.push(e.title + ": nothing"); continue; } if (!a) without.push(e.title); if (a ? f.title !== "§q§f§r" + a.name : !f.body.includes("No page")) wrong.push(`${e.title}: ${f.title}`); const gods = e.house === "gods"; for (const row of ["See It Move", "Tame One", "Back"]) if (f.buttons.some((b) => b.includes(row)) === (gods && row === "Tame One")) wrong.push(`${e.title}: ${row}`); if (a && f.buttons.length !== 5) wrong.push(`${e.title}: ${f.buttons.length} places`); }
none(`one tap opens the right page, or the plaque (${rooms.length - without.length} pages, ${without.length} plaques)`, wrong); if (process.env.LIST) console.log("without a page:", without.join(", "));
const shown = await press(K, pick("See It Move")); ok(shown.length === 1 && m.getProperty("qol:show") === 1, "See It Move on the page plays it"); pass(400);
ok((await press(K, pick("Back"))).length === 1, "Back closes, with nothing behind it"); { const spawn = w.spawnEntity.bind(w); w.spawnEntity = (id, l) => { const m = spawn(id, l); if (id === star.alive) m.getComponent = (n) => (n === "minecraft:tameable" ? { tame: () => true } : n === "minecraft:is_tamed" ? {} : undefined); return m; }; } w.base = (x, y) => (y < 64 ? "minecraft:stone" : "minecraft:air"); await press(K, pick("Tame One")); pass(20); ok(w.getEntities({ type: star.alive }).length === 1, "and the tame one still comes");
{ const ev = { player: me, block: { location: K.sign } }; globalThis.__shown = []; globalThis.__answers = []; tap(ev); pass(1); await turn(); ok(ev.cancel && globalThis.__shown.length === 1, "a tap on the plaque does the same"); const other = { player: me, block: { location: { x: 1, y: 2, z: 3 } } }; tap(other); ok(!other.cancel, "any other block is left alone"); }

// ---- one book, two views
T.known(me).target = "qol:mantis"; const before = JSON.stringify([[...T.known(me).seen], [...T.known(me).done], T.known(me).target, me.props?.["qol:tome"] ?? null]), book = () => JSON.stringify([[...T.known(me).seen], [...T.known(me).done], T.known(me).target, me.props?.["qol:tome"] ?? null]);
globalThis.__shown = []; globalThis.__answers = []; await T.openTome(me); ok(globalThis.__shown[0].buttons.length === ANIMALS.length && !globalThis.__shown[0].buttons.some((b) => b === " " || b.includes("not investigated")), "in the zoo every page is open from the start");
const page = T.pageOf("qol:mantis"); globalThis.__shown = []; globalThis.__answers = []; await T.openPage(me, page); ok(/Museum's Copy/.test(globalThis.__shown[0].body) && globalThis.__shown[0].buttons.some((b) => b.includes("Go to Its Room")), "the page says whose copy it is, and leads to the room");
w.spawnEntity("qol:mantis", { x: 0, y: 64, z: 4 }); T.seeStep(); for (let i = 0; i < 400; i++) T.studyStep(); ok(book() === before, "looking in the zoo writes nothing into the visitor's own book");
const home = new World(); home.id = "minecraft:overworld"; me.dimension = home; globalThis.__shown = []; globalThis.__answers = []; await T.openPage(me, page); ok(globalThis.__shown[0].title === "???" && globalThis.__shown[0].buttons.join() === "Back", "at home it is their own book again, and in survival no way to the room");
me.getGameMode = () => "Creative"; globalThis.__shown = []; await T.openPage(me, page); ok(globalThis.__shown[0].buttons.join() === "Go to Its Room,Back", "a creative player is led there from anywhere");
ok(G.roomOf((id) => T.alias(id) === "qol:mantis").title === "Mantis" && G.roomOf((id) => T.alias(id) === "qol:kangaroo") === undefined, "the room is the one whose star it is; no room, no row");

me.getGameMode = () => "survival"; home.spawnEntity("qol:mantis", { x: 0, y: 64, z: 4 }); T.seeStep(); ok(book() !== before && T.known(me).seen.has("qol:mantis"), "and outside it still fills by itself");

// ---- an older zoo takes the change by itself: its signature is another one (zoo_test.mjs builds again on that). And the colours
ok(+/LAYOUT = (\d+)/.exec(readFileSync(R + "QoL_BP/scripts/zoo.js", "utf8"))[1] >= 27, "the layout has a new number, so an old zoo is built again");
const apart = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]), same = [];
for (const [t, d] of Object.entries(D.DIORAMAS)) { const c = d.cast[0], tone = STILLS[c[0]].tone, mine = tone[Math.min(c[3], tone.length - 1)], best = Math.max(...d.skin.map((b) => apart(TONES[b], mine))); for (const b of D.staged(d).skin) if (apart(TONES[b], mine) < Math.min(20, best)) same.push(`${t}: ${b}`); }
none("no star stands on ground of its own colour", same);
// the page, the moves and "Go to Its Room" all go by the star: a guest in its place gives the room of the one the page of the other
none("the star of every room is an animal of that room", p.rooms.filter((e) => e.still && !e.shows.includes(e.members[0].alive)).map((e) => `${e.title}: ${e.members[0].alive}, not ${e.shows}`));
process.exit(bad ? 1 : 0);
