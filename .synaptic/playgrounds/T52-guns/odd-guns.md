---
description: "Nailgun with a railgun in it, chocolate hose, poop: his words, what I chose, what is only believed"
type: design
status: active
updated: "2026-12-31"
tags: [game, guns]
---

# Nailgun, chocolate hose, poop (T53, T54)

**His words (2026-12-31).** Nailgun mixed with the railgun: shots to the legs fix to the ground for a moment; holding the special charges for up to 20 seconds, then a burst of three supercharged nails that carry any not massive mob up to 10 blocks and pin it to a wall for 2 seconds; several enemies by one shot; ridiculous damage when full; held a little too long it blows out energy that hurts the player. Hose: a weaker AR with the effect of Humbaba's fling; the song goes on where it was cut off if he shoots again soon, and starts at the singing, "so its not anticlimactic to just hear the base"; real poop as ammunition, an item that is also thrown like a snowball and crafted into bigger bombs.

**My choice, he may change it.** 450 damage for the full three (a handgun deals about 340 in the same 20 seconds: waiting must pay). Three nuggets, taken when the charge begins. Two seconds of grace, then 5 hearts. Players are damaged but not carried. The hose exists in three metals like all guns, and its ability is Vent with filth in it. Poop comes from turds ([bowels](bowels.md), 2.100.0) and from chocolate rain. The bomb spares what is tame.

**Holding on a phone.** The button on the screen can only press a key ([hud buttons](../../knowledge/building/hud-buttons.md)): a script hears the tap and never the finger that lifts. So on the button it is tap, and tap again; the real hold is crouch and trigger.

**The song.** The game cannot start a sound in its middle. The song lies in the pack ten times, each beginning one second later (`song` in `make_gun_fx.py`, 430 KB in all), and `hose_song.js` plays the one nearest to where it stopped. First sung word at 11.55 s of the file: found by the jump in the band of the voice (1.5 to 4 kHz).

**Only believed, not seen:** `tryTeleport` each tick looks smooth; slowness 255 holds a mob; the box of a mob from `getAABB`; a sound that is not 3D goes with the player.

Files: `scripts/nailgun.js`, `poop.js`, `hose_song.js`, `lasergun.js` (`charge`, `railNails`); models `nailgun` and `hose` in `design/guns2.py`; numbers in `design/gun_specs.json`; test `nailgun_test`.
