import { world, system } from "@minecraft/server";
import { World, mkPlayer } from "./world_mock.mjs";
const T = await import("./scripts/tome.js");
const { ANIMALS } = await import("./scripts/tome_data.js");
let fail = 0; const ok = (c, m) => { if (!c) { fail++; console.log("FAIL", m); } };
const w = new World(), p = mkPlayer("p", w, 0, 0); globalThis.__players = [p];
let held = "qol:tome";
p.getViewDirection = () => ({ x: 0, y: 0, z: 1 }); p.isSneaking = false; p.selectedSlotIndex = 0; p.playSound = () => {};
p.getComponent = () => ({ container: { getItem: () => ({ typeId: held }) } });
const spawn = w.spawnEntity.bind(w);
w.spawnEntity = (id, l) => { const e = spawn(id, l); if (id === T.BAR) { e.hp = 100; e.getComponent = () => ({ setCurrentValue: (v) => { e.hp = v; } }); } return e; };
const at = (name) => ANIMALS.find((a) => a.id === "qol:" + name);
const scorpion = w.spawnEntity("qol:scorpion", { x: 0, y: 64, z: 3 }), gull = w.spawnEntity("qol:seagull", { x: 0, y: 64, z: 8 });
w.spawnEntity("qol:kangaroo", { x: 0, y: 64, z: -9 });
T.seeStep();
const b = T.known(p);
ok(b.seen.has("qol:scorpion") && b.seen.has("qol:seagull"), "seen in front");
ok(!b.seen.has("qol:kangaroo"), "behind is not seen");
ok(T.complete(p, at("seagull")), "untameable is complete once seen");
ok(!T.complete(p, at("scorpion")), "tameable waits");
ok(T.seconds(2) === 10 && Math.abs(T.seconds(10) - 20) < 1e-9 && Math.abs(T.seconds(20) - 60) < 1e-9, "timings");
// the index and the Investigate button
const pick = (n) => () => ({ canceled: false, selection: n });
const index = () => ANIMALS.filter((a) => b.seen.has(a.id)).findIndex((a) => a.id === "qol:scorpion");
globalThis.__answers = [pick(index()), pick(0)]; globalThis.__shown = [];
await T.openTome(p);
ok(globalThis.__shown[0].buttons.length === ANIMALS.length && globalThis.__shown[0].buttons.includes(" "), "blank pages");
ok(globalThis.__shown[1].buttons[0] === "Investigate", "investigate button");
ok(b.target === "qol:scorpion", "target set");
const run = (s) => { for (let i = 0; i < s * 10; i++) { system.currentTick += 2; T.studyStep(); } };
const bar = () => w.ents.find((e) => e.typeId === T.BAR && e.isValid);
run(3); ok(!bar(), "standing does nothing");
p.isSneaking = true; run(5);
ok(bar() && bar().hp === 50 && /scorpion/i.test(bar().nameTag), "half after 5 s: " + bar()?.hp);
T.onHurt(p, scorpion); run(2.9); ok(bar().hp === 50, "a hit halts");
held = "minecraft:stick"; run(4); ok(bar().hp === 30, "drains: " + bar()?.hp);
held = "qol:tome"; run(8);
ok(b.done.has("qol:scorpion") && !bar() && T.complete(p, at("scorpion")), "finished");
ok(JSON.parse(p.props["qol:tome"]).done.includes("qol:scorpion"), "saved");

// Creaturepedia aliases & King ficha showcase
const kp = mkPlayer("kp", w, 0, 0);
kp.getViewDirection = () => ({ x: 0, y: 0, z: 1 });
kp.isSneaking = false;
globalThis.__players = [kp];
w.spawnEntity("qol:look_therizinosaurus_canon", { x: 0, y: 64, z: 4 });
w.spawnEntity("qol:look_baryonyx_fossil_mix", { x: 0, y: 64, z: 5 });
T.seeStep();
ok(T.known(kp).seen.has("qol:therizinosaurus"), "look_therizinosaurus_canon unlocks qol:therizinosaurus");
ok(T.known(kp).seen.has("qol:baryonyx"), "look_baryonyx_fossil_mix unlocks qol:baryonyx");

