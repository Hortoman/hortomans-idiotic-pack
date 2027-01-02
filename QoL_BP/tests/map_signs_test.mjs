// The stickers over the map: does the HUD file put every picture where its land is, in each corner, size, shape and zoom; who gives way; what shows and what may not; and what it costs. Only mock-tested.
import { existsSync, readFileSync } from "node:fs";
import { system } from "@minecraft/server";
import { World, mkPlayer } from "./world_mock.mjs";
import { signsOn, cellsOf, hud, placeOf } from "./sign_reader.mjs";
const S = await import("./scripts/map_signs.js"), M = await import("./scripts/map.js"), W = await import("./scripts/waypoints.js"), C = await import("./scripts/config.js"), D = await import("./scripts/sign_data.js"), HUD = await import("./scripts/hud.js"), P = await import("./scripts/places.js"), PAN = await import("./scripts/map_pan.js"), SN = await import("./scripts/sonar.js");
let bad = 0; const ok = (c, m) => { if (!c) bad++; console.log((c ? "ok   " : "FAIL ") + m); };
const near = (a, b, e) => Math.abs(a - b) <= e, NAME = new Map(); for (const [t, l] of [["", D.ONE], ["lead ", D.LEAD], ["several ", D.PILE]]) for (const [k, n] of Object.entries(l)) NAME.set(n, t + k);
for (let i = 0; i < 16; i++) NAME.set(D.POINTER + i, "pointer " + i);
const say = (l) => l.map((s) => `${NAME.get(s.pic)} ${(s.c + 1e-9).toFixed(1).replace(/^-0\.0$/, "0.0")},${(s.r + 1e-9).toFixed(1).replace(/^-0\.0$/, "0.0")}`).join(" | ");
const flat = () => { const w = new World(); w.getTopmostBlock = () => ({ typeId: "minecraft:grass_block", y: 63 }); return w; };
let serial = 0;
const person = (w = flat(), set = {}) => { const p = mkPlayer("s" + ++serial, w, 0.5, 0.5); p.location = { x: 0.5, y: 64, z: 0.5 }; p.getSpawnPoint = () => undefined; p.getRotation = () => ({ x: 0, y: 0 }); Object.assign(C.getCfg(p), { mapView: 1, mapZoom: 1, mapSpawn: false, idiotMeter: false, mobHp: 0, ...set }); return p; };
const beast = (id, typeId, x, z, more = {}) => ({ id, typeId, location: { x: x + 0.5, y: 64, z: z + 0.5 }, isValid: true, hasComponent: () => true, hasTag: () => false, getComponent: () => undefined, ...more });
const draw = (p, view = M.MINI[0], shape = "circle") => { system.currentTick += 5; return M.renderMapHud(p, C.getCfg(p), view, shape); };

// ---- the numbers of the two files agree
{ const wrong = [];
  for (const [c, name] of [["c", "qol_map_tr_c"], ["m", "qol_map_tr_m"], ["l", "qol_map_tr_l"], ["h", "qol_map_huge"]]) {
    const m = hud[name], label = JSON.stringify(m).match(/"font_scale_factor":([\d.]+),"line_padding":-1/); const q = S.PANELS[c];
    if (m.size[0] !== q.w || m.size[1] !== q.h || Number(label[1]) !== q.k) wrong.push(c);
  }
  ok(!wrong.length && hud.qol_signs_tr.size[0] === S.BOX && hud.qol_signs_huge.size.join() === S.BOX_HUGE.join() && hud.qol_signs_tr.controls.length === S.SLOTS && hud.qol_signs_huge.controls.length === S.SLOTS_HUGE, `map, letters and boxes measure the same in the HUD file and in the script (${wrong})`);
  const all = [D.NONE, ...NAME.keys()], lost = all.filter((n) => !existsSync(`${process.env.QOL_RP}/textures/ui/signs/s${n}.png`) || n < 100 || n > 999);
  ok(!lost.length && all.length > 70, `${all.length} pictures, each with its file and three digits (${lost})`); }

