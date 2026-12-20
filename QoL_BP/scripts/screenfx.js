// FOR CLAUDE (any instance): read ../HANDOFF.md before changing anything here, run ../handoff_check.py, and update both before handing the files back.
// SCREEN FLASH (2.1.5): the flashbang. `flash(playerId)` starts a full-screen white picture that holds 8 ticks and fades out over 12; hud.js adds the token
// "§u§<step a-e>" to the subtitle and the generated hud_screen.json (hud_gen.py `qol_flash_*`) shows `textures/ui/qol_flash.png` stretched over the whole
// screen. Used by schizo.js when the player looks back at the spot where a monster vanished.
import { system } from "@minecraft/server";

const STEP_TICKS = 4, STEPS = 5;
const flashes = new Map();   // playerId -> { start tick, ticks per step }
export function flash(id, tick = system.currentTick, stepTicks = STEP_TICKS, from = 0) { flashes.set(id, { s: tick, st: stepTicks, from }); }   // 2.4.0: `from` = first step shown (3 = the dim steps only)   // 2.2.10: stepTicks 16 = the long angel flash (80 ticks)
// 0..4 while flashing, -1 when not
export function flashStep(id, tick) {
  const f = flashes.get(id);
  if (f === undefined) return -1;
  const k = Math.floor((tick - f.s) / f.st) + (f.from ?? 0);
  if (k >= STEPS) { flashes.delete(id); return -1; }
  return k < (f.from ?? 0) ? -1 : k;
}
export const flashForget = (id) => flashes.delete(id);
