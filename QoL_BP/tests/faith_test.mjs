import fs from "fs";
// 2.1.8 (micropatch M1): the faith state. Run (from QoL_BP): sh tests/run_tests.sh faith_test.mjs
const F = await import("./scripts/faith.js");
const MENU = await import("./scripts/menu.js");
const { getCfg } = await import("./scripts/config.js");
let fails = 0; const ok = (c, m) => { if (!c) { fails++; console.log("FAIL", m); } else console.log("ok  ", m); };
const tick = () => new Promise((r) => setTimeout(r, 5));
const mkPlayer = (id, mode = "survival") => { const p = { id, typeId: "minecraft:player", props: {}, msgs: [], setDynamicProperty(k, v) { this.props[k] = v; }, getDynamicProperty(k) { return this.props[k]; }, sendMessage(m) { this.msgs.push(m); }, getGameMode: () => mode, onScreenDisplay: { setActionBar() {} }, hasTag: () => false }; return p; };

// ---------- 1. state ----------
{ const p = mkPlayer("a");
  ok(F.getFaith(p) === "atheist" && F.getCirc(p) === 0, "defaults: atheist, uncircumcised");
  ok(JSON.stringify(F.FAITHS) === JSON.stringify(["atheist", "christian", "jewish", "muslim", "satanist"]), "the five faiths in contract order");
  const a = mkPlayer("b"); a.props["qol:faith"] = "pastafarian"; a.props["qol:circ"] = 7;
  ok(F.getFaith(a) === "atheist" && F.getCirc(a) === 0, "junk stored values read as the defaults");
  for (const f of ["christian", "satanist", "atheist"]) { const r = F.setFaith(p, f); ok(r.ok && r.changed && F.getFaith(p) === f && p.props["qol:faith"] === f, "any uncircumcised player can become " + f + " (stored)"); }
}
// ---------- 2. the invariant ----------
{ const p = mkPlayer("c");
  for (const f of ["jewish", "muslim"]) { const r = F.setFaith(p, f); ok(!r.ok && !r.changed && /circumcised/.test(r.reason) && F.getFaith(p) === "atheist", f + " is refused while uncircumcised: " + r.reason); }
  ok(F.setCirc(p, 1).changed && F.getCirc(p) === 1, "circumcise");
  ok(F.setFaith(p, "muslim").ok && F.getFaith(p) === "muslim", "a circumcised player can become Muslim");
  const r = F.setCirc(p, 0); ok(r.changed && r.faith === "atheist" && F.getFaith(p) === "atheist" && F.getCirc(p) === 0, "restoring a Muslim makes them atheist and uncircumcised");
  F.setCirc(p, 1); F.setFaith(p, "jewish"); F.setCirc(p, 0); ok(F.getFaith(p) === "atheist", "same for a Jew");
  F.setCirc(p, 1); F.setFaith(p, "christian"); F.setCirc(p, 0); ok(F.getFaith(p) === "christian" && F.getCirc(p) === 0, "restoring a Christian leaves the faith alone");
  F.setCirc(p, 1); F.setFaith(p, "satanist"); const s = F.setCirc(p, 0); ok(F.getFaith(p) === "satanist" && s.changed, "restoring a Satanist leaves the faith alone");
  const again = F.setCirc(p, 0); ok(again.ok && !again.changed, "restoring twice changes nothing");
  ok(!F.setFaith(p, "buddhist").ok, "an unknown faith is refused");
}
// ---------- 3. same faith again, hooks ----------
{ const p = mkPlayer("d"); const log = []; let calls = 0;
  F.onFaithChange((pl, from, to, why) => { calls++; log.push([pl.id, from, to, why]); });
  F.onFaithChange(() => { throw new Error("boom"); });
  F.onFaithChange((pl, from, to, why) => { log.push(["second", from, to]); });
  const r1 = F.setFaith(p, "christian", "test"); ok(r1.changed && log.length === 2 && log[0].join() === "d,atheist,christian,test" && log[1][0] === "second", "hooks fire once with from / to / why; a throwing hook does not stop the next one");
  const r2 = F.setFaith(p, "christian"); ok(r2.ok && !r2.changed && /Already/.test(r2.reason) && calls === 1, "the same faith again: no change, no hook");
  const bad = F.setFaith(p, "jewish"); ok(!bad.ok && calls === 1, "a refused change fires no hook");
  F.setCirc(p, 1); F.setFaith(p, "muslim", "hajj"); const n = calls; F.setCirc(p, 0);
  ok(calls === n + 1 && log[log.length - 2].join().endsWith("muslim,atheist,invariant"), "the invariant change is reported to the hooks with why = invariant");
}
// ---------- 4. persistence, creative, the switch ----------
{ const p = mkPlayer("e", "creative"); F.setCirc(p, 1); F.setFaith(p, "jewish");
  const same = { ...p }; ok(F.getFaith(same) === "jewish" && F.getCirc(same) === 1, "values live in the player's dynamic properties (a rejoin reads them back)");
  ok(F.setFaith(mkPlayer("f", "creative"), "satanist").ok, "creative players are allowed");
  ok(F.faithOn({ faith: true }) && !F.faithOn({}) && !F.faithOn(null) && getCfg(p).faith === true, "cfg.faith is on by default (2.20.0) and faithOn reads it");
}
// ---------- 5. the menu ----------
const shown = []; globalThis.__shown = shown; const go = (text) => (form) => ({ canceled: false, selection: form.buttons.findIndex((b) => b.includes(text)) });
{ const p = mkPlayer("m");
  globalThis.__answers = [go("Cheats & Testing"), go("Change Religion"), go("Become Muslim"), () => ({ canceled: true })];
  MENU.openMenu(p); await tick(); await tick(); await tick(); await tick(); await tick();
  const lab = shown.find((s) => s.title.replace(/^§q§\d(?:§r)?/, "") === "Cheats & Testing"), fp = shown.find((s) => s.title.replace(/^§q§\d(?:§r)?/, "") === "Change Religion");
  ok(lab && lab.buttons.some((b) => b.replace(/§./g, "").startsWith("Change Religion")), "Cheats & Testing has Change Religion");
  { const old = { id: "oldsave", getDynamicProperty: () => JSON.stringify({ faith: false, fillMode: false, eventOff: { baal: true } }) }, kept = { id: "kept", getDynamicProperty: () => JSON.stringify({ faith: false, allOn: true }) };
    const C = await import("./scripts/config.js"); ok(C.getCfg(old).faith && C.getCfg(old).fillMode && !C.getCfg(old).eventOff.baal && C.getCfg(kept).faith === false, "old saves are switched on once; a later choice stays"); }
  { const src = fs.readFileSync((process.env.QOL_RP || "").replace("QoL_RP", "QoL_BP") + "/scripts/menu.js", "utf8"); ok(/form\("Religion System",[\s\S]*?F\.faith/.test(src) && !/form\("Chaos Settings"[^\n]*F\.faith/.test(src), "the switch F.faith is its own Religion System form, not inside Chaos Settings"); }
  ok(fp && /Current:/.test(fp.body || "") && ["Become Atheist", "Become Christian", "Become Jewish", "Become Muslim", "Become Satanist", "Circumcise me", "Restore foreskin"].every((n) => fp.buttons.some((b) => b.replace(/§./g, "").startsWith(n))), "Change Religion has status body and every action");
  ok(p.msgs.some((m) => /needs a circumcised player/.test(m)) && F.getFaith(p) === "atheist", "the menu shows the refusal text: " + p.msgs[p.msgs.length - 1]);
  globalThis.__answers = [go("Cheats & Testing"), go("Change Religion"), go("Circumcise me")]; MENU.openMenu(p); await tick(); await tick(); await tick(); await tick();
  globalThis.__answers = [go("Cheats & Testing"), go("Change Religion"), go("Become Muslim")]; MENU.openMenu(p); await tick(); await tick(); await tick(); await tick();
  ok(F.getFaith(p) === "muslim" && F.getCirc(p) === 1 && p.msgs.some((m) => /now Muslim/.test(m)), "circumcise, then become Muslim through the menu");
  globalThis.__answers = [go("Cheats & Testing"), go("Change Religion"), go("Restore foreskin")]; MENU.openMenu(p); await tick(); await tick(); await tick(); await tick();
  ok(F.getFaith(p) === "atheist" && F.getCirc(p) === 0, "restoring through the menu turns the Muslim atheist");
}
console.log(fails ? `\n${fails} FAILED` : "\nall passed");
process.exit(fails ? 1 : 0);
