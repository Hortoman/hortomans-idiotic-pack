---
description: "What each script of the pack does, one line each, and which file writes which"
type: registry
status: active
updated: "2026-12-29"
tags: [building, code]
---

# Module map

Everything lives in `QoL_BP/scripts/`. **Every script must have its row here** or `handoff_check.py` fails. New detail goes in the comment at the top of the script, not here. Longer rows as of 2.28.0: [MODULES](../../references/raw/2026-12-26/docs/MODULES.md).

**The base**

| File | What it does |
|---|---|
| main.js | starts every module, each on its own `try/catch`; one loop per tick; cleans up when a player leaves |
| config.js | `DEFAULTS` of every setting (`profile` included), `resetCfg`, saved per player in `qol:cfg`. A changed default does not reach who already saved |
| menu.js | Control Center of four tabs (Play, Map, Settings, World & Cheats) with a fixed dock; the main switches of spawns and events ask for a yes, `Map Engine`/`Map Zoom` slider, presets, `/qol:diag`, `MessageFormData` reset dialog |
| forms.js | `showForm`, and `askForm` for menus with await: open any menu, retry while the game is busy, and the newest menu wins. A menu opened by a tap gives `askForm` its name, so a double tap opens it once. Every menu goes through it (`forms_test`) |
| gestures.js | look down + sneak = menu; look up + sneak = map page. Off by default since 2.66.0 |
| util.js | `warnOnce`, `isPassThrough`, `prettyName`, place of death |
| concepts.js | ideas shown under "Coming soon". When one is built, delete it here |

**Screen and maps**

| File | What it does |
|---|---|
| hud.js | unified 13-panel HUD controller; dual-speed scheduler (2-tick live pos, 2-tick 0-read arrow+compass, bar-only `idiotDirty`, 30-tick keepalive, 0-read `engineLast` swap) and complete ping layers |
| hud_buttons.js | the buttons of the HUD: which ones show and with what sign, reading a press (one key each: slot 9 the wheel, slot 8 the map, only while empty), press counts for the diagnosis, and the Pack Menu item |
| map.js | surface sampling (one typeId read per block, engine search below glass), zoom stride, cache invalidation (20k/600t), shape masks, marker anchors, rim-clamped tracking and detector context |
| map_work.js | per-player center-first plane sampler over flat arrays: shared tick and clock budget, shifts instead of re-reading, dirty columns, optional detail pass |
| map_relief.js | pure height-field painter (`paintRelief`): clamped slopes, SE shadows, 5×5 median anchor, 1-row thin-ridge cap, capped oblique projection and material faces; also used by the preview |
| map_engines.js | swappable surface engine registry (`2.5D Relief` + perfected `Rei 2D Satellite` with terrace hillshade, drop-off rims, bank water shadows and zero lifts) |
| map_atlas.js | generated `U+E200..U+E2FF` tile table (`tileFor`, `WATER_TILES`, `FACES`, `RADAR`, `SONAR`) for `QoL_RP/font/glyph_E2.png` (made by `make_rei_atlas.py`) |
| cave_legend.js | What each sign of the cave view means, drawn with the map's own tiles (Map > Cave View Legend) |
| sonar.js | The cave view: light floor, dark rock (`wallTile` outlines and diagonal corners, progressive ore sweep, 7 Spelunker ore classes x 3 heights, chest/spawner/portal POIs, Metal Detector) |
| slice.js | Terraria-style true-color side cross-section while crouching (legacy `cell()` kept for `sidemap.js`) |
| sidemap.js | full side map in a form |
| mobs.js | side-map sprites (`drawMobs`) and true-color E2 radar archetypes / 2x2 boss & megafauna emblems (`drawMobIcons`) |
| trail.js | walkable trail of particles to where you died |
| screenfx.js | state of the white flash |
| overlays.js | idle hands, and falls: who was saved and sees the face |
| thirdview.js | the view from behind on a mount or in a grip (T51). Whoever holds a player calls `gripped(player)` each tick; `boss_kit.js` does it for every boss |
| hp.js | health bar over mobs, animal tags, `NO_BAR` exceptions |

**Quality of life**

