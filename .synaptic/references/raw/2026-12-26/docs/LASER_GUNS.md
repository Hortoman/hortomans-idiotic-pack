# LASER GUNS, COLTAN, MARS PORTAL (his words 2026-12-24 11:40). PLANNING: no code until he picks.

**2.19.0 (owner 2026-12-25 06:26):** "laser guns work strange, maybe we should use only the beam and not the particle and make it a hitscan weapon, as it's showing in strange directions". Done for every laser, the alien's too: ray + `qol:beam` whose yaw / pitch / length are entity properties. No particles, no `qol:shot_*`. Mock only.

**2.18.0 (owner 2026-12-24 21:23):** player guns never jam. The pad is now the MARTIAN BEACON (id `qol:return_pad`), works both ways (Earth -> the Mars spot you were last at / died at), and one appears on Earth at the first abduction. My reading of "appear on earth at the location the player first gets abducted, to make sure the player doesn't die on Mars and lose items".
* Player laser gun with the same properties as the aliens' gun; the original laser (aliens too) weaker yet.
* Coltan ore, smelted into tantalum. Variants: iron = green, copper = blue, gold = red, "with increasing damage for higher metal conductivity" (real conductivity: copper > gold > iron, so ask).
* Tantalum also builds the Mars -> Earth portal (he thinks a crafted block is best); REMOVE the gold platform.
* He wants to be asked, with options: recipes for each, where the ore goes, how the portal works.

## BUILT 2.17.0 (mock-tested only)
`make_lasers.py` (items, recipes, blocks, shots, hand models, icons), `scripts/lasergun.js`, `scripts/portal.js`; coltan in `marsgeo.js` (`coltanAt`), town workshops in `mars_towns.js` (`stocks`), complex loot and ore in `mars_complex.js`; gold platform removed.
My choices: the plain Alien Blaster drops from 1 gun alien in 4; a shot per half second at most; a jam takes the gun and hurts you (explosion 1.2, no block damage).
Unproven: the gun's position in the hand, furnaces/barrels being stocked in the custom dimension, `projectile.owner`, the pad's open-sky read, the beam. Land built before 2.17.0 has no coltan and no town workshop.

## His picks (2026-12-24).
* Ore: coltan generates on MARS ONLY, but alien structures hold enough to leave: the mine has exposed ore, the settlements have furnaces with it, the complex chambers have it as treasure. (Also make redstone reachable there: the portal needs it.)
* Guns: same look as the mob's gun. Shaped: `M M M` / `R T .` / `. . .` (M = iron green, copper blue, gold red; R redstone; T tantalum).
* Portal: a crafted stand-on block, 8 tantalum around 1 redstone. Standing on it, a beam appears over you and takes you home 3 seconds later. Open sky only: does nothing indoors. Removes the gold platform.
* Damage: copper is the strongest (real conductivity): iron 1 heart, gold 1.5, copper 2. The original alien gun's damage stays as it is ("I mistook the gun's damage, keep it").
* Same properties as the alien gun (bloom, misfire, 1% jam).

## Video overlay (2026-12-24, idea stage)
youtu.be/E88HztclesA: green-screen overlay over the player's view replacing the hand, two animations (0-7 s, 7 s-end). Needs the video file from him. Wants ideas for when they play.

## 2.22.0 (2026-12-25)
Handgun: 1 nugget, 2 shots/s; iron 1 heart, gold 1.5, copper 2. Shotgun: 4 nuggets, 1 shot per 1.5 s, 8 pellets (half a heart iron, 1 gold... see METAL in lasergun.js), 7 degree cone, 24 blocks, summed per target, knockback under 6 blocks. Postal: 3.5 degrees. 1 tantalum = 9 nuggets. Scoped / assault rifle: ideas only, after the shots feel right.
