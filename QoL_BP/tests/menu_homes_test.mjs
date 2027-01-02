// The big menu: one home for every setting, the state on the card, no hole in a grid, and nothing that cannot work where you stand. Only mock-tested.
import { system } from "@minecraft/server";
import { World, mkPlayer } from "./world_mock.mjs";
const ok = (c, m) => console.log((c ? "ok   " : "FAIL ") + m);
const MENU = await import("./scripts/menu.js"), CFG = await import("./scripts/config.js");
const land = new World(); land.base = (x, y) => (y < 64 ? "minecraft:stone" : "minecraft:air");
const plain = (t) => String(t).replace(/§./g, ""), name = (b) => plain(b).split("\n")[0], shut = () => ({ canceled: true, cancelationReason: "UserClosed" });
const isCard = (b) => !/^§[tTd]/.test(b), pick = (t) => (f) => ({ canceled: false, selection: f.buttons.findIndex((b) => name(b).startsWith(t)) });
let serial = 0;
const someone = (dim) => { const p = mkPlayer("h" + ++serial, land, 0.5, 0.5); p.location = { x: 0.5, y: 65, z: 0.5 }; if (dim) p.dimension = Object.assign(Object.create(land), { id: dim }); return p; };
async function walk(p, path) {
  globalThis.__shown = []; globalThis.__modals = []; globalThis.__answers = [...path.map(pick), shut]; globalThis.__modalAnswers = [shut];
  MENU.openMenu(p); for (let i = 0; i < path.length * 2 + 4; i++) { system.currentTick++; system.__flush(); await new Promise((r) => setTimeout(r, 0)); }
  return { page: globalThis.__shown[path.length], form: globalThis.__modals[0] };
}

