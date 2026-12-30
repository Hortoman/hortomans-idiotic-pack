# Tests only he can do

**Goal:** know what really works. One row per area instead of one per release. · **Row:** T3

## Specs

- S1: when he says he is going to test, give him **everything open, in one message**, in his words, each with what he should see. Order it so one outing covers it: first what Cheats can spawn or give, then what needs new ground. He answers works, broken or not tried.
- S2: when he answers, one line under "Confirmed so far". Tick a row only when all of it is covered; otherwise leave in the row what is missing. What he does not mention stays open.
- S3: a new release adds its checks to the row of its area; it never adds a second list.
- S4: best in a new world or unexplored land: ores, towns, Babel and anthills only appear in new ground. Everything can be spawned or given from the menu, Cheats.
- S5: testing takes him some setup, so he does it on days he chooses. Never ask for a test after each change: add it here and say the list grew.

## Confirmed so far

- 2026-12-29, he: in 2.60.0 the arena fight and the race are broken.

- Works: crafting table recipes (2026-12-20), Mars loads and you can travel there (2.9.0; its map was rebuilt later), abduction (2026-12-22), birds "look and behave great" (2026-12-26), riding the solifuge (2026-12-26).
- Works as a whole, he says (2026-12-27; he did not say which details): menu and its settings since 2.28.0, kippah, Mars and its towns, the cell after the abduction, guns and shotguns, chainsword, kangaroo and its room, the thieving seagull, Komodo and Spitter.
- Broken: scorpion sting (2026-12-26, task T1), Tower of Babel (2026-12-27, T13), anthills and ant queen (2026-12-27, T9).
- Works on Android `1600×718` (`5da6f24`, 2026-12-29): Zoo Hub-first load, enlarged dark-slate arcade menus, brass Fullmap frame, and crimson arrow direction. Same run surfaced `white_terracotta` brick facades, 2.5D vertical lurches, 4-row thin-arch walls, and slow glass-dome reads — all fixed locally in `7190881`–`57651c1`, pending re-test.
- Tried, changed because of it, not tried again: tamed aliens, paintings.

## Tasks

- [ ] T3.1 **The move to the new script system (2.28.0), first of all.** *Menu and settings work.* Has anything that used to work died? Knockback of tree lurker and shotgun, saucer sounds
- [ ] T3.2 **Riding (solifuge, scorpion).** Reins appear? Attack button attacks, use button lunges or stings, and it really moves? Turns fast without jitter? Crouch + tap waits, again follows? Several colours?
- [ ] T3.3 **Scorpion.** Grabs a pig, crushes a golem? Tamed at night with a soul lantern in hand and 3 spider eyes? Does the tail cover the view? *The sting fails: task T1*
- [x] T3.4 **Lizards** · works, 2026-12-27
- [-] T3.5 **Ants** · broken, 2026-12-27: replaced by T3.26
- [ ] T3.6 **Pelican and waiting birds.** Crouch + tap opens 27 slots? Sack fills and empties? Waiting bird comes down to the ground? Everything drops when it dies? *The seagull works.*
- [x] T3.7 **Guns** · works, 2026-12-27
- [x] T3.8 **Kangaroo** · works, 2026-12-27. Its risky details: T3.19
- [x] T3.9 **Mars, towns, cell** · works, 2026-12-27. Its details: T3.19
- [ ] T3.10 **Alien pets.** Glasses, kippah and dead bat tame gun, dome and cat? Can you see it on them? Do they follow and sit?
- [x] T3.11 **Chainsword** · works, 2026-12-27
- [-] T3.12 **Babel** · broken, 2026-12-27: test again after T13
- [ ] T3.13 **War of the Worlds.** Beam visible (rebuilt in 2.8.1), aliens ride down it, four waves, leaves at the end? *Abduction works, 2026-12-22*
- [ ] T3.14 **Lurkers.** Appear where the block was when chopping, mining, swimming, not too often? Hit throws you? Rock troll like the picture? Which Ant probe, A or B, looks like Mob Forge?
- [ ] T3.15 **Religion.** Banners? Numbers? Shears on adult pillager, villager, piglin; splash potion near them? *The kippah works.*
- [ ] T3.16 **Paintings and necklace.** Painting flat on the wall, random picture, no health bar, drops when the wall goes? Necklace (a real totem) saves you?
- [ ] T3.17 **Events.** Countdown and warning flashes, Baal's heartbeat and sacrifice, believer saved? Chocolate rain: fog, song outside and silence under cover, fog gone afterwards?
- [x] T3.18 **Menus** · works, 2026-12-27
- [ ] T3.19 **Details nobody has confirmed, only if he passes by.** Kangaroo, with nothing precious inside: does a bed explode, and does everything drop when it dies? Mars: walking over the wrap line, the Tomb, ores, beacon both ways? Running out of nuggets, postal cat?

