# Tests only he can do

**Goal:** know what really works. One row per area instead of one per release. · **Row:** T3

## Specs

- S1: when he says he is going to test, give him **everything open, in one message**, in his words, each with what he should see. Order it so one outing covers it: first what Cheats can spawn or give, then what needs new ground. He answers works, broken or not tried.
- S2: when he answers, one line under "Confirmed so far". Tick a row only when all of it is covered; otherwise leave in the row what is missing. What he does not mention stays open.
- S3: a new release adds its checks to the row of its area; it never adds a second list.
- S4: best in a new world or unexplored land: ores, towns, Babel and anthills only appear in new ground. Everything can be spawned or given from the menu, Cheats.
- S5: testing takes him some setup, so he does it on days he chooses. Never ask for a test after each change: add it here and say the list grew.

## Confirmed so far

- 2026-12-30, his answers to a short numbered form (L3 below; he did not say which version). **Works:** new menus (four tabs, four buttons, nothing cut), quick wheel; Tome pages and investigating; the zoo builds, takes you in and back, old animals have the right skins, the new Baryonyx (concept and fossil), land appears past the island; radio block and portable radio menus (no music in the pack yet); riding solifuge and scorpion; whip spider and whip scorpion; mantis lunge, taming, riding; Hatzegopteryx flying and pouch; clawed giants, clawed hunters, chupacabra; microraptor and sharovipteryx gliding; pelican sack and waiting birds; Mars ground, ores, caves, magma tubes, red forests, astronauts, Tomb, beacon; War of the Worlds; Baal and chocolate rain; rope swing; taming aliens; banners, shears, splash potion; the kangaroo drops everything when it dies.
- 2026-12-30, **broken:** Babel, "doesnt dig its stairwell" (T13). Water animals in the zoo: "havent been able to see an aquatic mob in the zoos yet, not sure if it was because they fell out and is now fixed" (T37).

- 2026-12-29, he: in 2.60.0 the arena fight and the race are broken.

- Works: crafting table recipes (2026-12-20), Mars loads and you can travel there (2.9.0; its map was rebuilt later), abduction (2026-12-22), birds "look and behave great" (2026-12-26), riding the solifuge (2026-12-26).
- Works as a whole, he says (2026-12-27; he did not say which details): menu and its settings since 2.28.0, kippah, Mars and its towns, the cell after the abduction, guns and shotguns, chainsword, kangaroo and its room, the thieving seagull, Komodo and Spitter.
- Broken: scorpion sting (2026-12-26, task T1), Tower of Babel (2026-12-27, T13), anthills and ant queen (2026-12-27, T9).
- Works on Android `1600×718` (`5da6f24`, 2026-12-29): Zoo Hub-first load, enlarged dark-slate arcade menus, brass Fullmap frame, and crimson arrow direction. Same run surfaced `white_terracotta` brick facades, 2.5D vertical lurches, 4-row thin-arch walls, and slow glass-dome reads — all fixed locally in `7190881`–`57651c1`, pending re-test.
- Tried, changed because of it, not tried again: tamed aliens, paintings.

## Tasks

- [ ] T3.1 **The move to the new script system (2.28.0), first of all.** *Menu and settings work.* Has anything that used to work died? Knockback of tree lurker and shotgun, saucer sounds
- [x] T3.2 **Riding (solifuge, scorpion).** Reins appear? Attack button attacks, use button lunges or stings, and it really moves? Turns fast without jitter? Crouch + tap waits, again follows? Several colours? · works, 2026-12-30
- [ ] T3.3 **Scorpion.** Grabs a pig, crushes a golem? Tamed at night with a soul lantern in hand and 3 spider eyes? Does the tail cover the view? *The sting fails: task T1*
- [x] T3.4 **Lizards** · works, 2026-12-27
- [-] T3.5 **Ants** · broken, 2026-12-27: replaced by T3.26
- [ ] T3.6 **Pelican and waiting birds.** *Sack and waiting birds work, 2026-12-30.* Left: does everything drop when it dies?
- [x] T3.7 **Guns** · works, 2026-12-27
- [x] T3.8 **Kangaroo** · works, 2026-12-27. Its risky details: T3.19
- [x] T3.9 **Mars, towns, cell** · works, 2026-12-27. Its details: T3.19
- [ ] T3.10 **Alien pets.** *Taming works, 2026-12-30.* Left: can you see the glasses, kippah or blood on them? Do they follow and sit?
- [x] T3.11 **Chainsword** · works, 2026-12-27
- [-] T3.12 **Babel** · broken, 2026-12-27: test again after T13
- [x] T3.13 **War of the Worlds.** Beam visible (rebuilt in 2.8.1), aliens ride down it, four waves, leaves at the end? *Abduction works, 2026-12-22* · works, 2026-12-30
- [ ] T3.14 **Lurkers.** Appear where the block was when chopping, mining, swimming, not too often? Hit throws you? Rock troll like the picture? Which Ant probe, A or B, looks like Mob Forge?
- [ ] T3.15 **Religion.** *The kippah works; banners, shears and splash potion work, 2026-12-30.* Left: the numbers
- [ ] T3.16 **Paintings and necklace.** Painting flat on the wall, random picture, no health bar, drops when the wall goes? Necklace (a real totem) saves you?
- [ ] T3.17 **Events.** *Baal and chocolate rain work, 2026-12-30.* Left: countdown and warning flashes
- [x] T3.18 **Menus** · works, 2026-12-27
- [ ] T3.19 **Details nobody has confirmed, only if he passes by.** Kangaroo, with nothing precious inside: does a bed explode? Mars: walking over the wrap line? Running out of nuggets, postal cat? *Kangaroo drops, Tomb, ores and beacon work, 2026-12-30.*