// ---- every picture lies on its land
{ const off = []; let n = 0, worst = 0;
  for (const corner of [0, 1, 2, 3]) for (const size of [0, 1, 2, 3]) for (const [x, y] of [[0, 0], [-30, 12], [33, -33], [-33, -33], [33, 33], [21.4, -7.7]]) {
    const giant = size === 3, code = "cmlh"[size], panel = S.PANELS[code], name = ["TL", "TR", "BL", "BR"][corner], far = giant ? 3 : 1;
    const out = signsOn(giant ? "qolmapHRhxx" : `qolmap${name}${code}xx`, S.signText([null, { pic: 101, x: x * far, y }], panel, name, giant) + `qolbar${name}${code}§f1, 2, 3`); n++;
    const e = out.length === 1 ? Math.hypot(out[0].x - x * far, out[0].y - y) : 99; worst = Math.max(worst, e); if (e > 0.2 || out[0]?.pic !== 101) off.push(`${name}${code} ${x},${y}: ${out[0]?.x},${out[0]?.y}`);
  }
  ok(!off.length, `${n} places in four corners, three sizes and on the Full Map: at most ${worst.toFixed(2)} units (${(worst * 2.8).toFixed(1)} px) off (${off.slice(0, 2)})`);
  const t = S.signText([{ pic: 101, x: 0, y: 0 }], S.PANELS.c, "TR", false);
  ok(!signsOn("qolmapTRc", "qolbarTRc§f1, 2, 3").length && !signsOn("qolmapOFF", t + "qolbarTR0").length && !signsOn("qolmapOFFTR", t).length, "no signs sent, or no map: no picture");
  const seen = JSON.stringify(hud).match(/'((?:§.)+)'/g).map((q) => q.slice(1, -1)).filter((q) => q !== S.MARK), many = S.signText(Array.from({ length: 20 }, (_, i) => ({ pic: 100 + (i * 37) % 900, x: (i * 53) % 190 - 95, y: (i * 29) % 120 - 60 })), S.PANELS.h, "TR", true);
  ok(!seen.some((q) => many.includes(q)), `none of the ${new Set(seen).size} other signs of the HUD can be read out of the places`);
  ok(!/[^§d0-9r]/.test(many) && many.split("§").slice(1).every((q) => q.length === 1), "and no label can show them: every letter stands behind its §"); }

// ---- land and sign, with the relief
{ const w = flat(); w.getTopmostBlock = ({ x, z }) => { const h = x >= 4 && x <= 8 && z >= -6 && z <= -2; return { typeId: h ? "minecraft:red_wool" : "minecraft:grass_block", y: h ? 69 : 63 }; };
  const p = person(w); W.setWaypoint(p, { name: "Roof", x: 6, z: -2 }); let r; for (let i = 0; i < 30; i++) r = draw(p, M.MINI[0], "square");
  const s = cellsOf(r.signs)[0]; ok(s && NAME.get(s.pic) === "lead pin" && near(s.c, 6, 0.1) && near(s.r, -5, 0.1), `a pin on a roof rises with the roof (${say([s])})`);
  const lost = []; for (const shape of ["circle", "hex", "square"]) for (const zoom of [1, 2, 3, 4, 5]) for (const size of [0, 1, 2]) for (const [dx, dz] of [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [-1, 1]]) for (const far of [6, 900]) {
    const q = person(undefined, { mapZoom: zoom, mapSize: size }), st = [1, 2, 3, 4, 8][zoom - 1]; W.setWaypoint(q, { name: "A", x: dx * far * (far < 9 ? st : 1), z: dz * far * (far < 9 ? st : 1) });
    const l = cellsOf(draw(q, M.MINI[size], shape).signs, "cml"[size]), a = l.find((e) => NAME.get(e.pic) === "lead pin"), b = l.find((e) => e.pic >= D.POINTER), half = M.MINI[size].cols / 2;
    const side = a && Math.sign(Math.round(a.c / 2)) === dx && Math.sign(Math.round(a.r / 2)) === dz;
    const right = far < 9 ? a && !b && near(a.c, dx * far, 0.1) && near(a.r, dz * far, 0.1) : a && b && side && Math.hypot(b.c, b.r) > Math.hypot(a.c, a.r) + 2 && Math.abs(a.r) + 4 < half && Math.cos(Math.atan2(b.c * 1.195, -b.r) - (b.pic - D.POINTER) * Math.PI / 8) > 0.96;
    if (!right) lost.push(`${shape} ${zoom} ${size} ${dx},${dz} ${far}: ${say(l)}`);
  }
  ok(!lost.length, `the followed pin lies on its land, or whole inside the rim with its pointer outside it (${lost.length}: ${lost.slice(0, 3).join(" // ")})`); }

