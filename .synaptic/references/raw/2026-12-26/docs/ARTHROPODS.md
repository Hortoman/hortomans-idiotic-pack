# THE GIANT ARTHROPODS (his request, 2026-12-26 12:30). Build one batch at a time: he says "continue" and only adds what he expects from each.

## Round 1 (now): queen + solifuge DESIGNS
`design/arthropods.py` -> `images/queen_options.gif` (1 fire skin on his model, 2 standing on six legs, 3 bloated) and `images/solifuge_options.gif` (A camel spider, B night stalker, C bone runner). Style: more realistic, crude, TERRIFYING; special care on solifuge jaws, scorpion pincers, mantis raptorial forelimbs and wings. Waiting for his picks. NOTHING of these is in the pack.

## 2.27.0: built
His picks: queen 2 without crown (in the pack); ALL solifuge colours as random variants. Solifuge: 40 HP, speed 0.34, bite 4; tame = 3 thrown raw meats while you stand still; tap to ride, crouch+tap wait/follow; bites monsters in front while ridden, and whatever you hit. Desert, mesa, savanna. Untested in game.

## Round 2 (2026-12-26): scorpion + mantis DESIGNS, waiting for his picks
`design/arthropods2.py` -> `images/scorpion_options.gif` (A emperor, B fat-tail, C obsidian) and `images/mantis_options.gif` (A green hunter, B dead leaf, C devil's flower; female and male; walk, strike, double jump). Nothing of these is in the pack. Then: build with behaviours; soldier-ant riding; anomalocaris + trilobite designs.

## The spec (his words, tidied)
All three: aggressive, tameable, mountable, attack while mounted.
* **Solifuge:** giant, very fast (like a maxed horse), attacks quickly with its jaws.
* **Black scorpion:** giant, very tanky and heavy; pincer GRAB on mobs weaker than itself (only damage on bigger ones); weaker but venomous sting.
* **Mantis:** scythe attacks; lunges quickly forward and a little up; jumps like a maxed horse; DOUBLE jump in the air, wings visibly beating. Wanders until it sees prey (long sight), then stays frozen; lunges when prey is in range and turns aggressive. Female: larger, rideable. Male: smaller, not rideable, faster, less damage. Drops its HEAD, worn like a pumpkin: the female will not attack; feed her meat while wearing it (the only way to tame).
* **Soldier ants:** mountable too; a grab (smaller mobs than the scorpion's limit), used on its own for the colony as well; while ridden, climbs walls like a spider.
* All of these, the ants and the devil's horse are weak to Bane of Arthropods (family `arthropod`: ants already had it, devil's horse added in 2.26.0).
* **Later:** rideable Anomalocaris; turtle-sized trilobite, maybe a long, wide, flat slab, one-block mob with a detailed texture and spines.

## Taming ideas (mine, undecided)
* Soldier ant: eat pheromone, then feed it sugar while it lasts (his guess was pheromone).
* Solifuge ("sun spider", it chases shade): by day it runs after your shadow; throw it raw meat and stand still while it eats, three times.
* Scorpion: at night, hold a soul lantern (they glow under UV), it calms; feed spider eyes. Or: beat it to a quarter health, then feed.
* Anomalocaris: raw fish, underwater, three times. Trilobite: kelp, no fight.

## Not checked yet (research before building)
Wall climbing while a player rides is the riskiest item; then attacks by a ridden mob, the in-air double jump and the pincer grab.

## Built in 2.28.0 and his 17:38 decisions
* Scorpion C built in three colours (`make_scorpion.py`). Colour variants must be the SAME species (one body), like vanilla variants.
* Damage: solifuge chews (3 per jaw closing, every half second), lunge 10 (quick, shorter than the mantis's). Mantis: slower slashes that hit harder, longer lunge. Scorpion pincer 6 on what it cannot grab.
* Controls for every mount: attack button = attack, use button with the reins = ability.
* **Trilobite is a wild animal only** (no mount, no taming).
* New designs wanted: **amblypygid** (scorpion-strength grab, smaller body, huge splayed legs, climbs, not very powerful) and **uropygid** (same grab, more damage than scorpion and amblypygid, second attack a poison particle shot like the poison potion).
* **Anomalocaris:** body segments that undulate like a dolphin, two pairs of fins per segment; flies like an elytra in water, the use button is a rocket-like boost with a beat of the fins; in air momentum carries but cannot be gained.

## Round 3 DESIGNS (preview only, waiting for picks)
`design/arthropods3.py`: mantis heads 1-3 (all three mantis colours are chosen), amblypygid A-C, uropygid A-C, slab trilobite A-C (painted 32x44 plate; scale to turtle size in game), anomalocaris A-C. `design/mars_undead.py`: broken spacesuits A-C for husk and parched (only the suit is ours; the faces in the preview are stand-ins for the vanilla mob). Images: `images/*_options.gif`, `images/mantis_heads.gif`.
