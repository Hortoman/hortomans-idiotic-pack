---
description: "Laser guns, shotguns, postal cat, coltan and tantalum, Martian Beacon: his picks and my choices"
type: knowledge
status: active
updated: "2026-12-31"
tags: [game, guns, mars]
---

# Guns, coltan and the beacon

Numbers and recipes: `FEATURES.md`, "Guns". Here, the decisions.

**2.95.0 (T52, untested in game): looks, damage, abilities, traits, bayonet.** Every decision, his and mine, and what is only believed: [design](../../playgrounds/T52-guns/design.md). Numbers in `design/gun_specs.json` alone. Where a line below disagrees (kick from the button, `wound()` in `lasers.js`, shotguns' dice, one wait for all guns), the design wins.

- Every laser is a straight ray that hits at once, with one beam and no particles (2.19.0; he saw the old ones fly in strange directions).
- Player guns never jam and have no spread; hold to keep firing, one shot per 10 ticks so each one hurts. The alien's gun keeps spread and jams.
- Copper hits hardest, then gold, then iron: by conductivity (his idea). Beams: iron green, copper blue, gold red.
- Ammunition: tantalum nuggets, 1 per handgun shot, 4 per shotgun shot. Beams leave the barrel.
- Postal cat shotgun: use a shotgun on a cat or ocelot at arm's length. The cat is used up for good (he confirmed it, 2026-12-27).
- Coltan only on Mars, but alien towns and the Tomb hold enough to leave: ore, furnaces, treasure, and redstone too.
- **Martian Beacon** (id `qol:return_pad`): 8 tantalum around 1 redstone. Open sky, 3 seconds, both ways; to Mars it takes you where you last were or died. One appears on Earth at the first abduction, so nobody loses their things there.


## 2.92.0 (2026-12-31, his order, untested in game)

- **His words:** the lowest tier above the old highest; less ammunition; all guns fire two rounds in close succession at about their old rate, a little lower, with stronger bullets; damage per bullet written on the item as swords do; one pellet for all shotguns, better ones throw more; a blast up close worth what a rifle or pistol deals until the next.
- **How I read "without altering the rate":** a burst comes about as often as a shot did (handgun 12 ticks for 10; shotgun 34 for 30); the rifle keeps its rounds per second (2 in 7 ticks for 2 in 6). Numbers in `FEATURES.md`.
- The blue line is part of the item's name (`display_name` with line breaks), because the real `minecraft:damage` would make the gun a club too. It therefore also shows in the pop-up over the hotbar.
- **Bodies made of limbs** (`BODIES_OF_LIMBS`, `lasers.js`): a ray asks the boss kit which limb it meets. The hydra takes 40 % of a laser (`S.light`, my choice): else a rifle would end a phase in 12 seconds from a safe distance.
- Same numbers in `lasergun.js` and `make_lasers.py`; `guns_test` compares them.

## 2.87.0 (2026-12-30, untested in game)

- **Assault rifle, P3, his order,** "also with cat". Numbers in `FEATURES.md`; all of them my choice. The scoped gun stays an idea.
- **A hurt mob cannot be hurt again for half a second:** `wound()` in `lasers.js` saves what lands in that time and deals it at the end. Any fast weapon should use it.
- **Kick and flash** are drawn by the attachable alone, out of `q.main_hand_item_use_duration` as Mojang's bow does; the same numbers stand in `make_lasers.py` (`kick`) and `lasergun.js`, and `guns_test` compares them. An empty gun kicks too: the attachable does not know.
- The hand pose is still the one set on his screenshot; new guns keep the old grip, and only the muzzle of the rifle lies further out.
- Help for thumbs, heads and passing through pets are my choice. If he does not like one: `HELP`, `HEAD`, `isFriend`.
- **2.88.1:** the help for thumbs leaves endermen and zombified piglins alone; saved-up damage still lands when the shooter is gone.

**Kept as they are** (his answer, 2026-12-27): shotgun recipe and alien damage at half a heart. **My choice, not confirmed:** aliens drop the iron gun 1 time in 4.
**Tested in game:** guns and shotguns work, he says (2026-12-27). Before 2.19.0 they "work strange".
**Ideas:** P3 and P4 in [ideas](../../proposals/INDEX.md), and [thirty more](gun-ideas.md).

**Nailgun, hose, poop (2.99.0):** [design](../../playgrounds/T52-guns/odd-guns.md).

Files: `scripts/lasergun.js`, `nailgun.js`, `poop.js`, `hose_song.js`, `gun_damage.js`, `gun_feel.js`, `gun_melee.js`, `lasers.js`, `portal.js`, `make_lasers.py`, `design/guns2.py`, `design/gun_specs.json`, `make_gun_fx.py`, `make_beam.py`, `make_ores.py`.
Original: [LASER_GUNS](../../references/raw/2026-12-26/docs/LASER_GUNS.md)
- **Aim (2.114.0):** his test, 2027-01-02: most guns hit a small constant space under the crosshair. Guess, not proved: `getHeadLocation()` of a player lies about 0.1 under the camera. All guns take `eyeOf(player)` (`util.js`), which adds `LIFT`; setting `aimLift`. Never use `getHeadLocation()` of a player for a shot.
- **A hit on a block** is `chip` in `gun_feel.js` (particle `qol:gun_chip`), called by `scorch`, and alone for nails and the hose.
- **Pet guns:** the number in `qol:gun` is the place in the sorted list of gun names, in `pet_guns.js` and `make_pet_guns.py` alike. The shots of wild gun aliens pass through the bosses made of limbs; those of pets do not (his word, 2027-01-02, 05:53).
