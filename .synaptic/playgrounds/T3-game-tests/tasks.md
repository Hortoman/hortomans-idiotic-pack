# Tests only he can do

**Goal:** know what really works. One row per area instead of one per release. · **Row:** T3

## Specs

- S1: when he says "I am going to test", give him the **first three** open rows in his words, not the whole list. The rest only if he asks for all.
- S2: when he answers, one line under "Confirmed so far". Tick a row only when all of it is covered; otherwise leave in the row what is missing. What he does not mention stays open.
- S3: a new release adds its checks to the row of its area; it never adds a second list.
- S4: best in a new world or unexplored land: ores, towns, Babel and anthills only appear in new ground. Everything can be spawned or given from the menu, Cheats.

## Confirmed so far

- Works: crafting table recipes (2026-12-20), Mars loads and you can travel there (2.9.0; its map was rebuilt later), abduction (2026-12-22), birds "look and behave great" (2026-12-26), riding the solifuge (2026-12-26).
- Broken: scorpion sting (2026-12-26, task T1).
- Tried, changed because of it, not tried again: chainsword, tamed aliens, towns, Babel, lasers, paintings.

## Tasks

- [ ] T3.1 **The move to the new script system (2.28.0), first of all.** Does the menu open, do its switches and sliders save? Has anything that used to work died? Knockback of tree lurker and shotgun, saucer sounds
- [ ] T3.2 **Riding (solifuge, scorpion).** Reins appear? Attack button attacks, use button lunges or stings, and it really moves? Turns fast without jitter? Crouch + tap waits, again follows? Several colours?
- [ ] T3.3 **Scorpion.** Grabs a pig, crushes a golem? Tamed at night with a soul lantern in hand and 3 spider eyes? Does the tail cover the view? *The sting fails: task T1*
- [ ] T3.4 **Lizards.** Spitter: frill only when it spits, green spit visible, poison and blindness? Komodo: chases, legs right, poison bite?
- [ ] T3.5 **Ants.** Worker and soldier red, walking, biting? Queen on six legs, eats, hits back, lays eggs that hatch? Bane of Arthropods hurts more? Nearest anthill (Cheats > Trigger events): natural mound, starts the event at about 14 blocks, pheromone opens the nest?
- [ ] T3.6 **Birds, the part not confirmed.** Crouch + tap opens 27 slots? Sack fills and empties? Waiting bird comes down to the ground? Everything drops when it dies? Seagull takes the food in its bill and eats it after about 3 seconds?
- [ ] T3.7 **Guns (survival, for the ammunition).** Beam leaves the barrel, straight, in every direction? Holding the button keeps firing and every shot hurts? Shotgun near and far? Postal cat? Running out of nuggets?
- [ ] T3.8 **Kangaroo, with nothing precious inside.** Carrot, tap sits, crouch + tap enters the red room, opening leads back beside it? Chest, bed and furnace inside, then it dies outside: everything drops? Does the bed work or explode?
- [ ] T3.9 **Mars.** How long is "Preparing the ground"? The Tomb: cells, hall, Pharaoh's room, mines complete? Abduction wakes you in a cell and the gravel lets you out? Walking over the wrap line? Ores, towns, doors that fold down, aliens that leave you alone and go to bed? Beacon both ways?
- [ ] T3.10 **Alien pets.** Glasses, kippah and dead bat tame gun, dome and cat? Can you see it on them? Do they follow and sit?
- [ ] T3.11 **Chainsword.** Looks right in the hand? Flies with a chain? Stuck: carries you there smoothly? In the air: comes back? Recipe with the hilt?
- [ ] T3.12 **Babel.** Build Babel here (creative, flat plains): appears, then the ground sinks layer by layer? Freeze? Houses around, ladder and roof entry? Rooms with mobs and chests, too many or too few? Stairs climbable? Columns of water? Does one appear on its own?
- [ ] T3.13 **War of the Worlds.** Beam visible (rebuilt in 2.8.1), aliens ride down it, four waves, leaves at the end? *Abduction works, 2026-12-22*
- [ ] T3.14 **Lurkers.** Appear where the block was when chopping, mining, swimming, not too often? Hit throws you? Rock troll like the picture? Which Ant probe, A or B, looks like Mob Forge?
- [ ] T3.15 **Religion.** Kippa: icon, worn on the head, dyes, does not cover the screen? Banners? Numbers? Shears on adult pillager, villager, piglin; splash potion near them?
- [ ] T3.16 **Paintings and necklace.** Painting flat on the wall, random picture, no health bar, drops when the wall goes? Necklace (a real totem) saves you?
- [ ] T3.17 **Events.** Countdown and warning flashes, Baal's heartbeat and sacrifice, believer saved? Chocolate rain: fog, song outside and silence under cover, fog gone afterwards?
- [ ] T3.18 **Menus.** Options and Cheats on top; switch an event off, save, reopen: still off? Long lists scroll?

## Log

- L1 [2026-12-26] Built from the 33 lists in the old `docs/PENDING.md` ([original](../../references/raw/2026-12-26/docs/PENDING.md), with the detail per version). What is already known is in each area's note.