const PAGES = [["Play"], ["Map"], ["Map", "Cave View"], ["Settings"], ["Settings", "Playstyle Presets"], ["Settings", "Events & Chaos"], ["World & Cheats"], ["World & Cheats", "Zoo & Worlds"], ["World & Cheats", "Ecosystem"]];
const FORMS = [["Play", "Tool Details"], ["Map", "Map Settings"], ["Settings", "Controls & HUD"], ["Settings", "Religion System"], ["Settings", "Events & Chaos", "Random Events"], ["World & Cheats", "Daily Events"]];
{ const homes = new Map(), holes = [], add = (what, where) => { const k = what.toLowerCase(); homes.set(k, [...(homes.get(k) ?? []), where]); };
  for (const path of PAGES) {
    const { page } = await walk(someone(), path), cards = page.buttons.filter(isCard);
    if (cards.length % 2) holes.push(`${path.at(-1)} ${cards.length}`);
    for (const b of cards) add(name(b).replace(/ (● ON|○ OFF)$/, "").replace(/:.*/, ""), path.join(" > "));
  }
  for (const path of FORMS) {
    const { form } = await walk(someone(), path);
    for (const c of form.controls.filter((c) => c[0] === "toggle" || c[0] === "dd")) add(plain(c[1]).replace(/ \(.*/, ""), path.join(" > "));
  }
  // a door and the switch behind it may share the word
  const twice = [...homes].filter(([k, w]) => w.filter((x) => !x.toLowerCase().endsWith(k)).length > 1).map(([k, w]) => `${k}: ${w.join(" / ")}`);
  ok(homes.size > 70 && !twice.length, `${homes.size} things in the menu, each in one place (${twice})`);
  ok(!holes.length, `no hole in any grid (${holes})`); }

{ const bad = [], KEYS = { "Night Vision": "nightVision", "Auto Tool": "autoTool", Refill: "autoRefill", Trees: "treeCap", Veins: "veinMiner", "Area Tools": "fillMode", "Crossbow Swap": "autoCrossbow", "Low Gear Warning": "durabilityWarn" };
  const switches = [...Object.entries(KEYS).map((e) => [["Play"], ...e]), [["Map"], "Minimap", "minimap"], [["Map"], "Compass", "mapCompass"], [["Map", "Cave View"], "Sweep", "sonarPing"], [["Map", "Cave View"], "Side Slice", "mapSlice"],
    ...Object.entries({ Schizophrenia: "schizo", "Jumping Creepers": "creeperLeap", "Idle Hands": "idleHands", "Fall Face": "fallFace" }).map((e) => [["Settings", "Events & Chaos"], ...e])];
  for (const [path, card, key] of switches) {
    const p = someone(), cfg = CFG.getCfg(p); cfg[key] = true;
    const read = async () => name((await walk(p, path)).page.buttons.find((b) => name(b).startsWith(card)));
    const on = await read(); await walk(p, [...path, card]); const off = await read(), stored = cfg[key]; await walk(p, [...path, card]);
    if (on !== `${card} ● ON` || off !== `${card} ○ OFF` || stored !== false || cfg[key] !== true) bad.push(`${card}: ${on} / ${off}`);
  }
  ok(!bad.length, `${switches.length} switches tell their state on the card and turn with one tap (${bad})`); }

{ const p = someone(), cfg = CFG.getCfg(p), bad = [];
  for (const [card, key, first, order] of [["View", "mapView", 0, [1, 2, 0]], ["Size", "mapSize", 0, [1, 2, 0]], ["Shape", "mapShape", 0, [1, 2, 0]], ["Border", "mapFrameStyle", 0, [1, 2, 3, 0]], ["Corner", "mapCorner", 1, [3, 2, 0, 1]]]) {
    cfg[key] = first; const got = []; for (const _ of order) { await walk(p, ["Map", card]); got.push(cfg[key]); }
    if (got.join() !== order.join()) bad.push(`${card} ${got}`);
  }
  cfg.mobHp = 2; const got = []; for (let i = 0; i < 3; i++) { await walk(p, ["Play", "Health Bars"]); got.push(cfg.mobHp); }
  ok(!bad.length && got.join() === "0,1,2", `the cards with a choice go round all of it, the corner clockwise (${bad}; ${got})`); }

{ const p = someone(), cfg = CFG.getCfg(p); cfg.treeCap = false; globalThis.__shown = []; globalThis.__modals = []; const save = [];
  for (const [pickAfter, replant, leaves] of [[0, false, false], [1, true, false], [2, true, true]]) {
    globalThis.__answers = [pick("Play"), pick("Tool Details"), shut]; globalThis.__modalAnswers = [() => ({ canceled: false, formValues: [undefined, pickAfter, 3, false, true, undefined, undefined, true, true, undefined, undefined, 2, false] })];
    MENU.openMenu(p); for (let i = 0; i < 10; i++) { system.currentTick++; system.__flush(); await new Promise((r) => setTimeout(r, 0)); }
    save.push(cfg.replant === replant && cfg.leafDecay === leaves && cfg.treeCap === false && cfg.maxBlocks === 128);
  }
  ok(save.every(Boolean), `what happens after felling a tree is chosen apart from the switch (${save})`); }

{ const zoo = async (dim) => (await walk(someone(dim), ["World & Cheats", "Zoo & Worlds", "Zoo & Diagnostics"])).page.buttons.map(name), mars = async (dim) => (await walk(someone(dim), ["World & Cheats", "Zoo & Worlds", "Mars"])).page.buttons.map(name);
  const out = await zoo(), inside = await zoo("qol:zoo"), away = await mars(), there = await mars("qol:mars"), only = ["Zoo Map", "Leave the Zoo"];
  ok(only.every((n) => !out.includes(n) && inside.includes(n)) && out.includes("Go to the Zoo") && !inside.includes("Go to the Zoo"), "the zoo's map and its way out are offered inside the zoo only");
  ok(away.join() === "Go to Mars,Back" && !there.includes("Go to Mars") && there[0] === "Come home" && there.filter((n) => /^(Jump|Town):/.test(n)).length === 26, `Mars: from home only the way there, on Mars the way home first and then the jumps (${away}; ${there.length})`); }
