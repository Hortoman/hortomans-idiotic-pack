---
description: "Reusable piece: something thrown or spat that is seen, and hovering flight"
type: pattern
status: active
updated: "2026-12-31"
tags: [building, mobs]
---

# Piece: shooting and flying

**Something that flies at you** (spit, wind, webs): from `scripts/spitter.js`. For the uropygid and the wind monkeys.

- Wind-up first (14 ticks, the frill opens), then the shot: he sees it coming. That is what makes it fair.
- The script moves the shot tick by tick and draws it with a particle. Walls stop it. No projectile entity: those flew in strange directions.
- On a hit: damage plus effects. The spitter: 2, poison 6 seconds, blindness 4, every 3 seconds, up to 12 blocks.
- To hit at once with a straight line, use the ray in `scripts/lasers.js` (`shoot`).

**Flying**

- **Hovering:** `fly=True` in the profile of `QoL_BP/mob_import.py`, copied from the game's bee. The devil's horse uses it, with wings always beating.
- **Flying and landing:** the birds, `make_birds.py`. A bird told to wait must be brought down by script.

**State:** the spit has not been played yet.

Where a shot fits in a fight, and how long the player needs to read it: [combat system](boss-fights.md).
