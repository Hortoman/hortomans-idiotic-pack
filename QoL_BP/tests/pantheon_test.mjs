// The Pantheon (pantheon.js, pantheon_keeper.js, make_pantheon.py): every body of the pack once, looking at the walk, with its feet on the floor and room to itself; frozen, silent and out of reach; only there while somebody walks by; and what the one who tests would do with each, in one picture.
import { readFileSync, readdirSync, existsSync } from "node:fs";
import { execFileSync } from "node:child_process";
import { World, mkPlayer } from "./world_mock.mjs";
import { world, system, __subs } from "@minecraft/server";
const P = await import("./scripts/pantheon.js"), { BODIES } = await import("./scripts/pantheon_data.js"), I = await import("./scripts/zoo_isles.js"), E = await import("./scripts/zoo_isle.js"), K = await import("./scripts/pantheon_keeper.js"), L = await import("./scripts/zoo_land.js"), Q = await import("./scripts/diag_qr.js");
let bad = 0; const ok = (c, t) => { if (!c) bad++; console.log((c ? "ok   " : "FAIL ") + t); };
const BP = process.env.QOL_BP, RP = process.env.QOL_RP, json = (p) => JSON.parse(readFileSync(p, "utf8")), F = L.FLOOR, p = P.pantheon(), spots = p.spots, roster = json(`${BP}/../tools/roster.json`), fine = (l) => `${l.length ? ": " + l.slice(0, 5).join("; ") : ""}`;
const ops = I.TESTS.ops(), at = (x, y, z) => { x = Math.floor(x); y = Math.floor(y); z = Math.floor(z); for (let i = ops.length - 1; i >= 0; i--) { const o = ops[i]; if (x >= o[0] && x <= o[3] && y >= o[1] && y <= o[4] && z >= o[2] && z <= o[5]) return o[6].split(" ")[0]; } return "air"; };

// ---- the list
ok(spots.length === BODIES.length && new Set(spots.map((s) => s.tag)).size === BODIES.length, `${BODIES.length} bodies, each in one place`);
const without = roster.filter((r) => !BODIES.some((b) => b.of === r.id)); ok(!without.length, `every row of the roster has its body${fine(without.map((r) => r.id))}`);
const other = BODIES.filter((b) => (roster.find((r) => r.id === b.of)?.show ?? "active") !== b.show); ok(!other.length, `and the word of the roster says which hall (if not: python3 QoL_BP/make_pantheon.py)${fine(other.map((b) => b.id))}`);
ok(spots.every((s) => s.hall === (s.body.show === "archive" ? "archive" : "active")), "Archived ones stand in the Archive, all others in Active");
{ const gone = []; for (const b of BODIES) { const e0 = json(`${BP}/entities/pan_${b.id}.json`), e = e0["minecraft:entity"], c = json(`${RP}/entity/pan_${b.id}.entity.json`)["minecraft:client_entity"].description, k = Object.keys(e.components);
    if (k.some((n) => /behavior|movement|navigation|ambient|environment_sensor|timer/.test(n)) || e.component_groups || e.events || e.description.properties || c.sounds || c.particle_effects) gone.push(`${b.id} has a mind`);
    if (e.components["minecraft:damage_sensor"]?.triggers[0].deals_damage !== (e0.format_version >= "1.26" ? "no" : false) || e.components["minecraft:physics"]?.has_gravity !== false || e.components["minecraft:pushable"]?.is_pushable !== false) gone.push(`${b.id} can be hurt or moved`);
    if (Object.keys(c.geometry).length !== c.render_controllers.length) gone.push(`${b.id} has a model nobody draws`); if (Object.values(c.geometry).every((g) => g.startsWith("geometry.qol")) && !Object.values(c.textures).every((t) => [".png", ".tga"].some((x) => existsSync(`${RP}/${t}${x}`)))) gone.push(`${b.id} has a coat that is not there`); }
  ok(!gone.length, `no mind, no voice, every coat is there, and nothing hurts or moves them${fine(gone)}`);
  const clips = json(`${RP}/animations/pantheon.animation.json`).animations, moving = Object.entries(clips).filter(([, a]) => /query\.|q\.|variable\.|v\.|math\./.test(JSON.stringify(a)) || Object.values(a.bones ?? {}).some((b) => Object.values(b).some((v) => v && typeof v === "object" && !Array.isArray(v)))).map(([n]) => n);
  ok(Object.keys(clips).length > 60 && !moving.length, `${Object.keys(clips).length} poses, each one still: no time and no question to the game in them${fine(moving)}`);
  const files = readdirSync(`${BP}/entities`).filter((f) => f.startsWith("pan_")), odd = files.filter((f) => !BODIES.some((b) => `pan_${b.id}.json` === f)); ok(files.length === BODIES.length && !odd.length, `no body left over from an older list${fine(odd)}`); }

