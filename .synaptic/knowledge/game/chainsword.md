---
description: "Gilgamesh's chainsword: rules of the throw, looks, and what the rope swing would need"
type: knowledge
status: active
updated: "2026-12-30"
tags: [game, weapons]
---

# Gilgamesh's chainsword

Swing or throw, joined to you by a chain. Look A, the khopesh ("khopesh is cool"). Broken Hilt + chain + netherite ingot. The hilt should come from Humbaba; until he exists, Cheats > Give items.

- Swing: 10 damage. Long press: throw. The item never leaves your hand.
- **Stuck in a block or a mob, use:** you are carried to it; a wall stops you. **Still in the air, use:** it flies back. He turned this round in 2.16.0, after trying it.
- Comes back alone after 30 seconds, beyond 48 blocks, or on changing dimension.
- Enchantments since the version after 2.114.1 (`spells.js`), no wear (the one with the eye wears, below). Skips tamed mobs. **Other players can be hit.**

- **In the hand (2.87.0):** a real model, held where the guns are held, blade raised, edge down. While it is thrown the hand holds **only the chain**: the whole sword flies, handle too (his word, 2026-12-30). Pose untested.

**Tested in game:** his 2.15 try led to the rule above. It works, he says (2026-12-27).

## Rope swing (T12, in 2.38.0, 2026-12-27, untested in game)

Blade stuck in a block 3 or more above, you falling, not crouching: you hang and swing. Walk keys push, crouch lets go with your speed and the sword returns, use pulls you to the blade, landing ends it. My choices: it catches by itself; letting go returns the sword; no protection from the fall after letting go. The script teleports you each tick like the lunge, so the camera may be jumpy: that is the thing to watch.

**With a gun (T52, 2.95.0, untested in game):** the swing goes on whatever is in the hand; when it begins the strongest gun comes into it. Being pulled to an enemy ends with a kick that puts distance between you. [Design](../../playgrounds/T52-guns/design.md)

## The eye in the sword (T47)

His order (2026-12-30, 18:23), tidied: the sword that needs Humbaba's eye, and the eye itself. Same sword and same stats as the plain one, except for the eye in the hilt. **Three stages** show the energy taking over as it begins to break; the cracks only show the energy inside, the same as in Humbaba's own sword. Where any other weapon would break for good, it turns **for good** into **Humbaba's Cursed Chainsword**: more damage, longer flight, faster flight. He asked me to ask before building.

**His answers** (18:30): three stages, then the curse; netherite's durability, with a bar; 15 damage, 48 blocks, twice as fast; release now, the fight stays held.

**Built in 2.88.0, untested in game.** Ids `humbaba_eye`, `chainsword_eyed`, `_glimmer`, `_breaking`, `_awake`. Stages at 677, 1354, 2031 landed blows.

- **Who counts:** the sword itself (`qol:used`), and the script sets the bar from it. The game also wears a custom item by itself at a hit (documented, and it once took too much), so the bar has 2060 in it and the game never gets to break the sword. Digging is taken over once a second.
- My choice: no repair is built. Two of them put together in a grindstone may give a fresh one: not looked at.
- **The violet shines in the dark:** material `entity_emissive_alpha`, paint with alpha 130 of 255 (less alpha, more light). First use in the pack; if the sword looks see-through or all bright, that is the place (`GLOWS` in `design/held.py`).
- The thrown entity shows its stage by `qol:blade` (0 to 4).
- The cursed one is the khopesh of light Humbaba holds in his last body, on the same outline as ours.
- **Joined with the held fight** (2026-12-30): `hold/humbaba-fight` has main up to 2.88.1 in it, one sword and one eye, mock tests pass there. The fight itself is still not released.
- **After a review, 2.88.1:** at 3.6 blocks a tick the way home is looked at in steps, or it passes over mobs; a thrown blade counts on its own chain item, not on whatever eyed sword is in the hand.

Files: `scripts/chainsword.js`, `make_chainsword.py`, `design/held.py`.
Original: [CHAINSWORD](../../references/raw/2026-12-26/docs/CHAINSWORD.md)
