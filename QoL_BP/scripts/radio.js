// The radio block and the portable radio (T34), one menu for both. A block plays to everyone near it; the portable one plays to whoever
// carries it, from anywhere in the inventory or off hand, and wins over a block. Everyone on a station hears the same song.
import { bossSong } from "./humbaba.js";
import { world, system } from "@minecraft/server";
import { ActionFormData } from "@minecraft/server-ui";
import { STATIONS, BABEL_THEME, BABEL_REACH } from "./radio_data.js";
import { babelSites } from "./babel.js";
import { askForm } from "./forms.js";
import { warnOnce } from "./util.js";
import { timed } from "./ruler.js";
import { scored, mode, scoreForget, initSoundscape } from "./soundscape.js";

export const BLOCK = "qol:radio", ITEM = "qol:portable_radio";
const BLOCKS = "qol:radios", OWN = "qol:radio_station", REACH = 24;
const say = (p, t) => { try { p.sendMessage(t); } catch {} };
const playing = new Map();   // player id -> "station:song:turn"

export const radios = () => { try { return JSON.parse(world.getDynamicProperty(BLOCKS) ?? "[]"); } catch { return []; } };
const saveRadios = (l) => world.setDynamicProperty(BLOCKS, JSON.stringify(l.slice(-64)));
const same = (r, d, x, y, z) => r.d === d && r.x === x && r.y === y && r.z === z;
export function setBlock(block, station) {
  const d = block.dimension.id, { x, y, z } = block.location, rest = radios().filter((r) => !same(r, d, x, y, z));
  saveRadios(station ? [...rest, { d, x, y, z, s: station }] : rest);
}
const carries = (p) => {
  try {
    if (p.getComponent("minecraft:equippable")?.getEquipmentSlot("Offhand")?.getItem()?.typeId === ITEM) return true;
    const c = p.getComponent("minecraft:inventory")?.container;
    for (let i = 0; i < (c?.size ?? 0); i++) if (c.getItem(i)?.typeId === ITEM) return true;
  } catch {}
  return false;
};
export function stationFor(p) {
  const own = p.getDynamicProperty(OWN);
  if (own && carries(p)) return own;
  let best, d = REACH;
  for (const r of radios()) {
    if (r.d !== p.dimension.id) continue;
    const n = Math.hypot(r.x - p.location.x, r.y - p.location.y, r.z - p.location.z);
    if (n > d) continue;
    let b; try { b = p.dimension.getBlock(r); } catch {}
    if (b && b.typeId !== BLOCK) { saveRadios(radios().filter((q) => !same(q, r.d, r.x, r.y, r.z))); continue; }   // the block is gone
    best = r.s; d = n;
  }
  return best;
}
/** Which song the station is on at this tick. */
export function songAt(station, tick) {
  const songs = STATIONS.find((s) => s.id === station)?.songs ?? [];
  const total = songs.reduce((n, s) => n + s.seconds * 20, 0);
  if (!total) return undefined;
  let t = tick % total, i = 0;
  while (t >= songs[i].seconds * 20) t -= songs[i++].seconds * 20;
  return { song: songs[i], key: `${station}:${i}:${Math.floor(tick / total)}` };
}
export const atBabel = (p) => p.dimension.id.replace("minecraft:", "") === "overworld" && babelSites().some((s) => Math.abs(p.location.x - s.x) < BABEL_REACH && Math.abs(p.location.z - s.z) < BABEL_REACH);
export function radioStep(p) {
  if (scored(p)) { playing.delete(p.id); return; }   // our own music is playing for him (soundscape.js), it has already taken the place of the station
  const old = mode(p) === 1, station = stationFor(p), was = playing.get(p.id), boss = old ? bossSong(p) : undefined;   // the fight has its own songs, and its own silence
  const now = boss !== undefined ? (boss ? { song: { id: boss }, key: `boss${boss}`, loop: true } : undefined) : station ? songAt(station, system.currentTick) : old && atBabel(p) ? { song: { id: BABEL_THEME }, key: "babel", loop: true } : undefined;
  if (now?.key === was) return;
  if (was) try { p.stopMusic(); } catch {}
  if (!now) { playing.delete(p.id); return; }
  playing.set(p.id, now.key);
  try { p.playMusic(now.song.id, { fade: 0.5, loop: !!now.loop }); } catch (e) { warnOnce("radio-play", e); }
}
export function openRadio(player, block) {
  const f = new ActionFormData().title("Radio").body("Stations");
  for (const s of STATIONS) f.button(s.songs.length ? s.name : `${s.name}\n§8no songs yet`);
  f.button("Off");
  return askForm(player, f, "radio").then((r) => {
    if (r.canceled) return;
    const s = STATIONS[r.selection];
    if (block) setBlock(block, s?.id); else player.setDynamicProperty(OWN, s?.id);
    say(player, s ? `§7Radio: ${s.name}${s.songs.length ? "" : " (no songs yet)"}` : "§7Radio off.");
    radioStep(player);
  }).catch((e) => warnOnce("radio-menu", e));
}
export const radioForget = (id) => { playing.delete(id); scoreForget(id); };
export function initRadio() {
  initSoundscape(stationFor);
  world.beforeEvents.playerInteractWithBlock.subscribe((e) => {
    try {
      if (e.block.typeId !== BLOCK) return;
      e.cancel = true;
      if (e.isFirstEvent === false) return;
      const { player, block } = e;
      system.run(() => openRadio(player, block));
    } catch (err) { warnOnce("radio-use", err); }
  });
  world.afterEvents.itemUse.subscribe((e) => { if (e.itemStack?.typeId === ITEM) openRadio(e.source); });
  system.runInterval(timed("radio", () => { for (const p of world.getAllPlayers()) try { radioStep(p); } catch (e) { warnOnce("radio", e); } }), 20);
}
