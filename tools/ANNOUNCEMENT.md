# 2.115.0
**Enchanted guns and chainswords, a brighter and easier zoo, and a sharper map with signs.** Nobody has seen this combined release in the game yet.

## The big things
- **Enchantable guns, chainsword and upgraded Boss kit** · Ares & weapons. Enchant guns (Power, Piercing, Multishot, Quick Charge, Flame, Infinity) and the chainsword (Sharpness, Smite, Fire Aspect, Knockback, Looting, Loyalty). Boss kit hands everything out fully enchanted, now with nailguns, chocolate hoses and poop. *Try:* enchanting table or Boss kit.
- **Map signs, corner buttons, tap-to-open and Sharp land** · Maps. Creature and waypoint stickers on the map, compass/zoom/hide hugging the corners, tap the minimap to open Full Map, and optional Sharp land for both engines. *Try:* tap the minimap, or Map > Map Settings > Sharp land.
- **Museum and zoo lighting** · Zoo. Every scene, the Nature stair, ways, track, court and ruins are lit day and night. Existing worlds receive lamps piece by piece with nothing cleared. *Try:* Go to Zoo, walk the hall, then Zoo Map > Nature down the stair.
- **Zoo Map wheel and Tame One beside you** · Zoo. Direct doors to Pantheon and Archive from the Zoo Map wheel; Tame One spawns beside you per player and keeps your last animal on failure. *Try:* wheel > Zoo Map > Pantheon, and Tame One in the Insect House.

## Smaller things
- **Martian exo suit** · Ares & weapons. Muted shark mouth on the helmet, +2 armour toughness per piece, and the Tantalum Upgrade now takes diamond armour, sword and axe, **no longer netherite**.
- **Pet gun aliens** · Ares & weapons. Shots now hurt the great bosses.
- **Map readability** · Maps. Mended small marks, cave ore signs, and white/blue player arrow.
- **Zoo menu split** · Zoo. Repair & Diagnostics moved apart from travel on the Zoo page.

## Good to know
- Sharp land is off by default (Map > Map Settings > Sharp land) because it draws more per tick.
- Tapping the minimap uses empty hotbar slot 5 (disabled at the lower-left corner where the movement stick sits; toggle in Map Settings).
- Existing zoo worlds are never rebuilt for lighting: lamps arrive nearest-first while you stand on an island, and your chests and builds stay.
- Tame One still replaces your previous museum mount on a successful press; 13 of 15 pedestals still spawn harmless non-tameable exhibits.

## Technical details
**Tested, and how**
- Mock tests (147 of 147) and the official Bedrock server: all 289 creatures load; map, island travel, zoo light and Tame One probed by script.
- In the game: nothing yet.

**If you work on the pack, you may run into this**
- Shared HUD layout comes from `hud_gen.py`; Babel/tomb/hell/factory structures come from `QoL_BP/babel_gen.py`.
- Zoo lamps live in `zoo_lamps.js` (separate from island blocks) and Zoo Map doors come from `doors()` in `zoo_isles.js`.