// Open Creaturepedia hub (4 cards + 4 dock buttons) -> open Therizinosaurus -> cycle all 5 looks
const theri = at("therizinosaurus"), bary = at("baryonyx");
ok(theri.looks?.length === 5 && bary.looks?.length === 4, "both Kings carry full look metadata (5 / 4)");
globalThis.__shown = [];
globalThis.__answers = [pick(0), pick(0), pick(0), pick(0), pick(0), pick(0)]; // hub -> Theri -> cycle looks -> cancel
await T.openCreaturepedia(kp);
const hub = globalThis.__shown[0];
ok(hub?.title === "§q§2§rCreaturepedia" && hub.buttons.length === 8, "Creaturepedia hub uses 4 cards + 4 dock buttons");
ok(
  hub.buttons.slice(0, 4).map((btn) => btn.slice(0, 6)).join("") === "§w§8§r§w§9§r§w§8§r§w§9§r" &&
  hub.buttons.slice(4).every((btn) => btn.startsWith("§d")) &&
  hub.buttons.slice(0, 4).every((btn) => btn.startsWith("§f§l", 6)),
  "Creaturepedia hub cards alternate §w§8§r / §w§9§r columns before the §d dock",
);
ok(new Set(hub.icons.slice(0, 4)).size === 4, "Creaturepedia hub cards have 4 distinct icons");
const t0 = globalThis.__shown[1];
ok(
  t0?.title === "§q§f§rTherizinosaurus" &&
  t0.buttons[0].startsWith("§h") &&
  t0.buttons.slice(1).every((btn) => btn.startsWith("§d")) &&
  t0.buttons.length === 5 &&
  t0.body.includes("King of the Forest") &&
  t0.body.includes("Therizinosaurus cheloniformis"),
  "Therizinosaurus opens §q§f Ficha with §h Hero + 4 §d dock buttons",
);
const seenTheriIcons = globalThis.__shown.slice(1).map((s) => s.icons[0]);
ok(new Set(seenTheriIcons).size >= 5, "tapping §h cycles Therizinosaurus looks (" + seenTheriIcons.join(",") + ")");

// Open Baryonyx directly & verify Fossil Mix reachable on 4th look tap
globalThis.__shown = [];
globalThis.__answers = [pick(0), pick(0), pick(0)]; // blue -> river -> mud -> fossil_mix -> cancel
await T.openPage(kp, bary, { preview: true });
const bIcons = globalThis.__shown.map((s) => s.icons[0]);
ok(
  bIcons.includes("textures/ui/tome/look_baryonyx_concept") &&
  bIcons.includes("textures/ui/tome/look_baryonyx_fossil_mix") &&
  globalThis.__shown.at(-1)?.body.includes("Fossil · Shore Mix"),
  "Baryonyx Ficha cycles Concept coats through Fossil · Shore Mix",
);

// Verify look_baryonyx_concept also aliases to qol:baryonyx
const kp2 = mkPlayer("kp2", w, 0, 0);
kp2.getViewDirection = () => ({ x: 0, y: 0, z: 1 });
const w2 = new World();
kp2.dimension = w2;
globalThis.__players = [kp2];
w2.spawnEntity("qol:look_baryonyx_concept", { x: 0, y: 64, z: 4 });
T.seeStep();
ok(T.known(kp2).seen.has("qol:baryonyx"), "look_baryonyx_concept unlocks qol:baryonyx");

// openTome appends Back when onBack is given and retries UserBusy
let backCalled = false, busyTries = 0;
globalThis.__shown = [];
globalThis.__answers = [
  () => { busyTries++; return { canceled: true, cancelationReason: "UserBusy" }; },
  (form) => { busyTries++; return { canceled: false, selection: form.buttons.length - 1 }; },
];
const tomePromise = T.openTome(kp, { onBack: () => { backCalled = true; } });
await Promise.resolve();
system.__flush();
await tomePromise;
ok(busyTries === 2 && backCalled && globalThis.__shown.at(-1)?.buttons.at(-1) === "Back", "openTome retries UserBusy and calls onBack via appended Back button");

console.log(fail ? fail + " failed" : "tome: all pass");
process.exit(fail ? 1 : 0);
