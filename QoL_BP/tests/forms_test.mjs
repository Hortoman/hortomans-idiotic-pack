// Every menu waits behind the chat: a form refused because the game is busy is asked for again, whoever shows it. Only mock-tested.
import { readFileSync, readdirSync } from "node:fs";
import { system } from "@minecraft/server";
import { World, mkPlayer } from "./world_mock.mjs";
const ok = (c, m) => console.log((c ? "ok   " : "FAIL ") + m);
const F = await import("./scripts/forms.js"), R = await import("./scripts/radio.js"), Z = await import("./scripts/zoo_race.js"), A = await import("./scripts/zoo_arena.js");
const tick = async (n) => { for (let i = 0; i < n; i++) { system.currentTick++; system.__flush(); await new Promise((r) => setTimeout(r, 0)); } };
const busy = () => ({ canceled: true, cancelationReason: "UserBusy" }), shut = () => ({ canceled: true, cancelationReason: "UserClosed" });
const land = new World(), p = mkPlayer("f1", land, 0.5, 0.5);
for (const [name, open] of [["radio", () => R.openRadio(p)], ["race post", () => Z.openPost(p)], ["arena post", () => A.openPost(p)]]) {
  let asked = 0; globalThis.__shown = []; globalThis.__answers = [() => (asked++, busy()), () => (asked++, busy()), () => (asked++, shut())];
  open(); await tick(40);
  ok(asked === 3, `${name}: refused twice, asked for until it shows (${asked})`);
}
{ let first = "waits", second; globalThis.__answers = [busy, shut]; const form = () => ({ show: async () => globalThis.__answers.shift()() });
  F.askForm(p, form()).then(() => { first = "answered"; }); await tick(1); F.askForm(p, form()).then((r) => { second = r.cancelationReason; }); await tick(40);
  ok(second === "UserClosed" && first === "waits", "a newer menu takes the place of one still waiting"); }
const dir = `${process.env.QOL_BP}/scripts`, alone = readdirSync(dir).filter((f) => f.endsWith(".js") && f !== "forms.js" && /\.show\((player|p|pl)\)/.test(readFileSync(`${dir}/${f}`, "utf8")));
ok(!alone.length, `no menu is shown past forms.js${alone.length ? ": " + alone.join(", ") : ""}`);
