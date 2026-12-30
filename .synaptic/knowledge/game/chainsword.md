---
description: "Gilgamesh's chainsword: rules of the throw, looks, and what the rope swing would need"
type: knowledge
status: active
updated: "2026-12-27"
tags: [game, weapons]
---

# Gilgamesh's chainsword

Swing or throw, joined to you by a chain. Look A, the khopesh ("khopesh is cool"). Broken Hilt + chain + netherite ingot. The hilt should come from Humbaba; until he exists, Cheats > Give items.

- Swing: 10 damage. Long press: throw. The item never leaves your hand.
- **Stuck in a block or a mob, use:** you are carried to it; a wall stops you. **Still in the air, use:** it flies back. He turned this round in 2.16.0, after trying it.
- Comes back alone after 30 seconds, beyond 48 blocks, or on changing dimension.
- No enchantments, no wear. Skips tamed mobs. **Other players can be hit.**

- **In the hand (2.87.0):** a real model, held where the guns are held, blade raised, edge down. While it is thrown the hand holds **only the chain**: the whole sword flies, handle too (his word, 2026-12-30). Pose untested.

**Tested in game:** his 2.15 try led to the rule above. It works, he says (2026-12-27).

## Rope swing (T12, in 2.38.0, 2026-12-27, untested in game)

Blade stuck in a block 3 or more above, you falling, not crouching: you hang and swing. Walk keys push, crouch lets go with your speed and the sword returns, use pulls you to the blade, landing ends it. My choices: it catches by itself; letting go returns the sword; no protection from the fall after letting go. The script teleports you each tick like the lunge, so the camera may be jumpy: that is the thing to watch.

## The eye in the sword (T47)

His order (2026-12-30, 18:23), tidied: the sword that needs Humbaba's eye, and the eye itself. Same sword and same stats as the plain one, except for the eye in the hilt. **Three stages** show the energy taking over as it begins to break; the cracks only show the energy inside, the same as in Humbaba's own sword. Where any other weapon would break for good, it turns **for good** into **Humbaba's Cursed Chainsword**: more damage, longer flight, faster flight. He asked me to ask before building.

**Already there, held** on `hold/humbaba-fight` with the fight: items `humbaba_eye`, `chainsword_eyed`, `chainsword_glimmer`, `chainsword_awake`, recipe (sword + eye), count of landed blows (90, 240), 15 damage, chain 38, half again as fast. Icons only, no model in the hand, one visible stage in place of three. Build on that and keep its names, so that both meet without trouble.

Files: `scripts/chainsword.js`, `make_chainsword.py`.
Original: [CHAINSWORD](../../references/raw/2026-12-26/docs/CHAINSWORD.md)
