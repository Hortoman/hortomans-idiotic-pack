// The ways into the zoo as somebody reads them who does not know our words for its islands: is the creature gallery in sight, does a picture mean one thing in every menu, is going somewhere apart from repairing.
// Where each button comes out is pressed in zoo_ways_test; here only the forms, in every state of the wheel. Only mock-tested.
import { existsSync, readFileSync } from "node:fs";
import { world, system } from "@minecraft/server";
import { World, mkPlayer } from "./world_mock.mjs";
let bad = 0; const ok = (c, t) => { if (!c) bad++; console.log((c ? "ok   " : "FAIL ") + t); };
const MENU = await import("./scripts/menu.js"), U = await import("./scripts/zoo_mural.js"), Z = await import("./scripts/zoo.js"), G = await import("./scripts/zoo_guide.js"), I = await import("./scripts/zoo_isles.js"), HUD = await import("./scripts/hud.js");
G.usePlan(Z.planIn);
const land = new World(); land.base = (x, y) => (y < 64 ? "minecraft:stone" : "minecraft:air"); land.getEntities = () => []; world.getDimension = () => land;
const plain = (t) => String(t).replace(/^§(w[\dh]|[cdtT]\d?)§r/, "").replace(/§./g, "").replace(/\n/g, " ").trim(), shut = () => ({ canceled: true, cancelationReason: "UserClosed" });
let serial = 0;
function someone({ dim, creative, from, mounted, armed, at }) {
  const p = mkPlayer("d" + ++serial, land, 0.5, 0.5); p.isValid = true; p.location = at ?? { x: 0.5, y: 65, z: 0.5 }; p.getGameMode = () => (creative ? "Creative" : "Survival"); p.moves = 0; p.teleport = () => { p.moves++; }; p.playSound = () => {}; p.selectedSlotIndex = 0;
  if (dim) p.dimension = Object.assign(Object.create(land), { id: dim });
  if (from) p.props["qol:isle_back"] = JSON.stringify(from);
  const gun = { typeId: "qol:laser_rifle_iron", amount: 1, getDynamicProperty() {}, getLore: () => [], getComponent() {} };
  p.getComponent = (k) => (k === "minecraft:riding" && mounted ? { entityRidingOn: { typeId: "qol:mantis", isValid: true, getComponent: () => ({}), getProperty() {}, hasTag: () => false } } : k === "minecraft:inventory" ? { container: { size: 36, getItem: (i) => (armed && i === 0 ? gun : undefined), setItem() {} } } : undefined);
  return p;
}
const tick = async (n = 6) => { for (let i = 0; i < n; i++) { system.currentTick++; system.__flush(); for (let k = 0; k < 6; k++) await Promise.resolve(); } };
/** Opens a menu, presses what the patterns say, and gives the forms that came on the way: [{ title, body, words, icons, raw }]. What comes after the last one was closed: walk.after. */
async function walk(p, start, path = []) {
  system.currentTick += 50; globalThis.__shown = []; globalThis.__answers = [...path.map((re) => (f) => { const i = f.buttons.findIndex((b) => re.test(plain(b))); return i < 0 ? shut() : { canceled: false, selection: i }; }), shut];
  start(p); await tick(path.length * 8 + 12);
  const all = globalThis.__shown.map((f) => ({ title: plain(f.title.replace(/^(§q§.\d?)+(§r)?/, "")), body: plain(f.body ?? ""), words: f.buttons.map(plain), icons: f.icons, raw: f.buttons }));
  walk.after = all.slice(path.length + 1); return all.slice(0, path.length + 1);
}
const wheel = (p) => MENU.openQuickWheel(p), zooPage = (p) => MENU.openZooMenu(p, true), wall = (p) => U.openGuide(p);
const ARENA = { d: "qol:games", x: 82.5, y: 65, z: 75.5, rx: 0, ry: 180 }, TESTS = { dim: "qol:tests", at: { x: 101, y: 65, z: 80.5 } };
const MAP = /^Zoo Map/, ACTIVE = /Pantheon.*Active/i, ARCHIVE = /Archive/i, icon = (f, re) => f?.icons[f.words.findIndex((w) => re.test(w))], has = (f, re) => !!f?.words.some((w) => re.test(w));