| File | What it does |
|---|---|
| harvest.js | tree capitator and vein miner; `damageTool`, `removeBlock` |
| stalks.js | cuts cane, cactus, bamboo and kelp leaving the base |
| extras.js | crops, death coordinates, tool warning, night vision, sorting |
| autotool.js | best tool or weapon, and back |
| refill.js | refills the hand and broken armour |
| organize.js | puts matching items in nearby chests |
| fill.js | area tools marked with corners |

**Events and idiot meter**

| File | What it does |
|---|---|
| events.js | random events, one timer, switches, `TEST_MOBS` for the spawn menu |
| days.js | weekly calendar, daily events and Sabbath |
| idiot.js | idiot meter, `addIdiot`, `MECCA`. Must not import hud.js |
| idiots.js | the idiots: follow, laugh, gang up |
| chocolate.js | chocolate rain |
| baal.js | Baal |
| ufo.js | War of the Worlds, beam, abduction |
| schizo.js | monsters that vanish and the flash |
| creeper.js | creepers that leap at you |
| voice.js | the jockey's scream |
| paintings.js | places the Foreskin Painting on the wall and drops it when the wall goes |

**Religion**

| File | What it does |
|---|---|
| faith.js | the only one that writes faith and circumcision; `observe`, `onFaithChange` |
| shear.js | circumcision with shears, the foreskin, red particles |
| boogie.js | the Boogie Bomb: who dances, holding them still, the second round, the hop of whoever has no clip |
| dance_data.js | generated by `tools/dance/make_dances.py`: which clip each mob dances with, how long each dance is |
| communion.js | regeneration potion, splash, Communion |
| kippa.js | the kippah and the glasses on the head |
| mecca.js | Kaaba block and Hajj |
| satanist.js | Dead Bat, Dark Pact |
| daybuff.js | buff of each faith on its day |
| diet.js | diet penalties; never blocks |

**Mobs**

