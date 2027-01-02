# Humbaba, the fight

**Since 2.98.0 this is history: Humbaba 2.0 replaced it** (2026-12-31, his word: "replace everything Humbaba 1.0 is with 2.0", from now on only fixes). How 2.0 was made, his words, numbers and traps: [tools/humbaba/two/README.md](../../../tools/humbaba/two/README.md). What he asked for below still holds: the bolts, the bones, the end.

**This file is the plan and the state of the fight.** Models and moves: [swarm.md](swarm.md). Old briefs and songs: [tasks.md](tasks.md).

## His order (2026-12-30, 10:30), tidied

"Dead serious": go all out to craft the whole fight, iterate until he wakes. Weight and balance that seem alive; learn from the two kings, the megafauna data and Bloodborne's animation and above all its boss AI. **Not a carbon copy: a good manual** of attack windows, randomized moves and boss fights. Basic attacks and lunges for every phase. The new moves are "a great direction".

## His answers (2026-12-30, 10:37)

| Question | His answer |
|---|---|
| Publish when done? | **No, wait for me**: "i might want to tweak even more" |
| Difficulty | "It working is the objective for now." Time windows when he **misses or is deciding a move**, and **realistic hurtboxes**. Health and damage later |
| You die or leave | He goes back on his post, the offerings are kept. **Create no new blocks**: the post is just wood and stone stairs, any variant to decorate |
| Fought again? | Once for each Tower of Babel |
| Cheap tricks | He reacts to shooting from far and to standing behind him, **within reason: not instantly, not truly punishing**. Flying and building are punished naturally by the chain |
| Phase 4 song | Through Silver in Blood, the theme of the tower |
| What was missing | **Lightning well timed** to: the refleshing, the first transformation, both times the skeleton breaks apart, and a last bolt that "breaks" the eye and the hilt into dropped items |

**The hilt and the eye:** hilt + netherite + chain = today's chainsword (to be reskinned later). **The eye upgrades that sword.** Nothing to see at first; with use it begins to show the purple energy of the fight; after it "breaks" the energy is set free for good: stronger, and the chain reaches further and faster. **The price of using the eye:** it is then missing for the other thing it is meant for, a summon for the final boss of the mod, **the Demiurge**. Four bosses in all must exist before that item matters: noted, not built.

## His word on the first video (2026-12-30, 12:11)

"Iterate again and build it into a boss pipeline for future reference." "It's a very good direction, I just want maximum polish and effort." Done: the [boss pipeline](../../knowledge/building/boss-pipeline.md), and a second round on the fight:

- **Out of breath can be seen:** drawn for each body. 1 props himself on the long arm, 2 the same and shaking, 3 hangs slack on his threads, 4 leans on the planted sword.
- **The chain must touch.** It used to decide when it left his hand, while the blade was still flying overhead. Now until it arrives you can step aside, and he shifts while swinging so that you stand at its end.
- **His lightning hurts nobody** and no longer burns the hilt and the eye: they fall when the fire is out.
- **Fury:** the less a body has left the less he thinks and the longer his strings; at 45 % he roars, once.
- **Voices:** steps, limb through the air, wounds, breath, one sound of its own for the grab and one for the chain. The late blows sound like the early ones on purpose.
- He turns on his feet, not like a lamp. Longer blends out of the walk.

## His word on the second video (2026-12-30, 14:54)

"The animations look very good and looks like it's choosing moves based on the situation very well." Now: how Bloodborne grows short attacks into long lines; polish with the weight of the creature in mind; the fourth form on three limbs sometimes; analyse and revamp movement; improve the boss pipeline. **"Only show me a preview and what phase it was, I will eventually tell you when to release."** So: no questions, no version.

**Third round, done, mock-tested, HELD:**

- Strings for bodies 1, 2 and 4: 12 new blows each that begin and end in a stance, not in standing. Openers, links, slam (also late), long reach, letting go.
- Second gaits: body 4 on three limbs with the sword trailing, body 1 loping on its right arm, body 2 creeping near you and hunting far away. Body 3 came in the fourth round.
- Weight: speed and turning come and go slowly, he goes where he points, legs match his speed, own backward gait. This also removed a real fault: he ran on the spot at the edge of his ground.
- 66 of 66 test files, 12 of 12 seeded fights clean. Openings 38 to 44 % of the time.
- Still weak: feet slide about 2 to 3 blocks a second in a fast turn on the spot; body 3 is the least worked on.
- **To look at first in the game now:** do the legs keep time with the body (`qol:pace`), that is a thing no mock can say.

