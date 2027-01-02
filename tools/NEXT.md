# What the next version brings, for players. raise_version.py puts it into CHANGELOG.md. A big release: its whole text below a line ---, see .synaptic/knowledge/building/release-text.md
**Alien settlers stay near their houses and go home at night** (Mars and its towns in the zoo). They strayed before and none came back to bed. Only those that appear from now on: settlers already living in your world stay as they were. Tried on the official server with their own files, untested in game.
**The zoo is four islands now: Museum, Nature, Games and Tests.** The museum is new, with larger rooms and every figure turned to you. The Tests island has the Pantheon: 106 bodies of the pack side by side. The first Therizinosaurus, Baryonyx and solifuge left the pack, and those in your world turn into the new ones. **The 32 blocks of rusting iron from 2.110.0 work now:** the game had refused them. **Close your world and open it once** after the update, or the new islands are not there. Tried on the official server, untested in game.
---
**The zoo is four islands now, and the museum is new.** You start with less to load and less to walk past. Nobody has seen it in the game yet.

## The big things
- **Museum**. 24 scenes in three houses, each with the best bodies of one animal, larger and facing you. *Try:* Zoo Map > Museum.
- **Pantheon**. 106 bodies of the pack side by side, still, each with a button to say where you would keep it. *Try:* Zoo Map > Tests.
- **Games**. Race track, arena and jumping ruins have their own island. *Try:* Zoo Map > Games.

## Smaller things
- **Nature**. The old island keeps the land, the living animals and the gates.
- **Rusting iron**. Its 32 blocks came with 2.110.0, but the game refused them. Now they are there.
- **Zoo Map**. It starts with the four islands and brings you back to where you were.
- **Three old bodies left**. The first Therizinosaurus, Baryonyx and solifuge. The newer ones take their place.
- **Alien settlers**. They stay near their houses (Mars and its towns in the zoo) and go home at night. They strayed before and none came back to bed.

## Good to know
- **Close your world and open it once** after the update, or the new islands are not there.
- The zoo rebuilds itself once. Blocks you placed on it are cleared. Records, marks and your way home stay.
- An old Therizinosaurus, Baryonyx or solifuge in your world becomes the new one, with its name and its share of health. A tamed solifuge stays yours. The new Therizinosaurus and Baryonyx have no young.
- Spawn eggs of the first Therizinosaurus and the first Baryonyx disappear from chests. So do eggs of the redrawn solifuge.
- Settlers already living in your world stay as they were. Only new ones keep to their houses.

## Technical details
**Tested, and how**
- Mock tests: all pass but `nyar_test`, which fails the same way without these changes on the Mac it ran on.
- Official server: the settlers, and an earlier form of the zoo with two islands. Not the four islands, nor the three that changed.
- In the game: nothing.

**If you work on the pack, you may run into this**
- New dimensions `qol:museum`, `qol:games` and `qol:tests`. Nature is still `qol:zoo`.
- A body that leaves the pack goes through `heirs.js`: see `.synaptic/knowledge/building/kept-designs.md`.
- `QoL_BP/make_pantheon.py` runs last, after any change to a model or a sheet.