// ---- the gap: where are all the creatures?
{ const way = (await walk(someone({ dim: "qol:museum" }), wheel, [MAP])).at(-1), page = (await walk(someone({ dim: "qol:museum" }), zooPage, [MAP])).at(-1);
  for (const [n, f] of [["wheel", way], ["big menu", page]]) {
    ok(f.words.some((w) => /creature/i.test(w)) && has(f, ACTIVE) && has(f, ARCHIVE), `${n}: the first page of destinations shows the creature gallery, in use and archive, by a word one knows: ${f.words.join(", ")}`);
    ok(has(f, /^Test Hall/) && !f.words.some((w) => /test/i.test(w) && /pantheon/i.test(w)), `${n}: and the Test Hall is another thing`);
  }
  const taps = []; for (const re of [ACTIVE, ARCHIVE]) { const forms = await walk(someone({ dim: "qol:museum" }), wheel, [MAP, re]); taps.push(forms.length - 1); ok(/^Go to Tests\?/.test(forms.at(-1).title), `two taps of the wheel, then only the question before the first step onto that island: ${forms.map((f) => f.title).join(" | ")}`); } }

// ---- one picture, one meaning
{ const forms = { wheel: (await walk(someone({ dim: "qol:museum" }), wheel, [MAP])).at(-1), menu: (await walk(someone({ dim: "qol:museum" }), zooPage, [MAP])).at(-1), wall: (await walk(someone({ dim: "qol:museum" }), wall)).at(-1) };
  const DOORS = { museum: /Museum (?!Hall)/, active: ACTIVE, archive: ARCHIVE, nature: /Nature/, games: /Games/, hall: /^Test Hall/ }, seen = Object.fromEntries(Object.entries(DOORS).map(([k, re]) => [k, [...new Set(Object.values(forms).map((f) => icon(f, re)))]]));
  ok(Object.values(seen).every((v) => v.length === 1 && v[0]) && new Set(Object.values(seen).flat()).size === 6, `each destination has a picture of its own, the same in wheel, menu and on the wall: ${JSON.stringify(seen)}`);
  const maps = [icon((await walk(someone({ dim: "qol:museum" }), wheel)).at(-1), MAP), icon((await walk(someone({ creative: true }), wheel, [/^World & Cheats/])).at(-1), MAP), icon((await walk(someone({ dim: "qol:museum" }), zooPage)).at(-1), MAP)];
  ok(new Set(maps).size === 1 && maps[0] && !/zoom/.test(maps[0]), `Zoo Map has one picture, not the one of the map's zoom: ${maps}`);
  const all = [...Object.values(seen).flat(), ...maps, ...Object.values(forms).flatMap((f) => f.icons)].filter(Boolean), lost = [...new Set(all)].filter((t) => !existsSync(`${process.env.QOL_RP}/${t}.png`)); ok(!lost.length, `every picture is in the pack: ${lost}`); }

// ---- going somewhere is not repairing
{ const RISK = /Rebuild|Diagnostics|Probe|Cancel Stuck/;
  for (const who of [{}, { creative: true }, { dim: "qol:museum" }, { dim: "qol:zoo" }]) {
    const f = (await walk(someone(who), zooPage)).at(-1), cards = f.words.filter((w) => RISK.test(w)); ok(cards.length === 1 && /^Repair/.test(cards[0]), `${JSON.stringify(who)}: travel, and one door to what repairs: ${f.words.join(", ")}`);
    const r = (await walk(someone(who), zooPage, [/^Repair/])).at(-1); ok(has(r, who.dim ? /^Rebuild This Island/ : /^Go and Rebuild/) && has(r, /^Diagnostics & Copy/) && has(r, /5s Zoo Probe/) && has(r, /^Back/), `behind it everything that was there: ${r.words.join(", ")}`);
  } }

