# Ares, the fight

**The plan and the state of this fight.** How a boss is made: [pipeline](../../knowledge/building/boss-pipeline.md). Why it is made so: [combat system](../../knowledge/building/boss-fights.md).

**Row:** T64 · **Status:** station 2, bodies: naked body, **round 11**, good enough for him to order the armour (2027-01-01, 04:40); **phase 1: the hull; he likes the shape of the armour (06:22); its new steel waits for his look**; the living species: "looks great". **The whole fight is told, below.** Lives on the branch **`hold/ares`** (notes too): "do connect but dont merge to live until specified" (00:56). Never opened in the game.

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
- **Map** on the features page of main (`tools/mars_everything.py`, `images/mars_everything.jpg`), with a line that trails, camps, signs and factory come later. The pack itself stays held back.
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

**Still to do:** voices and songs · fewer faces · at the release: FEATURES.md, zoo list, guide.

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

## Round 5, naked (2027-01-01)

[Picture](../../../tools/ares/pictures/round_5_naked.jpg). His order: better textures; more muscular, the skin so loose that where its own weight draws it tight the muscles show; fewer faces, the detail into the paint; less bulky, the hanging skin too.

- **2452 faces** (was 2809, guide 2500), sheet 1024 x 1024. Belly drawn up, back line as he drew it; flaps about half as long.
- **Tight and slack** (`hide_at`): on top and over what stands out the strands of the muscle, cords and veins show; below and behind the joints it hangs in folds.
- From the story, mine: **plucked** (rows of pits, broken quills, a few feathers they missed), a **raw torn rim where the face was cut off**, a **docked, burned tail** with the bone showing.
- Flaws left: dark creases before and behind the shoulder, small slivers of light under the breast, folds on the upper arm a little pixelated.

## Round 6, naked (2027-01-01)

His word: "looks a bit like he's covered in chocolate or mud". Cause: brown shade on brown skin, brown blots, a wet shine. Now [a plucked bird](../../../tools/ares/pictures/round_6_naked.jpg): rose and cream, yellow fat, slate where the black feathers grew, **shade rose and violet, never brown**, raised goosebumps, dull.

## Round 7, naked (2027-01-01)

His word on round 6 (02:23): "skin looks much better, especially the goosebumps", but the textures were cut off at the edges of the boxes; he wants it smoothed out **completely, like a single continuous texture**. Now [one skin](../../../tools/ares/pictures/round_7_naked.jpg). Measured as the page shows it at rest: the colour jumps by 6.5 from face to face and by 6.7 over the same way inside one face (it was 12.7 against 6.2). 2485 faces. How: [clay-heads](../../knowledge/building/clay-heads.md), "One skin without edges". Still to see: the shoulder and the thigh keep a visible outline where the piece ends, because that is the shape, not the paint. Not opened in the game.

## Round 8, the head (2027-01-01)

His word on round 7 (03:01): "now you just need to polish the head", with a standard of quality and texture **equal to or greater than the hydra's**. So the body waits for nothing more but his word after the head. [The new head](../../../tools/ares/pictures/round_8_head.jpg), the shape he called great untouched: black horn on the cutting end, worn through; old bone, dark in each hollow; seams, nerve holes, a few cuts of the knife; flesh left at the joint and below; blood that runs down; the cheek is torn ropes of muscle; the hide ends in a peeled, turned-over rim; the tongue grey and violet; the nostril a clean hole right through. 2475 faces, one sheet of 1024. The blind hollow stays a shadow: with red in it, it read as a gouged eye, and he never had eyes.

## Round 9, one hide (2027-01-01)