- [x] T3.21 **2.41.0 Mars ground**, on land not visited before: do you reach bedrock; do the layers run level across cliffs; are ores rarer at the top; does a better pickaxe mine them faster; does the land load fast enough? · works, 2026-12-30
- [x] T3.22 **2.42.0 Mars caves**, on new land: do you meet caves often enough; are there openings in Marineris and cliffs; any floating sand or broken towns; does it load fast enough? · works, 2026-12-30
- [x] T3.23 **2.44.0 red forests**, on new land about 800 east-north-east of the landing: are they there; do trees look right across chunk edges; does it load fast enough? · works, 2026-12-30
- [-] T3.24 **2.45.0 Mars animals**: removed in 2.47.0, he called them a failure (2026-12-28)
- [x] T3.23 **2.43.0 magma tubes**, on new land (one about 390 blocks south of the landing, floor y 83): is it there; does the water stay; do the plants and lights look right; does it load fast enough? · works, 2026-12-30
- [ ] T3.20 **2.29.0.** *Whip spider, whip scorpion and Mars astronauts work, 2026-12-30.* Left: does the scorpion sting land? Trilobites in the sea and on beaches?

- [ ] T3.21 **2.30.0.** The five new beasts by spawn egg: do they look right, the right size, and move? Do the sea ones swim instead of sinking? Do the Hatzegopteryx's wings stay hidden on the ground? Do the two small ones fly and fold their wings when they land?

- [ ] T3.22 **2.31.0.** *Mantis lunge, taming and riding, Hatzegopteryx flying and pouch, and the clawed mobs work, 2026-12-30.* Left: does the wild mantis freeze, does the head look right on you, the second jump in the air with wings? Mosasaur and elasmosaur: ride, steer, dash, leap?

- [ ] T3.23 **2.32.0.** Shrew: size right, does it move? Jaekelopterus: ride, dash, leap, does the seat fit? Mixopterus: swims, poisons when hit back? Hatzegopteryx: do you see all 54 slots? *(The pouch works, 2026-12-30.)*

- [ ] T3.24 **2.33.0.** Anomalocaris: fins wave, tame with fish, steer by looking, boost visibly faster, does the seat fit?

- [ ] T3.25 **2.34.0.** *Gliding works, 2026-12-30.* Left: do they cling flat to the wall (belly in, head up), climb, and take off when you walk up?

- [ ] T3.26 **2.35.0 ants** (new land). Leafcutter craters (2.36.0) with an open stair in the middle dome? Can you walk down, is there a queen and does she stroll? Does a raid come (Cheats > Trigger My ANTagonist)? Cheats > Raise an anthill here for a quick look.

- [ ] T3.27 **2.37.0.** New animals: are there young ones, do they look right small (no floating, no sinking)? Do two fed adults breed? Does a young one grow? Tame a young mount: it must not carry you until grown.

- [x] T3.28 **2.38.0.** Rope swing: throw up into a ceiling or cliff, jump or fall below it. Smooth or jumpy? Do walk keys push the right way? Does crouch throw you onward, and does the fall hurt too much? · works, 2026-12-30

