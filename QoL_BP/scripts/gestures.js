import { getCfg } from "./config.js";
import { openMenu, openMapMenu } from "./menu.js";

// No items needed. Works the same with touch (sneak is a toggle button) and keyboard:
//   standing still, look straight DOWN and press sneak -> open the settings menu
//   standing still, look straight UP and press sneak   -> the Map page of the menu (minimap, giant map, sonar, full side map)
const state = new Map();
const PITCH = 85;

export function gestureTick(player, tick) {
  const cfg = getCfg(player);
  if (!cfg.gestures) return;
  const sneaking = player.isSneaking;
  const was = state.get(player.id) ?? false;
  state.set(player.id, sneaking);
  if (!sneaking || was) return; // only act on the moment sneak turns on

  const v = player.getVelocity();
  if (!player.isOnGround || Math.hypot(v.x, v.z) > 0.03) return;
  const pitch = player.getRotation().x; // +90 straight down, -90 straight up
  if (pitch >= PITCH) {
    openMenu(player);
  } else if (pitch <= -PITCH) {
    openMapMenu(player);
  }
}

export function gestureForget(id) { state.delete(id); }