His word on round 8 (03:13): blend the textures a bit more; he still sees where plenty of boxes begin and end, and plenty of the textures look low-fi. Right on both. [Now](../../../tools/ares/pictures/round_9_naked.jpg) neck, trunk, tail, arms, thighs and shins are **one single mesh** cut from the sculpt (`onehide`), no longer tubes pushed into each other; the old limbs lie below as a lining for when a joint opens. The sheet is 2048 x 1024 like the hydra's, left and right share their paint, so the skin has some twice as many points and the head more as well. About 2500 faces. Feathers lie on the skin; the black quill stumps are gone (they read as slashes); goosebumps are round. Not opened in the game. What a big swing of an arm shows at the joint is to be looked at again with the real moves.

## Round 10, the joints (2027-01-01)

His word on round 9 (04:02): "muuuch better"; now the other things, like the corners of the mouth and the neck, which are made of parts that clip when moving. [Now](../../../tools/ares/pictures/round_10_naked.jpg): the neck is a sleeve of six short rings (it was three stiff blocks) and takes 45 % of every turn of the head; the cheek is two sheets of muscle in circles round the joint of the jaw, one on the skull, one on the jaw, that slide past each other; the throat is one closed pad of flesh and the jaw comes out of it; shoulder, elbow, hip, knee and root of the tail have a piece of hide that turns half as far; balls of flesh in the sockets of shoulder and hip. 2445 faces, 52 bones. Still to see: in reap, arms right up, folds and ragged edges at the armpit and the hip. Not opened in the game.

## Round 11 and the armour (2027-01-01, 04:40)

**His words, tidied:** take a deep long look and fix all that is left: the tongue too far out, the corners of the mouth still too big and slipping, the wrists missing, and so on. Then **the snug armour: protected neck, heavy cast iron like the iron caps on the stumps, the wrists and the blades; heavy angular armour like Spartan armour from Halo, Eva, Gundam; a bit grey and cold iron.** (Inspiration only: ours copies none of them. Grey and cold takes the place of the red "Martian" of before.)

- **Naked, mended:** the tongue is six lengths one in the other, hidden at rest, and reaches as far as before; the corner of the mouth is small, lies between skull and jaw, and its pattern knows only the distance from the joint, so nothing is seen to slip; cuff, hinge and knuckles of the iron hands are closed castings (they were hollow, one looked right through).
- **The armour** ([picture](../../../tools/ares/pictures/armour_1.jpg), `armour.py`, 2383 faces, 56 bones, one sheet of 2048 x 1024): big flat-faced castings worked out on the sculpt itself, each on one bone; six rings on the neck like a lobster's tail, three bands over the throat, a keel of seven pieces along the back, a helm without eyes with a ragged edge of the mouth; the tight black suit shows only in the gaps. The bones `mask` and `jaw` carry the helm, so that phase 2 can force it open.
- Tried and thrown out: many small riveted plates (an animal hung with crates); bolts on every plate; square frames on the plates (temple carvings).
- Still to come: how the helm is forced open (phase 2), which pieces break off first, the glowing plates of the molten metal.

## Three exoskeletons to choose from (2027-01-01, 05:43)

**His words, tidied:** make some versions in which the armour makes more sense: **fewer plates, more of a mechanical exoskeleton**; he will choose which direction to go from.

[The three](../../../tools/ares/pictures/exo_three.jpg), all in `exo.py`, all moving, all in the same cold cast iron:

| | What it is | Faces, bones |
|---|---|---|
| 1 Frame | an open cage: a rail along the spine, hoops, a girder along every limb, a hinge at every joint, few pistons | 3649, 78 |
| 2 Hull | a sealed machine: one casting for each part, sleeves that run into each other, ball turrets at shoulder and hip | 2610, 64 |
| 3 Rams | hydraulics: thick ribs on a spine of blocks, cuffs on the limbs, pistons where muscles would pull, two on the neck | 3776, 94 |

The pistons are real: barrel on one bone, rod on the other (`ram`, `S.rams`, worked out in `moves.pose`). Measured through all five moves: no rod leaves its barrel; those that reach too far are telescopes (`stage=True`). Frame and rams are over the guide of 2500 faces; the chosen one is slimmed down. Not opened in the game.
**His choice (06:00): the hull**, with pistons like the other two, armour that **overlaps even more so that it is solid**, and **the corners of the helm's mouth painted white, so that it looks as if its makers made it to resemble teeth**.