| File | What it does |
|---|---|
| mounts.js | taming with food, wait and follow, reins, wall climbing under a rider, attack and ability buttons, lunge |
| mantis.js | the wild giant mantis: watch, freeze, pounce; the female spares whoever wears a mantis head |
| gliders.js | sharovipteryx and microraptor: glide to a wall or block top, cling, climb |
| claws.js | the seven clawed mobs: giants warn then attack, hunters stalk and leap, the chupacabra drinks |
| scorpion.js | grab, crush, sting, for scorpion, whip spider and whip scorpion |
| whips.js | the whip scorpion's poison spray |
| spitter.js | the spit and the frill |
| lurkers.js | the hit that throws you |
| lurkerspawn.js | when an ambush appears |
| birds.js | chest birds and the thieving seagull |
| colony.js | the ant nest's hunt: soldiers carry prey home, group kill, sharing the drops |
| whistle.js | mount whistles: who owns which mount, calling near and far |
| spawns.js | world-level Overworld spawn controller (`qol:spawns`), density/family filters, safety guards, capped ambient spawner, vanilla counter & cleanup |
| diag_qr.js | QR encoder for the diagnostics (byte mode, level L, V3-V10), drawn with two solid tiles of glyph_E2.png; payloads cut at 220 bytes |
| ruler.js | times every script loop for `/qol:diag`: average, p95 and worst tick, world ticks a second, the five dearest parts. Wrap a new `system.runInterval` with `timed("<module>", fn)`; in the main loop add a `lap("<name>")` after the call. `rulerStart()` and `rulerStop()` time one stretch on its own |
| pack_diag.js | pack-wide Android-first diagnostics (QR 1/2 & 2/2, Live HUD strip via `registerDiagHud`, Record Bug Clip, 2-page Screenshot Cards, Content Log JSON, PC-only copy modal, test spawn roll) |
| growth.js | gives animals from before 2.37.0 their grown-up parts, so they breed |
| ddui_probe.js | runtime `@minecraft/server-ui` capability probe (detects `2.0.0` vs DDUI `2.1–2.5+` `CustomForm`/`MessageBox`/`Observable*`/`image`/`multiButtonRow`) |
| wheel.js | reusable contextual radial wheel (`§q§w`), six slots around and up to three in the centre for Quick HUD Wheel and tamed animal / mount command wheels (`Stay`/`Follow`, `Call Here`, `Ability`, `Pin Map`, `Guide`); a slot that returns `"stay"` keeps the wheel open |
| zoo.js | the zoo dimension: Hub-first `64x64` tiling, sequential streaming, hover/preload, chests, exhibits (animals only near a player: `tend`), probe |
| zoo_diag.js | structured JSON diagnostics for zoo load/build/probe runs, summary view, copyable JSON modal & chat dump |
| zoo_mural.js | the map on the hub's wall with its table: hangs both, asks where to. Picture, model and entity are made by `tools/zoo_mural.py` |
| zoo_guide.js | where things are in the zoo, in words: `placeName` for the line under the minimap, `guide` (everything one can be led to) and the goal that map.js shows |
| zoo_land.js | the zoo's layout as a list of block fills: island, two-floor museum, grounds. After changing it, redraw the map on the features page: `python3 tools/zoo_map.py`, and look at it with `python3 tools/zoo_view.py OUTDIR` (`tools/zoo_common.py` reads the plan and block colours for both) |
| ../../tools/voxel_view.py | camera with sun and shadow for big builds; used by `tools/babel_view.py` (Babel), `tools/town_view.py` and `tools/tomb_view.py` (Mars). `tools/check_blocks.py` tells whether the game knows every block we name (`tools/blocks.json`, Mojang's list) |
| zoo_island.js | the land of the zoo's island, tile by tile: hills, lake, road, avenues, plots, gates (note: zoo-island). Look: `tools/zoo_island_view.py` |
| zoo_biomes.js | scenery of the safari rooms, one entry per ecosystem (note: safari) |
| zoo_dioramas.js | the frozen scenes of the museum, and the painted backs of all exhibits (note: museum) |
| zoo_stills.js | generated by `make_stills.py`: poses, coats and ages of the still figures |
| zoo_sewer.js | the sewer between lake and river: vault, round hall, two flooded caves, as one list of fills (note: zoo-island) |
| zoo_safari.js | the safari under the zoo: fixed room slots, the ecosystems and their scenery, the stairs down (note: safari) |
| zoo_arena.js | the zoo fighting court: arena post menu, two teams that fight with the game's own AI; Humbaba with all of his summoning, and the game's own golem, Wither, Warden, Elder Guardian, Ravager (`GUESTS`, set on each other by `goad`) (`COURT` in zoo_land.js); other attack scripts skip the tag `qolzoo_fight` |
| radio.js | the radio block and portable radio: stations, who hears what |
| soundscape.js | our own music in the game (T58): where each player is, enemies near him, his switch `bossMusic`; hands the orders of the conductor to `playMusic` and `playSound`; the radio asks it (`scored`) |
| conductor.js | GENERATED copy of `tools/sound/conductor.js`: what plays in which tick |
| score_data.js | GENERATED by `tools/sound/pack.py`: bars, zones and ticks of every sound |
| radio_data.js | the songs of the two stations (empty until they arrive) |
| zoo_pick.js | the pictured pick list of the race and arena posts |
| zoo_catalog.js | museum: who shares an exhibit and each one's biome (hall, family and order are in tools/roster.json) |
| zoo_lab.js | the zoo's performance hall: post menu, the test that runs by itself (`stepsOf`), the board of rows `qol:lab_board` (made by `make_zoo_lab.py`), the Automatic Test and its bodies (made by `make_cost_bodies.py`), results and their QR; place and size: `LAB` in zoo_land.js. See [measuring performance](performance.md) |
| zoo_race.js | the zoo race track: race post menu, animals moved along their lanes by script, your own lap time (lap line and track box: `TRACK` in zoo_land.js) |
| rush.js | land is made in bursts while everybody stands still and has agreed; the order in which land is made (`rank`) |
| zoo_mars.js | alien towns on the zoo's Mars: their houses, stores and settlers |
| zoo_outdoors.js | the zoo's amenities dressed: stands, track, ruins, crags, residence |
| zoo_terrain.js | the four lands round the zoo island: copies chunks from Overworld, Nether, End, builds Mars |
| zoo_data.js | written by `make_zoo.py`: what the zoo shows |
| pouch.js | the kangaroo's room |
| tome.js | the tome: seen animals, pages, investigation and its boss bar |
| tome_data.js | written by `make_tome.py`: the animals and their page texts |
| ants.js | larval cells, workers, soldiers, pheromone, the ant event |
| queen.js | the queen: eats, lays, defends herself |
| nests.js | anthills that rise in the world, when their nest is dug, the finder |
| ecosystem.js | off by default: a record of prey, plants and ants for each region, traces on arrival, and the budget `spawns.js` asks before adding an animal ([how](ecosystem.md)) |
| herds.js | off by default: herds that travel as a record, a few heads real near a player, the rest drawn seven at a time by `qol:far_herd` ([how](large-scale.md)) |
| director.js | off by default: who may turn up near a player: a deck without repeats, a pause, a ceiling by the memory of the device ([how](large-scale.md)) |
| anthill.js | mound, plan and digging of the nest |
| aliens.js | aliens living on Mars, doors, beds, glasses |

**Guns**

| File | What it does |
|---|---|
| lasers.js | the ray, the beam, the fixed figure of the pellets, the alien's shot, jam |
| gun_melee.js | the gun as a weapon of the hand: the off hand's weapon as a bayonet, its damage, enchantments and wear, putting it on and off |
| gun_damage.js | how a blow is dealt within the half second a hurt mob is protected; finds out which of three ways the game has |
| gun_feel.js | what a shot looks and sounds like, and the wires (cooldowns) by which the gun in the hand hears of it |
| gun_data.js | generated from `design/gun_specs.json` by `make_lasers.py`: every number of the guns |
| worm.js | the worm of Nyarlathotep that comes out of a turd: hunts, springs, drinks, goes underground |
| coat.js | what sticks to a body: poop, water, lava, drawn on five places of its skin |
| coat_data.js | generated by tools/coat: the five places of every mob |
| stink.js | the effect of poop: layers, slower, hurt, throwing up, washing off |
| bowels.js | everybody poops: the player's meter, crouch and accident, turds of mobs by size, how they rot |
| nailgun.js | nails in the legs, the held charge, mobs carried to the wall and pinned, the charge that goes off |
| poop.js | poop: what it does to whoever is hit, thrown and as a bomb, where it comes from |
| hose_song.js | the song of the chocolate hose: starts at the singing, goes on where it stopped |
| lasergun.js | the player's guns: bursts, heat, the ability of each, heads, friends, help for thumbs |
| portal.js | the Martian Beacon |
| gloom.js | The dark on somebody: slow, withers, the screen closes in, only milk (`gloom(e, layers, by)`) |
| boss_voice.js | The bosses' own voices: `cry(f, kind)`, one mouth for each body, ranks, never the same twice running; `chatter` in quiet moments |
| voice_data.js | GENERATED by `tools/sound/cries.py pack`: how many cries of each kind, how long |
| boss_habit.js | What a boss learns of one player: side, back, in, early, greed. Pure, no game calls (`S.learn`) |
| boss_brain.js | What any boss needs to choose: weights by distance, cooldown, repetition; limb-to-body distance. Pure, no game calls |
| boss_kit.js | The engine of any boss fight: body, driving, aiming, strings, phrases (`S.phrase`: so many blows, then he must stop), limbs that come off (`on.lose`), beasts that anger him (`f.grudge`), true limbs, catching, breath, fury, broken parts, harmless lightning. Boss-specific things come in through `bossKit({...})`. [Pipeline](boss-pipeline.md) |
| humbaba.js | The boss on top of Babel (T11), 2.0 since 2.98.0: offering, waking on the post, four bodies and fifteen crippled states of the last, moves, limb hits, grabs that behead, lightning, end. NOT TESTED IN GAME |
| humbaba_summit.js | The summit as he needs it: pentagram, post, four fires, four altars with item frames; laid by the script in every tower, borrowed by the zoo's court and the cheat, `undo` puts back what stood there. Pure layout, no fight. NOT TESTED IN GAME |
| boss_gear.js | Cheat "Boss kit": enchanted netherite on the body, every laser gun, blades, potions, apples. NOT TESTED IN GAME |
| humbaba_data.js | GENERATED by tools/humbaba/living/install.py: every move tick by tick. Never by hand |
| hydra.js | The pale hydra (T50): four phases, climbing with solid plates and stakes, dripstone bait, twins that bite each other, their end. Lies in its cenote (cenote.js), or from the cheat menu. NOT TESTED IN GAME |
| cenote.js | Chooses where the hydra's cave goes, looks at the land, digs it over some 25 seconds, dresses it, lays the hydra in it, remembers the dead. `seek`: finds the nearest one from afar for the cheat menu (tell, edge, bottom), dig here. Works in the game: NOT TESTED |
| places.js | The banner of a place on arrival: Mars, a finished Babel, a cenote; once in ten minutes. Pictures: tools/place_banners.py. NOT TESTED |
| cenote_plan.js | Pure: draws one cave from a seed (hall, shaft, shelf, pillars, stream, tunnels). Also run by the page tools/hydra/game/cave.html |
| hydra_data.js | GENERATED by tools/hydra/install.py: every move of the hydra tick by tick. Never by hand |
| nyarlathotep.js | Nyarlathotep, boss of the Martian temple (T36): four phases, in the last two bodies at once under one ticket, the skull worm that grows. Beta: only from the cheats (Boss Tests). NOT TESTED IN GAME |
| nyar_blood.js | Pure: the blood account. What a worm costs him, heals him, what its death costs, when the skull worm grows and falls |
| nyar_worms.js | The seven kinds of worm on the floor: creep, warn, leap three times, get fat, carry it home, puddles. NOT TESTED IN GAME |
| nyarlathotep_data.js | GENERATED by tools/nyarlathotep/fight/install.py: every move tick by tick. Never by hand |
| nyar_worms_data.js | GENERATED by tools/nyarlathotep/fight/install_worms.py. Never by hand |
| chainsword.js | throw, chain, rope swing, and the eye in the sword: its count, stages and curse |

**Mars and Babel**

| File | What it does |
|---|---|
| mars.js | builds the ground, travel, wrap line, chests |
| marsgeo.js | pure maths of the terrain and ores |
| mars_caves.js | pure maths of the Mars worm caves |
| mars_tubes.js | pure maths of the dead lava tubes of Mars |
| mars_flora.js | pure maths of the red weed and red forests |
| mars_data.js | GENERATED heights, `make_mars_data.py` |
| mars_complex.js | the temple on Mars: loot, places, which piece belongs to which chunk |
| mound.js | what an anthill looks like outside, by biome; trail, black earth |
| mars_forms.js | landforms of Mars: badlands, broken land, dunes, dry rivers and lakes |
| mars_spots.js | where the towns of Mars stand, imports nothing |
| mars_deep.js | the green underworld of Mars, its trees, the hollows in the lowlands |
| mars_hell_data.js | GENERATED by `mars_hell.py` (the hell under the temple) |
| mars_tomb_data.js | GENERATED by `mars_tomb.py` (which makes the landing town, the bridge and the whole temple) |
| mars_towns.js | the alien towns, as data |
| astronauts.js | places the dead astronauts on Mars |
| blend.js | fits houses to the ground |
| babel.js | finds the tower, places its nine pieces, slopes the land to it, has the town built |
| babel_town.js | the ruined town round the pit: plan and commands, pure (pictures: `tools/town_view.py`) |
| babel_floors.js | fills rooms with mobs and chests |
| babel_rooms.js | GENERATED by `babel_tower.py` (plans: `babel_maze.py`) |

**Generators** (from `QoL_BP`; they write models, textures, items and entities, so change them and not their result): `make_<thing>.py` for each thing, `make_spawns.py` for biomes, `make_recipes.py` for recipes, `make_growth.py` for [growth and breeding](../game/growth.md) (**run it last**), `make_arena.py` after it for the arena's fighting groups, `hud_gen.py` for the 13-panel screen, `make_rei_atlas.py` for the E2 true-color atlas, exact-geometry frames, arrows & compass (`make_minimap_assets.py` archived), `babel_*.py` for the tower, `mob_import.py` for `mobspecs/`. Previews in `design/`. `make_ants.py` replaces `mob_import.py` for the ants.