// ---- the wheel of Zoo Map in every state one can open it in
{ const WC = /^World & Cheats/, STATES = [];
  for (const creative of [false, true]) for (const [hold, extra] of [["", {}], ["mounted", { mounted: true }], ["armed", { armed: true }]]) for (const [where, at] of [["outside", {}], ["museum", { dim: "qol:museum" }], ["Nature", { dim: "qol:zoo" }], ["Games", { dim: "qol:games", at: { x: 82.5, y: 65, z: 75.5 } }], ["Tests", TESTS], ["Tests, from the arena", { ...TESTS, from: ARENA }], ["Test Hall", { dim: "qol:tests", at: I.TESTS.places()[0].to }]]) STATES.push({ name: `${where} ${creative ? "creative" : "survival"} ${hold}`, who: { ...at, ...extra, creative }, hold, where, creative });
  // the width of the game's own letters against the room each key has, as in hud_buttons_test, here in every state
  const ui = JSON.parse(readFileSync(`${process.env.QOL_RP}/ui/server_form.json`, "utf8")), W = (t) => [...t.replace(/§./g, "")].reduce((n, c) => n + ("i.,:;|!'".includes(c) ? 2 : c === "l" ? 3 : " tI[]".includes(c) ? 4 : "fk".includes(c) ? 5 : 6), 0), room = (i) => Object.values(ui[`qol_wheel_content_${i}`].controls.find((c) => c.slot_label))[0];
  const wrong = [], PLACE = ["Museum", "Pantheon", "Archive", "Nature", "Games", "More"], third = { mounted: /^Your Mount/, armed: /^Bayonet/ }; let forms = 0;
  for (const s of STATES) {
    const root = (await walk(someone(s.who), wheel))[0], first = s.where !== "outside" && !s.hold, may = s.where !== "outside" || s.creative, no = (t) => wrong.push(`${s.name}: ${t}`);
    if (has(root, MAP) !== first) no("Zoo Map on the first wheel"); if (s.hold && !third[s.hold].test(root.words[3])) no(`the key of what he holds or rides: ${root.words[3]}`);
    const cheats = (await walk(someone(s.who), wheel, [WC]))[1]; if (has(cheats, MAP) !== (may && !first)) no("Zoo Map in World & Cheats"); if (has(cheats, /^Leave Zoo/) !== (s.where !== "outside") || has(cheats, /^Go to Zoo/) !== (s.where === "outside")) no("the way in and out"); if (!may) continue;
    const path = first ? [MAP] : [WC, MAP], f = (await walk(someone(s.who), wheel, path)).at(-1), from = /from/.test(s.where); forms++;
    if (f.raw.map((b) => b[2]).join("") !== "0123456789h" || !/^Back$/.test(f.words[10])) no(`places ${f.raw.length}`);
    if (!PLACE.every((t, i) => f.words[i].startsWith(t)) || !/^Museum Hall,Insect House,Gods & Monsters$/.test(f.words.slice(7, 10).map((w) => w.replace(/ \d+ scenes/, "")).join()) || !f.words[6].startsWith(from ? "Way Back" : "Test Hall")) no(f.words.join());
    if (new Set(f.icons).size !== 11) no("a picture twice");
    for (const b of f.raw.slice(0, 10)) { const L = room(b[2]); for (const l of b.slice(5).split("\n")) if (W(l) * L.font_scale_factor > L.size[0]) no(`"${l}" is cut: ${W(l) * L.font_scale_factor} of ${L.size[0]}`); } if (W(f.title) > 262 || W(f.body) * 0.75 > 262) no(`the title bar is cut: ${f.title} / ${f.body}`);
    const marked = f.raw.filter((b) => /you are here/.test(b)).map(plain).join(); if (marked !== ({ museum: "Museum you are here", Nature: "Nature you are here", Games: "Games you are here", "Test Hall": "Test Hall you are here" }[s.where] ?? "") || !f.body.startsWith("You are here: ")) no(`where he is: ${marked} / ${f.body}`);
    await walk(someone(s.who), wheel, [...path, /^Back$/]); if (walk.after.length || (await walk(someone(s.who), wheel, [...path, /^Back$/])).at(-1).title !== (first ? "Quick Wheel" : "Quick Wheel > World & Cheats")) no("Back");
    for (const re of [/^Games/, /^Nature/, /^More/, /^Insect House/]) { const back = (await walk(someone(s.who), wheel, [...path, re, /^Back$/])).at(-1); if (back.title !== f.title) no(`Back from ${re} leads to ${back.title}`); }
    const p = someone(s.who), ask = (await walk(p, wheel, [...path, /^Pantheon/, /^Back$/])); if (!/^Test/.test(s.where) && (!/^Go to Tests\?/.test(ask.at(-2).title) || ask.at(-1).title !== f.title || p.moves)) no(`thinking better of it: ${ask.map((x) => x.title)}`);
    const q = someone(s.who); await walk(q, wheel, [...path]); if (HUD.isMenuOpen(q.id)) no("closed, and the menu still counts as open");
    const g = someone(s.who); await walk(g, wheel, [...path, /^Museum (?!Hall)/]); if (HUD.isMenuOpen(g.id)) no("on his way, and the menu still counts as open");
    const r = someone(s.who); await walk(r, wheel, [...path, /^Nature/]); if (!walk.after.length || HUD.isMenuOpen(r.id)) no("closing the page comes back to the wheel, and closing that one ends it");
  }
  ok(!wrong.length && forms === 39, `${forms} of ${STATES.length} states: same keys in the same places, where he is, what he holds, Back and cancel (${wrong.slice(0, 4).join("; ")})`); }
{ const L = { ...TESTS, from: ARENA }, page = (await walk(someone(L), wheel, [MAP, /^More/])).at(-1); ok(has(page, /^Test Hall/) && has(page, /^Back to Where You Were/), `with a way back the Test Hall is on the whole page: ${page.words.join(", ")}`);
  const { halls } = (await import("./scripts/pantheon.js")).pantheon(), said = []; for (const h of halls) said.push((await walk(someone({ dim: "qol:tests", at: h.to }), wall)).at(-1).words.find((w) => /you are here/.test(w))); ok(said.join() === "● Pantheon you are here,● Archive you are here", `in each hall its own door is marked: ${said}`); }
process.exit(bad ? 1 : 0);
