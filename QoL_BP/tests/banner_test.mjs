// 2.1.24: the faith day banners + announcements, and the banner files. Run (from QoL_BP): sh tests/run_tests.sh banner_test.mjs
import fs from "fs";
import { system } from "@minecraft/server";
const D = await import("./scripts/days.js");
const F = await import("./scripts/faith.js");
const CFG = await import("./scripts/config.js");
const EV = await import("./scripts/events.js");
let fails = 0; const ok = (c, m) => { if (!c) { fails++; console.log("FAIL", m); } else console.log("ok  ", m); };
let N = 0;
function mk(faith, o = {}) {
  const id = "b" + (++N), props = {};
  const p = { id, typeId: "minecraft:player", msgs: [], playSound() {}, getGameMode() { return "survival"; }, sendMessage(m) { this.msgs.push(m); }, addEffect() {}, removeEffect() {}, getDynamicProperty: (k) => props[k], setDynamicProperty: (k, v) => { props[k] = v; }, location: { x: 0, y: 64, z: 0 }, getComponent() { return undefined; } };
  if (faith === "jewish" || faith === "muslim") F.setCirc(p, 1); F.setFaith(p, faith);
  props["qol:cfg"] = JSON.stringify({ allOn: true, faith: o.on !== false }); CFG.forgetCfg(id); return p;
}
const setTime = (day, tod) => { globalThis.__day = day; globalThis.__tod = tod; globalThis.__abs = day * 24000 + tod; };
const players = globalThis.__players ?? [];
system.currentTick = 100000;
const cases = [["christian", 0, 6000, 6, /HOLY SUNDAY/], ["atheist", 3, 6000, 5, /SCIENCE DAY/], ["muslim", 5, 6000, 7, /JUMU/], ["satanist", 6, 14000, 8, /BLACK SABBATH/], ["jewish", 6, 6000, 4, /SABBATH/]];
for (const [faith, day, tod, kind, re] of cases) {
  setTime(day, tod); const p = mk(faith); globalThis.__players = [p]; EV.showBanner(p.id, -999, 0);
  D.daysTick(system.currentTick = system.currentTick + 20);
  const got = EV.eventBannerKind(p.id), msg = p.msgs.some((m) => re.test(m));
  ok(msg && got === kind && EV.eventBanner(p.id, system.currentTick) >= 0, `${faith}: ${re} banner kind ${kind} + chat line`);
  const n = p.msgs.length; D.daysTick(system.currentTick += 20); ok(p.msgs.length === n, `${faith}: announced only once per day`);
}
{ setTime(6, 14000); const p = mk("christian"); globalThis.__players = [p]; D.daysTick(system.currentTick += 20); ok(p.msgs.length === 0, "another faith's day: nothing"); }
{ setTime(0, 6000); const p = mk("christian", { on: false }); globalThis.__players = [p]; D.daysTick(system.currentTick += 20); ok(p.msgs.length === 0, "religion off: nothing"); }
{ setTime(0, 14000); const p = mk("christian"); globalThis.__players = [p]; D.daysTick(system.currentTick += 20); ok(p.msgs.length === 0, "Sunday after sunset: nothing"); }
// files
const RP = process.env.QOL_RP, BP = RP.replace("QoL_RP", "QoL_BP");
const gen = fs.readFileSync(BP + "/hud_gen.py", "utf8"), hud = fs.readFileSync(BP + "/scripts/hud.js", "utf8");
for (const n of ["science_day", "holy_sunday", "sabbath", "jumuah", "black_sabbath"]) ok(fs.existsSync(`${RP}/textures/ui/qol_banner_${n}.png`) && fs.existsSync(`${BP}/banners_src/${n}.png`) && gen.includes(`("${n}"`), `banner ${n}: texture, source and hud_gen entry exist`);
const screen = JSON.parse(fs.readFileSync(`${RP}/ui/hud_screen.json`, "utf8"));
for (let k = 0; k <= 8; k++) ok(screen[`qol_banner_${k}_0`] && screen[`qol_banner_${k}_4`], `hud_screen.json has the 5 steps of banner kind ${k}`);
ok(/"fghijmnpqstwst"\[eventBannerKind\(id\)\].*eventBannerKind\(id\) > 11 \? "01234" : "abcde"/.test(hud), "hud.js maps kinds 0-11 to the colour codes f g h i j m n p q s t w, 12 and 13 to s and t with digits");
const rows = D.FAITH_EVENTS.filter((r) => r.id !== "sabbath"); ok(rows.every((r) => r.kind >= 5 && r.kind <= 8 && r.announce), "every faith row but the Sabbath has a kind (5-8) and a text; the Sabbath keeps DAILY kind 4");
const rec = JSON.parse(fs.readFileSync(BP + "/recipes/mecca_block.json", "utf8")); ok("minecraft:recipe_shapeless" in rec, "mecca recipe is shapeless");
console.log(fails ? `\n${fails} FAILED` : "\nall passed"); process.exit(fails ? 1 : 0);