- [ ] T3.21 **2.41.0 Mars ground**, on land not visited before: do you reach bedrock; do the layers run level across cliffs; are ores rarer at the top; does a better pickaxe mine them faster; does the land load fast enough?
- [ ] T3.22 **2.42.0 Mars caves**, on new land: do you meet caves often enough; are there openings in Marineris and cliffs; any floating sand or broken towns; does it load fast enough?
- [ ] T3.23 **2.44.0 red forests**, on new land about 800 east-north-east of the landing: are they there; do trees look right across chunk edges; does it load fast enough?
- [-] T3.24 **2.45.0 Mars animals**: removed in 2.47.0, he called them a failure (2026-12-28)
- [ ] T3.23 **2.43.0 magma tubes**, on new land (one about 390 blocks south of the landing, floor y 83): is it there; does the water stay; do the plants and lights look right; does it load fast enough?
- [ ] T3.20 **2.29.0.** Does the scorpion sting land? Whip spider and whip scorpion: tame, ride, grab; does the spider climb with you; do you see the spray? Trilobites in the sea and on beaches? Astronauts on Mars: do the suits move with the body?

- [ ] T3.21 **2.30.0.** The five new beasts by spawn egg: do they look right, the right size, and move? Do the sea ones swim instead of sinking? Do the Hatzegopteryx's wings stay hidden on the ground? Do the two small ones fly and fold their wings when they land?

- [ ] T3.22 **2.31.0.** Mantis: does she freeze, lunge, spare you with the head on (does the head look right on you), tame with meat? Riding: held jump, second jump in the air with wings, scythes, lunge? Mosasaur and elasmosaur: ride, steer, dash, leap? Hatzegopteryx: fly, land, get off, pouch? Clawed mobs: walking forwards, single claws, giants warn, chupacabra drinks?

- [ ] T3.23 **2.32.0.** Shrew: size right, does it move? Jaekelopterus: ride, dash, leap, does the seat fit? Mixopterus: swims, poisons when hit back? Hatzegopteryx: does crouch + tap with a chest open the pouch, and do you see all 54 slots?

- [ ] T3.24 **2.33.0.** Anomalocaris: fins wave, tame with fish, steer by looking, boost visibly faster, does the seat fit?

- [ ] T3.25 **2.34.0.** Small gliders near trees or cliffs: do they glide smoothly, cling flat to the wall (belly in, head up), climb, and take off when you walk up?

- [ ] T3.26 **2.35.0 ants** (new land). Leafcutter craters (2.36.0) with an open stair in the middle dome? Can you walk down, is there a queen and does she stroll? Does a raid come (Cheats > Trigger My ANTagonist)? Cheats > Raise an anthill here for a quick look.

- [ ] T3.27 **2.37.0.** New animals: are there young ones, do they look right small (no floating, no sinking)? Do two fed adults breed? Does a young one grow? Tame a young mount: it must not carry you until grown.

- [ ] T3.28 **2.38.0.** Rope swing: throw up into a ceiling or cliff, jump or fall below it. Smooth or jumpy? Do walk keys push the right way? Does crouch throw you onward, and does the fall hurt too much?