// ---- who shows, who gives way
{ const w = flat(), p = person(w, { mapSpawn: true }); w.id = "minecraft:overworld"; p.getSpawnPoint = () => ({ dimension: w, x: -8, y: 64, z: 0 });
  W.setWaypoint(p, { name: "Mine", pic: "mine", x: 8, y: 60, z: -8 }); W.setWaypoint(p, { name: "House", pic: "house", x: 0, y: 64, z: 10 });
  const list = () => cellsOf(draw(p).signs); let l = list();
  ok(l.length === 3 && say(l).includes("lead house 0.0,10.0") && say(l).includes("mine 8.0,-8.0") && say(l).includes("home -8.0,0.0"), `three places, the followed one golden (${say(l)})`);
  p.setDynamicProperty("qol:death", JSON.stringify({ dim: w.id, x: 9, y: 64, z: -7, at: 0 }));
  l = list(); ok(l.length === 3 && say(l).includes("several death") && !/mine/.test(say(l)), `where he died lies on the mine: the death stays and says there is more (${say(l)})`);
  p.setDynamicProperty("qol:death", undefined); W.setWaypoint(p, null);
  ok(W.waypoints(p).length === 2 && /^lead home/.test(say(list())), `nobody followed: home leads (${say(list())})`);
  W.setWaypoint(p, { name: "Hell", dim: "minecraft:nether", x: 0, z: 0 }); ok(!/pin/.test(say(list())), "a waypoint of another dimension is not shown");
  const cows = Array.from({ length: 7 }, (_, i) => beast("cow" + i, "minecraft:cow", 8 + i % 3, 6 + (i / 3 | 0))); w.ents.push(...cows.map((e) => Object.assign(e, { dimension: w }))); const A = await import("./scripts/map_atlas.js");
  const marks = [...draw(p).gridText].filter((c) => c === A.RADAR.passive).length; ok(marks === 1, `seven cows in one place: ${marks} mark`);
  w.ents.length = 0; w.ents.push(beast("sam", "minecraft:player", 5, -5, { name: "Sam" }), beast("w", "minecraft:warden", -6, -9), beast("h", "minecraft:horse", 10, 4, { getComponent: (c) => (c === "minecraft:tameable" ? { tamedToPlayerId: p.id } : undefined) }), beast("h2", "minecraft:horse", -10, 8, { getComponent: (c) => (c === "minecraft:tameable" ? { tamedToPlayerId: "another" } : undefined) }), beast("h3", "minecraft:horse", -12, -3, { getComponent: (c) => (c === "minecraft:tamemount" ? { tamedToPlayerId: "another" } : c === "minecraft:is_tamed" ? {} : undefined) }), beast("still", "qol:still_babel_guard", 3, 11), beast("far", "minecraft:warden", 60, 0)); w.ents.forEach((e) => (e.dimension = w));
  l = say(list()); ok(/player 5\.0,-5\.0/.test(l) && /warden -6\.0,-9\.0/.test(l) && /horse 10\.0,4\.0/.test(l) && !/-10\.0,8\.0|-12\.0,-3\.0/.test(l) && /boss_far/.test(l), `a friend, a boss, his own horse and not another's, and a boss out of sight as a dot (${l})`);
  // Seen on the official server: the map had asked about the wild horse before it was tamed, and kept that answer for ten seconds.
  let tame = false; const others = w.ents.splice(0); w.ents.push(Object.assign(beast("colt", "minecraft:horse", 9, 5, { getComponent: (k) => (k === "minecraft:is_tamed" && tame ? {} : k === "minecraft:tamemount" && !tame ? {} : undefined) }), { dimension: w }));
  const wild = say(list()); tame = true; const t0 = system.currentTick; while (!/horse/.test(say(list())) && system.currentTick - t0 < 400) system.currentTick += 5; const after = system.currentTick - t0; w.ents.splice(0, 9, ...others);
  ok(!/horse/.test(wild) && after <= 60, `a wild horse has no sign, and once tamed it gets one soon (${after} ticks)`);
  // A creature with a drawing of its own shows it; whoever has none shows the picture of its kind.
  { const was = w.ents.splice(0), mine = { getComponent: (k) => (k === "minecraft:tameable" ? { tamedToPlayerId: p.id } : undefined) }; w.ents.push(...[beast("dog", "minecraft:wolf", 12, 4, mine), beast("llama", "minecraft:llama", -13, 5, mine), beast("drake", "minecraft:ender_dragon", 2, -13), beast("old", "minecraft:elder_guardian", -5, -12)].map((e) => Object.assign(e, { dimension: w })));
    const l = say(list()); w.ents.splice(0, 9, ...was); ok(/dog 12/.test(l) && /pet -13/.test(l) && /dragon 2/.test(l) && /boss -5/.test(l), `a dog is a dog, a dragon a dragon; a llama has the paw of all tame ones, a guardian the mask of all bosses (${l})`);
    ok(Object.values(D.CREATURES).every((k) => D.ONE[k] && D.PILE[k]), `${Object.keys(D.CREATURES).length} creatures with a picture of their own, each also for several in one place`); }
  const c = C.getCfg(p); for (const k of S.KINDS) { if (k.cfg) c[k.cfg] = false; else c.mapSignsOff[k.key] = true; } ok(!list().length, `all kinds off: nothing (${say(list())})`);
  c.mapStickers = false; c.mapSpawn = true; c.mapSignsOff = {}; const r = draw(p); ok(!r.signs && r.gridText.includes(A.RADAR.spawn) && r.gridText.includes(A.RADAR.player), "stickers off: points of the map, as before"); }