**Done the same hour** ([picture](../../../tools/ares/pictures/war_engine_1.jpg), `python3 tools/ares/moves.py hull write`, some 2800 faces, 83 bones):
- From the neck to the tail every piece runs on over the next; balls of iron in elbow, knee and ankle, a second scale below the shoulder, a breastplate in front of the arm, collars round the stumps, toes of iron. No black gap left at rest.
- Pistons on both sides at shoulder, elbow, hip, knee, neck and jaw; shoulder and neck are telescopes. Measured in all five moves: none comes apart.
- The edge of the mouth is a saw now, its points painted by hand in old white, chipped and run.
- Frame and rams stay in `exo.py`, off the page. About 300 faces over the guide of 2500.
- **Next:** phase 2, he forces the helm open with his own claws (bones `mask` and `jaw`); which pieces break first.

## The hull, third version (2027-01-01, 06:11)

**His words, tidied (with a drawing on a picture of the head: two white lines, one along each jaw):** not yet. Fuse the teeth together as they were before; he only wanted a **faded paint job on these plates, to give an illusion, not so exaggerated**. Some plates, like the top of the head, are **still split**. And the **blades shall point up like a pterosaur's fifth finger, in the naked and in the machine form**.

- The saw edge is gone, the plates of both jaws lie shut; between his two lines they carry old faded white, the iron shows through, every joint between two plates stays dark.
- The top of the head is one casting. Why other plates looked split too: every single face had an outline of its own; large castings have none any more (`cast(solid=True)`).
- The blades stand folded up beside the arm, a little outwards, on a hinge of their own **outside** the fist (bone `scythe_`); he walks on the knuckles (new bone `fist_`). In reap they swing up and over. `FOLD` in `moves.py`. Both bodies.
- [Picture](../../../tools/ares/pictures/war_engine_2.jpg). Hull 2809 faces, 86 bones; naked 2413, 58.

## The hull, fourth version (2027-01-01, 06:22)

**His words, tidied:** the blades are pitched too much, do half way between old and new. **He likes the shape of the armour now**; paint it a bit more rusty and so that **every piece looks like a single solid block of steel**. And make the **hooks of the beak clearly peek inside the mouth when it opens**.

- Blades at 37 degrees (flat was 0, upright 74), a little further outwards; both bodies.
- New steel (`cast`, `rusted` in `armour.py`): nothing in the paint follows the faces, rust lies in clouds over every edge and runs down. The first try was far too orange, a wreck in camouflage; he said "a bit".
- The hooks: two above, one below, in old bone, set deeper inside the steel (`beak_`), hidden in the other half when the mouth is shut. Red on them read as a tongue.
- [Picture](../../../tools/ares/pictures/war_engine_3.jpg). Hull 2851 faces, 86 bones.

## The hooks and the nod of the helmet (2027-01-01, 06:34)

His words: "Pitch the helmet down a bit so the lower hook is more visible than the too one, and generally make the top hooks a bit more hooked, theyre straight for now, in both models please".

- **Helmet:** turned down 4.5 degrees round the joint of the jaw (`NOD` in `armour.py`), both halves alike, so it still shuts. The lower hook now stands taller in the open mouth than the two above.
- **Top hooks:** curled back to a point like the bill of a bird of prey, in the naked body and in the machine (`HOOKLINE`, `HOOKR` in `naked.py`). Written in the measure of the head through `unpx`.
- **Lesson:** the step that removes faces nobody sees (`moves.py`, `seen`) also threw away the tiny tips of the hooks, so they ended blunt. Small bone pieces of the beak now have a limit of their own.
- **Not done:** the living species ("Before the capture") still has the old straight hooks. The machine has 2892 faces, the guide is 2500: to be trimmed once he approves the look.
- Checked on the live page only, never in Minecraft. Picture: `tools/ares/pictures/war_engine_4.jpg`.

