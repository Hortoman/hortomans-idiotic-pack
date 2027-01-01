// What the Pantheon does in the game (who stands where: pantheon.js): puts up the figures near a visitor and takes them away when he has gone, writes their plates, and asks at a plate's button where the one who tests would put this body.
// A figure has no mind, no clip and no loop: one keeper looks at all of them once a second, and only while somebody walks there. Whoever is in the test hall counts for none, so nothing stands in what he measures. Only mock-tested.
import { world, system } from "@minecraft/server";
import { LAB } from "./zoo_land.js";
import { ZOO } from "./zoo_data.js";
import { BODIES } from "./pantheon_data.js";
import { CHOICES, livesIn, listSum, packChoices, pantheon, plateText, titleOf } from "./pantheon.js";
import { TESTS } from "./zoo_isles.js";
import { dimensionOf, isBuilt } from "./zoo_isle.js";
import { qrPayload, qrText } from "./diag_qr.js";
import { PACK_VERSION } from "./pack_diag.js";
import { showActions } from "./zoo_diag.js";
import { showShelf } from "./forms.js";
import { timed } from "./ruler.js";
import { warnOnce } from "./util.js";

export const IN = 22, OUT = 28, AT_ONCE = 8, MARKS = "qol:pantheon_marks";            // blocks from a visitor at which a figure comes and goes; so many a second at most
const TAG = "qolzoo_pan";
const far = (s, l) => Math.hypot(Math.max(s.x0 - l.x, 0, l.x - s.x1), Math.max(s.z0 - l.z, 0, l.z - s.z1));
const inHall = (l) => l.x >= LAB.x0 && l.x <= LAB.x1 + 1 && l.z >= LAB.z0 && l.z <= LAB.z1 + 1;
const written = new Set();
const write = (dim, at, text) => { try { const s = dim.getBlock(at)?.getComponent("minecraft:sign"); if (!s) return false; s.setText(text); return true; } catch (e) { warnOnce("pantheon-sign", e); return true; } };
/** Puts up what is near these places and takes the rest away. */
export function keep(dim, places) {
  const near = (s, r) => places.some((l) => far(s, l) < r), p = pantheon(), have = new Map();
  for (const e of dim.getEntities({ tags: [TAG] })) {
    const s = p.spots.find((o) => e.hasTag(o.tag)), l = e.location;
    if (!s || have.has(s.tag) || e.typeId !== `qol:pan_${s.body.id}` || !near(s, OUT) || Math.hypot(l.x - s.x, l.y - s.y, l.z - s.z) > 0.2) { e.remove(); continue; }
    have.set(s.tag, e);
  }
  let n = 0;
  for (const s of p.spots.filter((o) => !have.has(o.tag) && near(o, IN)).sort((a, b) => Math.min(...places.map((l) => far(a, l))) - Math.min(...places.map((l) => far(b, l))))) {
    if (n++ >= AT_ONCE) break;
    if (!dim.getBlock(s.sign)) continue;                       // not loaded yet
    try { const e = dim.spawnEntity(`qol:pan_${s.body.id}`, { x: s.x, y: s.y, z: s.z }, { initialRotation: s.yaw }); e.addTag(TAG); e.addTag(s.tag); e.setRotation({ x: 0, y: s.yaw }); } catch (e) { warnOnce(`pantheon-${s.body.id}`, e); }
  }
  for (const s of [...p.spots, ...p.kinds]) { const k = `${s.sign.x},${s.sign.z}`; if (!written.has(k) && places.some((l) => Math.hypot(s.sign.x - l.x, s.sign.z - l.z) < IN + 8) && write(dim, s.sign, s.body ? plateText(s.body) : s.title.length > 16 && !s.title.includes("\n") ? s.title.replace(" & ", "\n& ") : s.title)) written.add(k); }
}
let asleep = true;
function tend() {
  const inside = world.getAllPlayers().filter((p) => { try { return p.dimension.id === TESTS.dim; } catch { return false; } });
  if (!inside.length) { asleep = true; written.clear(); return; }
  const dim = dimensionOf(TESTS); if (!dim || !isBuilt(TESTS)) { written.clear(); return; }
  const places = inside.map((p) => p.location).filter((l) => !inHall(l));
  if (!places.length && asleep) return;
  keep(dim, places); asleep = !places.length;
}

