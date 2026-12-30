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


## 2.87.0 (2026-12-30, untested in game)

- **Assault rifle, P3, his order,** "also with cat". Numbers in `FEATURES.md`; all of them my choice. The scoped gun stays an idea.
- **A hurt mob cannot be hurt again for half a second:** `wound()` in `lasers.js` saves what lands in that time and deals it at the end. Any fast weapon should use it.
- **Kick and flash** are drawn by the attachable alone, out of `q.main_hand_item_use_duration` as Mojang's bow does; the same numbers stand in `make_lasers.py` (`kick`) and `lasergun.js`, and `guns_test` compares them. An empty gun kicks too: the attachable does not know.
- The hand pose is still the one set on his screenshot; new guns keep the old grip, and only the muzzle of the rifle lies further out.
- Help for thumbs, heads and passing through pets are my choice. If he does not like one: `HELP`, `HEAD`, `isFriend`.
- **2.88.1:** the help for thumbs leaves endermen and zombified piglins alone; saved-up damage still lands when the shooter is gone.

**Kept as they are** (his answer, 2026-12-27): shotgun recipe and alien damage at half a heart. **My choice, not confirmed:** aliens drop the iron gun 1 time in 4.
**Tested in game:** guns and shotguns work, he says (2026-12-27). Before 2.19.0 they "work strange".
**Ideas:** P3 and P4 in [ideas](../../proposals/INDEX.md).

Files: `scripts/lasergun.js`, `lasers.js`, `portal.js`, `make_lasers.py`, `design/held.py`, `make_beam.py`, `make_ores.py`.
Original: [LASER_GUNS](../../references/raw/2026-12-26/docs/LASER_GUNS.md)
