# GILGAMESH'S CHAINSWORD (2.15.0, 2026-12-24). Mock-tested only; NEVER run in game.

His words (2026-12-23): "trident-like (swing or throw), joined to the player by a visible leash; use again after throwing = lunge to the weapon; if it already hit the ground, it flies back to you instead."
Hilt: meant to drop from Humbaba. Humbaba is postponed (2026-12-24), so the Broken Hilt comes from Cheats > Give items.

## How it works (`scripts/chainsword.js`)
* Swing: a normal weapon, 10 damage. Use (long press on a phone): throw.
* The item never leaves the hand. Throwing swaps `qol:gilgamesh_chainsword` for `qol:chainsword_out`; coming back swaps it again.
* The thrown blade is `qol:chainsword_thrown` (no physics, no damage of its own), flown by script: slight gravity, 10 damage per thing hit, chain 24 blocks, chain drawn with `qol:chain_link` particles.
* Use while it flies or sticks in a mob: lunge to it. Use after it hit the ground: it flies back, hitting what is on the way.
* Comes back by itself after 30 s, over 48 blocks away, or a dimension change. Orphan blades are removed every 100 ticks.
* Recipe: Broken Hilt + chain + netherite ingot, shapeless (three formats).
* No enchantments, no durability. Tamed mobs are skipped. OTHER PLAYERS CAN BE HIT.

## Looks (`make_chainsword.py`, `LOOK`; picture images/chainsword_round1.png)
* A (in the pack since 2.15.1, his pick: "khopesh is cool"): Mesopotamian sickle sword, bronze.
* B: great blade, netherite, gold guard.
* C: toothed literal chain-sword.

## Unproven in game
Whether use fires for these items on a phone; the lunge strength; which way the flying model points; how the chain particles look; how it sits in the hand.