## The beak inside, seams, pistons, bald skin (2027-01-01, 07:05)

His words: "Make it so its visible the same beak inside the armor. Heres some broken seams and pistonsto fix and remember the inner beast is bald, so no black interior" (three pictures of the page).

- **Beak:** the whole beak of the naked body, in its own paint, with tongue, throat and corners of the mouth, sits in the helm (`beak_`, moved only by `LIFT`). The pale recoloured hooks are gone.
- **Hole in the chin:** the front triangle of the lower casting had never been built and the two tips did not meet, so bone showed with the mouth shut. Both closed.
- **No black:** the black suit under the iron is gone for good. Below is his own skin: balls in shoulder and hip, smooth rings in the limbs, the end of the tail with the sawn bone.
- **Seams:** the hide of the naked body bulges where limb and trunk meet and came through the castings in scraps. Under iron it is left out (stumps and tail end excepted). Each hip has a shield (`slab`). The inner shoulder plate is narrower, it stood out behind the arm like slats.
- **Pistons:** every end stands on a block that grows out of the body (`eye`). The hip piston used to hang in the air. Measured through all five moves, none comes apart; the shoulder is the tightest (0.55 to 1.69 of its length, in reap).
- Checked on the live page only, never in Minecraft. 2900 faces, guide 2500: trim once he approves. Picture: `tools/ares/pictures/war_engine_5.jpg`.

## Sharper hooks (2027-01-01, 07:37)

His words: "The hooks used to look sharper i remember, or maybe im hallucinating, but make sure theyre sheer and sharp". He was right: the curl of 06:34 had made them shorter and blunt.

- Long tapering points again, still curled, the inner side pinched to a cutting edge (`HOOKLINE`, `HOOKR`, `rings_(thin=, edge=)`); the lower hook narrows to a needle too. Both bodies.
- In the helm the lower hook sits higher and the upper ones a little deeper, so the lower one shows most, as he asked at 06:34. Measured: nothing comes through the shut helm.
- Checked on the live page only. Picture: `tools/ares/pictures/war_engine_6.jpg`. Hull 2949 faces, naked 2433.

## The chains on the stumps (2027-01-01, 07:52)

His words, tidied: the wing stubs should have hanging chains, as that is where he hung from.

- `chains.py`: five heavy rusty links on the eye of each stump, the last one torn open; in the naked body and in the machine. Ten bones more (`link1_` to `link5_`).
- They are worked out as a real chain with weight that lies on the body (`hang`), once for every move; **a new move gets them by itself** through `all_` in `moves.py`. Loops run on without a jump.
- Lesson: between two keys the game turns x, y and z separately; links that whip round flickered (179 degrees off for half a frame). Now: shortest turn from link to link, no folding back, more weight; the worst is 14.
- The big shoulder plate is shorter at the back: its rim stood out in dark slivers.
- Hull 3152 faces, naked 2655; the guide is 2500, both to be trimmed. Live page only, never in Minecraft. Picture: `tools/ares/pictures/chains_1.jpg`.
- The chains that hold him at the start of the fight belong to the room and are still to be built.

## Phase 2 on the model, roar, grab, black beak (2027-01-01, 08:18 to 08:42)

