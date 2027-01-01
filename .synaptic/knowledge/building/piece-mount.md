---
description: "Reusable piece: riding a tamed mob, with attack and ability buttons, wait and follow"
type: pattern
status: active
updated: "2027-01-02"
tags: [building, mobs]
---

# Piece: mount

From `scripts/mounts.js`: one row in `MOUNTS` per animal says its reach, food, attack and ability. **Add a row; do not write another file.**

- **Same controls for every mount (his rule):** tap rides; crouch + tap waits or follows; attack button attacks; use button with the reins in hand does the ability. The reins appear on mounting.
- Riding and steering belong to the game: `rideable` and `input_ground_controlled` in the entity. Example to copy: `make_scorpion.py` (`behaviour`).
- It bites what the rider hit last, or else the nearest thing in front. Never players or tamed animals.
- **Speed goes in the group `qol:follow` as well as in `qol:waiting`.** Taking a group away also takes its speed: that was the "waits for ever" bug.
- **The view goes behind the rider by itself** (T51, `scripts/thirdview.js`); nothing to add per mount. A body longer than about 10 blocks: `third_person_camera_radius` 8 and `camera_relax_distance_smoothing` 6 at the seat, the numbers of the happy ghast.
- `max_turn` 90 makes turning fast.
- Lunge: a push plus a short speed effect, in case the push is ignored with a rider.

**State:** he rode the solifuge (2.27.0). New controls, 2.28.0: not confirmed.
**2.31.0, mock only:** look-to-steer (`free_camera_controlled`, `dash_action`, `vertical_movement_action`, copied from the nautilus and happy ghast) and a second jump (`playerButtonInput` + levitation).
**Not solved:** climbing walls while ridden, swimming like an elytra.

## The view from behind (T51, 2026-12-31)

His order: third person by itself on a mount or in the grab of a boss or enemy, first person the moment he walks again.

- **Built in:** `camera.setCamera("minecraft:third_person")` and `camera.clear()`. Clear gives back the view of his own settings ([Microsoft](https://learn.microsoft.com/en-us/minecraft/creator/documents/cameracommandintroduction)); while it is set, the perspective button does nothing.
- **Who holds:** the boss kit, `scorpion.js`, the saucer's beam. A new holder calls `gripped(player)` each tick. Ants never take players.
- **My choices:** boats, horses and minecarts count as mounts; after a grab it waits for the ground, 1.5 s at most; camera 8 blocks away on mosasaur, elasmosaur, Hatzegopteryx; idle hands stay away; a switch in Controls & HUD, on.
- **Not known:** whether the game heeds the seat's distance when a script has set the view.
- **Changelog line, ready:** you see yourself from behind when you ride or are grabbed: on any mount (boats and horses too), in the grip of Humbaba, a scorpion, whip spider or whip scorpion, and in the saucer's beam. Off the mount it goes back at once, after a grab when your feet touch the ground. Switch: Controls & HUD. Untested in game.
- **A script can carry a ridden mount** only if its riding controls are taken off first; with them on, it lost height in every tick (Gigatitan, official server, 2026-12-31).

Related: [taming](piece-taming.md) · [motion](mob-motion.md) · [game tests](../../playgrounds/T3-game-tests/tasks.md)

## A mount that flies like an elytra (the Black Phoenix, 2.110.0, mock only)

`scripts/phoenix_ride.js`, row in `MOUNTS` with `flaps`, `glides`, `reins`.

- **Jump = a beat;** each beat is two blows, together one rocket (measured 101 %). Without beats it glides and sinks.
- **One button, two meanings:** tap bites, held longer than 7 ticks grabs. With prey: tap chews, long press lets go. Nobody can hold a button and steer on a phone, so **the grab holds by itself**.
- **What it holds must sit where the beak is drawn.** The packer writes the path of the beak for each tick of the clips (`phoenix_ride_data.js`); the script reads it. Guessed offsets never fitted.
- **The neck reaches down to just below the feet** when it bites or grabs: he could not hit anything while it stayed level.
- Players can be taken, and get free by crouching. Anything that holds a player needs a way out on one button.
- A mount that nobody tames with food (`food: new Set()`) must be left out of `fewer_searches_test`.
