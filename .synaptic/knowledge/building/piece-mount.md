---
description: "Reusable piece: riding a tamed mob, with attack and ability buttons, wait and follow"
type: pattern
status: active
updated: "2026-12-26"
tags: [building, mobs]
---

# Piece: mount

From `scripts/mounts.js`: one row in `MOUNTS` per animal says its reach, food, attack and ability. **Add a row; do not write another file.**

- **Same controls for every mount (his rule):** tap rides; crouch + tap waits or follows; attack button attacks; use button with the reins in hand does the ability. The reins appear on mounting.
- Riding and steering belong to the game: `rideable` and `input_ground_controlled` in the entity. Example to copy: `make_scorpion.py` (`behaviour`).
- It bites what the rider hit last, or else the nearest thing in front. Never players or tamed animals.
- **Speed goes in the group `qol:follow` as well as in `qol:waiting`.** Taking a group away also takes its speed: that was the "waits for ever" bug.
- `max_turn` 90 makes turning fast.
- Lunge: a push plus a short speed effect, in case the push is ignored with a rider.

**State:** he rode the solifuge (2.27.0). New controls, 2.28.0: not confirmed.
**2.31.0, mock only:** look-to-steer (`free_camera_controlled`, `dash_action`, `vertical_movement_action`, copied from the nautilus and happy ghast) and a second jump (`playerButtonInput` + levitation).
**Not solved:** climbing walls while ridden, swimming like an elytra.
