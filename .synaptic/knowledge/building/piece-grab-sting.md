---
description: "Reusable piece: pincer grab and venom sting, from the giant scorpion"
type: pattern
status: active
updated: "2027-01-02"
tags: [building, mobs]
---

# Piece: grab and sting

From the scorpion, `scripts/scorpion.js`. For the amblypygid, uropygid and soldier ant.

- **Grab:** the victim is moved in front of the pincers every tick and squeezed once a second, 3 seconds, then a 5 second pause. One victim at a time.
- **Who can be grabbed:** up to 40 health and not in the list of big ones (`BIG`, `STRONG`). The rest get one crush of 6. Never tamed animals or creative players.
- **Sting:** weaker than the pincers, 3 damage and 6 seconds of poison, 3 second pause. The undead ignore poison.
- **Animation:** a flag on the entity (`qol:strike`, `qol:sting`) that the script raises and lowers. The model needs bones `tail`, `bulb`, `sting`.
- To reuse: pass the limits as numbers per mob; do not copy the file.

**State:** the sting failed in the game on 2026-12-26 and was mended in 2.29.0; whether it lands now is not confirmed (T3.20 in the [game tests](../../playgrounds/T3-game-tests/tasks.md)). The grab for a boss or a mob of several attacks: [combat system](boss-fights.md).

**Two more ways (Ares and the Black Phoenix, 2.110.0, mock only):** a tongue that reels you in, bites four times and throws you; a beak that carries you off until you crouch. Limits are health (260 for the beak), not a list of names.