// ---- what he would do with it
export const choicesOf = (p) => { try { return JSON.parse(p.getDynamicProperty(MARKS)) ?? {}; } catch { return {}; } };
const stateOf = (b, all) => all[b.id] ?? b.show, wordOf = (k) => CHOICES.find(([c]) => c === k)[1];
/** Only what differs from the proposal is kept: a proposal that changes later moves everybody who agreed with it. */
function choose(p, b, k) {
  const all = choicesOf(p); if (k === b.show) delete all[b.id]; else all[b.id] = k;
  try { p.setDynamicProperty(MARKS, Object.keys(all).length ? JSON.stringify(all) : undefined); } catch (e) { warnOnce("pantheon-save", e); }
  try { p.onScreenDisplay.setActionBar(`§f${titleOf(b)}: §a${wordOf(k)}`); p.playSound("random.orb"); } catch {}
}
const changed = (all) => BODIES.filter((b) => all[b.id] && all[b.id] !== b.show);
const portrait = (b) => [...ZOO.mobs, ...ZOO.figures].find((m) => m.id === `qol:${b.of}`)?.icon;
export function openPlate(p, s) {
  const b = s.body, all = choicesOf(p), now = stateOf(b, all), n = changed(all).length;
  const facts = [b.nth && `${b.nth[2][0].toUpperCase()}${b.nth[2].slice(1)} ${b.nth[0]} of ${b.nth[1]}${b.use ? ", §athe one in use§f" : ""}`, `Lives: ${livesIn(b)}`, b.coats && `${b.coats} more coat${b.coats > 1 ? "s" : ""}`, b.ages && `${b.ages} younger age${b.ages > 1 ? "s" : ""}`].filter(Boolean).join("\n");
  const again = () => openPlate(p, s);
  showShelf(p, titleOf(b), `§f${facts}\n§7Where would you put it? Nothing changes in the game: your choices go into one picture.`, [
    ...CHOICES.map(([k, w]) => [`${k === now ? "§a● " : "§f"}${w}\n§7${k === b.show ? "as proposed" : k === now ? "your choice" : " "}`, k === "museum" ? portrait(b) ?? "zoo" : k === "archive" ? "items" : "mobs", () => choose(p, b, k)]),
    [`§fMy Choices\n§7${n ? `${n} differ${n > 1 ? "" : "s"}` : "all as proposed"}`, "diag", () => openChoices(p, again)],
  ], undefined, (e) => warnOnce("pantheon-form", e));
}
/** One picture with all of them: the QR has every choice, the buttons beside it the same in words. */
export const choicesQr = (all) => qrPayload("QOLC", [["v", PACK_VERSION], ["n", BODIES.length], ["l", listSum()], ["c", packChoices(all), 160]]);
export function openChoices(p, back) {
  const all = choicesOf(p), list = changed(all), rows = [], again = () => { openChoices(p, back); return true; };
  rows.push([`§f${list.length ? `${list.length} of ${BODIES.length} differ` : "All as proposed"}\n§7${PACK_VERSION}`, "diag", again]);
  for (const [k, w] of CHOICES) { const of = list.filter((b) => all[b.id] === k).map(titleOf); for (let i = 0; i < of.length; i += 4) rows.push([`§a${w}: §f${of.slice(i, i + 4).join(", ")}`, k === "archive" ? "items" : "mobs", again]); }
  showActions(p, "pantheon-report", "§q§x§rMy Choices", qrText(choicesQr(all)), [...rows, ["§f§lBack", "back"]], back ?? (() => {}));
}
const at = (l) => pantheon().spots.find((s) => [s.button, s.sign].some((b) => b.x === l.x && b.y === l.y && b.z === l.z));
export function initPantheon() {
  world.beforeEvents.playerInteractWithBlock.subscribe((e) => {
    try {
      if (e.player.dimension.id !== TESTS.dim) return;
      const s = at(e.block.location); if (!s) return;
      e.cancel = true; if (e.isFirstEvent === false) return;
      const p = e.player; system.run(() => openPlate(p, s));
    } catch (err) { warnOnce("pantheon-tap", err); }
  });
  system.runInterval(timed("pantheon", () => { try { tend(); } catch (e) { warnOnce("pantheon", e); } }), 20);
}
