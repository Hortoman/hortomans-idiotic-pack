---
description: "Laser guns, shotguns, postal cat, coltan and tantalum, Martian Beacon: his picks and my choices"
type: knowledge
status: active
updated: "2026-12-27"
tags: [game, guns, mars]
---

# Guns, coltan and the beacon

Numbers and recipes: `FEATURES.md`, "Guns". Here, the decisions.

- Every laser is a straight ray that hits at once, with one beam and no particles (2.19.0; he saw the old ones fly in strange directions).
- Player guns never jam and have no spread; hold to keep firing, one shot per 10 ticks so each one hurts. The alien's gun keeps spread and jams.
- Copper hits hardest, then gold, then iron: by conductivity (his idea). Beams: iron green, copper blue, gold red.
- Ammunition: tantalum nuggets, 1 per handgun shot, 4 per shotgun shot. Beams leave the barrel.
- Postal cat shotgun: use a shotgun on a cat or ocelot at arm's length. The cat is used up for good (he confirmed it, 2026-12-27).
- Coltan only on Mars, but alien towns and the Tomb hold enough to leave: ore, furnaces, treasure, and redstone too.
- **Martian Beacon** (id `qol:return_pad`): 8 tantalum around 1 redstone. Open sky, 3 seconds, both ways; to Mars it takes you where you last were or died. One appears on Earth at the first abduction, so nobody loses their things there.

**Kept as they are** (his answer, 2026-12-27): shotgun recipe and alien damage at half a heart. **My choice, not confirmed:** aliens drop the iron gun 1 time in 4.
**Tested in game:** guns and shotguns work, he says (2026-12-27). Before 2.19.0 they "work strange".
**Ideas:** P3 and P4 in [ideas](../../proposals/INDEX.md).

Files: `scripts/lasergun.js`, `lasers.js`, `portal.js`, `make_lasers.py`, `make_beam.py`, `make_ores.py`.
Original: [LASER_GUNS](../../references/raw/2026-12-26/docs/LASER_GUNS.md)
