---
description: "What fails silently in Bedrock and in script API 2.x, learned by breaking it"
type: lesson
status: active
updated: "2027-01-02"
tags: [building, bedrock]
---

# Bedrock traps

The pack uses `@minecraft/server` 2.6.0 (since 2.110.0) and `server-ui` 2.0.0, engine 1.26.10 or newer. Mars and the pouch need game 26.50. Notes that say 1.17.0 are old.

**What is held in the hand (attachables), 2.99.0**
- **Never name a bone like one of the player's** (`body`, `head`, `rightArm`, `leftItem`, `root`, `waist`...). The held model takes over the pose of the player's bone, as armour does, and is gone from the hand. All 15 guns had a `body` from 2.95.0 to 2.98.0 and he saw none of them; the last ones he had seen called it `kick`. *Strong suspicion, his test pending (T3.135).*
- **Nothing in `pre_animation` may need the frame before** (`v.x ?? 0`). If the variable is forgotten, the formula stays at its start: "the gun comes up from below" then means "the gun is below", out of the picture (drawn in first person, that is just what it looks like). *Second suspect, gone with the first, so we may never know which it was.*
- A model must lie in the hand when every query answers 0. `gun_rules_test` checks all three for every gun and sword.

**API 2.x**
- `isValid` is a property, not a function.
- `applyKnockback({x, z}, vertical)`: two arguments, not four. **Of the horizontal force only 0.4 becomes speed** (official server, 2027-01-01, a simulated player and a cow): force 1 with 0.4 up throws 2 blocks, 2 throws 4, 3.5 throws 7. `applyImpulse` takes the whole: 1 throws 4.8. A mock that takes the force as speed is wrong by more than three times. A phone is not measured.
- `world.playSound` no longer exists. `player.playSound` stays where it started; music that follows the player is `playMusic`.
- Forms (`ModalFormData`) take option objects.
- **`playerDimensionChange` does not say where he comes out of a portal** (official server, 2027-01-02, a simulated player who walked through). `toLocation` is the place by the numbers alone, `0, 66, 0`, in the open; some ticks later he stood in the portal at `-0.5, 60, -1`. Look at the player for a while, not at the event (`throughPortal` in `places.js`). With the other dimension not loaded a simulated player gets no event at all: give it a ticking area first.
- **A simulated player on a headless server does not load the land round him** (official server, 2027-01-02). Code that refuses unloaded land then looks broken though a phone would load it (Tame One answered "No room"). Hold a ticking area round him.
- **A portal set by command needs its axis:** `fill ... portal ["portal_axis"="x"]`. Without it the game takes it away at once, though the command says it worked.
- **Nothing may touch `world` while the pack loads**, or the whole pack dies. `tests/load_test.mjs` watches it.
- Scripts cannot: make a player swing, set a mob's target, or make a mob walk to a place. **Since API 2.6.0 they can act before damage is done:** `world.beforeEvents.entityHurt`, cancel or change `damage` (`relics.js`, `exo.js`; not seen in the game, nor whether the number is before or after armour). The ways round are in `ants.js` and `mounts.js`.