## Fourth round (2026-12-30, 15:43: "Good direction you can do another round"), HELD

- **Body 3 has its strings:** the same 14 cuts, but the shadow does them with him: jerk, dead stop, loose, on an uneven beat. A slam in three pulls, each a storey higher.
- **Body 3 has a second way of going:** the stilts climb out of the pool and walk like an insect with him hanging underneath.
- **Turning on the spot** has a clip of its own in bodies 1, 2 and 4: the planted foot stays where it is.
- 67 of 67 test files, 12 of 12 seeded fights clean, openings 41 to 45 %.
- Body 3 is weakest right under him on purpose: his blade is long. Only the backspring, the drop and the spin answer there.
- Still weak: body 1 and 4 slide 1 to 3 blocks a second in tight running curves.

## Fifth round (2026-12-30, 16:14 "continue iterating and updating the pipeline", 16:20 his own film), HELD

**His order:** an attack for bodies 1 and 2 from two films of himself: Humbaba defecates into his hand and throws it in a swoop in front of him; slows the player for two seconds and adds a bit of poison; "don't take the poses as literal but rather as a movement base from idle"; it can chain with the grab thanks to the slow.

- **Built as `fling`:** 4.6 s in body 1, 3.7 s in body 2. 15 clods in a fan, 3 to 10 blocks, stopped by blocks. Damage 2 (his scale), Slowness III for 2 s, Poison I for 3 s (about one heart). Standing in front is always hit; 3 (body 1) and 5 (body 2) of 12 directions save who runs half a second before.
- **The chain:** hit and in reach, 8 times in 10 the quick grab `grab_now` follows (further than 8 blocks: the lunge). Slowed players still get out in 5 to 9 of 12 directions.
- My choice, his to change: Slowness III, poison 3 s, 8 in 10.
- **Bends:** bodies 1, 2 and 4 lean into a curve when they run, and their feet follow the arc.
- **Changes:** the crouch before the burst jolts with every crack; the bones of 2 and 3 are dragged into the shadow instead of lying about for three seconds.
- 67 of 67 test files, 10 of 10 seeded fights clean, openings 41 to 44 %.

## Sixth round (2026-12-30, 16:48 "Iterate again"), HELD

- **Body 4, four attacks redrawn** because his film showed what they lacked: *whirl* (he hangs against the flying sword on wide legs, was a post), *sweep* (winds up over the back leg, is dragged down over the front one; comes twice as often), *slash* (a real step into it), *pounce* (lands on hand and blade, tugs twice until it comes free).
- **Walks:** gentle bends with a lean in bodies 1, 2 and 4; for more he stops, turns and walks on. Out of a run he brakes before he whips round. Sliding while turning on the spot 0.2, walking bends 0.7 to 1.8 (were 2 to 3.4), running bends 1.3 to 1.8.
- 67 of 67 test files, 12 of 12 seeded fights clean.
- Not redrawn, still good: turn cut, three-cut combo, cleave.

## Seventh round (2026-12-30, 18:00), HELD

**His word on the Boogie Bomb:** "Boogie bombs will not be craftable so there's no risk of game breaking op cheesing. They're a creative feature." So no immunity: Humbaba dances like everybody.

- **He dances** with clips of his own in bodies 1, 2 and 4 (`tools/dance`, `add`); body 3 has too few limbs and hops. His fight script waits meanwhile, and if his health runs out he finishes the dance first.
- **Redrawn in bodies 1 and 2:** *swat* (a step and the whole body in it), *mule kick* (rump up over the hands, hoof out behind him), *long swipe* and *lunge* (they carry him on after the blow). Hooks, overhead, frenzy, backhand and skitter stay.
- **An old bug:** after some two full circles in one body he took the long way round and could strike or leap away from you. Mended in `angle` (boss_brain.js).
- **At his back:** he spun after you for up to 44 s. Now blows for his back may repeat, whirl and drop need no facing, and after some 2.5 s glued to him he breaks out in a run and comes about. Hits taken there in a fight: 5 to 7 before, 7 to 12 now. It is still a good place, on purpose.
- 68 of 68 test files, 12 of 12 seeded fights clean.

## Eighth round: the summit, the court, the test kit (2026-12-30, 18:34), HELD

**His order, tidied:** Humbaba stands on the tower from the start. Item frames make the lightning strike into the fires; the fires and Humbaba are the corners of a pentagram (4+1), and arena, pillar, fires and altars are designed for it. Check health bar and changes of body. Show him the spawn and every transformation. A cheat that gives all the gear to test bosses. The zoo's combat arena starts Humbaba with his whole summoning, and gets the vanilla bosses and the iron golem. He gives the signal for the release; the drops were the other chat's (T47).