// ---- where they stand
const geo = {}; for (const f of readdirSync(`${RP}/models/entity`)) if (f.endsWith(".json")) for (const g of json(`${RP}/models/entity/${f}`)["minecraft:geometry"] ?? []) geo[g.description.identifier] = g;
const turned = [], backwards = []; let heads = 0;
for (const s of spots) {
  const walk = s.face === 3 ? 1 : -1, dir = [-Math.sin((s.yaw * Math.PI) / 180), Math.cos((s.yaw * Math.PI) / 180)], off = (Math.acos(Math.max(-1, Math.min(1, dir[1] * walk))) * 180) / Math.PI; if (off > 10) turned.push(`${s.body.id} ${off.toFixed(0)}`);
  const c = json(`${RP}/entity/pan_${s.body.id}.entity.json`)["minecraft:client_entity"].description, g = geo[Object.values(c.geometry)[0]], mid = (l) => { let n = 0, z = 0; for (const b of l) for (const q of b.cubes ?? []) { const v = q.size[0] * q.size[1] * q.size[2] || 0.1; n += v; z += v * (q.origin[2] + q.size[2] / 2); } return n ? z / n : undefined; };
  const h = g && mid(g.bones.filter((b) => /^(head|skull|snout|jaw|beak)/i.test(b.name))), all = g && mid(g.bones); if (h === undefined) continue; heads++; if (h > all + 2 && !/phase|hydra|beetle_ball/.test(s.body.id)) backwards.push(`${s.body.id} ${h.toFixed(1)} ${all.toFixed(1)}`);   // a model looks to -z, and the game turns that to where the animal looks. Left out: bosses whose heads hang off their middle, and the beetle with its ball before it
}
ok(!turned.length, `every one looks straight at the walk${fine(turned)}`); ok(heads > 60 && !backwards.length, `and in ${heads} models with a head it lies on the side they look to${fine(backwards)}`);
const aside = BODIES.filter((b) => Math.abs(b.head) > 10); ok(aside.every((b) => b.id === "look_humbaba_phase0"), `no head turned aside more than 10 degrees, but one that hangs by his hands${fine(aside.map((b) => `${b.id} ${b.head}`))}`);
const air = spots.filter((s) => Math.abs(s.y - s.body.lift - (F + 2)) > 1e-6 || [at(s.x, F + 1, s.z), at(s.x, F + 2, s.z)].join() !== "light_gray_concrete,air").map((s) => s.body.id); ok(!air.length, `feet on the floor of the stage, which is there under each${fine(air)}`);
const close = []; for (let i = 0; i < spots.length; i++) for (let j = i + 1; j < spots.length; j++) { const a = spots[i], b = spots[j]; if (Math.min(a.x1, b.x1) - Math.max(a.x0, b.x0) > 0.01 && Math.min(a.z1, b.z1) - Math.max(a.z0, b.z0) > 0.01) close.push(`${a.body.id} in ${b.body.id}`); } ok(!close.length, `nobody stands in a neighbour${fine(close)}`);
const walked = spots.filter((s) => (s.face === 3 ? s.z1 > s.sign.z + 0.01 : s.z0 < s.sign.z + 0.99)).map((s) => s.body.id); ok(!walked.length, `and nobody reaches over the walk${fine(walked)}`);
const wall = ops.filter((o) => o[4] > F + 2 && !/light_block|barrier|sign/.test(o[6]) && o[3] >= p.x0 && o[0] <= P.EAST && o[5] >= p.z0 && o[2] <= L.LAB.z0 - 1); ok(!wall.length, `no wall and no glass between them${fine(wall.map(String))}`);
const dark = spots.filter((s) => at(s.x, F + 5, s.z) !== "light_block_15").map((s) => s.body.id); ok(!dark.length, `the same light over each${fine(dark)}`);
const signs = spots.filter((s) => at(s.sign.x, s.sign.y, s.sign.z) !== "birch_wall_sign" || at(s.button.x, s.button.y, s.button.z) !== "stone_button" || at(s.sign.x, s.sign.y, s.sign.z + (s.face === 3 ? -1 : 1)) === "air").map((s) => s.body.id); ok(!signs.length && new Set(spots.map((s) => `${s.sign.x},${s.sign.z}`)).size === spots.length, `each has its plate and its button, on a firm block${fine(signs)}`);
const sets = new Map(); for (const b of BODIES) if (b.nth) sets.set(b.set + b.nth[2] + b.show, [...(sets.get(b.set + b.nth[2] + b.show) ?? []), spots.find((s) => s.body === b)]);
const mixed = [...sets.values()].filter((l) => l.length > 1).filter((l) => { const o = [...l].sort((a, b) => a.body.nth[0] - b.body.nth[0]); return !o.every((s, i) => !i || (s.face === o[0].face && (s.face === 3 ? s.x > o[i - 1].x : s.x < o[i - 1].x) && Math.abs(Math.max(s.slot[0], o[i - 1].slot[0]) - Math.min(s.slot[1], o[i - 1].slot[1])) < 1.01)); }); ok(sets.size > 4 && !mixed.length, `designs and stages of one animal stand side by side, the oldest on the reader's left${fine(mixed.map((l) => l[0].body.id))}`);
const used = [...new Set(BODIES.filter((b) => b.nth?.[2] === "design").map((b) => b.set))].filter((k) => BODIES.filter((b) => b.set === k && b.use).length < 1); ok(!used.length, `of every animal with several designs the ones that live in the wild are marked${fine(used)}`);