{ const w = flat(), p = person(w); W.setWaypoint(p, { name: "Goal", auto: false, x: 15, z: 0 }); W.setWaypoint(p, { name: "Under", pic: "star", auto: false, x: 1, z: 1 }); W.setWaypoint(p, W.waypoints(p).find((q) => q.name === "Goal"));
  ok(!/star/.test(say(cellsOf(draw(p).signs))), "nothing lies under his arrow"); C.getCfg(p).mapPointer = 0; ok(/star 1\.0,1\.0/.test(say(cellsOf(draw(p).signs))), "without an arrow it does"); C.getCfg(p).mapPointer = 2; W.setWaypoint(p, W.waypoints(p).find((q) => q.name === "Under")); ok(/lead star 1\.0,1\.0/.test(say(cellsOf(draw(p).signs))), "and the one he follows always shows: he has arrived"); }

// ---- a crowd: a limit, and the weightiest stay
{ const w = flat(), p = person(w); for (let i = 0; i < 29; i++) W.setWaypoint(p, { name: "P" + i, pic: "star", x: (i % 6) * 6 - 15, z: (i / 6 | 0) * 6 - 14 }); W.setWaypoint(p, { name: "Goal", x: 300, z: 0 });
  const mini = cellsOf(draw(p).signs), full = cellsOf(draw(p, { cols: 81, rows: 61, giant: true }, "square").signs, "h");
  ok(mini.length === S.SLOTS && full.length === S.SLOTS_HUGE && mini.some((s) => NAME.get(s.pic) === "lead pin"), `thirty waypoints: ${mini.length} signs on the minimap, ${full.length} on the Full Map, the followed one among them`);
  const close = mini.filter((s) => s.pic < D.POINTER).some((a, i, l) => l.slice(i + 1).some((b) => NAME.get(a.pic) !== "lead pin" && NAME.get(b.pic) !== "lead pin" && Math.hypot(a.x - b.x, a.y - b.y) < 10.5)); ok(!close, "none lies on another");
  ok(W.waypoints(p).length === W.MOST && W.setWaypoint(p, { name: "One more", x: 999, z: 999 }) === null && W.waypoints(p).length === W.MOST, `${W.MOST} are the most, and the next is refused, not put in another's place`); }