- **The summit** (`humbaba_summit.js`): five points 11 blocks from the middle. North his post between two horns of black stone; on the others a fire, and 3 blocks behind each an altar with an item frame at eye height, facing the middle. Star of red nether brick, 81 blocks; what burns is redstone block. The script lays it, so **towers that stand already get it**, and gifts given before still count.
- **A gift:** any of the four into any frame. It hangs there for a second, the bolt goes into the fire before it, the gift is burnt out of the frame, and the fire runs along that point's two lines to their middles. The fourth closes the star up to the post; then the eye. Wrong things do not get into a frame. The altar's stone and the fire work as well as the frame: a phone hardly hits a frame. That is also the way out if the frame does nothing in the game.
- **Afterwards:** you die or leave, all stays lit. He dies: lines and fires go out.
- **From the start:** he is there as soon as somebody is within 96 blocks of the tower's middle, at any height (was 60, near the top only).
- **Health bar:** name and bar for each of the four bodies, seen from 55 blocks; none while he hangs or dies. Each body starts full.
- **The court** (`zoo_arena.js`): a small star without altars, four bolts by themselves, about 21 s until he fights. The others come when he is off his post. With an enemy team he leaves players alone; alone he goes for you. He leaves no hilt or eye there, and the court is put back. Blows on beasts count 2.5 times: a beast never steps aside.
- **Guests:** iron golem, Wither, Warden, Elder Guardian, Ravager. **No Ender Dragon:** as far as I know she does not fight outside the End but flies off; say so if he asks. Nothing on the court can be broken while they are there.
- **Boss kit** (`boss_gear.js`, World & Cheats and the Humbaba page): what he asked for, and as my additions sharpness sword, cursed chainsword, bow, shield, three totems, steak, milk, tantalum.
- **Boss kit fully enchanted** (his order, 2027-01-02, held with T65): guns and chainsword at their highest; rifles Piercing, other guns Multishot, chainsword Sharpness over Smite (my choice). The old Alien Blaster in it became the iron gun it turns into anyway. His word the same day: nailguns and chocolate hoses are in the kit too, with 64 poop; three spare stacks drop at the feet.
- **Cheat "The whole summoning, here":** all of it on any flat ground, put back by "Take him away".
- 70 of 70 test files; court 8 of 8 seeds.
- **Only the game can say:** does the frame look the right way and take the gift (`facing_direction`), do the guests turn on each other (`goad`), does the bar show.
- **Seen by the way:** who stands right under his belly in body 1 is hardly ever hit (0 hits in 45 s once). For the round about difficulty.

## His word on the eighth preview (2026-12-30, 19:02), HELD

"Make the bones stay on the ground until the tethers pick them, and the final dissolving faster so it's less janky. The eye and hilt do not break with the last bolt, when the intent is for the items to drop right then. **The rest looks good.**"

- **Bones:** from body 2 to 3 every bone lies where it fell until a black tether grows out of the pool, takes it and carries it to its place; the arm and leg he no longer needs are pulled under. From 3 to 4 the tethers pull the pile under, nearest first, while he climbs out. The third body begins exactly in the second one's pile (`gathered(pile=)`, `handed`, `fetched` in changes.py).
- **The end:** 9 s from the killing blow to the last bolt, was 20 (`HASTE`).
- **The last bolt:** in its own tick eye and hilt splinter and jump up as items (`spill` in boss_kit.js). Lightning burns items: each is watched for a second and laid down again if it burnt and nobody picked it up.
- The old video went on showing the two models after the bolt although they were gone; it now draws the items, the splinters and the old body while it goes.
- 70 of 70 test files. In one of six other seeds one player type saw the same move four times running (limit three): chance, left alone.
- Seen: the eye that falls is golden, its item (2.88.0) is violet. Ask him together with the next questions.

## His word on the second look (2026-12-30, 19:22): RELEASED as 2.90.0

"The eye must match Humbaba's … only that it's consistent." The flesh shall dissolve right during a bolt; then he looks **desperate and pleading** instead of shocked while the skeleton crumbles to dust; sword and eye fall when each has nothing supporting it, "and not float like Wile E. Coyote". "I feel it can be implemented and tested for now as stable, unless I forget anything." That is his signal.