// ---- the plates
const wide = (t) => [...t.replace(/§./g, "")].reduce((n, c) => n + ("i!.,':|".includes(c) ? 2 : c === "l" ? 3 : "tI[] ".includes(c) ? 4 : "fk()".includes(c) ? 5 : 6), 0);      // in the dots of the game's letters; a sign holds 90
const long = BODIES.filter((b) => { const l = P.plateText(b).split("\n"); return l.length > 4 || l.some((t) => wide(t) > 90); }).map((b) => P.plateText(b).replace(/\n/g, " / ")); ok(!long.length, `four short lines at most${fine(long)}`);
const old = roster.filter((r) => r.state === "redo" && r.show !== "museum" && r.show !== "archive").map((r) => r.id); ok(!old.length, `an old body stands in the museum or in the Archive, never in Active${fine(old)}`);
const wildOnes = new Set(readdirSync(`${BP}/spawn_rules`).map((f) => f.slice(0, -5))), mute = BODIES.filter((b) => b.show === "archive" && wildOnes.has(b.of) !== /still wild/.test(P.plateText(b))).map((b) => b.id); ok(wildOnes.size > 20 && !mute.length, `an archived one that still lives in the wild says so on its plate, and no other does${fine(mute)}`);
const named = ["worker_ant", "ant_queen", "look_termite_king", "look_termite_worker"].map((id) => P.nameLines(BODIES.find((b) => b.id === id)).join(" ")); ok(new Set(named).size === 4, `ants and termites each by their own name: ${named}`);
ok(new Set(BODIES.map(P.titleOf)).size === BODIES.length, "no two have the same name");