- [-] T3.29 **2.39.0 Babel.** Find a tower in new land: does the dig start as you come near, and say how many layers are left? Walk away mid-dig and come back. Cheats > Babel > Dig the nearest tower again on the broken one. · broken, 2026-12-30: test again after T13
- [-] T3.12b **2.70.1 Babel, the dig repaired (T13).** Go to a tower the world made (an old one will do): does the rest of it appear, and does the pit get dug? If not, what do the chat and the line above the hotbar say? · replaced by T3.90
- [ ] T3.30 **2.40.0 the zoo.** *It builds, takes you in and brings you back, 2026-12-30. Water animals not seen: T37.* Left: every box filled, any animal outside its box, any tank leaking? Chests full? (Peaceful difficulty leaves monster boxes empty.)
- [ ] T3.31 **2.47.0 ants.** In a nest: does a soldier bring a mob down, do the ants kill it, does the queen eat the meat? Are your pets left alone?
- [ ] T3.32 **2.48.0 rideable soldier.** Pheromone, then sugar three times: tamed? Sitting right on it? Does it walk, jump, bite, lunge, wait, follow?
- [ ] T3.33 **2.49.0 whistle.** Name a mount, ride it, walk a little and blow; then from very far (a few hundred blocks): does it come? Crouch + blow: list? Water mount into water?
- [ ] T3.35 **2.54.0 Zoo lands.** Open the zoo, then walk off the island in each diagonal direction. *The ground appears, 2026-12-30.* Left: do all four work? Does it meet the island in height? Any message or long wait?
- [ ] T3.34 **2.50.0 Tome.** Book + feather. *Pages appear and investigating fills the bar, 2026-12-30.* Left: pictures shown? Does a hit stop it? Is the unseen bar creature ever visible or in the way?
- [ ] T3.36 **2.56.0–2.64.0 Swappable minimap (`2.5D Relief` / `Rei 2D Satellite`), Terraria Scanner, Idiot Meter, arcade menus, Overworld spawns & Pack Diagnostics.** On Android (`1600×718`): check calibrated `[76/94/110]` `TR` clearance (Hunger, Night Vision, touch Jump), `Round`/`Hex`/`Square` + 4 borders (`White`/`Brass`/`Cyan`/`Borderless`), 16-frame animated pocket compass, crisp crimson+white arrow & red `N`, rim-clamped player/threat beacons, `1x..4x` zoom slider, and 1-tap `Engine: 2.5D / Rei 2D` swap (0-read in Surface mode; pale 1-row Zoo arches with no southern border zebra in `2.5D`, 1:1 unobstructed layout in `Rei 2D`). Check FPS and GC pressure flying over the Zoo glass dome, smooth cold fill, Terraria Scanner + Spelunker ores + Metal Detector + crouch side slice, Idiot Meter (`█` solid bar), 6-card Root & 6×2 Minimap arcade menus, Overworld spawning (`birch`/`roofed`, max 6 wild nearby), and Pack Diagnostics JSON (`hud.engine`, `zoom`, `cache`, spawns, zoo, warnings).
- [ ] T3.81 **2.71.0 Performance hall, lighter pack and finished megafauna.** *The test runs by itself and the board reads well on Android, 2026-12-30: rows with 10 Diprotodon and with 40 Baryonyx seen.* Left: shifted or striped paint on any animal? Diprotodon and Thylacoleo with no stuck pose or sliding feet? Echidna, crouch and hand: crest? Gun aliens shoot at once? Wild soldier ant takes sugar? Reins gone when you get off?
- [ ] T3.82 **2.74.0 Six animals that never loaded.** Mosasaur, elasmosaur, Anomalocaris, Jaekelopterus, Mixopterus and shrew: are they in the zoo now, moving, with their right skins, and do their eggs work? The game used to throw their files away without a word.
- [ ] T3.83 **2.74.0 Light in the zoo.** With your shaders on: can you see every room, the tanks, the basement and the performance hall? Too bright anywhere? The zoo rebuilds itself on the next visit.
- [ ] T3.84 **2.74.0 Cave view.** Go into a cave: is it clear without help that light is floor and dark is rock? Steps, drops (red hatching), ores above and below? Map > Cave View Legend: are the signs whole?
- [ ] T3.85 **2.74.0 Performance post.** One tap on the post: does the last test read well in one sentence? One Animal, More and More: families, then the animal; the next time, is it the first button? Last Results > QR: does it scan?
- [ ] T3.100 **2.78.0 Buttons on the screen, first thing to try.** The square one at the top opens the wheel, ten times in a row? The compass opens the Map page, or the wheel, or only moves the hand? Then `/qol:diag` > QR, a picture of the first one: it holds the count of presses that decides whether more buttons are possible. Only if the compass worked: ride an animal, does a paw appear and open its wheel?
- [ ] T3.101 **2.78.0 Menus and wheel.** Open the chat, tap the button twice, close the chat: one menu, not two? In the centre of the wheel, Map, Night and Pin switch and the wheel stays? Phone: the Pack Menu item has left the bag? The idiot meter, one line under the map in Survival, also at 0?
- [ ] T3.102 **2.78.0 Megafauna and ants.** Walk away from a Diprotodon: at 14 blocks the body changes; does one see the jump? Ants at 8 and 12; any side missing? The echidna digs itself in, the Megatherium sits up on its tail: do feet stay where they step? The two kings: no jump where a move repeats?
- [ ] T3.103 **2.78.0 The living land (off by default).** World & Cheats > Ecosystem & Spawns: turn it on, go far away, let days pass, come back: bones, a path or bare earth? What This Land Remembers answers in the chat?
- [ ] T3.104 **2.81.1 The two kings a tenth smaller, and steadier.** Beside a Therizinosaurus and a Baryonyx (not the fossil): does the whole head fit the screen at five blocks, do the feet stay where they step? Kangaroo, whip scorpion and aliens walking: no jump in each step? Swap two blocks in slots 5 and 6 for a while: the map button stays? Race and arena posts with the chat just closed: the list appears?
- [x] T3.45 **2.66.0 The new Baryonyx, zoo, east wing.** Concept and fossil beside today's: right size (7 and 9 blocks) and not through the glass? One pair of eyes and one mouth at a time, never several on top of each other? Walking, do the feet stay where they land, with no leg turning on itself? Hand: all the moves; crouch and hand: three coats. Smooth on a phone? · works, 2026-12-30
- [ ] T3.44 **2.66.0 Simpler menus, Android first.** *Tabs, buttons and the wheel from the Pack Menu work, 2026-12-30.* Left: crouch and use opens the whole menu? Small button only with the Pack Menu in the ninth slot? Full map off where it was turned on, and when hurt? Building bridges crouched no longer opens anything? A new player gets the Pack Menu in the ninth slot?
- [ ] T3.43 **2.64.0 New menus and wheels, first thing to try.** *Menus and wheel work, 2026-12-30.* Left: Spawn Mobs: pictures, four in a row, and a tap brings the right animal? Pack Menu in the ninth slot: does the old slot come back? Look at a mob: the plate at the top, and never the word "qoljade"? Tamed mount: with an empty hand do you still get on? Race, arena, radio and Tome pages open as before?
- [ ] T3.42 **2.64.0 Smaller sheets and the sorted zoo.** *Old animals have the right skins, 2026-12-30; not the water ones, he has not seen them (T37).* Left: is it smoother than before with many near? East wing the large, north and south the medium, west the small, each animal with its ages. Mantis head worn: right skin?
- [ ] T3.37 **2.58.0 race track.** Zoo, south-east corner: the race post by the chequered line. Pick four (one a swimmer), start: countdown, do they run the lap, do their legs or fins move, do they wait at the line? Cross the line yourself and go round: a time?
- [ ] T3.41 **2.62.0.** Arena: two gun aliens shoot each other and health drops? A melee pair, a peaceful animal, a swimmer, a lone fighter against you.
- [ ] T3.40 **2.61.0.** Zoo: a box for every size? Feed two grown trilobites kelp or seagrass: hearts, then a baby?
- [ ] T3.39 **2.60.0.** Race and arena posts: pictured list, picking the same animal twice, one fighter fights you, stopwatch and bell look right. *Both radio menus work, 2026-12-30; no music in the pack yet.* Left: do both radios craft?
- [ ] T3.38 **2.59.0 arena.** Zoo, inside the race track: the arena post. Pick two per side (try a shy or water animal), start: do they close in and hit, do they fall, is a winner announced, does rematch work, do they leave you alone?
- [ ] T3.60 **2.67.0 museum.** Do the four wings build fully? Exhibits closed, water tanks holding? Signs readable, does the button give a tame one and replace the last? Stairs to the basement? Any water or lava still falling off?