- **Blown pistons** ("so the mouth pistons are visibly blown"): `blown.py`. Both states hang on the ONE model; the game shows one of them by hiding bones: whole `jwc_ jwr_`, blown `jbc_` (barrel, burst open, swings) `jbr_` (rod, bent and snapped) `jbo_ jbj_` (oil, torn hose, marks of his claws). `python3 tools/ares/blown.py OUT` writes both for the page. `idle_loose`: the jaw hangs and works.
- **Moves** in `grab.py`, for the machine and the naked body: `roar` (70 degrees, shaking), `skewer` (stab, lift, throw), `devour` (stab, lift, 70 degrees, swallowed over his own blade, two gulps). The stand-in player is the bone `prey`: **its faces must not go into the game**, the bone is the place where the player hangs.
- The corner of the mouth covers the whole 70 degrees.
- **Black Phoenix** (`species.py`): the same beak as Ares with the new hooks, **fully black** (pale bone was my try, he refused it), throat feathered.
- Flaws left: single chain links jump for half a frame when the blade hits (36 degrees). Hull 3525 faces, naked 2721, bird 1830; guide 2500. The doll is some 30 of them.
- Live page only, never in Minecraft. Pictures: `tools/ares/pictures/runaway_1.jpg`, `phoenix_1.jpg`.

## His remarks on round 3 (2027-01-01, 01:35 and 01:38)

- **Armour, for later:** completely **snug**, as little as possible beyond his outline, **chunky, not thin sheets**, **quite stiff**: what lies on a jaw moves with that jaw. More of Eva 01 in the idea. This throws out barracuda, pike and needle.
- **Now: the naked body.** "You have to make all of the skin and muscles consistent, and you need to make the textures better. This is still not good enough, and I didn't want to start putting metal on it until we were done." **So: one body to the end first** (the pipeline says it too; I had run ahead).

## Round 4, naked (2027-01-01)

[Picture](../../../tools/ares/pictures/round_4_naked.jpg), same page. `python3 tools/ares/moves.py naked [write]`.

- **The whole animal is one sculpt** (`MUSCLES`, `Flesh`): trunk, ribs, spine and 20 muscles melted together; the faces of every limb are pushed out to it (`skinned`), so shoulder, chest and arm share one surface.
- **One hide for everything** (`hide_at`), worked out from the place on the body: folds follow a direction that melts from limb to limb (`grain`). Dark back, golden flank, rosy belly, red at the wounds.
- What lies buried until a limb is lifted is painted from a sculpt of the trunk or the limbs alone, or it bakes black.
- Folds thinner than a texel smear into bark: keep them above two.
- 2809 faces (guide 2500), sheet 1024 x 1024. Small flaws left: a pale chip behind the shoulder, hairline slits on the back, two small holes in the armpit when both arms are up, straight upper edge of the belly skin.

**Parked armour** (`armour.py`, [picture](../../../tools/ares/pictures/armour_parked.jpg)): blocks cast on the body's own surface, black undersuit in the gaps, jaws fixed to the jaws. Made before his second message, answers the first. Needs fitting to the new body, and 4475 faces are far too many.

## His remarks on round 2 (2027-01-01, 01:22 to 01:26)

- **"Head is great."** The edge: **not a row of teeth**, smoother, clearly part of the jaws. Then: the blades must look **incredibly sharp and cut by the curve they carry**.
- **The upper beak has two hooks side by side**, and the hook of the lower jaw fits between them. His drawing showed them one behind the other by mistake ("i messed up my perspective"); this replaces point 2 above.
- Skin textures again. Armour **more barracuda, less shark**, in some versions of the shape.

## Round 3 (2027-01-01)

`python3 tools/ares/moves.py [naked] [steel_a] [steel_b] [steel_c] [write]`. [Picture](../../../tools/ares/pictures/round_3.jpg), same page. The steel of round 2 is gone (in git: `de87705`).