- [ ] T3.29 **2.39.0 Babel.** Find a tower in new land: does the dig start as you come near, and say how many layers are left? Walk away mid-dig and come back. Cheats > Babel > Dig the nearest tower again on the broken one.
- [ ] T3.30 **2.40.0 the zoo.** Cheats > Zoo: does it build and take you in? Every box filled, any animal outside its box, any tank leaking? Chests full? Leave brings you back? (Peaceful difficulty leaves monster boxes empty.)
- [ ] T3.31 **2.47.0 ants.** In a nest: does a soldier bring a mob down, do the ants kill it, does the queen eat the meat? Are your pets left alone?
- [ ] T3.32 **2.48.0 rideable soldier.** Pheromone, then sugar three times: tamed? Sitting right on it? Does it walk, jump, bite, lunge, wait, follow?
- [ ] T3.33 **2.49.0 whistle.** Name a mount, ride it, walk a little and blow; then from very far (a few hundred blocks): does it come? Crouch + blow: list? Water mount into water?
- [ ] T3.35 **2.54.0 Zoo lands.** Open the zoo, then walk off the island in each diagonal direction. Does the ground appear? Which of the four works? Does it meet the island in height? Any message or long wait?
- [ ] T3.34 **2.50.0 Tome.** Book + feather. Do pages appear as you look at animals? Pictures shown? Investigate a tameable one: crouch with the tome, does the boss bar show and fill? Does a hit stop it? Is the unseen bar creature ever visible or in the way?
- [ ] T3.36 **2.56.0–2.64.0 Swappable minimap (`2.5D Relief` / `Rei 2D Satellite`), Terraria Scanner, Idiot Meter, arcade menus, Overworld spawns & Pack Diagnostics.** On Android (`1600×718`): check calibrated `[76/94/110]` `TR` clearance (Hunger, Night Vision, touch Jump), `Round`/`Hex`/`Square` + 4 borders (`White`/`Brass`/`Cyan`/`Borderless`), 16-frame animated pocket compass, crisp crimson+white arrow & red `N`, rim-clamped player/threat beacons, `1x..4x` zoom slider, and 1-tap `Engine: 2.5D / Rei 2D` swap (0-read in Surface mode; pale 1-row Zoo arches with no southern border zebra in `2.5D`, 1:1 unobstructed layout in `Rei 2D`). Check FPS and GC pressure flying over the Zoo glass dome, smooth cold fill, Terraria Scanner + Spelunker ores + Metal Detector + crouch side slice, Idiot Meter (`█` solid bar), 6-card Root & 6×2 Minimap arcade menus, Overworld spawning (`birch`/`roofed`, max 6 wild nearby), and Pack Diagnostics JSON (`hud.engine`, `zoom`, `cache`, spawns, zoo, warnings).
- [ ] T3.45 **2.66.0 The new Baryonyx, zoo, east wing.** Concept and fossil beside today's: right size (7 and 9 blocks) and not through the glass? One pair of eyes and one mouth at a time, never several on top of each other? Walking, do the feet stay where they land, with no leg turning on itself? Hand: all the moves; crouch and hand: three coats. Smooth on a phone?
- [ ] T3.44 **2.66.0 Simpler menus, Android first.** Four tabs and four buttons below, all on one screen? Pack Menu: use opens the wheel, crouch and use the whole menu? Small button only with the Pack Menu in the ninth slot? Full map off where it was turned on, and when hurt? Building bridges crouched no longer opens anything? A new player gets the Pack Menu in the ninth slot?
- [ ] T3.43 **2.64.0 New menus and wheels, first thing to try.** On Android: does the menu open, tabs above and four buttons below, nothing cut or empty? Spawn Mobs: pictures, four in a row, and a tap brings the right animal? Pack Menu in the ninth slot: does the wheel open once and the old slot come back? Look at a mob: the plate at the top, and never the word "qoljade"? Tamed mount: with an empty hand do you still get on? Race, arena, radio and Tome pages open as before?
- [ ] T3.42 **2.64.0 Smaller sheets and the sorted zoo.** Zoo: do the old animals look exactly as before (mosasaur, Deinocheirus, mantis, Komodo, seagull)? Any with wrong, stretched or see-through skin? Is it smoother than before with many near? East wing the large, north and south the medium, west the small, each animal with its ages. Mantis head worn: right skin?
- [ ] T3.37 **2.58.0 race track.** Zoo, south-east corner: the race post by the chequered line. Pick four (one a swimmer), start: countdown, do they run the lap, do their legs or fins move, do they wait at the line? Cross the line yourself and go round: a time?
- [ ] T3.41 **2.62.0.** Arena: two gun aliens shoot each other and health drops? A melee pair, a peaceful animal, a swimmer, a lone fighter against you.
- [ ] T3.40 **2.61.0.** Zoo: a box for every size? Feed two grown trilobites kelp or seagrass: hearts, then a baby?
- [ ] T3.39 **2.60.0.** Race and arena posts: pictured list, picking the same animal twice, one fighter fights you, stopwatch and bell look right. Radio block and portable radio craft and open.
- [ ] T3.38 **2.59.0 arena.** Zoo, inside the race track: the arena post. Pick two per side (try a shy or water animal), start: do they close in and hit, do they fall, is a winner announced, does rematch work, do they leave you alone?
- [ ] T3.60 **2.67.0 museum.** Do the four wings build fully? Exhibits closed, water tanks holding? Signs readable, does the button give a tame one and replace the last? Stairs to the basement? Any water or lava still falling off?

## Log

- L1 [2026-12-26] Built from the 33 lists in the old `docs/PENDING.md` ([original](../../references/raw/2026-12-26/docs/PENDING.md), with the detail per version). What is already known is in each area's note.
- L2 [2026-12-27] His answers to the test grid of the questionnaire. He marked whole areas, so the areas are closed and their unasked details went to T3.19. The necklace (T3.16) is the one he left as not tried.
- [ ] T3.70 **2.69.0 museum.** Does it build fully? Both staircases walkable up and down? Do the arches and stairs face the right way, or are some turned? Do animals appear as you come near and leave behind you? Anything leaking upstairs? Lag? Does the Tome map still behave inside?