// ---- the moved Full Map
{ const w = flat(); w.id = "minecraft:overworld"; const p = person(w, { giantMap: true, giantLayer: "surface", mapZoom: 1 }); let yaw = 0; p.getRotation = () => ({ x: 0, y: yaw }); p.teleport = (_, o) => { yaw = o.rotation.y; };
  const sent = []; p.onScreenDisplay = { setTitle: (t, o) => sent.push([t, o.subtitle]), setActionBar() {} };
  W.setWaypoint(p, { name: "Base", x: 20, z: 0 }); const tick = (n) => { for (let i = 0; i < n; i++) HUD.hudTick(p, ++system.currentTick, [p]); };
  tick(40); const before = signsOn(...sent.at(-1)); for (let i = 0; i < 20; i++) { yaw -= 1.5; tick(1); } tick(20); const after = signsOn(...sent.at(-1)), off = PAN.panOf(p.id), cw = 9.295 * 0.224 * 1.195;
  const me = after.find((s) => NAME.get(s.pic) === "you"), pin = (l) => l.find((s) => NAME.get(s.pic) === "lead pin");
  ok(off && me && near(me.x, (0 - Math.floor(off.x)) * cw, 0.3) && near(pin(after).x - me.x, pin(before).x, 0.3), `dragged ${off?.x.toFixed(1)} blocks: he is a sign of his own, and the pin moved with its land`);
  const n = sent.length; tick(200); ok(sent.length - n <= 200 / 30 + 1, `and with the finger still, ${sent.length - n} titles in ten seconds: only the ones that keep it alive`);
  ok(new Set(sent.slice(-3).map((s) => s[1])).size === 1, "each the same as the one before"); }

// ---- only what he found
{ const w = flat(); w.id = "minecraft:overworld"; const p = person(w), q = person(w); const E = await import("@minecraft/server");
  E.world.setDynamicProperty("qol:babel_sites", undefined); const B = await import("./scripts/babel.js"), N = await import("./scripts/nests.js");
  const key = Object.keys(N.loadNests()); N.loadNests()["0,0"] = { x: 12, y: 64, z: 4, s: 1 }; N.loadNests()["1,0"] = { x: 400, y: 64, z: 4, s: 1 };
  p.location = { x: 200, y: 64, z: 4 }; E.world.getAllPlayers = () => [p, q]; q.location = { x: -900, y: 64, z: 0 }; P.placesTick(); const none = W.finds(p).length; p.location = { x: 0.5, y: 64, z: 0.5 }; P.placesTick(); P.placesTick();
  ok(!none && W.finds(p).length === 1 && W.finds(p)[0].k === "nest" && !W.finds(q).length, "an anthill goes on the map of who stood before it, once, and on nobody else's");
  ok(/nest 12\.0,4\.0/.test(say(cellsOf(draw(p).signs))), "and there it is");
  // As the official server does it: the event names the place he would stand at, unrounded by any portal; he stands in the real one some ticks later.
  const due = []; E.system.runTimeout = (f, n = 1) => { due.push([E.system.currentTick + n, f]); }; const run = (n) => { for (let i = 0; i < n; i++) { E.system.currentTick++; for (const t of due.splice(0)) if (t[0] <= E.system.currentTick) t[1](); else due.push(t); } };
  const hell = Object.assign(flat(), { id: "minecraft:nether", getBlock: ({ x, z }) => ({ typeId: Math.floor(x) === -1 && Math.floor(z) === -1 ? "minecraft:portal" : "minecraft:air" }) }), end = Object.assign(flat(), { id: "minecraft:the_end", getBlock: ({ y }) => ({ typeId: Math.floor(y) === 48 ? "minecraft:obsidian" : "minecraft:air" }) });
  const go = (who, from, to, raw, real, wait = 8) => { const a = { ...who.location }; who.dimension = to; who.location = { ...raw }; P.throughPortal({ player: who, fromDimension: from, toDimension: to, fromLocation: a, toLocation: raw }); run(wait); who.location = { ...real }; run(210); };
  const ends = (who, k) => W.finds(who).filter((f) => f.k === k).map((f) => `${f.d.slice(10)} ${f.x},${f.z}`).join(" | ");
  p.location = { x: -8.5, y: 64, z: -2.5 }; q.location = { x: 0, y: 64, z: 0 }; go(p, w, hell, { x: 0, y: 66, z: 0 }, { x: -0.5, y: 60, z: -1 }); go(q, w, hell, { x: 90, y: 70, z: 0 }, { x: 90, y: 64, z: 0 });
  ok(ends(p, "portal") === "overworld -9,-3 | nether -1,-1" && !W.finds(q).length, `a portal: both ends, for who went through it, where he really came out; sent by a command, nothing (${ends(p, "portal")} / ${ends(q, "portal")})`);
  q.location = { x: 30, y: 30, z: 30 }; go(q, w, end, { x: 100, y: 50, z: 0 }, { x: 100.5, y: 49, z: 0.5 }); ok(ends(q, "gate") === "overworld 30,30", `the way into the End is kept (${ends(q, "gate")})`);
  ok(!due.length, "and nobody is watched for longer than ten seconds"); p.dimension = q.dimension = w; p.location = { x: 0.5, y: 64, z: 0.5 }; ok(/portal -9\.0,-3\.0/.test(say(cellsOf(draw(p).signs))), "its picture lies where it is"); }