- **Blades** (`ridge_`): one sickle above, one below, grown out of the jaw, hollow ground, with a honed rim; they pass beside each other. No waves, no teeth.
- **Hide** (`leather`): folds run across the limb and hang from the spine, grey ochre. First tries read as intestines, then as a tiger, then as a carrot.
- **Steel heads** are rings now (`shell_`, `SHAPES`): straight mouth, lower jaw longer than the upper, no gill slits, flat top; shut is shut. **a Barracuda:** strong underbite, two low fins far apart, forked tail, five plates. **b Pike:** broad bill, one broad fin far back, three long plates. **c Needle:** very long and thin, comb of small fins, eight narrow plates. My recommendation: a.
- What made round 2 a shark: gill slits, deep head, a snout over the mouth. A tall back fin does it too.
- Faces: naked 2726, a 2990, b 2811, c 3169 (guide 2500); sheets all 1024 x 1024. **Slim the picked one, not all three.**
- Next: his pick, slimming, then step 2, the cracked steel.

## The body, round 2 (2027-01-01)

`python3 tools/ares/moves.py [naked] [armour] [write]`; `naked.py`, `armour.py` (step 1, the whole machine), same 38 bones. [Picture](../../../tools/ares/pictures/round_2.jpg), [page, private](https://claude.ai/artifact/G5v3uJo3TLpsBhmFhu8QTw).
Naked 2663 faces, steel 2704 (guide 2500), sheets 1024 x 1024 and **2048 x 1024, too big, to be halved**. Read back: worst corner under 1 unit.

- Moves to judge by: idle, walk, scissor, **harpoon** (the tongue, three lengths inside each other), reap.
- Mine: three slits like gills in the steel, copper in the seams, red dust on top; he walks on his arms, two small steps behind to one in front.
- Gone: long neck, horns, the row of sawn spines (now five low stumps, or he was a stegosaurus).
- Still to do: step 2 (cracked) and 3 (tears it off), faces and sheet down, muscle at the corner of the jaw still looks like a sausage.

## The body, round 1 (2027-01-01)

`python3 tools/ares/moves.py` draws (`write`: game files to `tools/ares/models/game/naked`), body in `naked.py`. [Picture](../../../tools/ares/pictures/naked_1.jpg). Page, private: https://claude.ai/artifact/G5v3uJo3TLpsBhmFhu8QTw
2579 faces (guide 2500), 40 bones, one sheet of 1024. Six blocks tall at scale 1. Read back: worst corner 1 unit off.

- **My choices, not his:** the spines of the back are **sawn flat**, so that plates fit over them; stubs of his own claws stand out of the bronze sleeve; hide pushed up in rolls above the iron; an eye for a chain on each cap; hind legs shorter than the arms; blind, he points his skull and tilts it to listen.
- Four moves to judge him by, not the real set: idle, walk, scissor, reap (stands up, both scythes open like a mantis, cross and stick in the ground).
- Learnt: a file called `body.py` breaks the brushes (Humbaba has one). Teeth read as **one blade** when each point is broad at the root and overlaps its neighbour. Even folds across a limb read as stripes: wide and slanting, dense only at the joints.
- Open for round 2: some 80 faces too many; the web between elbow and flank does not follow the raised arm.

## To ask him, all at once (station 1)

1. Where does he stand, and what wakes him?
2. How many bodies, and one word for how each **feels**? What must be seen when one becomes the next?
3. The one thing nobody forgets about him: in his outline, and in a move.
4. What may not be missing in the fight, what is forbidden?
5. You die or leave: what then? Once or again?
6. Songs, one for each body? (Files from him; never into the repository.)
7. How does he end, what is left lying there, what is it for?
8. Publish when done, or hold back?

## Stations

- [ ] 1. Ask him (body, armour, reveal, place answered; the rest is listed above)
- [x] 2. Bodies (naked: round 1 drawn; armour after his yes to the naked one)
- [x] 3. Moves (bird missing)
- [x] 4. Export and pack (bird missing)
- [x] 5. Reach
- [x] 6. Script (phases 1 to 3)
- [x] 7. Fairness (his hands have the last word)
- [ ] 8. Report card
- [ ] 9. Look at a fight
- [ ] 10. Senses
- [ ] 11. Edges
- [ ] 12. Changes and the end
- [ ] 13. Cheats and court
- [ ] 14. Release, on his word
