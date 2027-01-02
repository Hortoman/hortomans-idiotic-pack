# Ares, the fight

**His words, the state of this fight and why it is so.** How a boss is made: [pipeline](../../knowledge/building/boss-pipeline.md). Why it is made so: [combat system](../../knowledge/building/boss-fights.md). How the body came to be, round by round: [history](history.md).

**Row:** T64 · **Status: out as 2.110.0, "Mars 3.0"** (his "Release", 2027-01-01, 23:44; the *update* is called Mars 3.0, the pack is not 3.0). Mock-tested, never opened in the game, not loaded on the official server. Waits for his test.

## What is true today

- **Bodies:** `qol:ares_1` iron (2130 health; from half on the mouth is open, inside the script that is body "2"), `qol:ares_3` naked (1030), `qol:ares_4` the newborn bird, `qol:ares_5` the chains to the walls, `qol:black_phoenix` the bird one keeps (40, 120, 260), `qol:phoenix_egg_laid`.
- **Files:** moves `tools/ares/` (packer `install.py`), `QoL_BP/mars_factory.py`, `make_exo.py`, `make_iron.py`, `make_phoenix_egg.py`; scripts `ares.js`, `factory.js`, `phoenix.js`, `phoenix_nest.js`, `phoenix_egg.js`, `phoenix_ride.js`, `exo.js`, `relics.js`, `iron.js`. Real numbers: FEATURES.md.
- **Page of his own:** [private](https://claude.ai/artifact/MVMZ2LkaUW7S8YeNthT4o2), slug `a5ec43b3-58e9-4afb-92d7-b369db185409`, made by `node tools/ares/arena/build.mjs`. The public arena has him too.
- **His first visit (2027-01-02):** the factory stands; lever dead, he looked about while hanging, no egg for the bird. Mended in 2.112.0: redstone through our iron and the lever read by itself (`factory.js`), a pose without any movement and `still` in `ares.js`, a spawn egg (`stray` in `phoenix_egg.js`), a factory of 2.110.0 laid again once (`renew`).
- **His second visit (2027-01-02):** lever works, the phoenix flies. He still turned, for about a second after he appeared: the spawn, not the pose (`born`, and he hangs from 60 blocks away now). Jump got him off the bird. Mended in 2.113.1.
- **04:53, he:** "He hadnt just spawned, he qas there then despawned and did that move". Right: `hang` in `factory.js` took away the saved Ares and hung a new one after each opening of the world. Since 2.113.2 he is found and kept (`hanging` in `ares.js`).
- **Open:** voices and songs (files from him) · fewer faces (hull 3882, guide 2500) · he and Nyarlathotep are not on the zoo's court, and have no report card there · anything his test finds.
- **To ask him:** T4.27 to T4.29 in the [questions](../T4-questions/tasks.md).
- **Handed over (2027-01-02):** the chat that built this retired at his word. Nothing is half done. What is left: his test (T3.159 to T3.162), the list under "Open", and the public arena, which still shows the Ares from before the release ([how to go on](../../knowledge/building/arena.md)). The branch `hold/ares` holds nothing that is not on main.
- **What was learned** went into the shared notes: [boss pipeline](../../knowledge/building/boss-pipeline.md#learned-on-ares-2027-01-01-for-any-boss), [boss motion](../../knowledge/building/boss-motion.md), [wings](../../knowledge/building/piece-wings.md), [mount](../../knowledge/building/piece-mount.md), [traps](../../knowledge/building/bedrock-traps.md), [places](../../knowledge/building/generation-handoff.md).
- **Where the sections below disagree, the newer one counts;** lines that say "held back", "the page only" or "nothing on main" are from before the release.

## The cocoon, the death and the bird (his order, 2027-01-01, 20:04). Points 1 to 6 built

**His words, tidied:**
1. **Map:** a complete map of Mars with everything, trails, biomes, underworld too, on the features page.
2. **Cocoon:** iterate on the armour so that he can fold up snug, like the chrysalis in his picture (the quality, not the design), when he hangs upside down, with a chain on the tail stub too. Arms flush against the chest; with the heavy front a teardrop; chest and neck fit the arms perfectly. Box 1 of his sketch.
3. **The death:** the Forgotten Abomination stops, because it is so damaged · spews blood from its mouth · falls to the ground, "in an allegory to the cruelty of bullfighting" · the back splits open · the Black Phoenix comes up folded inside its wings, which cover its head · it majestically spreads them and roars · tries to fly away, finds the shaft closed, falls · then as told before (it lies there, you look at it, it looks at the lever).
4. **Phoenix Down:** once it can escape a small shining particle falls; when it touches the ground it is a Phoenix Down, which revives as a totem does.
5. **Three separate items**, no reskin: Totem of Undying, foreskin necklace, Phoenix Down.
6. **Afterwards:** the newborn fits inside the Abomination; freed, it grows to full size, as big as the Abomination, feathered, with a long tail. It goes to the top of **Pavonis Mons** and builds a nest. Flying behaviour of its own: out of the shaft; in the wild it takes off from where it stands by rearing and beating its wings powerfully. It can lay an egg. It knows the player who saved it, and **backs carefully away from the egg under its chest** to show that he may take it.

**His answers (card, 20:20):**
- **Cocoon:** "head down, chained from three stumps, wing and tail stumps".
- **The second item:** the thing one needs to upgrade to netherite, but for **tantalum**: a Tantalum Upgrade (smithing template). "Netherite doesn't burn in lava, and the tantalum actually boosts player damage by any sword, gun, bow, whatever." So the two items are Phoenix Down and Tantalum Upgrade.
- **Egg:** hatches into a chick, a companion that fights beside you; it grows into your own phoenix, which can be ridden.
- **The freed bird** is full size at once, the next time one sees it.

**Done on 2027-01-01, 20:20 to 21:00** (mocks and pictures only):
- **Map** on the features page of main (`tools/mars_everything.py`, `images/mars_everything.jpg`).
- **Cocoon** ([hanging](../../../tools/ares/pictures/cocoon_hangs.jpg), [the armour, folded and standing](../../../tools/ares/pictures/cocoon_armour.jpg)): `dangle` in `fight.py`: head down, neck rolled in, skull on the breast between the forearms, fists on the belly, scythes shut along the flanks. Iron changed for it in `exo.hull`: nape scales twice as long as the rings, a lip of the chest over the neck; nothing gapes, folded or standing. 3982 faces.
- **Three chains:** an eye and five links on the tail stump too, in both forms (`chains.side`); blocks in `mars_factory.py` `CHAIN`. In the fight the third one drags behind him.
- **The fall** (`cut`, [picture](../../../tools/ares/pictures/cocoon_falls.jpg)): wings first, then the tail; he strikes with the nape, goes over, is thrown open.
- **The death** (`die`, 9.5 s, [picture](../../../tools/ares/pictures/death_of_the_bull.jpg)): stops, sways, coughs blood three times (events `blood` to `blood3`, `bleeding` in `ares.js`), the forelegs fold first, one last look up, then flat on the belly with the back up, ready to split.
- **Three items** (`relics.js`): the totem is the game's own again; necklace and Phoenix Down catch a deadly blow through `beforeEvents.entityHurt`. For that the pack asks for @minecraft/server 2.6.0, so for Minecraft 26.10 or newer. Necklaces made before become totems. **To see in the game:** is the damage counted before or after armour.

**His order, 21:00, tidied:** the blades cannot be seen when he is folded; he had thought of the arms as a cross over the chest, does not insist, "as long as you make it look good" · build the bird and the entire sequence, he has given all the information · first the bird of the middle size, the one that comes out of the dying creature; the big one is the same, only scaled, "so that the proportions are exactly the same as the abomination. It has to be the same size when it grows up".

**22:52, the lava, tidied:** the fall into the lava needs fixing. After his mouth opens he must **not** be completely off the rails with a huge chance of running into the lava; and when it does happen it must not be telegraphed. He **sinks slowly**, there is **a moment in which the player thinks he has won**, and then he **quickly jumps out of the lava and at once begins to charge** the player.

**22:27:** the bird's rig and proportions are the abomination's, so it gets *the same flowing walk and run as the abomination*, to be used as a mount on land as well. No claw attacks nor anything that is only for the boss.

**His order, 23:19, tidied:** build the nest on Pavonis, the egg and the **rearing** of the phoenix. The grab: **letting go is another long press; a short one chews the mob, up to twice, before it slips away. Otherwise it holds for ever.** (He asked whether the grab works in the game: not known.) The yes to 3.0 has not been given.

**23:23:** players can be grabbed too; they get free by **crouching**.

**23:30:** one wingbeat must run better into the next; the neck **reaches down** when it bites or grabs, so that it is easier to use, and what it holds must be **exactly where the beak is**. And: **"if i like the nest and rearing were ready to push"**: 3.0 goes live when he has seen nest and rearing and likes them. Until then nothing on main.

**Built, 2027-01-01, 23:20 to 2027-01-02, 00:00** (mocks and the private page; never in the game):
- **Nest** (`phoenix_nest.js`): highest point of the rim of Pavonis, laid in about 1900 blocks the first time somebody comes near after the bird is free: black stems, basalt, bones, iron from the factory, magma under the egg. He who saved it (`by`): it gets up, turns to him, backs 9.5 blocks off, bows; he takes the egg; it looks at him, rears, flies off, and is back after two minutes. Others: screamed at and blown back, no damage. Struck by its friend: a stranger for a minute. My choices: next egg after 8 days; the last words in the factory name Pavonis.
- **Egg** (`phoenix_egg.js`, `make_phoenix_egg.py`): needs fire, lava, magma or a campfire within two blocks, one day of it, half a day with two kinds.
- **Rearing:** one entity (`qol:black_phoenix`) from hen size to full size, its measures change as it grows (`CHICK`, `peep`, `patter` in `phoenix.py`). Fed (a meal lasts a day) it needs three days; stuffed every two minutes 26 minutes. Chick, fledgling at 40 %, grown at 100 % with the saddle. It fights for its owner from the start.
- **Ride:** the beat is one clip that runs round and round; the neck goes down to just under its feet; where the beak is comes from the drawing (`beaks`, `phoenix_ride_data.js`), so the prey sits in it.
- **Cheat menu,** Mars & Lasers: Nest of the phoenix, Phoenix Egg, Hurry my phoenix, Black Phoenix.
- **Page:** "5 The nest", "6 Rearing", "Ride the phoenix".

**Built, 2027-01-01, 22:25 to 23:30** (mocks, pictures and the private page; never in the game):
- **Main chain:** from his tail (`OUTWARD["t"]`) straight up to the gate, 26 pieces of body 5; above the gate it is blocks (`mars_factory.py`). The lever shuts the gate first; its last row cuts the chain and only then `wake`. He swings in the other two, they fail at 1.00 and 1.28 s, he strikes at 2.29 s and is limp 0.07 s later, neck first (`fall.py`). The 60 blocks of chain come down on him and tear off as he gets up.
- **Lava:** from two thirds of phase 2 on no rim holds him (`mad`, `rim`, `plunge` in `ares.js`): in 7 of 8 mock fights his own charge takes him in. Otherwise the last blow sends him on one last charge that ends there. Sinking 6.5 s, bar gone, 3.2 s nothing, `breach` 1.2 s, then `ram` at once. My reading of his sentence ("now completely off the rails"), told to him.
- **Flight:** second pair of wings 0.42 of a beat after the first, one wave from the skull to the end of the tail, wings that turn in the stroke.
- **Hind legs:** the bird had only a swift's little feet and could not walk as he does; it has his joints now (`LEG` in `species.py`), laid back in the air. Walk, trot and run are his own numbers (`gaits.BULL`).
- **Ride:** `phoenix_ride.js`, entity `qol:black_phoenix`, in the cheat menu under Mars & Lasers. One blow measured at 60 % of a rocket, both 101 %. Bite 28, five ticks after the tap; held longer than 7 ticks it grabs, 1 damage, nothing above 260 health, no players; the next tap lets go (my choice: on a phone nobody can hold that button and steer).
- **Page:** a lava ring, the gate, "Ride the phoenix" with sheep (`arena/ride.js`).

**22:26, the release, on ONE condition:** *if he likes the animation* (the new hanging, fall, flight), Ares and Mars go live as **3.0**; then all information is brought up to date and everything irrelevant or out of date is removed. Until he has seen it and said yes: nothing on main.

**His order, 22:24, tidied** (the chains, the landing, the flight, the mount):
- **Main chain:** the one on his tail goes **up to the ceiling**, not to a wall. It breaks **because the lever shuts the pit's gate, and the gate cuts it**; then the other two give way under his weight.
- **Landing:** he strikes completely solid, and then the neck stands out oddly. Quicker, one thing into the next, so that it looks like going limp.
- **Flight:** better; more flowing, like a dragon, for the bird is to be a **mount**.
- **Mount:** glides just like the Titanopteron, the same kind of control, and it can **add momentum by leading the wings**: the wings beat **in pairs**, a first and a second beat, **each half the push a rocket gives a player with elytra**. A bit quicker than elytra. **Jump button = a beat.**
- **Use button = bite**, a really big one. **Tapped** it is a bite: considerable damage, has to be timed. **Held** it is a **grab**: the first mob it runs into is taken and carried off; barely any damage. So one swoops down, takes a mob and flies away.

**His order on the hanging, 21:56, tidied:** the chains have to **reach the walls** · he hangs **pretty high up**, so that it is a big fall · he **falls like a solid stone**, shut; then he goes **limp on his side**; **and that is when he wakes up**. What he saw opened before it reached the ground and hung far too low.

**His look at the ending on the page, 21:51, tidied** ("in general really cool and pretty"):
- When it pops out its wings shall **cover its head like an angel's**; it spreads them **while** it roars.
- Flight: too slow and even. **Bursts of speed, from the first flap on**; each flap has weight; **the body pulses** up and down with the wings, as in birds and fish; quicker altogether.
- **Tail:** too twisted; at the start it takes seconds to straighten.
- **The lower wings walk:** on the ground it goes on its wrists, in the stance of the Abomination.

**His order on tantalum, 21:41, tidied:** make both, armour and weapons.
- **Armour = Martian exo armour** (Terran exo armour may come later): each piece gives **+1 damage**, whatever one fights with.
- **Upgraded weapons:** **+2 over netherite**, but not immune to lava.
- **Upgraded tantalum guns:** a boost to what they can do (their ability); more damage they get only from the armour.

**Built, 21:45 to 22:00** (`exo.js`, `make_exo.py`; mocks only): suit, sword and axe out of diamond or netherite, guns keep being themselves and get a mark. **Not through the game's own smithing screen:** Bedrock takes nothing but a netherite ingot there as third item (MCPE-191386). Instead: the Tantalum Upgrade in the hand, tap a smithing table, pick; costs the upgrade and one ingot; enchantments, name and wear stay. My choices: the upgrade can be doubled with seven ingots and an iron block; the ability is ready in 0.6 of the time, reaches, throws and pierces more, its damage stays; the chocolate hose (fed with poop, not tantalum) cannot be upgraded.

**Built, 2027-01-01, 21:00 to 22:20** (mocks, pictures, the private page; never in the game):
- **Hanging** (`fall.py`, `wall_chains.py`; [in the chamber](../../../tools/ares/pictures/hangs_from_the_walls.jpg)): 17 blocks over the floor, arms crossed, scythes in a V. Three chains a third of a round apart go to the walls: one body of their own (`qol:ares_5`), for a chain of blocks cannot run aslant; the old chains of blocks are gone from `mars_factory.py`.
- **The fall** ([stone](../../../tools/ares/pictures/the_fall.jpg), [limp and awake](../../../tools/ares/pictures/limp_and_awake.jpg)): left, right, tail give way; 1 s of free fall without moving anything; strikes with the nape, goes over as a lump; then the neck runs out and the skull sags to the floor; 2.5 s of nothing; then the upper scythe comes up, over and into the iron, and he heaves himself up. `points.py` knows his outermost points, so that he lies on the floor and not above it. The long chains swing against the walls and stay there.
- **The back opens** (`rip.py`): his hide is parted along the spine, three flaps a side, raw inside, a hollow with broken ribs. Clips `split` and `husk`; the carcass loses its health bar (`qol:dead`) and lies there until the bird has flown.
- **The Black Phoenix** (`tools/ares/phoenix.py`, `scripts/phoenix.js`, `qol:ares_4`; [veiled](../../../tools/ares/pictures/phoenix_veil.jpg), [on its wrists](../../../tools/ares/pictures/phoenix_on_its_wrists.jpg)): newborn half his scale, grown (`qol:grown`) exactly his scale, the same skull and trunk. Comes out with its wings over its bowed head, tears them open with the roar; flight in blows (`thrown`), 28 blocks a second on the first; the lid; the fall; lies there; trust after 15 s of being looked at, 100 s if not; stands up on its wrists, looks at the lever, walks to it; struck: throws itself back, trust from nothing again (my choice). Lid open: shakes itself, flies, and lets a spark fall that becomes the **Phoenix Down**, and the **Tantalum Upgrade**.
- The factory knows a state "bird" between fight and final; whoever leaves finds it lying there again.
- Tests: `phoenix_test` 28, `exo_test` 29, `ares_test` 43, `factory_test` 20.
- **Private page "Fight Ares":** buttons "0 In his chains" and "4 The end".
- **To see in the game:** does the boss bar come with the spawn event, are the long chains drawn when one looks away from their middle, how the armour sits, whether `damage` may be raised in `beforeEvents.entityHurt`.

**His sketch** ([picture](../../../tools/ares/pictures/his_sketch_ending.jpg)), as I read it: stops (head sinks, legs fold) → spews blood (neck bowed, a pool) → falls on his belly → a long slit opens along the top of the back → from the front: his head on the floor, the split a V between the shoulders, in it the wings closed like a bud of three leaves → roar: the bird stands up out of the V, neck in an S, wings wide → tries to leave → fails. Box 1: the folded form.

## The rusting iron and the factory (2027-01-01, 17:10)

**His order, tidied:** build the factory from his three pictures, on Mars · rusting iron cubes, and waxed ones, like copper, first the blocks, then the build out of them · the boss hangs limp from the chains, from the ceiling of the chamber at the bottom · a ring of molten iron: it flows out of a giant crucible, parts into a ring round the arena, comes together again and leaves on the other side · a mechanism that opens the pit by redstone when the final phase starts.

- **Blocks** (`make_iron.py`, `iron.js`, `tests/iron_test.mjs`): plating, riveted, grating, girder; clean, stained, rusted, corroded; each also waxed: 32. Stonecutter: one iron block gives eight; any form into any other. Honeycomb waxes, an axe takes off wax, then one age after the other. Near water they rust four times as fast, on dry Mars four times as slowly (my choice). Vanilla iron never rusts. The museum of the zoo does not show them yet: `make_zoo.py` at the release.
- **Place, moved** (his order, 17:53: "further from the temple, like on a steep cliff near hellas or the other smaller depression in the southeast"): the smaller one is **Argyre**; its south wall at mx 4991, mz 3340 is the steepest of both basins, 69 to 138 within 16 blocks (Hellas: 55 at most). 1350 from the landing in a straight line, about 3000 by trail. The hall stands on the crest, its round end hangs over the basin.
- **Turned:** the cliff falls north, the building is drawn with its round end to +z: land read and blocks written turned by 180 degrees (`load`, `away`, `turned` in `mars_factory.py`). `mars_spots.js` `FACTORY` keeps caves, tubes, landforms and the deep away from it.
- **The quarry** (my choice): the basin's floor lies above the arena, so the iron falls into a round hole they dug at the foot, 41 deep, with one road winding down its wall.
- **Build** (`mars_factory.py`, 59 pieces, 169 000 blocks, `tools/factory_view.py`, `tools/ares/in_factory.py`; [the cut](../../../tools/ares/pictures/factory_cut.jpg)): hall floor y 130, 113 long with two galleries, broken roof, presses, chimneys, a round end over the canyon · shaft 24 wide with a ramp in rounds, control room, room of his empty moulds · chamber 84 wide: crucible in the north, ring 5 wide, gallery, two bridges, five stumps to ram into, out through the foot of the cliff into the quarry.
- **Proofs:** one can walk from the land to the arena and back, to every room and chest; no lava has an open side; nothing stands where he hangs.
- **Two seals, one lever** (**his decision**, 2027-01-01: "the same lever closes the pit too, the double containment system by its captors"): the chains and the lid over the shaft. The shaft stands open when one arrives. First pull: the chains let go of him and the two leaves draw shut. While he lives: "The seal holds." In the last phase the next move of the lever lights 16 lamps one after the other up to the lid, and the leaves draw apart: the way out for the Black Phoenix (**confirmed by him**: the lid is the pit he meant). Nothing but the lever wakes Ares, neither coming near nor hitting him.
- **People are never locked in:** the ramp passes beside the lid (proved with the lid shut). If everybody dies or leaves: lever up, lid open, he hangs there again.
- **Ares** (`hang` and `cut` in `fight.py`, `hangHere` and `wake` in `ares.js`): the chains snap, he falls, lies, roars. Beaten in iron he goes down in the molten ring and bursts out of it naked.
- **How** (`factory.js`): lever on the console in the south-east, a real circuit, any redstone counts. Last phase = `arm()`, today called when the naked one lies still, for the bird is not built. The leaves are moved by the script, not by pistons: a piston pulls one block, the opening is 17 wide.
- **Tests:** `tests/factory_test.mjs`, 20 ok. Mocks only. **To see in the game:** does lava placed from a file stay where it is, do iron bars join, does the custom component tick, how dark is the shaft, is 166 000 blocks too much for his phone.

## Steel 3, and real rust (2027-01-01, 16:33)

**His words, tidied:** "I like 3 but with better rusting, investigate on rust".

- **What real rust does** (studies of rust layers on steel, notes of inspectors and of model painters): it lies in layers, grey to black inside (goethite, magnetite), orange outside (lepidocrocite); it is spotty; it sits at lower rims, edges and crevices, and where it is it holds water and goes on; it flakes; water carries it down in streaks; some steel stays clean.
- **How it is painted** (`naked.oxide`, `naked.traps`): ONE field says how far a place has gone, and all colours follow from it: clean steel, brown breath with single points, thin orange front, thick brown scale with pits and fallen flakes, black heart. Hollows, lower rims and seams go further, ridges stay bare and bright, streaks begin under the seams.
- The same rust is now on everything he has of iron, in both forms: fists, caps, chains, pistons. The helm is darker, to go with the body.
- Steels 1 and 2 are gone from the page; their shapes are still in the code (`armour.LOOK` 1 and 2).
- **Quick trial:** without hide and skull the hull draws in 15 seconds instead of 6 minutes: replace `naked.onehide`, `lining`, `sleeve`, `head_`, `legs_` and `armour.beak_` by nothing, then `exo.hull()`, paint, `shot`.
- Both pages show it. 3884 faces, sheet 2.5 MB: still to be trimmed. Never in the game.

## The end of the tail, and three versions of the steel (2027-01-01, 15:47)

**His words, tidied:** the end of the tail does not look the same; in both forms it has to be burned or capped in iron · the armour looks better, but try three versions, in case one is better still.

- **Tail** (`naked.tailend`): one cap of cast iron over burnt flesh, the same in both forms, like the stumps of the wings.
- **Three steels** (`armour.LOOK`, `exo.shell`): **1 deep folds** (every second corner nearly twice as deep), **2 spikes** (each piece has a waist and opens like a bell, the points stand free), **3 black keels** (few sharp ridges, a real hollow of two faces between them, darker, bright edges; my recommendation). Shoulder, hump and cheeks are hollowed in all three. 3774, 3882 and 3864 faces.
- Draw one: `LOOK=1 python3 moves.py hull write` writes `models/game/hull_1`. The pack model `hull` is version 3 until he chooses; then copy the chosen one to `hull`, set `LOOK`, run `install.py 1:`, remove the others and the row of buttons in `tools/ares/arena/build.mjs`.
- **To see:** the private page "Fight Ares" has a button for each; picture `tools/ares/pictures/ares_steel_versions.png`. The public arena still shows the steel and tail of this morning until he has chosen.
- He chose 3 (16:33, above).

## New moves, one bar for the iron, hollow steel (2027-01-01, 11:04 to 11:50, he was asleep for most of it)

**His words, tidied:** armour less flat, more concave and angular, a better texture · phases 1 and 2 in one health bar, the mouth opens half way · the tongue is a grab that goes on into chewing · all moves made anew as with the other bosses · whatever rears up stamps like a sauropod · "the scythe should only move up and down relative to the forearm, to swipe the ground the arm needs to pivot, not the blade" · "iterate on the animations and movement for a while".

- **Steel** (`exo.py`, `armour.py`): every shell is fluted, ridge and fold by turns, rims run out in points; light bends inwards, ridges are bright and chipped, soot and rust sit in the folds, two engraved lines. The cheek is hollow under the brow. 3733 faces: too many, still to be trimmed.
- **One iron body** `qol:ares_1`, 2130 health; at half he rubs the pistons off (`qol:dress`, clips `o_*`, layers `open_*`), same bar. Inside the script that is still body "2". Naked `qol:ares_3`, 1030.
- **Blows** (`blows.py`): blade is a hinge; sweep, chop, backward blow, reap, stab come out of shoulder and elbow and run into each other (`boss_flow.js`). The heavy lifting takes .10 to .15 s longer than it did.
- **Rearing** (stamp, roar, bursting out): slowly up, tail as third leg, elbows behind, then he falls on two pillars, the ground goes up in a ring.
- **Tongue:** sinks back, quite still, all of him fires; reels you in, four bites, throws you; with 8 health or less you are swallowed.
- **Drawn again:** running into a wall (rump comes up, sits dazed, shakes his head), struck off balance, leap, gallop rocks more, out of breath.
- **Two faults found by measuring jerks** (joint acceleration, every move): bones blended by the hand's position made the elbow jump over and the blade with it (now both bones turn the short way, `moves.between`); curves ran on past their last key, so the naked one's jaw once swung right through his skull (now `fight.held`).
- **Odds** (made-up players): good one in best armour wins 50 of 80, in diamond 4 of 80, everybody else loses; a warden mostly loses. After the mouth opens 41 % of his moves are charges.
- **Tested:** mocks and both pages only, never in the game. Nothing on main.
- **Open:** average players last only 50 s (other bosses: about two minutes); the page cannot show whether the new steel is what he means.

## The fight, as he told it (2027-01-01, 02:20, tidied)

**The names of the phases** (his, 02:23; since 11:04 the first two are one body with one bar): **1 War Engine Ares · 2 Runaway Ares · 3 Forgotten Abomination · 4 Black Phoenix.**

**What it means:** a forgotten weapon, left behind by masters long gone, that could never die, found by a player who helps it **without knowing**.

**Place:** he hangs by the stumps from chains in the middle of a giant room at the bottom of the factory. A shaft joins that pit to the rest of the factory.

| Phase | What he is | What he does |
|---|---|---|
| 1, armour | fully armoured | gathers a lot of speed and tries to **ram** you; if you get out of the way he rolls and turns, for he only wants to get at you, **even if it harms himself**. Like some monsters of Monster Hunter, and Darkeater Midir |
| 2, helmet open | **forces his own helmet open with his claws** | the blows we already have (scissor, harpoon, reap) come in between the moves of phase 1. **A grab:** he skewers you on one claw and **throws** you if it does not kill, **chews** you if it does |
| 3, naked | loses the whole armour; lava, or bashing the walls: he is not sure | at the end he **fakes his death**; the player believes it |
| 4, the original form | his back opens, **like a phoenix, and the original form flies out** ([species](#what-he-was-before-his-words-2027-01-01-0155-tidied)) | he wants ideas; "pretty straightforward and clean" |

**The end: nobody dies. His last word on it (card, 02:22); it replaces a fight against the bird:** the Black Phoenix **tries to leave by the shaft, finds no way out, slams into it and falls**. There it lies **like a destitute, wet bird, turned to you**. **The longer you look at it instead of attacking, the sooner it understands** that you are not there to hurt it; then it begins to look **at a lever**. The lever opens a **system of pistons in the shaft**. It looks up, looks at you, flies away, and **in the middle of its flight two items drop**.

- **Two items for every boss** from now on (his wish); which two here he does not know yet. Invent nothing.
- **Blind**, as Ares is. It turns its head to you and listens.
- **Hit it while it lies there:** it flinches, then leaps back screaming. (Mine, to be asked: does its trust start again from nothing?)
- **The armour goes both ways:** his ramming cracks it on the walls in phase 2, molten metal finishes it, he tears off the glowing plates.
- My eight ideas for a fight against the bird (clumsy flight, stoop, falling feathers, updraft, tail grab, chains, last iron, mercy) are **not taken**; the mercy lives on in his ending.

## The fight stands, phases 1 to 3 (2027-01-01, 09:10; his order: "Start building the fight")

**Play it:** [private page](https://claude.ai/artifact/MVMZ2LkaUW7S8YeNthT4o2), slug `a5ec43b3-58e9-4afb-92d7-b369db185409`, made by `node tools/ares/arena/build.mjs`: the real script, kit, models and moves. [Picture](../../../tools/ares/pictures/fight_1.jpg). **Never on the public arena without his word.**

**Files:** moves `tools/ares/fight.py`, packer `tools/ares/install.py` (`2:butt,ram` for a few), script `QoL_BP/scripts/ares.js`, tests `QoL_BP/tests/ares_test.mjs`, `ares_card.mjs`. In the game: Boss Tests, page Ares. Ids `qol:ares_1..3`, health 400 / 440 / 400.

| Phase | Moves |
|---|---|
| 1 | ram, headbutt, blade left and right, both fists, drop, back, leap |
| 2 | the same, with an open mouth: bite, tongue, both blades, the stab; **43 % charges** |
| 3 | all of it, and the frenzy |

- **Ram into a wall:** he lies there and it costs him 7 % of his own health. That is the trick of the fight.
- **The stab:** he lifts you on the scythe and throws you; with 8 health or less he swallows you.
- **Changes:** 1 to 2, he rubs his face on the ground, claws the pistons off and roars (8.4 s); 2 to 3, he falls, still biting, silence, then bursts out naked (7.5 s). Nobody is hurt meanwhile.
- **Tried only in mocks and on the page**, never in Minecraft. All of `ares_test.mjs` ok; every blow hits who stands still (67 to 100 %); ways out 2 to 9 of 12, fewest at both fists.
- **Missing:** the room on Mars, the lava pit and the corner he cuts (now he topples where he stands), the chains that hold him, the lever, **the whole ending with the bird**, songs and voices, the general boss tests, the number of faces (hull 3525, naked 2721, guide 2500).

## Twice as big, and he moves like an animal (2027-01-01, 11:40). Newer than every section below

His orders: 10:21 "very stiff movement. Look up animal kinematics and give it a hippo or rhino gait that is fluid and reactive to its moves and AI behaviour like other bosses" · 10:27 "make naked Ares have a more bovine gait" · 10:33 "needs to be like twice as big and do things like fall and slide while aiming at the player with its mouth during charges because it's so massive". [Picture](../../../tools/ares/pictures/fight_2.jpg).

- **Size:** `SIZE = 2` in `install.py`: the drawings stay as they are, joints, roads and paces grow, the game draws him twice as large; `SLOW` makes moves and gaits 1.15 to 1.55 times as long. 17 blocks long, 6 high. Every range (`at`) measured anew.
- **Gaits** (`tools/ares/gaits.py`, sources in its head): steel: **walk of a rhino** (foot after foot), **trot of a hippo** (diagonal feet almost together), **gallop of a rhino**. Naked: **a bull**: hips that drop, head hanging and nodding, stiff back that rocks, tail up. Rise, pitch and roll are worked out from which foot carries how much.
- **The engine** (`boss_kit.js`, only for who asks): `acts.trot` a third gait; `S.surge` his weight goes on when he starts and brakes; `S.gaze` the head follows you up to 48 degrees and **bites where it points** (953 of 953 ticks nearer to you). Ares now also has what the others had: turning on the spot with steps, leaning into bends.
- **Blows:** neck, skull and tail swing after (`loosen`); shoulder blades go with the arms.
- **The spill** (`spill_l`, `spill_r`, `again` in ares.js): a charge that misses: in 40 to 55 % he goes down and slides on his belly, a third of it towards you, turning after you, three bites; into a wall it costs him 7 %. Otherwise he skids and comes again. The charge bends after you (`BEND`).
- **Trampling** under his belly. The made-up players of the arena stand 6.2 blocks from him now, not 3.2, which was under him.
- **Odds, 40 fights, mock:** good in best netherite 19, average 2, hit and run 1, careless 0, good in diamond 0. Before the last change of charges: two good 38, four good in diamond 12 (too often); one warden 23 of 30 for him, two wardens 0; he beats the wither and Humbaba every time. Fights last 140 s, 3 to 4 walls each.
- The arena page shows leaning and gaze for every boss that has it.
- **Open:** nobody has seen him in Minecraft; the pit must be built for 17 blocks (court 30 to each side is just enough); four in diamond; `nyar_test.mjs` "and spits it out again" failed before this too, not ours.

## Tuned (2027-01-01, 10:10; his order: "Tweak moves iterate"). Newer than the two sections below

Health 647 / 693 / 647, `harm` 2.5, `beasts` 1.9, `crowd` 1.7, `cancel` 0.39 / 0.65 / 0.9. 40 whole fights each, mock:

| Player | wins before | wins now | the other three |
|---|---|---|---|
| good, best netherite | 37 | **18** | 20, 18, 17 |
| average, best netherite | 13 | 4 | 11, 7, 3 |
| hit and run | 18 | 1 | 0, 3, 4 |
| careless | 14 | 1 | 17, 4, 8 |
| good, diamond | 10 | 0 | 0, 0, 0 |
| two good | 40 | 29 | 37, 30, 32 |
| four good, diamond | 39 | 6 | 1, 2, 2 |

Ares wins: one warden 40 (was 3), two wardens 2, wither 0, Humbaba 40, hydra 36 (4 open), Nyarlathotep 2 (20 open, 18 lost).

- **Why he was weak:** `acts.reach` was missing, so `S.late` never carried a blow after who stepped back. `install.py` measures it now. **Not for the ram:** with it he brakes in front of you instead of running past.
- **New moves:** `skid`: a charge that missed slides, whips round and comes again, 1 / 3 / 1 times in a row (`RUNS`, `again` in ares.js), then he is spent. With an open mouth the headbutt comes twice, the second from below, and the fists come down twice, the second a stride further.
- Charges in phase 2: 46 % of his moves.
- After a change of blows always run `practise.mjs` first: the good player must know them, or the odds lie.
- **Open:** four in diamond win a little too often (6); Humbaba never beats him; the wither still does.

## In the arena against everybody (2027-01-01, 09:35; his order: "run it against players and wardens and allat")

On the [boss test arena](https://claude.ai/artifact/SRpki41xN9stGQeUBHLJ3U). 40 whole fights each, mock.

**How often the player beats the boss:**

| Player | Ares | Humbaba | hydra | Nyarlathotep |
|---|---|---|---|---|
| good, best netherite | **37** | 20 | 18 | 17 |
| average, best netherite | 13 | 11 | 7 | 3 |
| hit and run, best netherite | 18 | 0 | 3 | 4 |
| careless, best netherite | 14 | 17 | 4 | 8 |
| good, diamond | **10** | 0 | 0 | 0 |
| two good, best netherite | 40 | 37 | 30 | 32 |
| four good, diamond | **39** | 1 | 2 | 2 |

**How often the boss wins:**

| Against | Ares | Humbaba | hydra | Nyarlathotep |
|---|---|---|---|---|
| warden | **3** | 40 | 14 | 26 |
| wither | 0 | 40 | 40 | 0 (all open) |
| ravagers, golems, zombies, skeletons, the zoo | 40 | 40 | 25 to 40 | 29 to 40 |

Ares against Humbaba 36 or 37 of 40, hydra 36 (4 open), Nyarlathotep 2 to 0 (12 or 26 open, the others lost).

- **He is too easy**, against his rule that all bosses are almost equally hard: fights last 80 s, the others' 145 to 185; the steps back of `known.js` get a player out of nearly every heavy blow. Not tuned yet, asked him.
- Repaired: his grab picked up other bosses; they are too heavy now.

## How one phase becomes the next (his words, 2027-01-01, 07:37, tidied). Newer than the table above; where they differ, this counts

- **Phases 1 and 2 use the same model.** What changes is the mouth: the pistons that keep it shut.
- **1 to 2:** he rubs his face on the ground like a dog, which breaks the pistons of the jaw, then claws at them until he has torn it loose, and **roars**.
- **Phase 2 is mostly charges.**
- **2 to 3:** during a charge the player steps out of the way, he tries to cut the corner too close and **falls into a pit of lava**. He does not care: **still falling, he goes on trying to bite**. Phase 3 begins after that.
- **3 to 4:** after he dies, a **gash opens in his back** and the Black Phoenix rises out of it, slowly; **slowly and with majesty it spreads its wings**, tries to fly away, but the way out is blocked and it falls to the ground.
- **The end:** pathetic, it looks at you with fear and **yells if you come too close**. Only after you have proved you are no danger does it calm down and begin to point at the mechanism that opens the shaft.
- **He also wants the model of the black bird polished** before it goes in.

**His answers (card, 2027-01-01, 07:50):**

- **The fall:** only once he is weakened; before that he skids to a stop at the edge.
- **2 to 3:** silence after the lava, you think it is over, **then he bursts out of it**, already naked.
- **Hit the bird while it lies there:** in his words, "It yells and scurries flying a distance away". (Whether its trust starts from zero he did not say.)
- **Place:** the factory stands **on the surface of Mars**; the pit where he is stored is **deep below it**.

Reading of mine, to be confirmed: "its patterns should mostly be charges" stands beside the fall into the lava, so I take it for phase 2.

## What kind of boss he is (his words, 2027-01-01, 08:23, tidied). Counts for every move from now on

**The most blindly violent boss so far, self-destructive in its will to flatten, as it was built that way through trauma.** So: every blow carries his whole weight, he falls after it, hits the ground with his chin, bites over his own blade; he never guards himself and never backs off. He does not hate you, he knows nothing else. That is what makes the frightened bird at the end hurt.

- **The mouth opens 70 degrees**, very uncanny. Only once the pistons are blown: in phase 1 they hold it (26 at most).
- **The grab:** he stabs you with the scythe and throws you; **if your health is low enough he simply swallows you**.

## His words (2027-01-01, 00:35), tidied

- The last of the four bosses before the Demiurge: **the war engine Ares**. An organic creature, seized by an ancient civilisation and turned into a biomechanical engine of war.
- Four-legged. **One long scythe for a hand;** he walks on the back of the hand and the wrist, like an anteater or a pterosaur.
- Head: bony, **no eyes**, full of ridges and processes, vaguely draconic; some ridges hint at an eye, but there is none. Sharp hooked beak that works like scissors: **no palate, no gums, no sides, only one jagged edge in the middle**, or a single row like a Thylacoleo's.
- The arms were **butchered to carry metal claws**; he was born with claws of his own. **Cauterised stubs where wings were, capped with iron.**
- Loose flaps of hide, wrinkled texture.
- **First the naked body; armour goes over it later** and hides in phase 1 what he is; in the fight he turns out to be alive.
- The metal: **bulkier, smoother, like a barracuda:** the steel maw does not break the outline while shut; when it opens at last, the sharp beak is inside.
- Named as inspiration: the daggerwrist of Darwin IV (body), Snaiad (beaks), Eva 01 and the living armour of Fullmetal Alchemist (armoured phases), Darkeater Midir (how the fight feels). **Inspiration only: Ares stays an animal of our own**, no copy of any of them. His three pictures are not in the repository.

## His answers (2027-01-01, card)

- **Body:** he is sharing **sketches of his ideas**; wait for them before round 2.
- **Armour: Martian,** "that's why he's Ares". Perhaps a war engine Terra later: only noted, not ordered.
- **Losing it, three steps:** whole machine; cracked, with flesh and beak showing; then he tears the rest off.
- **Place:** hangs in chains by the caps on his stubs, in a buried arsenal that is an **abandoned factory**, inspired by the one in Code Lyoko; stored away there by masters long gone. You cut the chains. Ours in plan and detail, no copy.
- Still to ask: songs, how he ends and what he leaves, once or again, size (six blocks now).

## His sketches (2027-01-01, 00:54), as read

Not in the repository; their outline of the head lives on as numbers (`SKULLLINE`, `JAWLINE` in `naked.py`).

1. **Shape:** one arched back from neck to tail, almost no neck, head nearly half as long as the body and carried low, heavy arms straight down with the blade flat behind, small hind legs, short thick tail.
2. **Head:** lump on the crown, drooping tip with **two points**, jaw that hooks up, **the nostril goes right through** from one side to the other, **tongue like a woodpecker's**: long, straight, barbed.
3. **Armour, broad concept:** smooth spearhead with a short jagged mouth line, tall riveted sleeve over the arm, plates over one another behind; **head crack:** the steel opens and the real beak is inside.
- **On my first skull (01:11):** it should "have these curves and not be so angular and discordant, one smooth shape". Rule for this head: no struts, no spikes, no cracks for show.

## What he was before (his words, 2027-01-01, 01:55, tidied)

"Imagine how it would have looked when its species was once in full splendour." The front claws and the wing stubs would have been **four wings**, and the legs basically residual: an animal **like a swift**, a bird that almost never touches the ground because of its long, strong wings. **Feathers all over, black, a long swirl of a tail.** They cut two wings, changed the other two for claws and **peeled its face off**. That is why he looks as he does.

Built: [`species.py`](../../../tools/ares/species.py) on the same skull, trunk and wing roots, [portrait](../../../tools/ares/pictures/species.jpg); 1735 faces, 54 bones, moves `fly` and `glide`; on his page as "Before the capture". Mine: it is blind too (the skull has no eye), crown feathers, a little blue oil in the black, a dusty red sky. **Whether it ever appears in the game is his to say.**
- **Exo suit, drawn again (his words, 2027-01-02, 05:10 to 05:21):** the look of Ares, protection of diamond, netherite stays for defence; teeth only as the painted mouth of a war plane, round the sides too, and very muted, like those of Ares (05:43, **after 2.114.1, not released: he said do not push**); raised plates that overlap as in Berserk (the effect, not that suit). All in `make_exo.py` (`volume`, `mouth`), models `qol_martian_exo_*.geo.json`. Mock and drawing only.
