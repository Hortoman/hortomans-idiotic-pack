import { getCfg } from "./config.js";
import { openQuickWheel, openMapMenu, closeGiant } from "./menu.js";

// No items needed. Works the same with touch (sneak is a toggle button) and keyboard:
//   standing still, look straight DOWN and press sneak -> open the Quick Wheel
//   standing still, look straight UP and press sneak   -> close the Full Map if open, else open the Map page
const state = new Map();
const PITCH = 75;

export function gestureTick(player, tick) {
  const cfg = getCfg(player);
  if (!cfg.gestures) return;
  const sneaking = player.isSneaking;
  const was = state.get(player.id) ?? false;
  state.set(player.id, sneaking);
  if (!sneaking || was) return; // only act on the moment sneak turns on

  const v = player.getVelocity();
  if (!player.isOnGround || Math.hypot(v.x, v.z) > 0.08) return;
  const pitch = player.getRotation().x; // +90 straight down, -90 straight up
  if (pitch >= PITCH) {
    openQuickWheel(player);
  } else if (pitch <= -PITCH) {
    if (cfg.giantMap || cfg.giantLayer != null) {
      closeGiant(player);
      try { player.onScreenDisplay.setActionBar("§7Full Map closed"); } catch {}
    } else {
      openMapMenu(player);
    }
  }
}

export function gestureForget(id) { state.delete(id); }
