# Features (what each thing actually does, with the real numbers)

<!-- Where a change goes: a mob under 1, an item or recipe under 2, a place or dimension under 3, an event under 4, religion under 5, menu, HUD or quality of life under 6. Change the thing's own entry; never add a "what's new" section at the top (that is CHANGELOG.md). -->

Read from the code, up to version 2.115.101. "Untested" means only mock tests have run: I cannot play the game, so nothing here is a claim about how it looks or feels unless you told me. **No picture here is a game screenshot:** animals, items and menus are drawn from the files of the pack, places from their real blocks. 20 ticks = 1 second. 2 damage = 1 heart.

**Contents:** [1. Mobs](#1-mobs) · [2. Items and crafting](#2-items-and-crafting) · [3. Dimensions and places](#3-dimensions-and-places) · [4. Events](#4-events) · [5. Religion](#5-religion-beta-on-by-default-since-2200) · [6. Menu, HUD and quality of life](#6-menu-hud-and-quality-of-life)

---

## 1. Mobs
The bosses are with their places: [Humbaba](#humbaba-2900-rebuilt-in-2980-untested) and the [Pale Hydra](#the-pale-hydra-2920-untested). [Ares](#ares-and-the-black-phoenix-21100-untested) in his factory on Mars. [Nyarlathotep](#nyarlathotep-21030-beta-untested) has no place yet.

Wild animals are **on by default** in the Overworld: change how many, or switch a family off, under **World & Cheats > Ecosystem & Spawns `[World]`**. Every one of them can be called with **World & Cheats > Spawn Mobs** or its egg. Every picture here is drawn from the bodies and coats that are in the pack now.

### The megafauna and the kings

#### The seven megafauna (2.71.0, untested in game)
![the seven megafauna, each in its five coats](images/f_megafauna.webp)

Diprotodon, Megatherium, Thylacoleo, Whollydooleya, Palorchestes, giant pangolin and giant echidna, five coats each, the last one opal. They live wild in the Overworld and in the zoo's Outback. **For now they are harmless:** 40 health, they walk, look about and rest, but do not fight, breed or let themselves be tamed. Wild ones all wear the first coat for now. Tap one for its next move, crouch and tap for its next coat.

#### The kings: Therizinosaurus and Baryonyx (2.81.1, look and walk work in the owner's test, 2026-12-30)
![The Therizinosaurus in its two coats, and three other looks; Baryonyx in three coats, and the one after the fossils](images/f_kings.webp)

The Therizinosaurus stands 4.5 blocks tall, the Baryonyx 3.7. The first comes in two coats, with three sets of claws, two tails and three bills mixed by chance; the second in three coats. Three more looks of the first (cassowary, condor, crane) are only in Spawn Mobs. The Baryonyx after the fossils keeps its real size. **The wild Therizinosaurus defends itself:** 90 health, and it starts nothing. Within 14 blocks it stands and warns for 3 seconds; step back and it turns its face away. Stay, or hit it, and it comes. **The first contact is a shove:** 1 heart at most, and you fly about 7 blocks; near a drop, lava or fire only a nudge. Then the heavy blow, 1.75 seconds from its first sign to the claws: 3 hearts on Easy, 5 on Normal, 7 on Hard, never a kill from full health. After it you have 2 seconds to get away; whoever comes straight back sometimes gets a slap of half a heart. On flat ground it runs 6.2 blocks a second, a little faster than your sprint; uphill 2 at most, so climb. It gives up when you are 28 blocks away, or after 20 seconds without reaching you. It has five calls: calm, warning, offended, tender and hurt. While it warns or fights, a tap does not change its move. Hearts, paces and shove measured on the official server, not seen in the game. The Baryonyx and the three guests are harmless for now, like the megafauna. The first, fighting versions of both are under [Clawed mobs](#clawed-mobs-2310-works-in-the-owners-test-2026-12-30).

#### Beetles and termites (2.55.0, untested in game)
![dung beetle, rhinoceros beetles, a grub, and the five kinds of termite](images/f_insects.webp)

The two beetles roam the Overworld. The termites live at their mound in the zoo's Outback and in Spawn Mobs. Only to look at.

### Mounts (tame and ride)

Mount a tamed one and reins appear in your hand. **Attack button:** jaws or pincers. **Use button (with the reins):** the special attack. Crouch and tap: wait or follow. The [mount whistle](#mount-whistle-2490-untested) calls them.

#### Giant solifuge (2.27.0, riding works in the owner's test, 2026-12-30)
![the giant solifuge in its three coats](images/f_solifuge.webp)

40 health, as fast as the best horse. Three coats at random. **Tame:** throw raw meat beside it and stand still, three times. Each time a jaw closes, every half second, 3 damage; the lunge 10, three seconds between lunges. Wild ones lunge at you from 4 to 9 blocks; a tame one bites monsters in front of you and whatever you hit. Weak to Bane of Arthropods. **New body (untested):** bristles, eyes and heavier jaws in the same three coats; a saved one keeps its owner and name and wears it too.

#### Giant scorpion (2.28.0, riding works in the owner's test, 2026-12-30)
![the giant scorpion in its three coats](images/f_scorpion.webp)

80 health, slow, heavily armoured, cannot be knocked back. Grabs what has 40 health or less and squeezes it for 3 seconds; bigger things take 6. **Tame:** at night, hold a soul lantern and throw spider eyes, three times. **Sting** (mended in 2.29.0, untested): the tail draws back and stabs in front half a second after the press; 3 damage and 6 s of poison.

#### Whip spider (2.29.0, works in the owner's test, 2026-12-30)
![the whip spider in its three coats](images/f_amblypygid.webp)

36 health, bite 4. Climbs walls, also with you on it: push forward into the wall. No fall damage. Grabs smaller prey. **Tame:** three glow berries thrown beside it while you stand still.

#### Whip scorpion (2.29.0, works in the owner's test, 2026-12-30)
![the whip scorpion in its three coats](images/f_uropygid.webp)

60 health, bite 9, armoured. Grabs like the scorpion and hits harder. Second attack: three jets of poison, 2 damage and 8 s of poison, 4 s between sprays. **Tame:** three fermented spider eyes, standing still.

#### Giant mantis (2.31.0, lunge, taming and riding work in the owner's test, 2026-12-30)
![female and male mantis in three coats](images/f_mantis.webp)

Jungle, savanna and flower forest, in daylight. It wanders until it sees you (32 blocks), stands frozen and stares, then lunges when you are within 9. Weak to Bane of Arthropods.

| mob | health | damage | |
|---|---|---|---|
| Female | 64 | 12 | rideable |
| Male | 32 | 6 | smaller, faster, never tame |

Both drop a **mantis head**, worn like a pumpkin: the female then leaves you alone, and three pieces of raw meat thrown beside her tame her. **Riding:** hold jump for a horse-high jump, press jump again in the air for a second one with beating wings; attack button: scythes (14); use button with the reins: long lunge (14).

#### Gigatitan, the mantis that glides (untested)
![Gigatitan with folded wings in bark, and gliding in lichen with blue hind wings](images/f_gigatitan.webp)

From its egg only, beside the mantis, which stays as it is. A cousin of the crickets from the Triassic, as large as a horse: a long dead leaf until it opens its wings, almost 9 blocks from tip to tip. Two coats: bark, and lichen, whose blue shows only with open wings. 56 health, bite 12; young, teenage, adult. Wild and hungry it behaves like the mantis, and it is tamed the same way (mantis head, three raw meat).

**Riding:** jump from high ground, then jump again in the air: the wings open and it glides. Look to steer; level it moves 10 blocks a second and loses 1.5, looking down it is faster and drops sooner. It never climbs. Getting off in the air is safe. Attack button: forelegs (12). Use button with the reins: it scrapes its wings, and spiders and small animals within 16 blocks keep still for 5 seconds (12 seconds between calls).

#### The Black Phoenix (2.110.0, untested)
![on its egg, bowing to whoever saved it, the threat for everybody else, gliding, a beat of the wings, the egg](images/f_phoenix.webp)

What comes out of [Ares](#ares-and-the-black-phoenix-21100-untested), if you let it live. As big as he is, 260 health.

* **The nest:** the highest point of the rim of **Pavonis Mons**, built after the bird is free. It knows who saved it: it backs away from the egg, bows, and lets you take it; the next one is laid after 8 Minecraft days. Everybody else is screamed at and blown back, without damage.
* **The egg** has to lie warm: fire, lava, magma or a campfire within two blocks, for one Minecraft day, or half a day with two kinds of heat.
* **Rearing:** one meal of meat lasts a day. Fed like that it is grown in about three days; stuffed every two minutes, in about 26 real minutes. Chick (40 health), fledgling (120), grown (260). It fights for you from the first day. Crouch and tap: wait or follow.
* **Riding:** look to steer, like an elytra. **Jump = a beat of the wings;** each beat is two blows, together the push of one rocket. Hold it to keep beating.
* **Use button (reins):** tap to bite, 28 damage. Hold to grab the first thing the beak meets, 1 damage, nothing above 260 health. It stays in the beak until you let go with another long press; tapping chews it, 12 damage each, and after the second time it slips away. Players can be grabbed too; **crouch to get free.**
* *Cheats > Mars & Lasers:* Nest of the phoenix, Phoenix Egg, Hurry my phoenix, Black Phoenix. Since 2.112.0 also a **spawn egg**: grown, and it belongs to whoever stands nearest.

#### Mosasaur, elasmosaur, Jaekelopterus, Hatzegopteryx (2.31.0; the Hatzegopteryx works in the owner's test, 2026-12-30, the others untested)
![Mosasaur, elasmosaur, Hatzegopteryx, and Jaekelopterus in three coats](images/f_sea_mounts.webp)

Throw three pieces of food beside one: raw fish for the swimmers, raw meat for the Hatzegopteryx.

- **Mosasaur** (bite 12) and **elasmosaur** (bite 7): look to steer, jump to dash, use button with the reins to leap out of the water.
- **Jaekelopterus** (claws 12): as the mosasaur.
- **Hatzegopteryx** (beak 8): look to steer, jump to rise; 54 slots in its throat pouch (get off, crouch and tap holding a chest).

#### Anomalocaris (2.33.0, untested in game)
![the Anomalocaris from the front and from behind](images/f_anomalocaris.webp)

Ocean, rare. 70 health, damage 10. Three raw fish tame it. Look to steer; attack button: claws (10); use button with the reins: a 1.5 second boost, only in water.

### Pets and helpers

#### Pelican and frigatebird (2.23.0, sack and waiting work in the owner's test, 2026-12-30)
![the pelican and the frigatebird](images/f_flying_chests.webp)

Flying chests, 20 health. Tame with cod, salmon or tropical fish (50 % per fish). Tamed, it follows you; **tap** = wait or follow; **crouch and tap** = open its 27 slots. The sack is slack when empty and bulges when anything is inside. If it dies, the contents drop.

#### Kangaroo (2.20.0, works in the owner's test, 2026-12-27)
![the kangaroo from three sides](images/f_kangaroo.webp)

30 health. Tame with a carrot (50 % per carrot), tap to sit, it follows you. **Crouch and tap** to climb into its pouch: a 3x3x3 room with unbreakable walls, one per kangaroo, shared by every player who enters. Tap the opening to leave. If it dies, everything inside drops where it died and the room is gone.

#### Alien pets (2.14.0, taming works in the owner's test, 2026-12-30)
![tamed: glasses, Kippa and blood](images/f_alien_pets.webp)

Tame a gun alien with **glasses**, a dome alien with a **Kippa**, a cat alien with a **Dead Bat**, and it wears it from then on. They follow you; tap one to make it wait. A pet gun alien shoots monsters, straighter, and never jams. **Give him a gun** (2.114.0, untested): hold any gun of the pack and tap him; he carries it, and you see it in his hand. He shoots it with its own damage and pace, without ammunition and without its special attack. Another gun in exchange gives the first one back; crouch and tap with an empty hand to take it; if he dies he drops it. His shots hurt the great bosses too.

![a pet gun alien with a laser rifle, a laser shotgun, a Postal shotgun and a nailgun](images/f_pet_guns.webp)

 **Glasses** (2 sticks + 2 glass) also work on you: an atheist gets the Kippa's two golden hearts, and everyone who puts them on is a nerd idiot (+10).

### Wild animals

#### Seagull (2.23.0, works in the owner's test, 2026-12-27)
![the seagull from three sides](images/f_seagull.webp)

Wild, cannot be tamed, 10 health. Hold food within 20 blocks in Survival and it swoops, takes one, deals half a heart and leaves; it tries again after 30 seconds. Put the food away in time and it gives up. The stolen food sits in its bill and is eaten after about 2.5 seconds: kill it first and you get it back. "Idiot, the seagull took your food." (+3 idiot points).

#### Komodo dragon and Spitter (2.24.0, works in the owner's test, 2026-12-27)
![Komodo dragon and Spitter](images/f_lizards.webp)

Komodo dragon: 60 health, bite 5 and 10 s of poison. Spitter: 30 health, opens its frill and spits poison that also blinds. Both attack on sight.

#### The Evil Fucking Skeleton (2.108.0, untested in game)
![four of the five kinds, one row each: with the jaw of a donkey, with a snapped femur, with his own arm, without legs](images/f_evil_skeleton.webp)

One mob, five kinds, by chance: of 64 born, 39 walk about, 13 lie there as a pile of bones, 7 are a head on legs and 5 are a pair. Tall, in the colours of old bone, half of each eye under the brow from wherever you look. **Never born wild in caves or at night: only on set places** (below). Nothing in him feels pain: he never guards, flinches or steps back. He hauls himself near, stops dead, stares, and strikes the moment a blow would land. Drops 1 to 3 bones.

| kind | health | light blow | heavy blow | how to deal with it |
|---|---|---|---|---|
| Jawbone, drags the jaw of a donkey | 36 | 5, a wide sweep | 12, from over the skull | step aside as the heavy one falls |
| Thighbone, a snapped femur as a spear | 30 | 6, a stab, far and narrow | 13, throws himself on the point | one step to the side |
| Spare Arm, hits you with his own torn-off arm | 30 | 3, very wide, throws you back | 9 | keep off the edge |
| Legless, hauls himself along with the jaw | 22 | 4, mows your ankles, slowness for 2.5 s | 10, rears up and falls on you | jump over the sweep |
| Legs, a skull on two legs | 14 | none | none | there is nothing to deal with |

* **Light** comes about half a second after the first sign and a shield stops it. **Heavy** hangs over him for up to 1.3 s until you are in reach; half of it goes through a shield, and after it he is down for over a second and a half.
* He learns: a blow that keeps missing you comes less often for a while, after a few light ones he wants the heavy one, and there is no fixed beat. Several of them fight as a group (below). Twelve seconds of walls between you and he gives up.
* **Three or more others have you** within 6 blocks: he points and laughs, and then one of three, in turns: push-ups, a hip dance with the weapon held in front of his hips (with ribs: hands on his chest), or he turns round and moons you, bobbing at the knees. Until at most one of them is left, or until you hit him. The Spare Arm does his push-ups on his only arm, points at you with it, hangs in the air for a moment, falls flat on his face and gets up ashamed.
* **You kill something (8 health or more) with one blow in front of him:** three times in ten he has had enough. he lifts the hand beside his face, slaps the whole arm down, "pfff, fuck this", the weapon goes with it, the swing takes him round and he leaves. Nothing brings him back, and once nobody is looking he is gone.
* **He throws his weapon,** once, from 4.5 to 13 blocks: mostly when you run away, draw a bow or stand where he cannot reach you. Jawbone 7, Thighbone 9, Spare Arm 5, Legless 6; step aside, or a shield stops it. Then he tears out his own ribs and stabs with them: 4 and 4 in one go, or both from above for 10 (8 with one rib). Jawbone and Thighbone take two, the other two have only one hand for it. It lies there for ten seconds.
* **The pile:** any kind but the Legs can be born as a heap of bones with the skull on top. Come within 4.5 blocks, turn your back on it within 10, or hit it, and it puts itself together in 1.4 s.
* **The pair:** a Legless on the shoulders of a Jawbone. The lower one only carries; the upper one hits for 6, every three seconds or so. Kill the lower one and the upper one goes on crawling.
* **The Legs** hurt nobody. They go off in any direction at 11 blocks a second (you sprint at 5.6), slide to a stop, stand about, sleep. Come from behind or while they sleep, within 3.5 blocks, and the eyes they do not have pop out of the skull, they drop on the floor and hold their head with both feet, then they are gone.

![nine of the scenes: the slap, the skull on backwards, the xylophone, the eye socket, the handshake, the hat, the stool, the fright, the bite](images/f_skeleton_gang.webp)

* **They have ranks** (Marrow over all others; whole ones over one arm, over no legs, over a head on legs), stand about together where they live and when they meet. **While somebody is looking at them** (within 40 blocks, in the middle of the picture, nothing in between) they play one of **eighteen little scenes** every 5 to 16 seconds; look away for three seconds and it is over, and unwatched they stand still and cost next to nothing: the ring game and the slap that knocks the skull off, ribs as a xylophone, a finger in the nose and then in somebody's eye socket (an ant larva lives there), a handshake that takes the arm off, a Legless as a stool, a head on legs as a hat or a football, a fright that makes all bones fall, knucklebones, an itch, a smoke lit at Marrow, a whisper, a skull spun on a finger, a tune on his own ribs, a bow, swapped skulls, a conga, and one who will not let go of an ankle. In the middle of a scene they notice you only from 8 blocks (otherwise 18), and then all of them do.

* **Where they are,** each place once, and never appearing near you in plain sight:

| place | who and where on it |
|---|---|
| abandoned camp of the game | 2 or 3 round the fire, a pile beside the straw bed, one by the chest, now and then a head on legs |
| abandoned village (cobwebs, no door, no light) | 3 or 4 round the bell, piles beside beds and workshops |
| monster room | 2 piles in the corners, one on his feet; deep down with lava within 10 blocks they are Marrow's |
| portal room of a stronghold | a pair and two others before the portal |
| Tower of Babel | in the rooms of every floor; above floor 27 Marrow |
| Nether fortress, bastion | 2 or 3 of Marrow's round the spawner or the gilded blackstone, and a pile |
| hell under the temple of Mars | Marrow, up to three in the corners of every 34 blocks |

* **As a group** (two or more after you): with two one may strike at a time, with three to five two, from six on three. The others run round you, to the sides and behind you, and wait; whoever has your back needs no turn. The spear stabs past the others from a step further out. Knocked back by the Spare Arm, held by the Legless or hit by a thrown weapon, the two nearest strike at once, and heavily. The highest sends the others first; if he falls the rest go wild for six seconds. One throws at a time, never through a friend. One who sees you calls the others within 11 blocks; piles get up last, when you are busy.

#### Marrow (2.108.0, untested in game)
![the burnt one with his small prisoner, the one with his own arm, the head on legs](images/f_marrow.webp)

The same five kinds, burnt to chalk, with the fire still glowing in the cracks. Everything above holds for him too, but his blows are half as hard again and set you on fire for 3 to 5 seconds, fire and lava do nothing to him, and he falls apart into embers when he dies. Health 60, 50, 50, 38 and 24.

* Instead of the jaw: **a small head on legs, held by one ankle.** It kicks and shouts in everything he does.
* Instead of the femur: **a burnt femur, hollow.** From 4 to 13 blocks, every nine seconds at most, he sets it to his mouth and blows three burning splinters: 2 each, and 4 seconds of fire.
* Where he lives: the table above. Drops bones and sometimes blaze powder.

#### Endless waves (2.108.0, untested in game)
![a wave on its way: Marrow in the middle with his arm raised, the others round him](images/f_endless_waves.webp)

At the **arena post** of the zoo, for one or more players. Nobody can win; the wave you reach is the score, and the record is kept.

* Your own things are stored in the world first and come back when it ends, when you leave, or when you return after the game was shut. If they cannot be stored safely, it does not start.
* **Equipment:** something better every other wave: wooden sword (1), stone, bow and leather (3), iron sword and shield (5), iron armour and golden apples (7), enchanted (9), laser gun (11), diamond sword (13), diamond armour (15), laser shotgun (17), netherite (19), chainsword (21), Protection IV and a totem (23), better guns (25). After that two more hearts every other wave, up to twenty.
* **Who comes:** husks, spiders and the skeletons at first; later solifuge, amblypygid, uropygid, vindicator, scorpion, rock troll, Marrow (11), mantis (16), the wild Therizinosaurus with all its tricks (21). 8 in the first wave, 2 more each wave, 48 at most; up to 12 at once for one player. Waves ending in 7 are skeletons only. Health and harm grow for ever: health x1.7 at wave 10, x3.4 at 20, x6.7 at 30.
* **Boss every fifth wave,** round and round: Ravager, Elder Marrow with his gang, Warden, Pale Hydra, Wither, Humbaba. The second time round there are two of each but the hydra and Humbaba.
* Who falls is back with the next wave while somebody else still stands. Twelve seconds of rest, healed, food and ammunition partly refilled. Now and then a kill drops *Full ammo*, *Kaboom* (everything but a boss dies), *One blow is enough* (20 seconds) or *All healed, all mended*.

#### Clawed mobs (2.31.0, works in the owner's test, 2026-12-30)
![the five clawed mobs, each in three coats](images/f_claws.webp)

Giants rear up as a warning and attack whoever is still there 3 seconds later. Hunters stalk you, then leap. The chupacabra comes out in the dark, takes farm animals, leaps with open wings and heals 4 from each bite.

| mob | health | damage | wild in |
|---|---|---|---|
| Chupacabra | 30 | 6 | plains, savanna, desert, badlands, in the dark |
| Gigantoraptor | 60 | 9 | savanna, plains |
| Deinocheirus | 100 | 12 | swamp, mangrove |
| Maip | 60 | 11 | cold biomes, taiga, savanna |
| Saurophaganax | 80 | 13 | savanna, badlands |

The first Therizinosaurus and the first Baryonyx are gone (untested): one in a saved world turns into the new one, with its name and its share of health.

#### Sea, sky and small beasts (2.30.0, untested in game)
![Mosasaur, Elasmosaur, Hatzegopteryx, Sharovipteryx and its rainbow rarity, Microraptor](images/f_small_beasts.webp)

What they do in the wild; riding and taming are under Mounts.

| Beast | Health | Bite | What it does |
|---|---|---|---|
| Mosasaur | 80 | 10 | swims the ocean, hunts squid, fish and drowned |
| Elasmosaur | 60 | 6 | swims the ocean, hunts fish |
| Hatzegopteryx | 50 | 7 | walks the savanna and plains, fights back |
| Sharovipteryx | 6 | none | flits through forests; 1 in 20 is rainbow |
| Microraptor | 10 | 2 | glides and climbs in jungles and forests, hunts sharovipteryx and silverfish |

#### Gliding (2.34.0, works in the owner's test, 2026-12-30)
![Microraptor and Sharovipteryx from below and above](images/f_gliding.webp)

Sharovipteryx and microraptor have no powered flight. From a raised spot they glide up to 14 blocks, gently downwards, onto a block or the side of a wall, and cling there for 4 to 10 seconds. With nothing lower to reach they scramble up a wall (6 blocks at most). Come within 5 blocks and they take off.

#### Shrew and sea scorpions (2.32.0, untested in game)
![the shrew, and Mixopterus in three coats](images/f_shrew.webp)

| mob | health | damage | |
|---|---|---|---|
| Shrew | 4 | 1 | smaller than a silverfish, hunts them, flees you |
| Mixopterus | 20 | 4 | wild, poisons |
| Jaekelopterus | 60 | 9 | rare; [rideable](#mosasaur-elasmosaur-jaekelopterus-hatzegopteryx-2310-the-hatzegopteryx-works-in-the-owners-test-2026-12-30-the-others-untested) |

#### Trilobite (2.29.0, untested in game)
![the trilobite from the front and from behind](images/f_trilobite.webp)

14 health, hard shell, turtle-sized. Wild only. Lives on the sea floor and on beaches.

### Monsters and others

#### Lurkers (ambushes, survival/adventure only)
![tree lurker, rock troll and devil's horse](images/f_lurkers.webp)

| Lurker | How it finds you | Chance | Cooldown | Health | Bite | Shove (sideways / up) |
|---|---|---|---|---|---|---|
| **Tree lurker** (5 blocks tall, headless) | you break a log or stem | **4%** per block | 3 min | 60 | 3 | 1.6 / 1.15 (strongest) |
| **Rock troll** (squat, thumbs up) | you break stone, ore, deepslate, granite, netherrack, basalt and similar | **2.5%** per block | 3 min | 40 | 4 | 1.4 / 0.95 |
| **Devil's horse** (= damselfly = dragonfly, flies) | you are swimming | **1.2% per second** | 4 min | 12 | 2 | 1.1 / 0.8 |

* They appear in the block you broke, with a grey whisper. Cooldown is per player and per kind, and starts only when one actually appears.
* The shove gives no slow falling, so the landing hurts. Height is not known (my guess 6-8 blocks). No loot.
* Tree capitator / vein miner probably count as one roll per tree or vein.

#### Aliens (about chicken size)
![gun alien, dome alien and cat alien](images/f_aliens.webp)

| Alien | Health | Attack | Speed |
|---|---|---|---|
| **Gun alien** | 10 | green laser (the iron gun), 1 damage, every **0.4-0.8 s**, stops to shoot within 16 blocks | 0.28 |
| **Dome alien** | 16 | melee 3 | 0.22 |
| **Cat alien** | 8 | melee 2 | 0.36 |

* They see you within 20 blocks. The gun alien drops his gun 1 death in 4, the others nothing.
* **Aim:** 4 degree spread on every shot; **20%** of shots are wild misses (16 degree spread).
* **Jam: 1% of shots** are eaten by the gun: smoke, fizz, and about 2 s later the alien **explodes** (power 1.2, no block damage, no fire).
* Lasers hit at once, up to 48 blocks, drawn as one straight beam with a light where it lands. Walls stop them.
* **Towns:** 155 of them on Mars, of four kinds (plain, cliff, polar, mountain): 6 or 7 round shells half buried in sand, a glass farm, lamps and a workshop, with paths between. One-block doors fold down for aliens. On Mars they ignore you until hit and go to bed at night. The towns are pictured under [Mars](#mars-2110-works-in-the-owners-test-2026-12-27-needs-minecraft-2650-or-newer).

#### The Idiots
![three Idiots](images/f_idiots.webp)

* One appears 4-8 blocks away **every time you gain an idiot level** (every 25 points). Lives **2 in-game days**. 4 health, 1 damage. Follows you and laughs.
* **10 or more within 64 blocks** of you: they gang up and attack. Below 10 they calm down. No more than 30 near you.

#### Ants (2.48.0, untested in game since the queen was mended)
![worker, soldier, queen and larva](images/f_ants.webp)

* **Worker** (8 health, bites 1, carries larvae), **soldier** (20 health, bites 3, rideable), **queen** (150 health, hits for 7), **larva** (4 health, drops itself). Ants attack within 24 blocks unless you ate **pheromone** (5 real minutes). Hurting a larva angers every ant within 15 blocks.
* **The queen** eats food you throw, lays eggs that hatch, calls 2 soldiers at half health, and lashes out (12) if left hungry for 10 minutes. She drops 4 pheromone and 3 eggs.
* **My ANTagonist** (2.35.0): an ant raid, a random daytime event with no anthill. 20 ants come from 20-30 blocks away (at most 10 alive, 8 minute limit). The last one drops pheromone.

#### Anthills (rebuilt in 2.82.0, untested)
![the three kinds of anthill, and the rooms below](images/anthills.png)

About 6 of every 10 areas of 320 x 320 blocks have one. Outside it depends on the land: a field of craters about 30 wide on grass, a clay tower 10 to 14 high in deserts, savannas and badlands, a needle heap 7 high in woods. A trail leads to a real tree, which the colony strips leaf by leaf (24 at most) to feed its gardens; with few ants left the leaves grow back. Below, a colony with three ways in: winding tunnels to fungus gardens, larva rooms, a store with stolen things in a chest, a rubbish room and the queen at y 0. The nest digs and fills itself once the ground around it is loaded. Nothing is dug through buildings: that mound stays empty. World & Cheats > Zoo & Worlds > Anthills: Raise an anthill here, or Nearest anthill?

**Anthills dug from now on** (untested; the ones that stand already do not change):

* **Crumbs in the floor tell you where you are going.** Green moss leads to a fungus garden, white calcite to the larvae, red terracotta to the larder, black soul soil to the rubbish. A few dots on the main way, more and more in the tunnel, the whole floor at the door.
* **One larder.** The soldiers bring their prey to the store and kill it there. Iron and whatever else is not eaten goes into its chest: yours, if you get there.
* **You can watch them feed.** A worker takes a piece of meat on its back and walks the tunnels to a cell; half a minute later the larva is an ant. With pheromone you may walk beside it; without, it drops the meat when you come within ten blocks, for it has you to deal with. The queen still gets her half.

#### Dead astronauts (2.29.0, works in the owner's test, 2026-12-30)
![a husk and a parched in broken spacesuits](images/f_astronauts.webp)

The game's husk and parched in broken spacesuits, wandering Mars: up to 4 around you, never within 64 blocks of the landing pad.

### For all of them

#### Young ones and breeding (2.37.0, untested in game)
![a scorpion and a Baryonyx, young, teenage and adult](images/f_ages.webp)

*To scale: a quarter, a half and the whole.*

| size | animals | young |
|---|---|---|
| small | shrew, sharovipteryx, microraptor | none |
| medium | trilobite, seagull, pelican, frigatebird, Mixopterus, Komodo dragon, spitter, kangaroo | young, then adult |
| large | mantis and male, solifuge, scorpion, whip spider, whip scorpion, anomalocaris, mosasaur, elasmosaur, Jaekelopterus, Hatzegopteryx, gigantoraptor, deinocheirus, maip, saurophaganax | young, teenage, adult |

| fed with | animals |
|---|---|
| raw meat | mantis, solifuge, Hatzegopteryx, gigantoraptor (also seeds), maip, saurophaganax, Komodo, microraptor (also fish) |
| raw cod or salmon | anomalocaris, mosasaur, elasmosaur, Jaekelopterus, Mixopterus, pelican, frigatebird, seagull (also bread), deinocheirus (also kelp) |
| spider eye | scorpion, spitter, sharovipteryx, shrew (also seeds) |
| other | trilobite: kelp or seagrass; whip spider: glow berries; whip scorpion: fermented spider eye; kangaroo: carrot |

* Feed two grown ones to breed them; 20 minutes a stage, food speeds it up. Tame at any age, ride only grown ones. World & Cheats > Spawn Mobs > Young / grown changes the one you look at.

#### Where they spawn (read from the spawn rules, 2.91.0)
![who lives in which biome](images/f_where.webp)

| Animal | Biomes | Light | Weight | Together |
|---|---|---|---|---|
| Anomalocaris | ocean | any | 2 | 1 |
| Baryonyx | mangrove, river and its banks (never frozen), swamp | light | 6 | 1 |
| Baryonyx, fossil | mangrove, river and its banks (never frozen), swamp | light | 4 | 1 |
| Chupacabra | badlands, desert, plains, savanna | dark | 4 | 1 |
| Deinocheirus | mangrove, swamp | light | 1 | 1 |
| Devil's horse | mangrove, river, swamp | dark | 4 | 1 |
| Diprotodon | meadow, plains, river, savanna | light | 14 | 1-3 |
| Dung beetle | badlands, desert, plains, savanna | light | 12 | 1-2 |
| Elasmosaur | ocean | any | 2 | 1-2 |
| Frigatebird | mangrove, mushroom island, warm beaches | light | 4 | 1-2 |
| Giant echidna | badlands, birch forest, forest, savanna, taiga | light | 14 | 1-2 |
| Giant mantis | jungle | light | 1 | 1 |
| Giant mantis, male | jungle | light | 2 | 1 |
| Giant pangolin | birch forest, forest, jungle, plains, savanna | light | 12 | 1-2 |
| Giant scorpion | desert; caves under desert and badlands | dark | 3 | 1 |
| Giant solifuge | desert; caves under desert, badlands and savanna | any; caves: dark | 3 | 1 |
| Gigantoraptor | plains, savanna | light | 1 | 1 |
| Hatzegopteryx | plains, savanna | light | 2 | 1-2 |
| Jaekelopterus | ocean, river, swamp | any | 2 | 1 |
| Evil Fucking Skeleton | badlands, desert, savanna, and any cave; Babel | dark | 8 | 1 |
| Kangaroo | badlands, desert, savanna | light | 8 | 1-3 |
| Komodo dragon | jungle, savanna | any | 8 | 1 |
| Maip | cold biomes, savanna, taiga | light | 1 | 1 |
| Megatherium | birch forest, dark forest, flower forest, forest, taiga | light | 12 | 1-2 |
| Microraptor | forest, jungle | light | 10 | 2-4 |
| Mixopterus | ocean, river, swamp | any | 5 | 1-3 |
| Mosasaur | ocean | any | 1 | 1 |
| Palorchestes | birch forest, forest, meadow, plains, swamp, windswept hills | light | 12 | 1-2 |
| Pelican | beach, river, swamp | light | 8 | 1-3 |
| Rhinoceros beetle, female | birch forest, dark forest, forest, jungle | light | 10 | 1 |
| Rhinoceros beetle, male | birch forest, dark forest, forest, jungle | light | 10 | 1 |
| Rock troll | mountain, windswept hills | dark | 6 | 1 |
| Saurophaganax | badlands, savanna | light | 1 | 1 |
| Seagull | beach, stony shore | light | 10 | 2-4 |
| Sharovipteryx | forest | light | 10 | 1-3 |
| Shrew | forest, plains, swamp, taiga | light | 10 | 1-2 |
| Spitter | badlands, jungle, mangrove, swamp | any | 8 | 1-2 |
| Therizinosaurus | birch forest, dark forest, forest, taiga | light | 2 | 1 |
| Thylacoleo | birch forest, forest, jungle, savanna, taiga | light | 10 | 1 |
| Tree lurker | forest, jungle, taiga | dark | 4 | 1 |
| Trilobite | beach | any | 4 | 1-2 |
| Trilobite | ocean | any | 6 | 1-3 |
| Whip scorpion | only caves: under badlands, savanna and swamp, dripstone caves | dark | 3 | 1 |
| Whip spider | only caves: under jungle and swamp, lush and dripstone caves | dark | 3 | 1 |
| Whollydooleya | mountain, savanna, taiga, windswept hills | light | 12 | 1-2 |

**The big arachnids and the mantises keep to narrow places** (untested): their biome, caves, an egg, the events, and the game's own monster rooms. The first time you come near such a room, one or two whip spiders, whip scorpions or, in dry land, solifuges and scorpions wait inside; once per room, and never put there while you look. They count for the spawn switches and the animal budget.

*Weight: how often it is chosen against the others of its biome; a cow has 8.* Young ones turn up among the wild. The lurkers still ambush lumberjacks, miners and swimmers as well. Aliens stay on Mars, ants come from their hills and their event, Idiots from the idiot meter.

#### The living land (2.78.0, off by default, untested)
![its place in the menu: Ecosystem and Spawns](images/f_living_land.webp)

World & Cheats, Ecosystem & Spawns. Each region of land keeps how much prey, plants and ants it has. When you come back after days, you may find what happened: bones, a beaten path, bare earth. No animal is made for it: only the trace is real. With it on, animals turn up a little more often where there is what they live on.

## 2. Items and crafting

Crafting table recipes.

### Tome (2.50.0, works in the owner's test, 2026-12-30)
![the Tome, and nine of its portraits](images/f_tome.webp)

Book + feather, or `/qol:tome`. Opens the Creaturepedia hub with portrait King fichas (switching between the new Therizinosaurus and Baryonyx looks) and the 35-animal Field Guide, blank until seen (within 24 blocks, in front of you). **Inside the zoo every page is open** (untested in game): that is the museum's copy, and your own book stays as it was. A page whose animal has a room shows **Go to Its Room**, in the zoo and anywhere in creative. Animals that cannot be tamed are complete at once. For the 14 tameable ones press **Investigate**, then crouch with the tome in hand near one: about 10 s within 3 blocks, 20 s at 10, 60 s at 20. A hit from it stops progress for 3 s; leaving drains it over 20 s.

### Mount whistle (2.49.0, untested)
![copper and gold whistle, and the reins](images/f_whistle.webp)

Bone + copper nugget, or bone + gold nugget. Name-tag a tamed mount and ride it once: it is then yours. Blow: the last ridden comes. Crouch + blow: pick from the list. Water mounts need water near you; other dimensions do not hear it. A far mount takes a few seconds.

### Everybody poops (2.100.0, untested)
![small poop, medium turd and giant shit, three shapes of each](images/turds.png)

| | From whom | Broken, it gives | Craft |
|---|---|---|---|
| **Small Poop** | chicken, cat, rabbit, small birds | **1** poop | 1 poop |
| **Medium Turd** | pig, cow, sheep, zombie, horse; you, from 60 to 84 | **3** | 3 poop |
| **Giant Shit** | iron golem, camel, ravager, the great beasts; you, from 85 on | **10** | 3 medium turds and 1 poop (` P ` / `MMM`) |

**Mobs.** Each one goes about every 5 minutes while you are within 32 blocks, twelve turds around you at most. What flies drops it to the ground. Under water there are only the pieces. After a Minecraft day they rot away. Bosses with a hall of their own hold it in, and the zoo stays clean.

**You.** The poop meter stands under the idiot meter and fills in a Minecraft day; food adds 3 and its hunger points (a steak 11), rotten flesh 25, pufferfish 40. **From 60:** crouch and stand still for three quarters of a second. **At 100** you poop yourself wherever you are: giant, loud, 10 idiot points. It also runs in Creative. What you leave or place never rots. World & Cheats > Give Mod Items has turds and **Fill my poop meter**. Settings > Controls & HUD switches your meter and the mobs off.

### The poop worm (2.102.0, untested)
![the worm crawls, draws back, drinks and goes under](images/f_worm.webp)

One turd in fifty is alive: half a second after it lands it is gone and **the turd**, a worm of Nyarlathotep made of dung with corn for teeth, comes out of the ground in its place. **A medium turd: one. A giant shit: two.** Small poops never. Yours count too. What you place by hand does not.

| | |
|---|---|
| **Health** | 12 |
| **Hunts** | the nearest animal, monster or player within 14 blocks; not tamed ones, not massive ones, not you in Creative |
| **Attack** | draws back and trembles for a good second, then springs 3.3 blocks. Step aside at the end of the tremble and it misses |
| **Bite** | hangs on for three seconds, 2 damage four times. The first bite leaves a layer of [stink](#the-stink-21010-untested) and blinds a player for 1.5 s |
| **Fed** | swells with every bite and glows red when full, crawls a little, and goes underground for good |
| **Hungry** | after three misses or 45 seconds it goes underground too |
| **Dead** | 2 to 4 poop |
| **At most** | 6 at a time |

World & Cheats > Give Mod Items has **Call a Poop Worm**.

### The stink (2.101.0, untested)
![the five places on the skin of fifteen mobs where poop, water and lava stick](images/skin_spots.png)

The pack's own effect of poop. The game lets no add-on make a real one, so it has no icon in the list of effects. It works on every mob, the undead too.

| Layers | Slowness | Damage each 1.5 s |
|---|---|---|
| 1 / 2 | I / II | 1 |
| 3 / 4 | III | 2 |
| 5 | stops and throws up for 2 s, 4 damage, then it starts at none | |

One layer: thrown poop, or half a second of the hose. Two: Flush, Humbaba's fling, pooping yourself, the rim of a poop bomb. Three: its middle. Five seconds after the last hit it wears off, a layer a second. **Water, rain and milk end it.** Nobody can be made to throw up again for 5 s after it; bosses and massive mobs throw up but do not stop.

**It shows on the body.** Each layer is a brown blob that moves with the mob, and it drips. The five places of each mob were worked out from its model, off the legs, so that nothing floats beside a walking animal (the pink marks in the picture). Mobs out of the water drip for four seconds, those out of lava glow for five. Drawn up to 24 blocks away, at most 60 particles at a time. **On your screen:** two small splashes a layer, by lot in ten places at the rim.

### Guns (2.22.0; rebuilt in 2.95.0, new look in 2.96.0, nailgun and hose in 2.99.0, untested)
![handgun, shotgun and assault rifle, from the front and from behind](images/guns.png)

**Every gun but the nailgun fires bursts of two:** one pull, or each beat of a held button, is two rounds a tenth of a second apart. No reload, no aiming down sights. Each kind has its own pause, so changing to another kind is faster than waiting. The item says its damage, its ability and its trait.

| Gun | Craft | A nugget gives | Bursts a second (gold) | Damage a round, the same in every metal since 2.112.0 |
|---|---|---|---|---|
| **Handgun** | 3 metal, redstone, tantalum (`MMM` / `RT`) | 4 rounds | 1.7 (2) | **6** |
| **Assault rifle** | 4 metal, redstone, 2 tantalum (`MMM` / `TRT` / `M`) | 8 rounds | 2.9 (3.3) | **5** |
| **Shotgun** | 4 metal, redstone, tantalum (`MMM` / `MRT`) | half a blast | one each 1.7 s (1.45 s) | **3 per pellet**; 8 pellets a blast, always in the same figure; whole up to 8 blocks, half at 24 |
| **Nailgun** | 3 tantalum, 3 metal, redstone (`TTT` / `MRM` / `M`) | 4 nails | 2.5 single nails (2.9) | **7**, up to 40 blocks |
| **Chocolate hose** | 2 cocoa beans, bucket, 2 metal, redstone (`CBC` / `MRM`) | 8 rounds **for each poop** | 2.9 (3.3) | **2**, up to 18 blocks |
| **"Is this a postal reference?"** | use a shotgun on a cat or ocelot at arm's length (the cat is used up) | like the shotgun | same | same, half the spread |
| **"Is this still a postal reference?"** | use an assault rifle on a cat or ocelot (the cat is used up) | like the rifle | same | same, half the spread, 46 rounds before it is too hot |

Damage counts as on swords: 2 is one heart. Two blasts up close are worth what a rifle deals until the next two.

**One ability for each gun.** The button above the hotbar while a gun is in the hand (it needs slot 8 empty; the map is then in the wheel), or crouch while you shoot. Settings > Controls & HUD puts the button right, left or at the top. The light on the gun's side says when it is ready. One part of each gun slides at a shot: the pistol's top, the shotgun's pump, the collar on the rifle's barrel.

| Ability | What it does | Wait (gold: 30 % less) |
|---|---|---|
| Handgun: **Lance** | one thick ray, three times a round, through up to four bodies; 1 nugget | 5 s |
| Shotgun: **Both Barrels** | both blasts at once for the price of a burst; throws them, and you. At your feet it is a jump | 4 s |
| Rifle: **Vent** | throws the heat out in front, 1 to 12 damage, 3.5 to 7 blocks far, by how hot it is; it shoots again at once. Crouching does it only from a third of the heat on | 3 s |
| Nailgun: **Rail Nails** | charged up to 20 s, see below; 3 nuggets | 5 s |
| Hose: **Flush** | like Vent, 1 to 8 damage, and two layers of [stink](#the-stink-21010-untested) on all in front | 3 s |
| Postal shotgun: **Both Barrels + Fetch** | the cat goes with the blast, claws four times for 3 and slows whoever it lands on | 5 s |
| Postal rifle: **Vent + Zoomies** | after every vent nothing heats and you run: 1 to 5 s, by how hot it was | 3 s |

**Metals.** They deal the same; what differs is what they are good at. *Gold, Quick:* 15 % less wait, cools twice as fast. *Iron, Hammering:* each hit on the same body makes the next worth 10 % more, up to 50 %, until 3 s without a hit. *Copper, Conducting:* 40 % of a hit jumps to the nearest monster within 4 blocks, 8 if the first is wet.

![nailgun and chocolate hose, from the front and from behind](images/guns_odd.png)

**Nailgun.** A nail in the legs (the lower 42 % of the body) holds a mob where it stands for 1.5 s; the same mob can be nailed down again 2 s after it is free. **Rail Nails:** crouch and hold the trigger to charge, let go to shoot; with the button, tap to begin and tap again (or shoot) to let go. Three nails, each through up to six bodies: 8 damage each at once, about 147 after 10 s, **400 after 20 s**. They carry mobs along, 3 blocks up to **10**, by the charge; at a wall the mob is pinned for 2 s. Two seconds after it is full it goes off in your hands: 5 hearts, and you fly backwards. *Massive, not carried or held:* bosses, Wardens, Ravagers, everything about 2 blocks wide, over 3.5 tall or with 200 health.

**Chocolate hose.** Everyone hit gets a layer of [stink](#the-stink-21010-untested), at most one each half second. After 40 rounds in a row it is clogged for 2 s. While you shoot it plays the chocolate rain from the first sung word; stop, and within 10 s it goes on where it was, to the second.

**Poop.** Comes out of [turds](#everybody-poops-21000-untested); chocolate rain drops pieces too. Load the hose with it, throw it (half a heart and one layer of stink), or craft 8 round gunpowder into a **Poop Bomb**: 4.5 blocks, up to 4 damage, three layers in the middle and two outside, no blocks broken. It spares you and everything tame.

![blades and all five chainswords under the barrel, and in the cat's mouth](images/gun_bayonets.png)

**Bayonet (new in 2.112.0, untested).** Quick Wheel > **Bayonet** (while a gun is held) lists every sword, axe, spear, trident, mace and chainsword of your bag with its damage; tap one and it goes under the barrel, `Take it off` undoes it. The weapon **stays in your bag** and every gun uses it until you change it. The attack button strikes with it: its damage, Sharpness, Smite, Bane of Arthropods, Fire Aspect and Knockback, and it wears. Nothing chosen: the butt, 3 damage. Running or on the chain: half as much again. A chainsword deals 10, the cursed one 15, and one with the eye goes on cracking there. With a totem or shield in the off hand it works but is not drawn.

**Heat.** The rifle starts almost straight (0.4 degrees) and spreads to 3 as it heats; crouching halves that. After 30 rounds in a row it is too hot for 2 seconds (gold 1). A strip on its side fills with it.
**For all guns.** A head counts 1.5 times (not for shotguns, nor on animals that carry no head above their back). A kill within 6 blocks gives half a nugget back and the ability a second sooner. Shots pass through your mount and every tamed animal. On a touch screen or a controller, a shot that would miss a monster by 2.5 degrees or less is turned onto it, up to 32 blocks. A cross marks a hit, a golden one a head, a red one a kill, each with its own sound.

1 tantalum makes 9 nuggets. Aliens carry the iron gun and drop it 1 death in 4.

**Enchantments** (after 2.114.1, untested). Every gun takes them from the enchanting table or from books on an anvil:

| On a gun | What it does |
|---|---|
| **Power I to V** | 10 % more damage a level |
| **Piercing I to IV** | one more body a level |
| **Multishot** | two weaker rays beside the shot (40 %; on shotguns two pellets each). Not together with Piercing, as on a crossbow |
| **Quick Charge I to III** | the special attack is ready 15 % sooner a level |
| **Flame** | what it hits burns for 5 seconds |
| **Infinity** | one shot in three costs nothing |

On the **chainsword**, in the hand and thrown: Sharpness, Smite, Fire Aspect, Knockback, Looting, and **Loyalty** (it flies back 40 % faster a level). They stay on it through all its stages. The table may offer something that means nothing on them, such as Protection: it turns into its nearest relative, so nothing is wasted.

**Hits on a block** (2.114.0, untested): every gun strikes bright sparks in its own colour and a puff of smoke off the block, so you see where you missed. **Aim:** the guns shoot from the camera, where the crosshair is; if they still hit beside it, Pack Menu, Controls & HUD, *Aim of the guns* moves it in five steps.

### Gilgamesh's chainsword (2.15.0, works in the owner's test, 2026-12-27)
![the sword, and the chain that stays in the hand](images/chainsword_held.png)

**Broken Hilt + chain + netherite ingot.** Swung: 10 damage. Used: thrown on a 24-block chain, 10 damage to what it hits (other players included). Stuck in a block or a mob, use it to be pulled right to it; still in the air, use it to call it back. The hilt comes from [Humbaba](#humbaba-2900-rebuilt-in-2980-untested), or from World & Cheats > Give Mod Items. **Rope swing** (2.38.0, works, 2026-12-30): stick the blade into a block at least 3 above you and be falling below it, and you swing from the chain. Walk keys push, crouch lets go (you keep your speed, the sword returns), use pulls you up, touching ground ends it. **Since 2.95.0 (untested):** when a swing begins, the strongest gun of your hotbar comes into the hand if you have nuggets. Being pulled to an enemy ends with a kick: 4 damage, it flies back and is slow and weak for 1.5 s, and you hop away; what cannot be moved throws you back instead.

Since 2.87.0 it is a model in the hand (untested); while the sword is away you hold only its chain.

### Eye of Humbaba and the cursed chainsword (2.88.0, untested)
![the three stages, and what comes out of them](images/chainsword_eye.png)

**Chainsword + Eye of Humbaba**, in the crafting table. The same sword, 10 damage and a 24-block chain, now with an eye in its hilt and a durability bar as long as netherite's: one for every blow or throw that lands.

| Landed blows | What you see |
|---|---|
| 0 | whole; the eye is shut |
| 677 | the eye opens, violet shows through cracks |
| 1354 | the blade is in splinters round a core of light |
| 2031 | any other sword would be gone. This one becomes **Humbaba's Cursed Chainsword**, for good |

**Humbaba's Cursed Chainsword:** 15 damage swung or thrown, a 48-block chain, flies, returns and pulls you twice as fast, never breaks. It is the sword he holds in his last body. The violet shines in the dark. Digging with the sword wears it too.

The eye drops from [Humbaba](#humbaba-2900-rebuilt-in-2980-untested), once for every tower. To try the sword: Cheats > Give Mod Items. "Chainsword with the eye" gives every stage, the third one ten blows from the end.

### Coltan, tantalum and the way home
![coltan, tantalum, the Martian Beacon and the four ores of Mars](images/f_coltan.webp)

**Coltan** is on Mars only (large veins in the plain terracotta layers, the complex's mines, furnaces in alien towns) and drops **raw coltan**; smelt it into **tantalum**. **Martian Beacon:** 8 tantalum round 1 redstone; stand on it under open sky for 3 seconds: from Mars home, from Earth to the Mars spot you were last at. Your first abduction leaves one on Earth.

**Mars minerals:** one ore per terracotta colour: iron in red, gold in cream, redstone in dark brown, coltan in plain.

### Phoenix Down and tantalum gear (2.110.0, untested)
![Phoenix Down, necklace, Tantalum Upgrade, the four pieces of the suit, sword and axe](images/f_relics.webp)

Both come from the Black Phoenix, which lets them fall as it leaves. **Needs Minecraft 26.10 or newer, like the whole pack since this version.**

| Item | What it does |
|---|---|
| **Phoenix Down** | brings you back like a totem, held in either hand |
| **Tantalum Upgrade** | hold it, or the gear you want to change, tap a smithing table and choose. Costs the upgrade and 1 tantalum; enchantments, name and wear stay. Doubled with 7 tantalum and 1 iron block |
| **Martian exo armour** | from diamond armour (not from netherite: that is its counterpart), in the rusted steel of Ares, with raised plates that overlap like scales and a faded mouth painted round the helmet, as on old war planes, in the dull browns of his teeth: the protection of diamond (3, 8, 6, 3: a full bar, and +2 armour toughness a piece, which holds against heavy blows), and each piece adds 1 damage to whatever you fight with. It is the suit for attack; netherite is the one for defence, with +3 toughness a piece, its hold against knockback and against lava |
| **Tantalum sword, axe** | from a diamond sword or axe; 2 more damage than netherite |
| **Upgraded guns** | laser guns, Postal guns and the nailgun: the special attack is ready in 0.6 of the time, reaches farther and goes through three more bodies. Normal damage stays |

None of it survives lava. Creative: search for "tantalum"; or Pack Menu, Cheats, Mars & Lasers, Tantalum Upgrades.

![the Martian exo armour, worn](images/f_exo.webp)

### Iron that rusts (2.110.0, untested)
![plating, rivets, grating and girder, from clean to corroded](images/f_iron.webp)

Plating, riveted iron, grating and girder, in four ages: clean, stained, rusted, corroded. Stonecutter: one iron block gives eight. They rust by themselves, four times as fast beside water, four times as slowly on Mars. Honeycomb stops it, an axe takes the wax off, then the rust, one age at a time. Ordinary iron blocks never rust.

### Boogie Bomb (2.86.0, untested)
![scorpion, Baryonyx, Therizinosaurus and gun alien in the three dances](images/f_boogie.webp)

Throw it: everything alive within 8 blocks dances, except you; up to 40 at once. Each one picks its own dance at random, the Fortnite default dance (6.4 s), Gangnam Style (7.3 s) or the Carlton (5.5 s), and does it twice. Meanwhile it cannot walk or hurt, its arrows vanish and creepers do not blow up. 85 kinds of mob have the real dance fitted to their own body, cows, horses, scorpions and dinosaurs included: whoever has no arms stands up on its last pair of legs and uses the others. Everybody else hops and turns on the beat. A mount with somebody on it is left alone. Other players dance too. It bursts into coloured glitter, lights the ground like a dance floor for the length of the song, and notes rise from the dancers on the beat. The song is its own: 14.5 s, a choir of very small animals in trouble. **No recipe, on purpose:** too strong. Cheats > Give Mod Items > Pack & Weapons (16), or the creative inventory.

### Foreskin and what it makes
![the eight things made of it](images/f_foreskin.webp)

| Item | Recipe | Effect |
|---|---|---|
| **Foreskin** | circumcise with shears (religion on): adult villager, enderman, another player, or yourself (sneak + shears in the air). **Always exactly 1.** | food; eating it restores your own |
| **Foreskin Painting** | 8 sticks + 1 foreskin | click the side of a wall: 1 of 7 random pictures (3x4, 2.25x4, 4x4 or 4x3 blocks) |
| **Foreskin Necklace** | 5 foreskin + 1 string | brings you back like a Totem of Undying; an item of its own since 2.110.0, older ones have become totems. Dying with one in your bag: +10 idiot points |
| **Kippa** | 5 white wool + 1 foreskin | head item, dyeable, repair with leather |
| **Foreskin Regeneration Potion** | 1 foreskin + water bottle | restores the foreskin |
| **Splash potion** | that potion + gunpowder | regrows everyone within 4 blocks |
| **Communion** | the potion + 1 bread | makes you Christian |
| **Dark Pact** | 1 Dead Bat (any bat kill) + 1 foreskin | makes you Satanist |
| **Kaaba block** | 1 foreskin + 1 obsidian | place it at x 39.8262, z -21.4225 (within 10 blocks): Hajj |

Painting: a punch on its centre block breaks it; it drops if the wall behind goes. Since 2.8.1 it looks for a spot where the whole picture is in free air; if none, you get the item back.

The seven pictures (the pig plus six drawn by me, since 2.21.0):

![the seven paintings](images/foreskin_paintings.png)

### Radio (2.60.0, menus work in the owner's test, 2026-12-30; no songs yet)
![the radio block and the portable radio](images/f_radio.webp)

A **radio block** (6 planks, redstone, tantalum) plays for everyone within 24 blocks. A **portable radio** (3 iron, tantalum, redstone) plays only to whoever carries it, anywhere on them or in the off hand. Both have the same menu: horto fm, alfaro fm, off. Both stations are silent until the songs arrive.

### Every item
![all item icons of the pack](images/item_icons.png)

## 3. Dimensions and places
Each boss is with the place it lives in: [Humbaba](#humbaba-2900-rebuilt-in-2980-untested) on the Tower of Babel, the [Pale Hydra](#the-pale-hydra-2920-untested) in the cenote, [Ares](#ares-and-the-black-phoenix-21100-untested) in his factory on Mars. Mars, a finished tower and a cenote greet you with their banner when you arrive (2.94.0, untested), not again for ten minutes if you only step out and in.

### Mars (2.11.0, works in the owner's test, 2026-12-27; needs Minecraft 26.50 or newer)
![the banner of Mars](QoL_RP/textures/ui/qol_banner_mars.png)

**All of it on one sheet** (tap to enlarge): biomes, towns, roads and footpaths, crossroads, camps, miners' huts and every way down; below it the underworld at the same scale.
![all of Mars: the surface with biomes, 155 towns, trails, camps and cave entrances, and the green underworld beneath it with its lakes, forests, lava tubes and hell](images/mars_everything.jpg)

**From orbit:**
![Mars from orbit, with close-ups of the landing, Olympus, a red forest and broken land](images/mars_satellite.jpg)

**Biomes:**
![the biomes of Mars, with every alien town](images/mars_biomes.png)

**Below the ground:**

![Mars with the crust taken off: the green underworld with every tree, its lakes, the red forest below, lava tubes, hell, and four close-ups](images/mars_under.jpg)

*155 alien towns and the one at the landing, every red forest, cave and lava tube. The map of the temple is further down.*

One continuous map of 8,192 x 4,096 blocks made from real Martian altitude data. It wraps east to west; ice walls north and south. Orange sky. Land is built as you go (5 chunks each way); what you dig stays dug.
* Deepest ground about y 6; Olympus Mons tops out about y 310, about 210 blocks above its plain; Valles Marineris about 130 deep at the landing.
* Polar ice, dark volcanoes, layered canyon walls, dark basalt regions, pale dust basins.
* **Landforms (2.80.0, untested),** each where the real planet has it; the altitude data stay:
  * **Badlands** along the rims of Valles Marineris: gullies up to 25 deep in steps, rock towers with dark caps, arches.
  * **Broken land** east of the canyon and in Noctis Labyrinthus: sunken blocks some 30 wide with gaps 4 wide between them.
  * **Dunes** up to about 17 high: dark ones on the basalt lands, red ones below the north polar ice and in the far south.
  * **Dry rivers and lakes** in the old highlands: beds 8 deep, pale cracked lake floors with old shorelines.
  * Landslides at the foot of the canyon walls, boulders.

![badlands, broken land, dunes, a dry lake, a town on the plains, a town at the pole](images/mars_land.png)

* **The green underworld (2.79.0, untested):** galleries and halls under about half of the planet, floors at about y 14 to 38, roofs up to about y 70, lakes at y 22. Moss, trees up to 22 high with teal trunks, hanging glow berries, lamps in the roof and under the water, and its own dark green air.
* **Lava tubes (rebuilt in 2.79.0, untested):** 225 of them, dead and black, about 18 to 28 wide. Each begins on the highlands where its roof has fallen in, slopes down for 230 to 350 blocks and ends on a ridge of old lava inside the underworld. The nearest begins about 440 blocks from the landing.
* **Where they meet (2.79.0, untested):** the red forests of the lowlands stand right on top of the underworld. There its roof has fallen in: one walks down slopes from red to green, red trees grow below and green ones have come up among the red.

![a tube's mouth, inside it, its end, the underworld, a hollow in the lowlands, inside a hollow](images/mars_deep.png)

![a cut through the planet: red lowlands, a tube, the highlands](images/mars_cut.png)

* **The landing, the alien town and the temple of the black pharaoh (2.76.0, untested)**, one straight line from north to south:

![the view from the landing, everything from the air, the front, his hall, the town and the hole](images/mars_temple.png)

  * **Town at the landing:** 10 domes half buried in sand with one alien each, 2 greenhouses, a workshop with a chest, 2 sphinxes and 2 small pyramids on both sides of the way down. The aliens are peaceful until hit.
  * **The way:** steps cut into the rim, a balcony over the canyon, then a passage on either side down to the bridge (some 85 blocks lower). Between the two passages the door of the mines (3 floors, 6 chests).
  * **The bridge** is the way over, 38 blocks long, with 4 gun aliens on its towers.
  * **The court:** 2 sphinxes, 2 obelisks, 2 pyramids and 4 seated kings, the same on both sides. On the plateau above, a black pyramid 34 high between two pale ones.
  * **Inside:** a columned hall with a false door; two equal stairs down to two equal tombs, one of which bites; loose gravel to the room of the scales; a hidden ladder; a gallery of 44 steps up; the hall of the coffin, right under the black pyramid. He stands there without a head. Before his feet the floor is torn open and a stair of bones goes down to the gate of hell.
  * **Hell (2.77.0, untested)**, behind that gate: one hall 256 x 320 and about 85 high, dug under the plateau south of the black pyramid, with red air of its own. A balcony; a stair that is a spine; an avenue of ribs; swords, gibbets and cages; four falls of blood; a frozen black lake with an island, nine black needles and an empty armor stand (where Nyarlathotep's skull will go; he is only in the cheats yet); a town that never stops burning; a horned skull 70 high; a cathedral hanging upside down from the roof. 7 chests: 3 in the mouth of the skull, 4 near the town. Nothing lives there yet.
  * The aliens' camp (cells, bunks, store, hatchery, workshop) is east of the columned hall. Abducted, you wake up in a cell.

**Map of the temple complex** (green is the way to walk):
![the temple complex from the air, its lower and upper storey, a cut from the side, and hell](images/mars_temple_map.png)

![hell: from the balcony, the ribs, the summoning place, the skull, the swords, looking back](images/mars_hell.png)

* Mars visited before 2.76.0 keeps the old temple until World & Cheats > Zoo & Worlds > Mars > Rebuild temple & town. That wipes what stands there, the landing field included.
* **Abduction** wakes you in a cell; one bar is gravel.
* Get there: World & Cheats > Zoo & Worlds > Mars, or be abducted. That page also has test jumps to each part, to Olympus, the canyon floor, Hellas, the north pole and the wrap line.
* Underground (2.41.0, untested): solid down to bedrock, level sediment layers, ores set by depth and rare near the surface.
* Caves (2.42.0, untested): long winding tunnels with rooms, opening mostly in cliffs and canyon walls.
* Red weed and red forests (2.44.0, untested): far from the landing, in the low ground. A surprise.
* **Roads, camps and huts (2.110.0, untested):** 426 roads and footpaths join all 155 towns, the landing, the factory, Olympus Mons, Hellas and 70 ways underground. Roads have lamps, footpaths to the caves do not. 199 signs at 104 crossroads, all gibberish; 23 camps of dead astronauts; 17 miners' huts with a chest. Only on ground nobody has visited yet.
* Jump Boost II. Home: a Martian Beacon (see crafting), or the same Mars page > Come home.

### The zoo (2.57.0, untested)
**`Go to Zoo`** in the wheel, or **World & Cheats > Zoo & Worlds** (or `/qol:zoo`, `/qol:diag` for full pack diagnostics), Minecraft 26.50 or newer. **Four islands, each for one thing (untested in game):**

| Island | What is there |
|---|---|
| **Museum** | where you arrive: the best animals, insects, gods and monsters of the pack in 24 scenes, supply chests (refilled every visit), the map |
| **Nature** | living animals in the safari, mountain, cliffs and falls, lake, woods with a trail, residence, sewer, and four gates to endless lands |
| **Games** | race track, arena with waves and bosses, ruins to jump |
| **Tests** | the test hall, and the Pantheon with every body of the pack |

**Zoo Map** takes you to any island and any place on it, and back to where you were. **All the creatures of the pack standing still are behind its `Pantheon`** (the ones in use) **and `Archive`** (the old ones). Each island is built the first time somebody goes there, while you wait where you stand: the museum lets you in first. "Leave the zoo" puts you where you were outside. When the pack gains content an island rebuilds on the next visit. A world you already had must be **closed and opened once** after the update; the old zoo then turns into Nature by itself. Random events never start there; triggered ones run outside. Babel and anthills still need the overworld.

![the museum, Nature with its lands, a cut from west to east, sewer and safari, from above](images/zoo_map.png)

**Humbaba to look at (2.81.0, untested).** One scene, in the cavern under the house of gods and monsters; all seven bodies in Cheats > Spawn Mobs: hung skeleton, starved (ten clips), flayed (ten), held by the shadow, whole, dying, erased. About 6 blocks tall, the post 13: outdoors there is more room. Tap: next move. Crouch and tap the erased one: next of eight stages. 40 health, no attack: only the looks and moves of the boss, not the fight.

**Nature (2.82.0; the museum left it, untested).** You come to a round plaza with a pavilion: its stair leads down to the safari. 448 blocks across instead of 256, with real land: hills, a snowy mountain behind the cliffs, a deep lake with a jetty, woods, two streams. A road runs all the way round and through the mountain; four avenues lead from the plaza to the edge. Towards the edge the ground turns into the land that begins there (Overworld, Mars, Nether, End), each with its gate. Eight level plots wait for future amenities. Mountain, cliffs, lake, woods, residence, gates and lands are where they were.

**Underground.** The island is solid down to bedrock. A river in the north-west ends in a sinkhole; dive in and swim through to a huge old sewer, with walks, bridges, copper pipes and a round hall, and out again through a cave in the lake. It is wide and deep enough for the big swimmers.

![the sewer: the long vault, the round hall, the bays, from the water; the view over Mars; the way down into the Nether](images/zoo_sewer.jpg)

**The four lands, all at one height.** Each keeps its real terrain, stands on the same bedrock and begins level with the island. The Overworld is taken from a place that is as high as the island. Mars begins on the rim of its great canyon, some 120 blocks deep: mind the step behind the gate. The Nether has lost its whole roof: you look down on its lowlands and walk down to the lava sea, 97 blocks below. The End is the real middle of the End, with its pillars just outside the gate, and void below. **Mars has its alien towns since 2.84.0 (untested):** they stand where they stand on Mars, the nearest at about 544 -16, some 320 blocks past the end of the east avenue; settlers appear only when you are close. Mars ground you already walked on is made again where a town belongs.

![the island: from the air, the lake, the mountain, the tunnel](images/zoo_island.png)

**The map on the wall (untested).** Beside the door of the museum hangs a map of the four islands, and next to it a portrait of everyone in each house and of who lives on Nature. Tap the table under it for the **Zoo Map**: first Museum, Pantheon, Archive, Nature, Games and Test Hall, yours marked, then what the chosen one holds, and **it takes you there**, on your feet and facing it. Before Games and Tests it asks. The same doors with the same pictures are a wheel of their own in the quick wheel while you are in the zoo (the Creaturepedia is then in the Full Menu), and the Zoo page of the big menu has the map. What rebuilds or examines an island is apart, behind **Repair & Diagnostics** on that page. The line under the minimap names the place you stand in: the scene before you, a room of the safari, the lake.

![the map on the wall of the museum](images/zoo_mural.png)

**The museum (new, untested in game).** Three houses on one lawn, all three in sight where you arrive. **Only the newest and best bodies, one scene for each species,** in rooms made to the measure of the animal: nobody turns his back on you, sinks into the ground or touches a wall, not even in his widest move. That is measured, not seen in the game yet. Every other body stands in the Pantheon. **Museum Hall**, a Victorian hall of stone, iron and glass with the chests in its lobby: Diprotodon, Palorchestes, pangolin, echidna, Thylacoleo, Whollydooleya, Baryonyx, Megatherium, and a pair of Therizinosaurus in the largest room at its end.

**Light everywhere (untested in game).** Every scene has the lamps of its house in its posts and low edge and soft light over the animals, so you see them at any hour; the cavern and the sewer stay darker, on purpose. The stair from the plaza of Nature down to the living animals, which had no lamp at all, is lit. By night lamps stand along the ways, and four masts light the race track and the court. A world you already have gets it on the next visit, piece by piece while you are there: nothing is cleared, and what you built stays.

**The scenes are alive without a mind (2.109.0, untested in game):** the animals breathe, look round or work, each on its own clock, every age among them. They cannot leave, be hurt or hurt you, so there is no glass, only a low edge with plants. **The figures appear only when you come near and leave when you go**, to spare the phone. The button before each scene opens the animal's page; **Tame One** there brings a tame one beside you; the last one you asked for leaves once the new one is there, and stays if it cannot come or there is no room (what cannot be tamed comes harmless).

**The button on the low pedestal** (untested in game) opens the animal's page in the Creaturepedia, with **See It Move** (its best one to three moves, then it rests again), **Tame One** and **Back**. A room without a page yet has a small plaque with the same buttons. In the house of gods and monsters there is no Tame One: the second button there is Zoo Map. An animal without a scene stands in the Pantheon on the Tests island, and its page leads there.

![the museum island from the air and where one arrives, and its 24 scenes as a visitor sees them, each with its name](images/zoo_museum.jpg)

**The insect house (untested).** A low house of wood and glass with a beetle over its door: mantises, the Gigatitan, rhinoceros beetles with their grub, dung beetles at their balls, leafcutter ants and termites. **Queen, soldier, worker and larva each have their own plate.** Beside the ants stands half an anthill in miniature and beside the termites half a mound, cut open so that you see the chambers; they are only to look at. The other bugs are in the Pantheon.

**The house of gods and monsters (untested).** A small ziggurat in the mud brick, blue and gold of our Babel, with an eye over its gate. Inside a dark walk with three rooms to each side: the Idiot, the Rock Troll, the Tree Lurker, the Chupacabra, the Evil Fucking Skeletons and the Marrow Skeletons. At its end a stair down to one cavern: Nyarlathotep at one hand, Humbaba at the other, the Pale Hydra across the end, in their full size and with room round them. **They are figures:** they breathe and show a move at the button, but have no mind, fight nobody, drop nothing and start no boss music. The real ones stay where they are.

**The safari.** Deep under the plaza of Nature: go down the stairs of its pavilion, or Zoo Map > Nature > Living Animals. Eight rooms, 48 x 48 and 20 high, which you walk into through a small gate.
* **The Outback lives:** kangaroos and all seven megafauna round a billabong, and since 2.84.0 ants at their hill (six workers, two soldiers) and termites at their mound. Harmless. They do not yet interact.
* **Six rooms keep their scenery without animals** (Valley of the Claws, Old Sea, Dry Night, Undergrowth, Cliffs, Old Wood): they wait for the special biomes to come. One is free.

![the seven rooms, each from its gate, from above and from the side](images/zoo_safari.jpg)

**The amenities, dressed (2.84.0, untested).** Races, fights and jumps work as before.
* **Stands outside the race track (2.92.0):** a long covered one to the north, one behind the western bend, a low open one towards the ruins. From each you see the race in front and the fight behind it.
* **Race track:** a sign over the start (tall enough for every runner), kerbs in the bends, worn lanes, flags.
* **Ruins to jump:** the platforms are now a broken causeway, a row of column stumps, two crags and a keep with the ladder. Every gap and height is the old one.
* **Climbing crags** instead of the cobblestone walls, as high and as sheer as those.
* **The residence** in the museum's stone, with a slate roof, a staircase, a fireplace, beds, a balcony, two pavilions, the pool and a garden.

![the stands, the court, the residence, the ruins](images/zoo_amenities.jpg)

**The Games island (untested in game).** Race, fights, waves and jumps moved to an island of their own, with room round them: **Zoo Map > Games**. Nothing about them changed, and your records came along. It is built on the first visit, while you wait where you are; a world you already had must be closed and opened once after the update.

**The race track (2.58.0, untested).** On the Games island. Tap the **race post** beside the chequered line: tap up to four animals in the pictured list (the same one as often as you like, swimmers too), then start. They appear in their lanes, wait 3 seconds, run one lap at their own speed (swimmers swim it, fliers fly low) and wait at the line until you run it again or choose others. They cannot hurt anyone. **Your own lap:** cross the line and go round; the time runs on screen and your best is kept.

**The fighting arena (2.62.0, untested).** A court that fills the whole inside of the race track (77 x 35 since 2.92.0) with a red and a blue half. Tap the **bell**, right beside the race clock at the start line: tap up to four picks in the pictured list (1 and 3 red, 2 and 4 blue), then start. They are set on each other at once and fight **for real**: the game's own attacks, shots and health. Pick only one and it waits on the red half until you step onto the blue one, by the bell, then goes for you. **Bosses too:** Humbaba (he hangs at the far end of his own half, facing the other one, and begins with his whole summoning, lightning and all; the others come when he is off his post), the **Pale Hydra** (2.93.1), Wither, Warden, Elder Guardian, Ravager and the iron golem. Nothing on the court breaks. Winners stay standing; 3 minutes without a winner is a draw.

**The Tests island (untested in game).** What is for trying and comparing lies apart from the zoo now, on an island of its own: **Zoo Map > Pantheon, Archive** or **Test Hall**. It asks before it takes you there and is built on the first visit, while you wait where you are. Back: Zoo Map > Back to Where You Were, or Leave the Zoo, which goes home. A world you already had must be closed and opened once after the update. Rebuilding an island clears what you built on it.

**The Pantheon (untested in game).** Zoo Map > **Pantheon** or **Archive**, on the Tests island: every body of the pack once, 106 of them, standing still and facing you, in two halls. **Active** holds the new bodies, the parts of the bosses, aliens and astronauts; **Archive** every old body. The Archive is only a place here: who lives in the wild goes on living there, and its plate says "still wild". All designs of an animal and all stages of a boss stand side by side, oldest first; the one in use stands on green. The plate says the name, which one it is, where it lives (wild, event, only here) and how many coats and ages are not shown. Its button asks where you would keep it, **Museum, Active or Archive**: nothing changes in the game, but **My Choices** puts all your answers on one screen with a QR code.

![the Tests island from above: the hall, the walks of the Pantheon with a box for every body; gold would go to the museum, blue stays active, violet is the archive](images/zoo_tests_island.png)

**The test hall (performance 2.71.0, works on Android; mechanics 2.109.0, untested in game).** On the Tests island, with a green, yellow and red bar over the door. Tap the **post** (Zoo Map > Test Hall takes you there), or, for performance, from anywhere `/qol:diag` > **Performance** > **Run the Performance Test**: it takes you there and starts by itself.
- **Play Every Scene**, about 3 minutes: ten short scenes of things that are slow or dangerous to find in the wild, and after each you press Good, Odd or Skip. Six are the Therizinosaurus's heavy blow, its shove and slap, its run on the flat and uphill, its moves and coats, a log that grows old and a small grave. Four are the Evil Fucking Skeletons: two blows with the jawbone, the throw and the ribs, four round you, all kinds twice. Each can be played alone. At the end one screen with a QR code is the whole report. The hall heals you: a blow shows for a second, then your hearts come back. Health, hunger, armour, game mode and difficulty are given back. A second person standing in the pen can be hit too, and everybody notices the difficulty change for some seconds.
- **Automatic Test** (untested in game), about 9 minutes, all by itself. Start it with the device cool and off the charger, put it down with the screen on (longest screen timeout) and do not touch it; at the sound, one picture of the board is enough. Fourteen rows, in tenths of a millisecond a frame. Each asks one question and has four columns: the thing as it is, changed, changed, as it is again, so that the heat of the device weighs the same on both sides. A made-up body with more faces, boxes, bones, bones that hold still, holes, backs not drawn, a big sheet; how the cost grows with 0, 10, 20 and 40 of them; the lighter body for far away, things with next to no body, Diprotodons drawn in groups or standing as figures, the map on, and animals that arrive one by one or all at once.
- **One animal, more and more:** 5, 10, 20 and 40 of an animal you choose, by family; the last one is the first button. **By hand:** any animal, 1 to 40, with live figures.
- **The board** shows the frames a second of **your own device** for every step, 99 at most. They are not stored anywhere: walk out or start another test and they are gone.
- **Last results** (post or Performance page, with a QR code): one sentence with the verdict, then script time, world speed and longest tick of each row, and whether animals were missing or you moved.

![The performance hall, a drawing with made-up figures](images/performance_hall.png)

**The four lands (2.54.0).** Past the island the ground goes on for ever and appears as you walk: Overworld north-west, Nether south-west (without its roof), Mars north-east, End south-east (its middle, with the pillars). Overworld and Nether are copied from places far from your spawn, the End from its centre as it stands in your world, builds included; Mars is our own. If you outrun it you are held back until it arrives. The island also has a villa terrace with a main house, two guest cottages and a pool.

### Tower of Babel
![the banner of the Tower of Babel](QoL_RP/textures/ui/qol_banner_tower_of_babel.png)

Not timed: it generates with the world in plains, deserts and savannas (2.72.0, untested, new chunks only). First only its middle stands on the horizon. Come near and the whole tower appears around it with its pit already open, in about 20 seconds (short freezes are possible); then the land around slopes to meet the rim. 192 x 192, from bedrock to the build limit.

![the pit and tower, the first gardens, the broken blue stage, and the summit](images/babel_v3.png)

**Outside.** A stepped pit you walk down, wet stone at the bottom, sandstone at the top. In it a ziggurat of seven stages: mud brick, red brick, sandstone, white stone, scorched brown, broken blue glaze, black. Hanging gardens and waterfalls on the lower ones; higher up the plants are dead and pieces of wall are missing. Nothing outside helps you climb.

**Inside: 35 floors, a maze on each** (cisterns, granaries, a labyrinth, crypts, chambers, vaults, a shrine). The way up is the dead end furthest from where you arrive. Some halls are two floors high and you look down into them. **Hidden treasure:** 1 to 3 walled-up cells on every floor, reached only by a ladder and trapdoor from the floor above or below, and a chest at the far side of each garden; both hold better loot. Mobs get nastier and chests richer as you climb, and there are fewer lamps.

**The music (2.107.0, untested).** The tower has its own, and it follows you.

| Where | Floors | Alone | An enemy near | 4 | 8 |
|---|---|---|---|---|---|
| The pit | 1 to 11 | quiet | drums and guitar | more | everything |
| The maze | 12 to 26 | quiet | drums and guitar | more | everything |
| The sky | 27 to 35 | quiet | drums and guitar | more | everything |

Near means within 16 blocks and on your floor. Some count for more than one: an evoker or a brute 2, a vindicator, wither skeleton or blaze 1½. The first enemy sets it off at once with a blow; it calms down a step every 4 seconds, and 2½ seconds after the last one is dead you hear that it is over. A radio wins over it. **Settings > Controls & HUD > Music of Babel & Humbaba:** our own, the four songs (only with the separate music pack), or none.

**The summit.** A dead cedar grove, 53 blocks across: burnt trunks, four horned towers, and on the floor a pentagram with a post, four cold fires and four altars. There hangs the boss of the tower, [Humbaba](#humbaba-2900-rebuilt-in-2980-untested).

**The ruined town (2.73.0, untested).** Round the pit, up to 250 mud-brick houses stand wall to wall along crooked lanes, some round a court, a few entered by the roof. Near the pit about a third are nearly whole; further out come bare walls, then foundations, then nothing. A processional way lined with pillars leads to the north gate; a dry canal with plank bridges, dead fields, a stepped shrine, wells, kilns, palms and pieces of a town wall lie around it. Every tower has another town. It follows the ground, keeps off water, cliffs and anything a player built, and builds itself within 90 blocks of you as you walk. Nobody lives there.

An older tower stays as it was until **Cheats > Babel > Rebuild nearest tower**, which wipes whatever stands in its place. **The big structure files are not in this repo.**

![the ruined town from the air, on the way to the gate, and among its houses](images/babel_town.png)

#### Humbaba (2.90.0, rebuilt in 2.98.0, untested)
![the hung skeleton and his four bodies](images/f_humbaba.webp)

The boss of the Tower of Babel, once for each tower. He hangs from his post on the summit from the start.
- **Wake him:** put a Dark Pact, a kippah, a Mecca block and a Communion into the item frames of the four altars, one each, in any order. Lightning burns each gift into its fire; the fourth closes the pentagram.
- **Four bodies, one after the other:** 1 the Starved (600 health), 2 the Flayed (520, the same moves, faster), 3 the Held (520, hangs on threads, longer reach), 4 Humbaba (800, with the sword). Lightning marks every change and hurts nobody.
- **Strike when** he misses, thinks, staggers or is out of breath. Any limb and the head can be struck and broken. Only what touches you hurts. He strikes in strings of one to six blows, longer the less he has left, and then he has to stop: that is your turn. A clean blow costs about five of your 20 health even in the best armour; a raised shield stops nearly all of it. In body 4 each limb comes off after 104 damage to that limb, whoever does it; blows to the trunk or the head never cost him one.

| What he does | Bodies | Reach in blocks | Damage, before armour |
|---|---|---|---|
| **Swings in a row**, one to five, ending in a slam or a long reach | all | 0 to 8, the Held to 15 | 10 to 14 each, the slam 20 to 26, the reach 16 to 22 |
| **Single blows:** swats, hooks, jabs, slashes | all | 3 to 9 | 8 to 18, the wide sweep of the sword 28 |
| **Flurry** | all | 2 to 9 | three to six blows of 8 to 26 |
| **Overhead**, now and then held back to fool you | 1, 2, 4 | 3 to 8 | fists 24, sword 32 |
| **Comes at you from afar:** a leap; the Held is thrown at you by his own shadow | all | 7 to 16 | 20 to 28 |
| **Grab:** he chews you, then throws you | 1, 2 | 2 to 6 | 4, then the bites. **With 4½ hearts or less he takes your head**, at the end of a chain with 6½ |
| **Sword on its chain:** hauls you in and slams you down | 3, 4 | 7 to 13 | 18, then 18 more in his hand. The head as with the grab |
| **A handful of his own dung.** It hardly hurts, it opens you for what comes next | 1, 2 | 3 to 14 | 4, slow for 2 s, two layers of stink |
| **Darkness out of his chest** (2.105.0): the shadow pulls his arms back, his ribs swell twice, and it bursts out | 3 | 4 to 14 | 4, slow for 3 s, two layers of gloom |
| **Throws a worm** (2.105.0) made of vein, muscle and flesh out of his free arm. It bites, crawls back and mends that arm; kill it on the way and the arm is worse off. The sword is already coming behind it | 4 | 5 to 15 | 4 a bite; home: 40 of the arm's damage gone, 15 health back |
| **Throws his own hand** (2.105.0), once that arm has had two fifths of what tears it off. It holds you still for 0.8 s and he comes after it with the sword. Whoever moves at once can just get away. The arm is gone for good | 4 | 5 to 15 | 6, then the sword |
| **Against cheap tricks:** kicks and spins at whoever stays behind him, drops or whirls on whoever leans on his belly, aims further ahead of archers | all | 0 to 9 | 12 to 24 |

- **The beginning:** he wakes as bare bones, throws his legs over his head, squats on the post above his own nailed hands, tears one loose, then the other, and goes up backwards. On top he stands up and holds still; the lightning gives him his flesh, he roars with it, and jumps on you.
- **What does not work any more:** a pillar (knocked down), a hole (you are heaved out), the far edge (he leaps further and throws, first filth, later a black wave), standing between his feet (kicked out after a second), a raised shield (a heavy blow puts it down for 4.5 s). An ender pearl gets you out of his hand.
- **The last body comes apart.** Strike an arm or a leg until it comes off; it lies there twitching for half a minute. Fifteen states, each with its own gait, blows and death: without arms he takes the sword between his teeth, without legs he drags himself, with nothing left he rolls and bites.
- **He comes when you drink or eat,** unless he is panting himself or has just ended a string.
- **Beasts that hurt him** (an archer, say) are fair game for half a minute; the rest he leaves alone.
- **On the zoo's court he holds nothing back:** any of his four bodies beats a Warden more often than not (made-up fights).
- **Low on health (4½ hearts or less) and caught, you lose your head,** and you see it: pulled off by hand, bitten off, sliced with the sword turned over, or laid on the floor and chopped like a carrot. You die when it has stopped rolling.
- **Watch for:** the handful of dung (1, 2), the darkness (3) and the worm (4). If it hits, he leaps or grabs (1, 2) or throws the sword (3, 4), and that chain takes your head from full health.
- **The gloom** (2.105.0, untested): his darkness on you, up to four layers. Slower, 1 to 3 health every 2 seconds, and the edge of your screen goes black, further in with each layer; the middle stays clear. It can kill. Only milk takes it off; left alone it stays 6 seconds and then goes, a layer every 1.5 s. Water does nothing. **Strike when** he misses a heavy blow or stands there panting.
- **The end:** a bolt tears the flesh off him, the eye opens in the bare skull, he begs, and goes to dust. The last bolt strikes the eye.
- **You die or leave:** he goes back on his post, and what you gave stays given.
- **He leaves** the Broken Hilt and the [Eye of Humbaba](#eye-of-humbaba-and-the-cursed-chainsword-2880-untested).
- **His music (2.107.0, untested):** the grove grows louder with each gift, the last one wakes him, and each body has its own music; the last one changes again when he loses a limb. A roar or a heavy blow gets a riff on top. Your radio is silent while you fight.
- **His voice (2.107.0, untested):** real people screaming. Bodies 3 and 4 also talk: "Look at me!", "Come back here!", "Worm!", "Fuck you!" and "I'll eat your guts!". At least 7 seconds lie between two lines, 30 before the same one comes again.
- **The songs** (Raining Blood, Blood and Thunder, Repulsive, Through Silver in Blood) are not in this download: they play only with the separate music pack turned on and the switch above on "The four songs".
- **To try him:** Cheats > World & Cheats > **Boss kit** gives armour and every weapon. The page **Humbaba** takes you to his post, runs the summoning on any flat ground, or starts at any body.

### The cenote (2.92.0, untested)
![the banner of the cenote](QoL_RP/textures/ui/qol_banner_cenote.png)

![the hole from above, the shaft, the hall, all of it cut open](images/cenote.jpg)

The cave of the [Pale Hydra](#the-pale-hydra-2920-untested), a different one each time. In the Overworld, on any dry land that is not too steep: one wish in 0.84 square kilometres, against one try in 0.41 for Babel, which takes only three kinds of land. It is dug when somebody comes within 130 blocks, in about 25 seconds, **in land you already know too**. Never where something is built, and not beside a tower. If a place is refused, the same stretch of land gets up to three others (2.94.0).
- **Finding it (rebuilt in 2.94.0):** Cheats > World & Cheats > Zoo & Worlds > **The Hydra's Cave**. **Find the nearest cave** looks at the land from afar, digs the cave if it is not there yet, and only then tells you where it is; up to three minutes, with the progress over your hotbar. **Take me to its edge** and **Take me to the bottom** do the same and put you there. **Dig a cave here** makes one 40 blocks ahead.
- **The hole:** 12 to 16 blocks across, then a shaft of about 80 to 100, with a shelf winding down its wall. For the last stretch: vines on hanging roots.
- **The hall:** 76 to 82 across, 24 to 28 high, its floor around y -45. 11 to 15 dripstone pillars, moss and fern where the light falls, glow berries over the water.
- **The stream** comes in by one tunnel, follows the wall and leaves by another. Both tunnels end in caves of your world if there are any within reach; if not, in a spring and a pool.

#### The Pale Hydra (2.92.0, untested)
![its four phases](images/f_hydra.webp)

The boss of the cenote, one for each cave. A pale, blind thing, made and not born, some 25 blocks from tail to snout, with rusty stakes in its back. Its teeth are its voice: when they chatter it gathers itself, when they stop it strikes.
- **Wake it:** it lies limp in the light. Come within 16 blocks or hit it. Leave or die and it sleeps again with all its health; killed, it is gone from that cave for good.
- **Phase 1, whole (420 health):** hit the head until it cracks.
- **Phase 2, the mouth opens four ways (340), and 3, two heads (420):** stun the heads and it goes down. Then you have 16 seconds to climb it and tear out the stakes, on the neck first, later on the ribs. In 3 a head left alone wakes again.
- **Phase 4, laid open (420):** the chest bites too. The last stakes sit at the hips.
- **The twins:** it tears in two, and nothing you do hurts them. Stand so that a bite meant for you lands on the other half; enough of that and they turn on each other, and what is left runs into red goop.
  - **Two excited horses before one carriage** (2.106.0, untested): they fall in side by side, gallop at you together, bash their heads and snap at each other without slowing down, bite one after the other at the same spot, run on past you, turn and come again. Now and then they come from two sides at once and run into each other.
  - **Every knock counts:** a quarter for a bash or a shove, a half for a hard one, one for a head-on crash, one for a bite into the other. At 8 they stop and really fight; at 10 it is the end. The bar in the chat shows it. About a minute in made-up fights.

| What it does | Phases | Reach in blocks | Damage, before armour |
|---|---|---|---|
| **Feet and belly:** stamps, kicks behind it, drops on whoever is under it | 1 to 4 | 0 to 8 | 12 to 18 |
| **Bites:** a nip, a peck, a snap, in 3 and 4 several in a row or both heads at once like scissors; in 3 one head may only pretend | 1 to 4 | 7 to 17 | 12 to 18 each |
| **The neck as a weapon:** sweeps the floor or comes down like a hammer, now and then late | 1 to 4, sweeps to 3 | 8 to 16 | sweep 16 to 18, hammer 20 to 22 |
| **Charge.** Stand before a dripstone pillar: it knocks itself off its feet | 1 to 4 | 10 to 24 | 18 |
| **Catches and chews you,** then throws you: chatters over you, opens the whole mouth, herds you into its chest | all | 2 to 18 | 6, then three or four bites of 6 to 10 |
| **Screams** you away and slows you | 2 | 0 to 13 | none |
| **Its chest** sucks you in and snaps | 4 | 2 to 17 | 18 to 24 |
| **The twins** pounce, whip with the neck, snatch and swallow | twins | 2 to 20 | 14 to 18, bites of 8 |

- **If you die in its teeth** you run into a puddle yourself, over the things you carried.
- **Lasers** count for 40 percent, so that nobody ends it from the far wall.
- **It leaves nothing yet.** Its gift will be one of four, with the Eye of Humbaba, for a last arena that does not exist yet.
- **To try it:** its spawn egg (2.94.0; creative inventory, the zoo's egg chest, or Spawn Mobs > Lurkers, Marsupials & Misc) lays it down asleep at least 13 blocks from you, on flat open ground. Or Cheats > World & Cheats > Zoo & Worlds > **Boss Tests** > The Pale Hydra: the whole fight or any phase. It also fights on [the zoo's court](#the-zoo-2570-untested), where against Humbaba it is an even match in the mock tests.

![its spawn egg](images/f_hydra_egg.webp)

#### Ares and the Black Phoenix (2.110.0, untested)
![War Engine Ares, his mouth open, the Forgotten Abomination, the Black Phoenix](images/f_ares.webp)

A weapon somebody forgot. He hangs by three chains at the bottom of an **abandoned factory** on the steep south wall of **Argyre**: a hall on the crest, a shaft with a ramp, and a round chamber with a ring of molten iron.

![the factory on its cliff, the hall, Ares in his chains, the whole building cut in half](images/mars_factory.jpg)

**One lever wakes him,** in the control room, or any redstone on it. It shuts the gate over the pit, the gate cuts his chain, and he falls about 16 blocks. Whoever stands under him takes twice what an anvil does from that height (about 60, before armour). Nothing else wakes him. You are never locked in: the ramp passes beside the gate. If everybody dies or leaves, he hangs there again.

1. **War Engine Ares (2130 health):** he only wants to run you over. Step aside: a wall costs him 7 % of his own health and leaves him dazed. That is the trick of the fight.
2. **His mouth is open (the same bar, from half):** he has scraped off the pistons that held it shut. Now he bites too. From two thirds of this phase on, nothing stops him at the rim of the lava.
3. **The lava:** he sinks. It is over. It is not over.
4. **Forgotten Abomination (1030 health):** without the iron, faster, and in the end in a frenzy.
5. **The Black Phoenix:** not a fight. It falls out of his back, finds the gate shut and lies there. Look at it and do not hit it: after about 15 seconds it trusts you. Then the lever once more. It leaves a Phoenix Down and a Tantalum Upgrade behind, and a [nest](#the-black-phoenix-21100-untested) is waiting on Pavonis Mons.

| What he does | When | What to do |
|---|---|---|
| **Ram, headbutt** | always | to the side, late; best with a wall behind you |
| **Scythes:** sweep, chop, backhand | always | away from the arm; they only reach the ground when he leans |
| **Fists, both fists, leap, rearing up to stamp** | always | out from under him |
| **Bite, tongue that reels you in** | mouth open | keep to his flank; chewed at 8 health or less, you are swallowed |
| **Skewers you on a blade and throws you** | mouth open | stand close or far, not in between |

*Try:* World & Cheats > Zoo & Worlds > **Boss Tests** > Ares, every phase one by one; or > Mars > **The factory**, which also hangs him up again.

#### Nyarlathotep (2.103.0, beta, untested)
![his bodies](images/f_nyar.webp)

A mummy with a skull for a sceptre, and the worms that are taking it over. **Beta: only from the cheats,** Cheats > World & Cheats > Zoo & Worlds > **Boss Tests** > Nyarlathotep. He will live in the temple on Mars once what calls him is in the game. He leaves nothing yet.
- **He is made of worms.** The tip of the arm that has just struck comes off and hunts you: up to three leaps, fatter and redder with each bite, then it crawls home and heals him. Kill it on the way and he loses a little more.
- **Body 1, the mummy (660 health), 2, the worm wears the skull (700; it hardly sees you on its dark side), 3, carried by ropes (780).**
- **Body 4, the tower (860), and one skull that goes round (2.107.0, untested).** The tower swallows and spits its skull at you: step aside, or strike it off while it hangs on and bites. As a worm it eats the fat worms and grows, one step every few seconds: a body of tendrils, a bigger one, then another tower, which stays and spits it out again. Beaten on the way it lies helpless for seven seconds while the rest crawls to its help. Kill it as a worm and another grows in a tower after 25 seconds; only the very first time it grows instead of dying. The first tower that falls leaves his skeleton, and a skull in need jumps into it. Left alone the towers go on coming; six stand at once at most. He is dead when no tower and no skull are left.

| What he does | Bodies | Reach in blocks |
|---|---|---|
| **Hands, sceptre, back arms:** rakes, stabs, flails, slams, now and then late | 1, 2 | 0 to 7 |
| **Takes you in his arms** and feeds; a shield does not help | all | 0 to 10 |
| **Fire:** breath, two rings that run outwards (stand at his chest), a stare in a line for who keeps away | 1 to 4 | 3 to 16 |
| **Out of the ground:** roots, a forest, where you will be | 3, 4 | 5 to 20 |
| **The small skull** bites, spits three times, bores through the floor | 4 | 0 to 20 |

**Chains (2.104.0, untested).** In the best netherite, with full health, **no single move of the three kills you; falling for a whole chain does.** A blow that lands opens you: for a moment you are slower, and the boss follows with what fits. Every further move of the same chain that hits within 2.5 seconds hurts a fifth more. Dodge any link and the chain is broken. A lone hit costs 1 to 9 of your 20 health, the few big ones up to 15, and the long flurries nearly everything if you stand in all of it.

**One blow grows out of the last (2.107.0, untested).** The hydra and Nyarlathotep no longer stand up between two blows: a sweep turns into a hammer, a hammer into a bite. After a great blow that missed it is still your turn.

| Boss | Bodies | Chains that kill from full health |
|---|---|---|
| Humbaba | 1, 2 | dung, leap, grab: the head |
| Humbaba | 3, 4 | darkness (3) or worm (4), sword on its chain: the head |
| Pale Hydra | 1, 2 | neck along the floor, hammer, teeth |
| Pale Hydra | 3, 4 | scissors, hammers, and in 4 it herds you into its chest |
| Nyarlathotep | 1 | crown of fire, leap, embrace |
| Nyarlathotep | 2, 3 | spew, haul, seize; roots, fall, offering |
| Nyarlathotep | 4 | sweep, crush, gather |

**What the bosses share since 2.103.0 (untested):** no blow goes past armour, they hit harder instead; the best netherite feels a third to a half of it. Hit while you swing yourself: 35 to 40 % more. Step out of a great blow at close range and he hangs there panting, about three seconds in all; hydra and Nyarlathotep then take half as much again. While a blow is on its way they take half to two thirds. They learn which way you dodge, and lean there every second time. Each further player makes them tougher. They are late game: meant for the best netherite.

## 4. Events
![what the timer can bring; War of the Worlds comes at night](images/f_timer.webp)

**One timer per player: every 10-20 minutes** (survival/adventure, not while an event runs), with warning flashes in the last 10 seconds. It picks one of: Chicken Jockey, Chocolate Rain, Baal, My ANTagonist (by day), War of the Worlds, Arack Attack and Spooky Scary (all three at night). Overworld only.

### Arack Attack (untested)
![whip spider, whip scorpion, solifuge and scorpion: the raid](images/f_arack.webp)

* A raid at night, built like My ANTagonist: a message, four seconds, then they come from 20-30 blocks away. **5 waves, 20 arachnids** (2, 3, 4, 5, 6), at most 10 alive, 8 minute limit: whip spiders, whip scorpions, solifuges and one scorpion, with the game's own spiders and cave spiders.
* A new wave comes when one is left of the last, or after 30 s.
* **The last one leaves what tames the others:** glow berries, fermented spider eyes and spider eyes, three of each. The rest drop what wild ones drop. When it ends, or you leave, what is left of them goes; one you tamed stays.
* **To try it:** the Trigger Events page of the menu, best at night (by day the game's own spiders stay calm). Its switch is with the other events.

### Spooky Scary (2.108.0, untested in game)
![a pile of bones puts itself together](images/f_spooky.webp)

A night raid of [Evil Fucking Skeletons](#the-evil-fucking-skeleton-21080-untested-in-game) in five waves, 19 in all, at most 7 at once: some come walking, some lie there as piles and get up, the last two waves bring a pair, and heads on legs run about in between and count for nothing. The last one leaves 6 bone blocks, a skeleton skull, a carved pumpkin and 8 bottles of experience. It ends after eight minutes at the latest.

### War of the Worlds (works in the owner's test, 2026-12-30)
![the saucer, its beam and the aliens that ride down it](images/f_war.webp)

* A purple saucer (his PNG, 10 blocks wide) floats 24 blocks up, 22-34 blocks away, with a green beam to the ground.
* **4 waves, 21 aliens:** (3 cats) (2 cats, 1 dome, 1 gun) (3 cats, 1 dome, 2 guns) (3 cats, 2 domes, 3 guns). They leave the saucer one at a time and **ride down the beam** (about 4 s).
* Next wave 10 s after the field is clear, or after 60 s regardless. Ends when the last wave is dead, or after 8 minutes.
* **Secret:** stand in the beam for 2 s: you are lifted, blinded (4 s), sick (12 s), weakened (30 s) and taken away.
* You wake up on Mars, in a cell.

### Chicken Jockey
![its banner](images/f_jockey.webp)

30 jockeys (1 health each) in waves of 2-4 every 2 s, max 20 alive, 4 minute limit. They scream.

### Chocolate Rain (works in the owner's test, 2026-12-30)
![its banner](images/f_chocolate.webp)

2 minutes. Uncovered: Poison I (5 s) and Slowness II (3 s), refreshed every second. +2 idiot points. It is shit; the song follows you.

### Baal (works in the owner's test, 2026-12-30)
![his banner, and what lies over your screen](images/f_baal.webp)

1 magic damage every 4 s for up to 5 minutes: it **will kill you** unless you sacrifice a neutral mob (goat, wolf, bee, enderman, spider, fox, piglin and similar; two goats are provided). Believers (religion on, christian/jewish/muslim) are saved at the last hit with Regeneration III + Resistance V for 10 s. Death = +5 idiot points.

### Weekly days
![the banners of Monday, Tuesday and Thursday](images/f_days.webp)

Monday **Fuck You Day** (undead immune to fire), Tuesday **Dimensional Shift** (nether monsters in the overworld, mob griefing off), Thursday **Double Monster Day** (every monster spawn gets a twin), Saturday **Sabbath** (religion).

## 5. Religion (Beta, on by default since 2.20.0)
![the five holy days](images/f_faiths.webp)

| Faith | Day buff (on its day) | Special |
|---|---|---|
| Atheist (default) | Wednesday: Haste | **double idiot points** |
| Christian | Sunday: Regeneration | Communion on Sunday: Absorption II. Hitting someone on Sunday loses the buff |
| Jewish | Saturday: Resistance + Saturation | must be circumcised. Sabbath work is blocked (+1 point). Kippa: 2 golden hearts |
| Muslim | Friday: Speed + Saturation | must be circumcised. Hajj: Resistance |
| Satanist | Saturday night: Night Vision + Strength | kill a baby mob: Speed II. Cannot sleep |

Diet rules punish: Christian meat on Friday, Jewish/Muslim pork, Satanist vegetables, Muslim eating during Friday prayer (Nausea, Weakness, idiot points).

## 6. Menu, HUD and quality of life

### The idiot meter and HUD
![the faces you see at each level](images/f_meter.webp)

* One line under the map (bottom right when the map is at the top right), also at 0; in Creative it says that it rests. 25 points = 1 bar of 10. At **250** it resets and plants a sign: "<name> became a total idiot right here", facing Mecca. Goes down one bar per in-game day.
* Some causes: self-damage (up to 50), death +25 (more for stupid deaths), killing pets or villagers +4, rotten food +4, breaking a tool +2.
* Shows "Next event m:ss".

### Pictures over the screen (2.89.0, untested)
![drinking, smoking, and the face after a survived fall](images/f_overlays.webp)

* **Idle hands (2.89.0, work in the owner's test, 2026-12-30):** stand completely still for 8 seconds and gloved hands open a bottle and drink (7 s) or smoke (16 s), at random. Your own hand and what it holds leave the screen meanwhile (2.91.1, untested). Moving, looking about or a blow ends it at once; then half a minute of peace.
* **Saved (2.89.0, mended in 2.91.1, untested):** a face fills the screen for 0.3 s and fades when a fall should have cost at least 2 hearts (7 blocks and more) and **something caught you**: water, lava, powder snow, a web, a ladder or vines, slime, honey, hay, a bed, a mount or vehicle, or the chainsword's chain in the last block before the ground. It must have taken all of the damage, or so much that you live where you would have died. Plain ground never shows it, however good your boots. Not in creative, with wings, or in a world without fall damage.
* Both have a switch in Settings > Events & Chaos.

### Stand still and the land is made faster (2.83.0, untested in game)
![which piece of land comes first, and how far it reaches](images/f_order.webp)

* **Mars and the zoo** are laid by the pack while you play, gently, so that the game stays smooth. The first time you stand still there with much left to do, it asks whether it may go faster. Yes and No are both remembered; closing the question asks again next time you join. Change it in Settings, Controls & HUD.
* **With a yes:** after 1.5 seconds without a step or a turn, each game tick may work up to 220 ms on land. The game stutters meanwhile; a line at the bottom says how much is left. Moving, turning, fighting, digging or using an item ends it at once.
* **Farther out:** Mars ten chunks each way instead of five, the zoo's four lands 256 blocks instead of 96.
* **With friends** everybody must stand still and have said yes, because one game tick belongs to all.
* **The order, always:** under your feet, then the nearest edge, what lies ahead counting as up to 45 % nearer.
* Animals and dioramas still appear only within 26 blocks and leave beyond 40.

### Menu
![the four tabs and four of its buttons](images/f_menu.webp)

**Pack Menu** (given on computers and consoles, in the ninth slot when that is free; on phones the square button at the top does its work, and the item can be asked for in Settings, Controls & HUD): use it for the quick wheel, crouch and use it for the whole menu. Or `/qol:menu`, `/qol:wheel`, `/qol:tome`. Without items (on by default since 2.68.0, toggleable in Controls & HUD): stand still, look straight down and crouch for the menu, or look up and crouch for the Map page (or to close Full Map).

| Tab (this order untested in game) | What is in it |
|---|---|
| **Play** | what you switch while playing, each with its state on the card: night vision, health bars, auto tool, refill, trees, veins, area tools, crossbow swap, low gear warning; also waypoints, Creaturepedia and `Tool Details` (limits, replant, crops, drops, chests) |
| **Map** | minimap on/off, view (automatic, surface, cave), zoom, size, shape, border, corner, compass, **map signs** (what the map shows, a picture for each kind), map settings (look of the surface, pointer, readout), cave view (its legend and its four switches), full side map |
| **Settings** | only yours: presets, events and chaos, religion, controls and HUD, guide of shortcuts, reset |
| **World & Cheats** | zoo and worlds, animals of the wild, spawn mobs by family, give items, boss kit, trigger events, the daily events of everybody, change religion, pack diagnostics, coming soon |

* **One home for each thing:** inside the menu a setting is in one place only, with the word, the picture and the colours of the wheel: green ON, red OFF, blue the choice you are on. The map and the exit of the zoo appear only in the zoo, the jumps of Mars only on Mars. `tests/menu_homes_test.mjs` walks all of it.
* **Every page:** the 4 icon tabs above (`Play`, `Map`, `Settings`, `World & Cheats`), fixed buttons below built as stack-panel columns for phones: `Sort`, `Chests`, `Full Map`/`Close Map`, and `Close` on root tabs (`Back` on sub-pages). Green border: on. Amber: changes the world for everybody. Red: careful. The main switches for wild animals and for events ask first; the density of animals does not.
* **Presets** change only your own settings, never the animals of the world.
* **Spawn Mobs:** the animals by picture, four in a row (all 65 zoo portraits covered).

![the quick wheel](images/f_wheel.webp)

* **Quick wheel (untested on a phone in this shape):** six keys round, a grid of four in the middle and a round **hub** in the very middle, always one step out: `Close` in the first wheel, `Back` in the others, which also have an `×` in the title bar to leave at once. The title bar says the way you came and one line of state. No place is ever empty and nothing is in two wheels, but the minimap switch and the Full Map. The second line of a key is its state: green `ON` (and the key lit), red `OFF`, blue the choice you are on, grey a word of help. The upper left key is always the whole page of the subject.
  * **Quick Wheel:** `World & Cheats`, `Map Options`, `Full Map`/`Close Map`, `Creaturepedia` (`Zoo Map` in the zoo, `Your Mount` while riding, `Bayonet` with a gun in the hand), `Gear & Tools`, `Full Menu`; in the grid `Minimap`, `Night`, `Waypoint`, `Sort`.
  * **Map Options:** `Auto` (the surface outside, `Cave View` by itself under a roof), `Surface` (the next taps swap 2.5D and Rei 2D), `Cave View`, `Full Map`, `Legend`, `More`; in the grid `Minimap`, `Zoom` (`Size` in the cave view, which has one zoom), `Shape`, and `Corner`, whose picture shows the corner.
  * **Gear & Tools:** `Dump Chests`, `Health bars`, `Area tools`, `Controls & HUD` (`Pin Menu` when you have the item), `Presets`, `More`; in the grid `Auto tool`, `Refill`, `Trees`, `Veins`.
  * **World & Cheats:** `Go to Zoo`/`Leave Zoo`, `Zoo Map` (`Bosses` while the first wheel has the map, or where you cannot use it), `Go to Mars`/`Come Home`, `Babel Menu`, `Anthills`, `More`; in the grid `Spawn`, `Events`, `Items`, `Religion`.
  * **Zoo Map:** `Museum` (its square), `Pantheon`, `Archive`, `Nature`, `Games`, `More` (the whole page); in the grid `Test Hall` (`Way Back` after you came over from another island), `Museum Hall`, `Insect House`, `Gods & Monsters`.
  * `QoL_BP/make_wheel.py` holds its measures and draws its keys. With the Pack Menu in Slot 9 **or** Slot 9 empty, a square button at the top opens it too (returning to your previous slot). Full Map also has its own top-right `×` close button (`24×24`), closing regardless of what sits in Slot 9.
* **Buttons on the screen (2.86.1, the compass untested on a phone):** the square one beside the phone's own opens the wheel; the compass opens the Map page. Each needs its hotbar slot empty: the ninth for the wheel, the eighth for the compass; with something in the eighth, the compass opens the wheel. The brass compass has no plate round it and is there in every state of the map. Zoom, with its steps lit, and hide are two small signs; the three sit on corners of the map, a little over its edge, in every shape, and the map's pictures keep out of their way; with the map hidden a small compass stays in the corner and brings it back (all three untested on a phone). **A tap on the small map itself opens the Full Map** (untested on a phone; Map Settings switches it off; not at the lower left, where the game's stick is). They use slots 7, 6 and 5, only while those are empty; with fewer empty, hide goes first, then the zoom, then the tap. `/qol:diag`, first QR, counts the presses that arrive.
* **Wheel for your mounts:** tap a tamed one with the Pack Menu in hand, or crouch and tap with the reins or a whistle: `Following`/`Waiting`, `Call`, `Pin` and `Guide` in the grid, so they never move, and `Ability` on top when the animal has one.
* **Plate at the top:** name and health of what you look at, on its own actionbar factory host. It hides while an event banner or Full Map is up. A boss with its own bar at the top gets no second one from us, neither here nor over its head, and nor does the animal you are riding.
* **Diagnostics (`/qol:diag`):** built for Android screenshots and recordings — scannable QR codes (Pack 1/2, 2/2 and Zoo), an opt-in 2-line Live HUD strip, 1-tap Record Bug Clip, and high-contrast 2-page Screenshot Cards (PC text copy is last). It also times the script loops of the pack: average, p95 and worst tick, how fast the world really runs (20 is full speed), animals loaded and the five dearest parts. The **Performance** page gathers all of it with what the game tells about your device, and starts the performance test in the test hall.
* To turn off, in Settings, Controls & HUD: the small button, the map button, the Pack Menu item, the idiot meter, the event countdown, the plate, the wheel by crouching with any item, and the look + sneak gestures. The new look of the menus has no switch.

### Minimap (2.64.0, untested in game)
![surface in 2.5D and 2D, cave view, and the cut from the side; a made-up place, the pack's own map tiles](images/f_minimap.webp)

* **Surface, two engines, swapped with one tap:** 2.5D Diorama (heights, shadows, waterfalls; at the zooms Close and Near) and Rei 2D (from straight above). Farther out and in the Nether it is always Rei 2D.
* **Cave view (scanner):** a cut through the ground at your height: light is floor, dark is rock, red hatching is a drop; ores, hazards, a metal detector. The signs are in Map > Cave View > Cave View Legend; crouch for a cut seen from the side (off since 2.66.0, `Side Slice` on the same page). Auto mode ignores the narrow quartz cross-ribs over the zoo hub.
* Round, hexagonal or square; white, brass, cyan or no border; compass; five zooms: Close, Near, Middle, Wide and Far (1, 2, 3, 4 and 8 blocks to a point; Far shows 296 blocks on the small minimap and 648 on the full map); open-center crosshair reticle (`§a§g`). The map remembers the land you have been near until the world is closed, so the wide zooms show the way you came; land nobody has seen stays blank. The full-screen map can be dragged with a finger to look elsewhere while you stand still: a cross marks the middle, the line below says how far that is from you, and the target button brings it back to you. Its buttons stand beside the land in one line: options (or the target), zoom and pin at the left, × at the right. It shows 81 x 61 blocks at Close, clears the top menu button, and closes in 1 action (top-right `×` button, Full Map dock button, Compass, look up + sneak, or taking damage).
* **Sharp land (off by default, untested in game):** Map > Map Settings > `Sharp land` draws the same map in points half as small, in both engines: each block in the colour the game's own map gives it (wool, copper, roofs, rails, fields and other packs' blocks too), soft light on slopes, a line only where the land really drops, trees with a round crown. The round minimap then shows 31 x 31 blocks, the Full Map 89 x 55. It costs the minimap 1.4 to 2 times the older drawing and the Full Map about the same. Pack Diagnostics > `Sharp Map Check` shows in one photo whether a phone draws it right.

### Signs on the map and waypoints (untested in game)
![the full map and the minimap with their signs, and sixteen of the stickers; drawn from the pack's own files](images/f_signs.webp)

* **Stickers:** every sign is a small picture of its own over the land, with a pale edge and a light shadow, upright and the same size at every zoom: home a bed, where you died a skull, players, bosses and tame animals (horses, dogs, cats, parrots, warden, wither and dragon have a picture of their own, the others a paw or a mask), portals, towers, cenotes, anthills, and your waypoints.
* **Only what you know:** a portal shows once you went through it, a tower, a cenote or an anthill once you were there. Each player has his own; nothing on the map gives away what is still to be found.
* **Waypoints, 30 at most,** each with one of twelve pictures, a name and its distance: Play > Waypoints. `Set One Here`, choose the picture, and it has a name already. One is followed at a time: it has a golden edge, the line under the map says how far and which way, and out of sight it waits at the rim with a golden pointer. Nobody followed: where you died a moment ago, else home.
* **The pin button of the Full Map** sets one under the cross of a moved map, or where you stand. On one you have it follows that; once more and it lets go (a pin without a name is taken away). It needs slot 6 or 7 empty. The key `Waypoint` of the wheel sets and clears one where you stand, as before.
* **Map > Map Signs:** one page, a picture for each kind, grey while it is off; one tap each. Also the small marks of animals and monsters (icons, dots, off), who waits at the rim, and the way back to signs made of map points.
* **Tame animals:** the game often does not say whose an animal is. Then it shows to everybody; one it knows to be another player's does not.
* **When two meet** the weightier stays and carries a blue plus: the one you follow, then death, players, bosses, waypoints, home, animals, places. Of a herd one mark is drawn, not seven.
* The death sign and the chat line with the place of your death are one switch, `Last Death`.

### Quality of life
![what it does for you](images/f_life.webp)

| Feature | What it does |
|---|---|
| Quick Wheel / map menu (on since 2.68.0) | stand still, press sneak while looking straight down (Quick Wheel) or straight up (Map page / close Full Map) |
| Auto tool | picks the best tool or weapon, then switches back |
| Tree capitator | fells natural trees, one durability per log, max 128 blocks (16-256), replants |
| Vein miner | takes the whole ore vein (20 blocks), with XP |
| Stalk and crop harvest | cane, cactus, bamboo, kelp; right-click ripe crops to harvest and replant |
| Auto refill | refills the held slot, food and broken tools |
| Chest organiser (off) | sneak + empty hand stores what the chest already holds |
| Fill tools (on since 2.20.0) | 3 corners, up to 32 per side / 8192 volume |
| Mob health bars | 4 s over mobs you hit, with Milk / Shear / Breed tags (aliens and lurkers included since 2.11.0; not lasers, idiots, the saucer or paintings); it leaves the head of an animal that could kill a player near it, so that the death message shows its real name |
| Maps | [minimap](#minimap-2640-untested-in-game), full-screen map, side view (crouch), sonar with ping, death trail, death coordinates |
| See yourself from behind (2.92.0, untested) | third person by itself on anything you ride (boats and horses too), in the grip of Humbaba, the Pale Hydra, a scorpion, whip spider or whip scorpion, and in the saucer's beam. Off the mount: back at once. After a grab: when your feet touch the ground, 1.5 s at most. Back means the view of your own Minecraft settings, normally first person. The perspective button does nothing meanwhile. The camera stands 8 blocks behind on mosasaur, elasmosaur and Hatzegopteryx, about 4 on the rest. Switch: Settings > Controls & HUD |
| Night vision (on), crossbow swap, durability warning, creeper leap (Beta) | |