// ---- the keeper
const w = new World(); w.id = "qol:tests"; w.ents = []; world.getDimension = () => w; const made = [], texts = new Map(); let gone = 0;
w.getBlock = ({ x, y, z }) => ({ typeId: "minecraft:" + at(x, y, z), getComponent: (n) => (n === "minecraft:sign" && /sign/.test(at(x, y, z)) ? { setText: (t) => texts.set(`${x},${z}`, t) } : undefined) });
w.getEntities = ({ tags } = {}) => w.ents.filter((e) => e.isValid && (!tags || tags.every((t) => e.tags.has(t))));
const spawn = w.spawnEntity.bind(w); w.spawnEntity = (id, l, o) => { const e = spawn(id, l); e.yaw = o?.initialRotation; e.setRotation = (r) => { e.yaw = r.y; }; const r = e.remove.bind(e); e.remove = () => { gone++; r(); }; made.push(e); return e; };
const props = {}; world.getDynamicProperty = (k) => props[k]; world.setDynamicProperty = (k, v) => { if (v === undefined) delete props[k]; else props[k] = v; }; props["qol:isle_tests_built"] = JSON.stringify(E.signOf(I.TESTS));
let folk = []; world.getAllPlayers = () => folk; const quiet = globalThis.__intervals?.length ?? 0; K.initPantheon(); ok(globalThis.__intervals.length - quiet === 1, "one loop for all of them"); const [tick, pace] = globalThis.__intervals.at(-1);
const up = () => w.getEntities({ tags: ["qolzoo_pan"] }), q = mkPlayer("v", w, 0, 0); q.isValid = true; q.playSound = () => {}; const stand = (l) => { q.location = { ...l }; for (let i = 0; i < 20; i++) tick(); };
tick(); ok(!up().length && pace === 20, "nobody there: none"); folk = [q];
stand(L.LAB.stand); ok(!up().length, "who stands in the test hall has none in what he measures");
const near = (s, l, r) => Math.hypot(Math.max(s.x0 - l.x, 0, l.x - s.x1), Math.max(s.z0 - l.z, 0, l.z - s.z1)) < r, bones = (l) => l.reduce((n, e) => n + BODIES.find((b) => `qol:pan_${b.id}` === e.typeId).bones, 0);
const miss = []; let most = [0, 0, ""]; for (const s of spots) { stand(s.to); const have = up(), want = spots.filter((o) => near(o, s.to, K.IN)); if (!want.every((o) => have.some((e) => e.hasTag(o.tag) && e.yaw === o.yaw))) miss.push(s.body.id); if (have.some((e) => !spots.some((o) => e.hasTag(o.tag) && near(o, s.to, K.OUT)))) miss.push(`too many at ${s.body.id}`); if (bones(have) > most[1]) most = [have.length, bones(have), s.body.id]; }
ok(!miss.length, `walking along every stage: those within ${K.IN} blocks are there, turned to the walk, and those beyond ${K.OUT} have gone${fine(miss)}`);
console.log(`     most at once: ${most[0]} figures, ${most[1]} bones, before ${most[2]}`); ok(most[1] < 2300, "no more still bones at the worst place than were measured for the notes (performance.md)");
ok(spots.every((s) => texts.get(`${s.sign.x},${s.sign.z}`) === P.plateText(s.body)), "and every plate was written on the way");
const twin = w.spawnEntity(up()[0].typeId, up()[0].location); for (const t of up()[0].tags) twin.addTag(t); const pushed = up()[1]; pushed.location = { ...pushed.location, x: pushed.location.x + 2 }; const n0 = up().length; tick(); tick(); ok(up().length === n0 - 1 && !pushed.isValid, "a second one, or one that was moved, is put right"); folk = []; tick();