**Entities**
- Removing a component group removes its components: never leave `movement` only in a "waiting" group.
- A bone's turn about Y and Z is the **opposite** in the game to the old previews. `design/pose.py` fixes it. X is right: positive looks down.
- The front of a mob is -z. Which side is its right is written two ways: +x in the old kit document, -x in `design/pose.py`, which was checked against vanilla mobs. I trust `pose.py` (my choice; the game has not settled it). Blockbench's own exporter follows the same rule.
- An add-on cannot add new paintings: use an entity. A totem of our own catches the deadly blow in `beforeEvents.entityHurt` (`relics.js`, since 2.110.0).
- **The smithing table takes nothing but a netherite ingot as third item** (MCPE-191386). Way round: the thing in the hand, tap the table, a form (`exo.js`).
- **`unlock` in a recipe of format 1.20 or newer is an object** (`{"context": "AlwaysUnlocked"}`), a list is refused. `creatures_test` sees it, but only with `PACK_ROOT` set.
- **`minecraft:tags` in a block needs `format_version` 1.26.20.** At 1.21.100 the game drops the whole block, and every recipe that makes it (the 32 iron blocks of 2.110.0, seen on the official server). `iron_test` asks it of all blocks.
- **A cactus breaks when a solid block stands beside it**, also in a scene of the museum: `museum_test` looks.
- **A lamp seven blocks up leaves 8 at the feet, and 8 is a fifth of the light, not half:** one level is lost a block, and the curve bends (15 full, 12 half, 10 a third, 8 a fifth, 4 a twentieth; known for the game, not measured on Bedrock). By day our own dimensions have the sky's 15, by night 4 (official server). `light_block_<0..15>` lights and is not seen; `getLightLevel` and `getSkyLightLevel` read it ([the zoo's light](../game/zoo-isles.md#the-light)).
- **A full block of ours carries no redstone** unless it says `minecraft:redstone_conductivity` with `redstone_conductor: true` (Microsoft's default is false): a lever on it does not reach the lamp behind. He found it in the factory (2027-01-02).
- **Two mobs that a script puts nearer than their boxes are wide are pushed apart by the game every tick.** Pulling them back makes them shake. Make them unpushable for that time (`qol:close` and `qol:loose` in `evil_skeleton.json`), and put nobody back who is less than .3 off.
- **A mob spawned and turned afterwards swings its trunk round about half a second later,** in front of everybody. Give `initialRotation` at the spawn (`born` in `boss_kit.js`). Seen in his film of Ares (2027-01-02); the cure is not yet seen.
- **On a phone, jump can get the rider off a mount that does not say it can jump** (the Black Phoenix, 2027-01-02). `can_power_jump` and `horse.jump_strength` in the tamed group; `phoenix_ride.js` also sets him back.
- **A HUD button moves the hand for a moment.** Whatever asks "what is in his hand" in that tick gets the empty slot: judge by the slot the hand came from (`readPress`), and wait until it is back before using the thing (`pressAbility`).
- **A persistent mob outlives the script's memory of it.** After the world is opened, look for the one that is there and take it over; do not remove and spawn. Mobs also load later than the blocks of their place: look twice before you spawn, and sweep for twins (Ares, 2.113.2).
- Blocks that age: a custom component with random ticks; the waxed twin has no component and costs nothing (`iron.js`).

- To put a costume on a vanilla mob: your own entity copying the vanilla files, plus a second geometry and render controller with the same bone names and pivots, so the vanilla animations move both. Mock only so far.
- On a tail that already arches over, turning every segment the same way curls it tighter instead of striking: move the base forward too, and look at a render of the strike.

**Entities, tried on the official server 1.26.71 with boxes (2026-12-27 and 28). How it feels to a player is untested**
- **The panda's habits need the panda's engine.** On another animal `behavior.roll` never ends and `random_sitting` never gets up. With `"runtime_identifier": "minecraft:panda"` they work and the body stays ours. Price: Mojang does not promise it, and an animal can borrow only one.
- **Whoever stands on a mob's back is left behind when it walks.** To travel, sit.
- A solid body (`minecraft:is_collidable`) stops others only while it stands still; Microsoft's page says so too. One upright box that does not turn: a long body needs several solid pieces ([plan](../../playgrounds/T50-pale-hydra/fight.md), untried).
- `move_to_block` never sets out for a block above its head. A hidden lure at the foot, hunted with `melee_attack` at 0 damage, works.
- To end a grudge, `melee_attack` must leave with the anger group. Removing the tag and the target goal is not enough.
- The game cannot tell from which side a blow comes: a script tags whoever is behind, `damage_sensor` reads the tag. **How `deals_damage` is written follows the file's `format_version`:** at 1.21.0 `"no"` is ignored without a warning, at 1.26.0 `false` is refused (only these two tried, on the server). For it 57 of 68 still figures could be killed, and eight big animals hurt themselves falling. Mended in 70 files and their generators, tried on the official server; `handoff_check.py` now looks at the spelling.
- A figure without weight needs `knockback_resistance` (without it a blow threw it 724 blocks), and `fire_immune` while its sensor is ignored.
- Climbing walls and ceilings, rider included: a group without gravity, and a script that writes the speed every tick.
- `minecraft:pushable` is not in the current schemas. In a file of `format_version` 1.26.70 the whole entity then fails to load (1.26.0 still takes it); `load_test` cannot see it, the official server says so. `ItemStack.setDynamicProperty` throws on items that stack.
- Asking for a block below the bottom of the world throws.
- **Boxes written by a script:** x runs the other way, so mirror x and write a turn (a, b, c) as (-a, -b, c), order Z, Y, X. With uv for each face, `down` is turned compared with box uv: look at the animal from below.
- **Many thin parts that only lean** (scales, plates, spines): write each as a turned box, `pivot` and `rotation` on the cube, inside the bone that carries it. The giant pangolin needs 59 bones and not 198. Same signs as a bone. Checked with an independent reader of the format, not in the game; `qol_chainsword.geo.json` already has turned boxes.

- **Sinking or rising in a film:** move the root bone. A shift added only by whoever draws the picture is lost on export. The collision box never follows a film.
- **More than one hit box, not tried here:** `minecraft:custom_hit_test` takes a list of boxes for melee and ranged hits, apart from the collision box; the hoglin of the game uses it. Whether the boxes turn with the animal is not known (one unconfirmed report says no). Try it on a long animal first.

- **A move is added to the resting turn of a bone,** x, y and z apart, and only then made into a turn (Mojang, Animations.html, read 2026-12-30). `tools/mob_raster.py` multiplies the two unless `ADDED` is set, and it draws a mirror image.
- **`entity.playAnimation` can move a vanilla mob without replacing its file.** The clip needs its bone names. Its default end is after one round, looped or not: for two rounds call it twice. Not seen in the game yet (T45).

**World**
- **A biome of our own appears without experiments** (official server 1.26.71, 2026-12-28), in land nobody has visited. `minecraft:replace_biomes` wants full names, `minecraft:taiga`; one wrong name throws the whole biome away and the log names only the first. A low `noise_frequency_scale` gives big patches. How: [redwood valley](../../../tools/redwood/README.md).
- A tree bigger than a vanilla one: `structure_template_feature`, five blocks of trunk below the ground, and `block_intersection` with the blocks it may touch, so trees never stand in each other or in water.
- `getTopmostBlock` skips water, lava, leaves, cobweb, carpet, snow layers and short plants; it does return glass, ice and slabs (measured by others on 1.26.71: [wiki](https://github.com/mcbe-dev/wiki/pull/25)). To know what is on the ground, read the block above its answer. Its second argument is the height where the search **starts**, not a floor. In an unloaded column it throws, or gives a block that throws when read. Our test mocks do not copy this unless they say so.
- Two titles sent in one tick: only the last is drawn.
- **Names that do not exist fail without a word in a fill:** `terracotta` is `hardened_clay`, `rooted_dirt` is `dirt_with_roots`. Run `python3 tools/check_blocks.py`.
- Generated structures do not dig: air leaves the ground. New structures need new chunks. `/locate structure` finds ours on 1.26.71.
- **Of a jigsaw structure of nine 64 x 384 x 64 pieces only the first is generated** (server 1.26.71). `structureManager.place` places all nine.
- **The official server runs here:** `https://www.minecraft.net/bedrockdedicatedserver/bin-linux/bedrock-server-<version>.zip` (the host must be allowed), `online-mode=false` and `allow-list=false`, and a script that plays the player. The pack: unzip the `.mcaddon`, `QoL_BP` into `behavior_packs`, `QoL_RP` into `resource_packs`, and tell the world in two files, `worlds/<level-name>/world_behavior_packs.json` and `world_resource_packs.json`, each `[{"pack_id": "<uuid of the header of that manifest>", "version": [2, 103, 0]}]` with the version of that manifest. `tools/check/server.sh` writes them so. The first runs had the pack in `development_behavior_packs`. That a pack without those lines lies there unused is how I know the game, not something tried here. Try what the mocks cannot show there before telling him it is mended.
- **`attack_interval` of `nearest_attackable_target` is in seconds and its shape follows the format of the file:** `{"min": 2, "max": 2}` from 1.26, `{"range_min": 2, "range_max": 2}` before. With a bare number a 1.26 file is dropped whole, and the mocks do not see it. Six creatures never loaded for that reason until 2.74 (anomalocaris, mosasaur, elasmosaur, jaekelopterus, mixopterus, shrew); mended and summoned on the official server 1.26.71. `creatures_test` watches it. Loading the pack there and summoning every creature is step 7 of the [release](release-steps.md).
- **Breeding changed shape in format 1.26:** `breeds_with` is `{"qol:mate": {}}` and what is born goes in the component `minecraft:offspring`, `offspring_pairs: {"qol:mate": "qol:baby"}`, as in the game's own cow and horse. The old `mate_type`/`baby_type` is refused there and still right in older files. Nine animals had it wrong. `make_growth.py` writes both.
- **A recipe's `unlock` is an object, `{"context": "AlwaysUnlocked"}`, not a list with one.** As a list the server prints two errors per recipe; without it, one. 54 of 78 recipes. The particle of a hit is `crit`, not `critical`.
- **Read the server's log to the last line.** 124 errors were taken for normal noise for days, and six animals that never loaded were among them. On 2026-12-30 it was brought to none of ours: from now on, one line is news.
- Scripts can only build in loaded chunks: ticking areas first.
- A powered iron trapdoor stands upright: shut.
- Dimensions are registered only when the world starts, and are empty.
- An item file with a repeated identifier breaks silently. Recipes go in three formats (`make_recipes.py`).

**HUD & UI (`hud_screen.json`, `server_form.json`, Android)**
- **Everything about drawing on the screen,** menus, the HUD, buttons, Android: [the screen](screen.md). Here only what a script or a file gets wrong.
- In hot script loops, bound cold block reads per tick (`map_work.js`: 640/tick for one player, 1280 for all, and a pass stops after 10 ms) rather than only throttling cache refreshes, and prefer `hasComponent` over `getComponent` when only presence matters.
- **Android diagnostics without clipboard:** Android blocks touch copy in `ModalFormData.textField` and chat, and Scoped Storage hides `ContentLog__*.txt`. `diag_qr.js` encodes ISO 18004 QR codes (byte mode, ECC L, V3–V10, ≤220 B) via existing `glyph_E2.png` uniform tiles (`\uE284`/`\uE2CA`, `0.34` seam offset) inside `§q§x`.
- **ESM init cycles involving `hud.js`:** `hud.js -> zoo.js -> zoo_diag.js -> pack_diag.js -> hud.js` caused a TDZ error with `let`; use hoisted `var` bindings (no `= null`) with `registerDiagHud()`.
- **Zoo dome cross-ribs vs Auto Cave Scanner:** single-column or symmetric `(±3, ±3)` probes hit the perpendicular `x === 0 || z === 0` quartz ribs at `(±3, 0)`/`(0, ±3)`. Confirm >=2 of 4 asymmetric knight-move offsets `[[3,2],[-2,3],[-3,-2],[2,-3]]` and return `null` (not `0`) for open columns so `y === 0` roofs still work.
- **Pillow outline alpha trap:** `ImageDraw.rectangle(..., outline=(..., alpha))` overwrites destination alpha instead of compositing; pass opaque muted RGB when drawing hairlines over dark UI icons.
- **Real Android `v2.68.0` QR baseline:** `diag_qr.js` (`glyph_E2.png` QR 1/2 & 2/2) decoded 100% bit-exact via OpenCV and zxing-cpp from phone screenshots. Measured QuickJS minimap timing: `avg=3.9ms`, `p95=15ms`, `max=76ms`, `pace=2` ticks over `2,852` frames; in the zoo, another run of 2026-12-30: 2.4, 7 and 26 ms over 1,025. **`ui=cmoirth`** confirms all 7 DDUI capability flags are live on Android.
- **Tower of Babel minimap camouflage:** 3,300/3,364 (98%) above-ground columns in the tower structure are topped by `moss_block` or azalea over `terracotta`, painting green-on-green over grass. `map.js:onGround()` shows underlying masonry when `moss_block` sits on `terracotta`/`sandstone`/`brick`/`concrete`, leaving natural moss on dirt/stone green.
- **`paintRelief` northern arc crescent:** `capTable` only clamps `r === 0` of the bounding square, so negative `lifts[i]` along the curved northern circle/hex edge exposed `SONAR.unknown` cells (worse at 1x `limit=4`). Clamp negative lift to contiguous sampled rows north (`H[j] !== GAP`).
- **Live Android runtime warnings (`spawns-ev`, `trail-particle`, `nests`):** guard `entity.isValid === false` before reading `entity.dimension` in `entitySpawn`; check `heightRange` and cached `dim.isChunkLoaded?.(at)` before `spawnParticle`; read `top?.typeId` inside `try` and verify the full mound footprint is loaded before raising an anthill.

**Style of the code**
- Every feature fails alone: `try/catch` and `warnOnce(tag, e)`. One feature must never take down the rest.
- A new setting: default in `config.js`, its own switch in `menu.js`. A deleted one is removed in `getCfg`.
- Count ticks with a counter, not `tick % N`.
- **Generated files are never edited by hand:** `babel_rooms.js`, `mars_tomb_data.js`, `mars_hell_data.js`, `mars_data.js`, `hud_screen.json`. Edit their generator.
- `slice.js:paint` looks unused but the tests need it.

If something still fails without a reason, the game's own list says it: Settings > Creator > Content Log. Ask him for **one** screenshot, once.

**Asking the land from a script (official server, 2026-12-31).** A question about land that is not loaded is refused, and costs about seventy times a good one: `isChunkLoaded` first. One `containsBlock` over 9,000 blocks is about .03 ms, `getBlocks` over the same box about 1 ms; one unknown block name and the whole question is refused. Saplings, ferns and litter hold on mud; on stone the first two fall.

**`minecraft:home` holds only if the animal is born with it (official server, 2027-01-01).** In the base of the file, or in a group added by the file's own `minecraft:entity_spawned`, its radius keeps the animal near its birthplace, also after a restart. In a group added by an event that a script fires right after `spawnEntity` it does nothing and nothing says so: 100 such animals strayed as far as 100 loose ones. `go_home` then leads nowhere either.
- **Our alien colonists had this fault** until 2.111.0 (`qol:settle`, fired after birth). Their own files on the official server, 30 of each kind on flat open land without houses: after two minutes of day 26 to 28 of 30 were more than 12 blocks away, with a radius of 10; sent home for the night, none of the 90 was there after a minute. So they did not get to bed.
- **What mended it** (in the pack since 2.111.0, `moveIn` in `aliens.js`, and `zoo_mars.js`): let them be born with the event, `dim.spawnEntity(id, place, { spawnEvent: "qol:settle" })`, and do not fire it again. None past 10 blocks by day, 90 of 90 at home in half a minute; the same with `@minecraft/server` 2.5.0 and 2.12.0. Those already living in a saved world stay without a home.
- The ant queen has it in the base, which is right.

**What a script cannot do (types and change log of 26.70, read 2027-01-01).** Hear a vibration: no event tells it. Know when a piece of land loads or unloads: `chunkLoad` and `chunkUnload` are only in the beta of the 27.0 preview. Order an animal to walk somewhere: only its own goals do it (a hidden lure, above). Read whom it hunts, `Entity.target`, outside the beta.

**Silence that looks like success (official server, 2027-01-01).** `getComponent("minecraft:tamemount")?.…` on a foal does nothing and says nothing: a foal cannot be tamed. Check what the call returns. A name given by script does not keep an animal: [who stays and who leaves](spawns.md#who-stays-and-who-leaves).

**When an animal dies (official server, 2026-12-31).** Our health bar borrows `nameTag` from whatever a player hits: read `qol:orig` before you call an animal named. A lead is off by the time the hurt or death event comes: look for the lead lying beside it. `/kill` hides both, so test with a player's blow too. A block with `placement_filter` falls when its ground goes; one without stays in the air.
- **Armour toughness** (he calls it "absorption") exists in Bedrock: diamond +2 a piece, netherite +3. `minecraft:wearable` of a pack item knows only `protection`; the exo suit reckons it in `exo.js` (`soften`), assuming that the damage in `beforeEvents.entityHurt` is the one before armour. Not seen in the game.