## Log

- L3 [2026-12-30] His answers to the short form: A 1 2 7 8 11 12 13 18 19 21 22 24 27 28 32 37 to 42 44 45 46 49; B 26 36; all others untested. Rule used: an answer that names the whole row ticks it; one that names a part leaves the rest in the row.

- L1 [2026-12-26] Built from the 33 lists in the old `docs/PENDING.md` ([original](../../references/raw/2026-12-26/docs/PENDING.md), with the detail per version). What is already known is in each area's note.
- L2 [2026-12-27] His answers to the test grid of the questionnaire. He marked whole areas, so the areas are closed and their unasked details went to T3.19. The necklace (T3.16) is the one he left as not tried.
- [ ] T3.70 **2.69.0 museum.** Does it build fully? Both staircases walkable up and down? Do the arches and stairs face the right way, or are some turned? Do animals appear as you come near and leave behind you? Anything leaking upstairs? Lag? Does the Tome map still behave inside?
- [ ] T3.80 **2.70.0 safari.** Basement passage west: do the stairs go down to the corridor? Is it lit? Does the gate open and shut? Outback: all 18 there, moving, none escaped? Upstairs trilobite tank and bird floors in place?
- [ ] T3.90 **2.72.0 Babel, version 3.** Easiest: Cheats > Babel > Build Babel here in a flat place. Does the whole tower with its pit come, how long is the freeze? Do the stairs inside face the right way, do ladders and trapdoors open? Water where it should be? Is the edge natural? Lag near it? Are the mazes fun or too long? Then a tower the world made.
- [ ] T3.91 **2.73.0 Babel's town.** Does it grow around you as you walk, does it stutter? Do the houses sit on the ground on hills? Can you walk the lanes and the bridges? Is it too dense or too empty?
- [-] T3.92 2.75.0 temple · replaced by T3.93
- [ ] T3.93 **2.76.0 landing, town and temple on Mars.** (If you were on Mars before: Cheats > Mars > Rebuild temple & town.) From the landing: does the black pyramid appear across the canyon, after how long? Any bits of the old temple or bridge left? Gaps between chunks? Do aliens live in the domes, do their doors work? Is the walk down and over the bridge good or too long? Can you find the coffin? Is the hole clear? Do the chests hold things?
- [ ] T3.94 **2.77.0 hell.** Shortest way: Cheats > Mars > Jump: Hell, balcony. Does the hall come whole as you walk, without walls of rock left standing? Does the game stutter? Is it dark and red enough, too dark to walk? Does the fire spread or the lava leak? Is the armor stand on the island? Can you walk from the coffin to the skull without digging?
- [ ] T3.96 **2.79.0 Mars below.** Cheats > Mars > Jump: Nearest lava tube, and walk to its end. Is it wide and dark, can you get down without falling? Then Jump: Green underworld: light enough, too full, does the game stutter? Do the vines and plants stay, do leaves decay, does water run out anywhere? Then Jump: Nearest hollow: does red against green look right? Is land built much slower than before?
- [ ] T3.97 **2.80.0 the face of Mars.** Cheats > Mars > Jump: Badlands, Broken land, Dunes, Dry lake. Does each look like its name from the ground, is it fun to cross? Any rock floating, any hole without a floor? Town: plain, cliff, polar, mountain: do the doors fold, do aliens sleep inside, does the farm keep its water? Does Mars load slower than before?
- [ ] T3.98 **2.81.0 Humbaba to look at.** Cheats > Spawn Mobs, outdoors, by day: starved, flayed, held by the shadow, whole, dying, erased, hung skeleton. Do all parts sit where they belong and do the feet stand on the ground? Tap through the moves: any jump, any limb turned the wrong way? Is the eye of the hung skeleton missing (it is, for now)? Does the phone slow down with one, with three? In the falls: do the bones stay whole? Erased, crouch and tap: does he vanish in stages?
- [ ] T3.99 **2.82.0 the zoo island.** Enter the zoo: how long until the middle stands, until "Zoo island complete!"? Does the game stutter or stop? Walk the road once round and through each gate: do the four lands begin at the island's height, does the Overworld fit, does the Nether look like lowlands and can you walk down, do the End's pillars stand there? Did the dragon wake or anything change in your own End? Dive into the sinkhole in the north-west: does one come up in the sewer, does the water stay where it is?
- [ ] T3.100 **2.82.0 the dioramas.** Museum, east wing, both floors: do the figures stand still, in the right place, facing right, none in a wall or in the air? Does the button still give a tame living one?
- [ ] T3.101 **2.82.0 the safari.** All six new rooms: are the animals there and on the ground, is any too large for its room, is the sea watertight and its tunnel dry, light enough?
- [ ] T3.102 **2.82.0 anthills.** World & Cheats > Zoo & Worlds > Anthills > Raise an anthill here, once on grass, once in a desert, once in a spruce wood. Right shape each time? Below: can you find the garden, the store, the queen? Does the tree at the trail's end lose leaves?
- [ ] T3.103 **2.83.0 stand still.** Go to a new part of Mars, or to the zoo while its island is still growing, and stand still: does the question come, and only once? After yes: does the number at the bottom run down clearly faster, does it stop as soon as you move, does the game ever freeze for longer than about a quarter of a second, or close? Does the phone get hot? Do animals appear in finished wings while the island is still growing, and only close to you?
- [ ] T3.104 **2.84.0 dioramas.** The zoo rebuilds on the first visit. Walk all four wings, both floors, and the basement: does every glass front show a frozen scene, does any figure stick through a wall, float oddly or lie in the dark? Are the sea scenes full of water with no leak (upstairs: Trilobite, Pelican, Frigatebird, Seagull)? Astronauts: is there a body in the suit? Do the figures vanish when you walk away, and does the button give a living animal?
- [ ] T3.105 **2.84.0 outside.** One race and one fight watched from the ring of stands: do you see both well, does a fighter get stuck on the rail or climb out? Jump the ruins, climb a crag on an animal, walk through the residence and up its stairs.
- [ ] T3.106 **2.84.0 Mars and Outback.** East avenue out of the island and about 320 blocks on: does an alien town stand there, with settlers that come and go with you? Outback: ants and termites at home, no fights with the others?
- [ ] T3.107 **2.86.0 Boogie Bomb.** Cheats > Give Mod Items > Pack & Weapons > Boogie Bomb. Throw it at a zombie, a cow and one of ours together. Do they really dance, or stand, or bend into a knot? Does the zombie keep its arms stretched out while it dances (then the clip adds up instead of replacing)? Is there a jerk between the first and the second round? Do they stop attacking? Do you see glitter, coloured lights on the ground and notes? Is the music loud enough, and does it end with them? Does the game stutter with many?
- [ ] T3.108 **2.86.1 compass and wheel, phone.** Slot 8 empty: does the compass beside the minimap open the Map page, and does your hand stay where it was? With a block in slot 8 it should open the wheel. In the wheel: is the title on top whole, are the four keys in the middle easy to read and hit, do they light up when on, does no picture lie over a word? Map Options: does the picture of Corner move with the corner?
- [ ] T3.109 **2.87.0 guns and sword in the hand.** Hold each gun, first and third person: does it sit in the hand as before, does it kick and flash at each shot, does the beam leave the barrel? The rifle: hold it down until it says Too hot; does it feel good, too strong, too loud? Use it on a cat. Hold the chainsword: is the blade up and in the fist, or somewhere odd? Throw it: do you hold only a chain? Are the new icons easy to tell apart?
- [ ] T3.110 **2.88.0 the eye in the sword.** Cheats > Give Mod Items > Chainsword with the eye. Look at all four in the hand, by day and in the dark: does the violet shine, is anything see-through? Throw each one: does the blade in the air look like the one in the hand? Hit something ten times with the splintered one: does the bar run out and does it become Humbaba's, without the sword ever vanishing? Throw that far and let it pull you: too fast?
- [ ] T3.111 **Not released yet: the redrawn Solifuge, and closer paint.** Put today's and the new one side by side with their eggs (Giant Solifuge, New Solifuge: Redrawn). Which one? Do the bristles look like bristles from three blocks? Hand on it: does it bite? And on any animal: thin lines of a wrong colour along the edges?
- [ ] T3.112 **Not released yet: the Automatic Test.** `/qol:diag` > Performance > Run the Performance Test, device on the charger with the screen on, leave it. After about 9 minutes, or later: does the board still show its fifteen rows? One photo. Did the screen go off? No row empty?
- [ ] T3.113 **Not released yet: the map on the wall of the zoo.** In the hub, left of the north wing's door: is it the right way round, sharp, readable from the middle of the hub? Tap the table (and the picture): does the list open? Choose an animal upstairs: does the star lead there, does it say when you have arrived? Does the line under the minimap fit?