// ---- what he would do with it: pressed at the plate, for real
const turn = async () => { for (let i = 0; i < 12; i++) { await Promise.resolve(); system.__flush(); } }, press = (re) => (f) => ({ canceled: false, selection: f.buttons.findIndex((b) => re.test(b)) }), plain = (t) => t.replace(/^§c\d§r/, "").replace(/§./g, "");
const tap = async (s, ...answers) => { globalThis.__shown = []; globalThis.__answers = answers; const e = { player: q, block: { location: s.button }, cancel: false, isFirstEvent: true }; for (const f of __subs["before.playerInteractWithBlock"]) f(e); await turn(); return [e.cancel, globalThis.__shown]; };
const of = (id) => spots.find((s) => s.body.id === id), marks = () => JSON.parse(q.getDynamicProperty(K.MARKS) ?? "{}"); q.location = { ...of("look_baryonyx_fossil_mix").to };
{ const [stopped, f] = await tap(of("look_baryonyx_fossil_mix"), press(/Archive/)); ok(stopped && /Baryonyx/.test(f[0].title) && f[0].buttons.slice(0, 3).map(plain).map((t) => t.split("\n")[0]).join() === "Museum,● Active,Archive" && /as proposed/.test(f[0].buttons[1]), `the plate asks Museum, Active or Archive, with today's marked: ${f[0].buttons.map(plain).join(" | ").replace(/\n/g, " ")}`); }
ok(JSON.stringify(marks()) === '{"look_baryonyx_fossil_mix":"archive"}', "a choice is kept"); const was = JSON.stringify(roster);
{ const [, f] = await tap(of("look_baryonyx_fossil_mix")); ok(/● Archive\nyour choice/.test(plain(f[0].buttons[2])), "and shown the next time"); }
await tap(of("look_baryonyx_fossil_mix"), press(/Active/)); ok(!Object.keys(marks()).length, "back to the proposal: nothing is kept");
await tap(of("look_baryonyx_fossil_mix"), press(/Archive/)); await tap(of("therizinosaurus"), press(/Museum/));
{ const [, f] = await tap(of("look_baryonyx_fossil_mix"), press(/My Choices/)); const r = f[1]; ok(/^§q§x§r/.test(r.title) && r.body.length > 400 && r.buttons.some((b) => /Archive: .*Fossil/.test(plain(b))) && r.buttons.some((b) => /Museum: Therizinosaurus/.test(plain(b))) && r.buttons.length === 4, `one picture: the QR, and beside it what differs: ${r.buttons.map(plain).join(" | ").replace(/\n/g, " ")}`); }
ok(up().length === 0 || up().every((e) => e.isValid), "nothing in the game changes");
const read = (all) => JSON.parse(execFileSync("python3", [`${BP}/../tools/read_choices.py`, K.choicesQr(all), "--json"], { encoding: "utf8" })), some = { look_baryonyx_fossil_mix: "archive", therizinosaurus: "museum", [BODIES.at(-1).id]: BODIES.at(-1).show === "archive" ? "active" : "archive" }, every = Object.fromEntries(BODIES.map((b) => [b.id, P.CHOICES.map(([k]) => k).find((k) => k !== b.show)]));
ok(JSON.stringify(read(some)) === JSON.stringify(Object.fromEntries(BODIES.filter((b) => some[b.id]).map((b) => [b.id, some[b.id]]))) && Object.keys(read({})).length === 0, "tools/read_choices.py reads the same out of the QR");
ok(JSON.stringify(read(every)) === JSON.stringify(every) && Buffer.byteLength(K.choicesQr(every)) <= Q.QR_MAX_BYTES, `also when every one differs: ${Buffer.byteLength(K.choicesQr(every))} of ${Q.QR_MAX_BYTES} bytes`);
process.exit(bad ? 1 : 0);