- **One eye:** golden with a slit, in the skull, on the ground, as item and in the hilt of the sword (`iris` in make_icons.py and design/held.py). The violet stays for the energy in the blade.
- **The fifth bolt** (six in all) comes half a second after the killing blow and takes the flesh in under a second. It pushes back who stands under him.
- **Pleading:** he sinks on his haunches, open hand out, bows and looks up, head on one side, trembling, whimpering. He goes on with it until there is nothing left of him.
- **Dust, in an order in which nothing hangs in the air:** begging hand, sword hand (the sword falls), arms, skull (the eye falls), trunk from above down, feet.
- Killing blow to last bolt: 8.5 s.
- **Test in the game: T3.112.** The branch `hold/humbaba-fight` is merged; work goes on on main.

## The holes the report card found (2026-12-30, 19:51), 2.90.1

His order: gather everything learnt in the [pipeline](../../knowledge/building/boss-pipeline.md) and the [combat system](../../knowledge/building/boss-fights.md), let them work with the mob recipe and its painting, then iterate if I find it interesting. I did: a report card for any boss (`boss_card.mjs`), and it found three safe places at once.

| Place | Struck a minute before | now | How |
|---|---|---|---|
| behind the last body | 0.0 | 2.8 | a new move, `kick`: the heel goes off behind him (`heel` in basics.py) |
| at the belly of the first | 1.9 | 5.1 | `close` in the brain: grab, frenzy, drop, whirl come after 2 s of leaning |
| far off with a bow, first body | 1.8 | 3.1 | each shot taken makes him aim 5 % further ahead |

12 fights with each player. Still long in safety for a good shooter (up to 91 s in the first body): on purpose, his rule is "not truly punishing". 71 of 71 test files.

## State (2026-12-30, second round done): the whole fight is built and HELD

**Where:** the branch `hold/humbaba-fight` holds the pack with the fight in it (up to date with 2.83.0). Tools, moves and notes are on main. **No new version before his word.** To release: merge that branch into main, then the release steps.
**Tested:** all mock test files pass, `humbaba_test.mjs` among them (whole fights by five kinds of made-up players). **Never opened in the game.**

| Part | How it is |
|---|---|
| Beginning | The post grows to 13 logs of its own wood with a foot of stone stairs and slabs. Each cold fire takes one gift (Dark Pact, kippah, Mecca block, Communion), lightning lights it. After the fourth the eye opens, silence, a bolt, and he has flesh |
| Four bodies | 600, 520, 520, 800 health (my first guess). 12, 12, 7 and 10 moves. Each thinks for a different time, walks as fast as his feet, aims at where you will be, and stops turning 5 ticks before a blow |
| Your windows | While he thinks (a third of the fight), after a miss, and when he is out of breath (3 to 4 seconds, a pose of its own). Measured: open a third of the time, never more than 12 seconds without. A limb struck often enough (23 % of his health, head 27 %) makes him stagger |
| Hits, both ways | Limb by limb, from the drawn moves. The thrown chainsword sticks in the limb it meets |
| Grabs | Bodies 1 and 2 by hand, 3 and 4 with the sword on its chain. At four hearts or less it is the head |
| Shooters, backs | Who stays away is leapt after, or caught with the chain if he keeps running the same way. Behind him: backhand, kick, spin; only after a second at his back |
| Lightning | Flesh, burst, twice falling apart, and the last one that breaks him into Broken Hilt and Eye |
| You die or leave | He hangs again, the gifts stay, touch a fire and it begins |
| The eye | Out since 2.88.0, by his new order (T47): [three stages, netherite's wear, 15 damage, 48 blocks, twice as fast](../../knowledge/game/chainsword.md#the-eye-in-the-sword-t47). The branch has it too since the evening of 2026-12-30 |
| Cheats | Menu, Tower of Babel, Humbaba: to his post, any body here, take him away. Give: Eye, awake sword |

**Fairness, measured:** a player who stands still is hit (always in front, two times in three or more behind him), and one who starts to run half a second before it has at least 4 of 12 directions that save him.

**To look at first in the game** (what no mock can say): does he glide or stutter when he walks; do the blows hurt where they are seen; does a swing at an arm count; is the caught player held in the hand; do the four bolts come in the right picture; does the music change and stop.

**Guesses of mine that are his to change:** health, damage (all blows times 2.0), 90 and 240 blows for the eye, 4 hearts for the head.

**Not built, only noted:** the summon of the Demiurge; the new look of the sword.

**How to look at it without the game:** a test run writes a fight tick by tick, `tools/humbaba/living/replay.py` draws it from the game files. It found what numbers did not: body 3 repeating one move seventeen times, a player under him flung out to the blade, walking through his own post.