// ---- the pin of an earlier version
{ const p = person(); p.setDynamicProperty("qol:wp", JSON.stringify({ name: "Pin", dim: "minecraft:overworld", x: 5, y: 70, z: -5 })); p.dimension.id = "minecraft:overworld";
  ok(W.getWaypoint(p)?.x === 5 && W.waypoints(p).length === 1 && /lead pin 5\.0,-5\.0/.test(say(cellsOf(draw(p).signs))), "the saved pin of 2.113 is there, in the list, and leads");
  W.setWaypoint(p, { name: "Farm", pic: "farm", x: 9, z: 9 }); ok(W.waypoints(p).length === 2, "a second one does not take its place");
  const e = W.editWaypoint(p, W.waypoints(p)[0], { name: "Old pin" }); ok(!e.auto && W.waypoints(p).some((w) => w.name === "Old pin"), "it can be given a name"); W.setWaypoint(p, null); ok(W.waypoints(p).length === 2 && !W.getWaypoint(p), "clearing stops the way, not a waypoint with a name"); }

// ---- the cave view has them too, and what it costs
{ const w = flat(); w.typeAt = (x, y) => (y === 60 || y >= 64 ? "minecraft:stone" : y < 60 ? "minecraft:stone" : "minecraft:air"); const p = person(w, { mapView: 2 }); p.location.y = 61; W.setWaypoint(p, { name: "Deep", x: 7, y: 61, z: 7 }); w.ents.push(beast("above", "minecraft:warden", -5, -5, { dimension: w }));
  const r = SN.renderSonarHud(p, C.getCfg(p), ++system.currentTick, M.MINI[0], "circle"); ok(/lead pin 7\.0,7\.0/.test(say(cellsOf(r.signs))), "the cave view shows the pin"); 
  w.ents.at(-1).location.y = 90; system.currentTick += 5; ok(!/boss/.test(say(cellsOf(SN.renderSonarHud(p, C.getCfg(p), system.currentTick, M.MINI[0], "circle").signs))), "and no boss that stands on the land above"); }
{ const w = flat(), p = person(w); for (let i = 0; i < 12; i++) W.setWaypoint(p, { name: "P" + i, x: i * 5 - 30, z: i * 3 - 15 }); for (let i = 0; i < 40; i++) w.ents.push(beast("c" + i, "minecraft:cow", i % 9, i % 7, { dimension: w }));
  const cfg = C.getCfg(p), time = (on) => { cfg.mapStickers = on; for (let i = 0; i < 300; i++) draw(p, M.MINI[2]); let best = Infinity; for (let k = 0; k < 10; k++) { const t = performance.now(); for (let i = 0; i < 200; i++) draw(p, M.MINI[2]); best = Math.min(best, (performance.now() - t) / 200); } return best; };   // the best of ten: a busy computer only ever adds
  time(true); const a = time(false), b = time(true); console.log(`     a picture of 55 x 55 with 12 waypoints and 40 cows: ${a.toFixed(3)} ms as points, ${b.toFixed(3)} ms with stickers; ${draw(p).signs.length} letters sent`); ok(b < a + 0.15, "stickers cost next to nothing"); }
console.log(bad ? `\n${bad} FAILED` : "\nall passed"); if (bad) process.exitCode = 1;
