---
description: "How a boss is made here from first idea to release: stations, tools, gates and traps, and what it shares with the mob recipe. Built with Humbaba"
type: playbook
status: active
updated: "2027-01-02"
tags: [building, bosses, code, animation, testing]
---

# The boss pipeline

Ordered by the owner (2026-12-30: "build it into a boss pipeline"; 19:51: gather everything learnt, and let it "work in tandem with the mob creation and texturing one and improve each other"). **What** to do, in which order, with what. Why a fight is made so: [combat system](boss-fights.md). **Proven in mocks only; Humbaba is out since 2.90.0 and waits for his test.** What the game teaches goes here first.

**Begin:** `python3 tools/boss/new_boss.py <name> T<n> "his words"` writes the page with the questions and stations, the script and the packing list.

## Stations

**Never animate as video. Only game animations are ever made** (his rule, 2026-12-30). To design a move or a change of phase: words and single still pictures; then straight to the game file. **To show him moves before the fight exists: a live page that plays the game files** (`tools/hydra/game/index.html`, made for the hydra; camera, slow, jump to a move). Without one of its own, any creature can use [`live.py`](../../../tools/ik/README.md#a-live-page-from-the-game-files). It is not a film: what is wrong in the files is wrong there.

**Done when the gate is true, not when it looks good.** Each leaves something that works, saved.

| # | Station | Gate |
|---|---|---|
| 1 | **Ask him, once, all together** (the starter has the eight questions) | answers in `playgrounds/T<n>-<boss>/fight.md` |
| 2 | **Bodies.** Steps 1 to 4 of the [mob recipe](mob-recipe.md), painted by the [order of paint](paint-order.md), heads [in clay](clay-heads.md); several to choose from, then one body to the end before the next | he likes it from the front, the side and below; up to 2500 faces, 135 bones |
| 3 | **Moves.** One common stance. Each body: idle, walk, stagger, roar, **pant**, two quick ones, a string, a heavy one, a leap, **one for his back that reaches 2 blocks, one for his belly**, one signature; a late twin of one or two | weight over the feet (`balance.py`); every blow its own silhouette, **measured, not believed** (`tools/nyarlathotep/living/tells.py`: how long the outline really warns, and which two blows look alike; on a phone never under half a second); contact sheets looked at |
| 4 | **Export and pack.** Cut a clip where luck decides (the hand closes, the blade **arrives**): the game cannot jump into the middle of one | read back from the game files and drawn again, same picture |
| 5 | **Reach.** `REACH=1 sh tests/run_tests.sh boss_look.mjs` | every `at` comes from it, none guessed |
| 6 | **The script**, from the template; into `main.js`, `radio.js`, `menu.js`, module map | runs in the lab to the end with every player |
| 7 | **Fairness** (`L.fairness()`) | standing: hit. Running from 11 ticks before: at least 2 of 12 ways out |
| 8 | **Report card.** `BOSS=<name> FIGHTS=12 sh tests/run_tests.sh boss_card.mjs` | nothing left under LOOK AT without a reason written down |
| 9 | **Look at a fight, in the game.** For me only, still sheets: `SEED=3 OUT=/tmp/f.json sh tests/run_tests.sh boss_look.mjs`. **Never a film for him, ever** (his rule, 2026-12-30): what moves is made as a game animation and he sees it in the game | sliding, dead time, jumps, floating things mended on the sheets; then he tries it |
| 10 | **Senses.** A voice for each kind of move, whoosh, steps, wounds, breath; a song for each body, silence before the first (made by the [music pipeline](music-pipeline.md)) | names checked against the game's own list |
| 11 | **Edges:** you die, you leave, the world closes in the middle, two players, a rebuilt place, creative | a line in the test for each |
| 12 | **Changes and the end** (below) | nothing moves, vanishes or hangs without something that does it |
| 13 | **Cheats, court, kit:** any body, the whole summoning, away again; `HUMBABA`-like row in `zoo_arena.js` | he can test the third body without playing two |
| 14 | **Release** on his word | [release steps](release-steps.md); a row in the game tests |

A big boss lives on a branch `hold/<boss>`, the one exception to "straight to main"; tools and notes go to main at once. A new one gets its row in [who is on what](boss-board.md#who-is-on-what) the same day.

## In tandem with the mobs

A boss is a mob with more bodies and a will. **Whoever learns something writes it in the shared note, not here:**

| Shared | A mob gives the boss | Humbaba gave back |
|---|---|---|
| [Recipe](mob-recipe.md) | three versions, one signature feature, he points | one body to the end first; the whole script played and drawn before he sees it |
| [Order of paint](paint-order.md), [grime](mob-grime.md), [coats](coats-and-skin.md) | light by areas, folds, few colours | dirt that comes from somewhere, rot, coats that change (blood, tar, dust), things that glow |
| [Clay heads](clay-heads.md) | faces and proportions of real animals | Nyarlathotep: sculpting tool, brushes with height, for any mob |
| [Bodies](mob-bodies.md), [IK](../../../tools/ik/README.md) | what a box costs, round by paint | bodies of cut faces; `seen` drops what no pose shows; `bake.py` |
| [Motion](mob-motion.md), [of bosses](boss-motion.md) | the head with its own beat, feet first | legs exactly as fast as he goes, turn clips, bends as a layer, three limbs |
| [Mechanics](mob-mechanics.md) | verb, cue, answer | `boss_brain.js` is pure: **any mob with two attacks or more can choose with it** (weights by distance, side, memory) |
| [Dances](../../../tools/dance/README.md), zoo, statues | a clip of his own when his bones differ | the court can take anything with a tag |

When a mob or a boss is finished: one line back into the table's note, or nothing. When he likes something in one ("textures are perfect"), try it on the other once, on a copy, and show him both.

## What is shared code

`boss_brain.js` choosing, no game calls · `boss_flow.js` blows that run into each other (clips `B_from_A`; drawn by `tools/nyarlathotep/living/flows.py`, for the hydra by `FLOWS` in `tools/hydra/attacks.py`) · `boss_kit.js` the fight (its head lists every field and hook) · `tools/boss/pack_boss.py` drawings to game files and `<boss>_data.js` with every joint; a second model on the same bones: property `qol:dress` (bodies without their skeleton: `tools/nyarlathotep/living/strung.py`) · `tools/boss/template_boss.js`, `new_boss.py` · `tests/boss_lab.mjs` made-up world and players, recorder · `tests/boss_card.mjs` the report · `tests/straw_boss_test.mjs` the smallest whole boss, 60 lines.
**Humbaba's own, as example:** `tools/humbaba/living/` (`flesh`, `basics`, `strings`, `gaits`, `changes`, `game.py`, `install.py`), `humbaba.js`, `humbaba_summit.js`, `humbaba_test.mjs`, `court_test.mjs`.

## How to draw and wire

- **Strings:** in `strings.py` with stances `a` and `b`; in `MOVES` say `from`, `to`, `link`, `ender`, `stop`; lengths are `strings` and `lets` in `TEMPER`. A body that does not fight itself (puppet, rider) gets the same names and its own drawing.
- **From a film of him:** take the **order and the beat**, never the poses. Sheet at 6 pictures a second, the fast part at 15; a table of what starts when (hand, hips, shoulder, trunk); a giant takes a third longer; draw from his own stance; compare. His films and pictures never go into the repository.
- **What flies** is `K.toss`: aim at a spot on the floor and give it a flight time; a fixed speed from a high hand sails over everybody.
- **A blow that opens for another** (dung, then the grab): an event at the end of the swing asks whether somebody was hit. The second needs a short beginning of its own. Measure the way out: `boss_combo.mjs`.
- **Bends** (`curve.py`): each run drawn bending both ways, half the difference as a layer (`lean`). No sizes in it. A foot cannot stay under a body that turns more than some 45 degrees over it: for more he stops, turns (`turns.py`), walks on.
- **Gaits:** `walk` near, `run` far; the packer makes `back` and ties all to `qol:pace`.
- **Old moves beside new ones,** drawn again side by side: do the hips move before the hand, does the weight change legs, does the body go on after the blow? What fails is redrawn. What flies round him pulls at him.
- **Moved from outside** (Boogie Bomb): `on.busy`; his will and his end wait.
- **A missing answer:** borrow the drawing of another body. The heel of the last body is the mule kick of the first on two legs: an hour from the report to the test.

## The place and the summoning

- He stands **on the edge, not in the middle.** `base` is the middle of his ground, `pole` where he hangs, `posts` what he walks round, `box` a court with corners.
- The script lays the place as pure lists of cells and writes down what stood there (`humbaba_summit.js`): old worlds, the zoo and the cheat use the same, `undo` gives the ground back.
- **A body that will be cut or parted:** every tooth, spike and staple belongs to **one** place of the spine; paint it laid out straight and bend afterwards; count both sides in code (learnt on the hydra, T50).
- **One function per gift** (`strike`), called by a hand or by the clock (`ceremony`): cheat and court show the real thing.
- Let frame, stone and fire mean the same altar; take the gift only when it has left the hand.
- Against beasts: `foes`, `tags`; they take `S.beasts` times the harm, for they never step aside.

## Does skill pay? The station before he sees it (2026-12-31)

After the script, before the release, three commands; the page and the rest are in [the arena](arena.md):

1. `node tools/arena/practise.mjs`: a made-up player tries seven ways out of **every** blow and keeps the best. Its table says for each move which way is right, how often it hits him all the same, and which way is worst. A good blow: best way under 10 %, a wrong one over 70 %. `LOOK` (over 45 %): no way out, mend it. Found on its first run: the skull's spit hit the perfect player 65 % of the time.
2. `node tools/arena/tune.mjs` (`CROWD=1`: groups): whole fights of a good, an average, a hit-and-run and a careless player, and a good one in diamond. It fails when the careless one does better than the good one. On the first day he did, with all three bosses.
3. `node tools/arena/check.mjs`: every pairing ends, nothing breaks.

**A fight is won by numbers only after it is won by eyes:** change the opening (`earn`, `counter`, `brace`) before health and damage.

## Changes and the end

His corrections, each now a rule:

- **What lies, lies until something takes it,** and that something is seen (tethers). No sinking, no jerking by itself.
- **The next body begins in the pile of the last:** give it the last frame of the fall, overlap some five ticks.
- **Every great change has its bolt,** in the very tick of the change. Loot falls in the tick of the last one: `spill(f, [[place, id], ...])`.
- **Whatever loses its support falls at once,** from where it is. So dissolve from the ends inwards, then from above down: begging hand, sword hand (sword falls), arms, skull (eye falls), trunk, feet.
- **Fast.** Killing blow to last bolt 8.5 s; 20 was tedious. Steps of a dissolving picture 4 ticks or less.
- **Give him a feeling at the end.** Pleading, not shock: haunches, open hand, head on one side, he bows and looks up whether it helped, and goes on until there is nothing left of him.
- **One thing, one look:** the eye in the skull, on the ground, as item and in the sword are the same eye.

## Numbers to begin with (guesses that worked in mocks)

| | slow first body | wild | strange | last |
|---|---|---|---|---|
| thinks, ticks | 22 to 54 | 8 to 30 | 16 to 44 | 6 to 26 |
| turns per tick, degrees | 4.5 | 7 | 5.5 | 8 |
| aims ahead, share | .55 | .75 | .7 | .95 |
| a string goes on | .55 | .72 | .6 | .8 |
| out of breath, ticks | 76 | 60 | 70 | 58 |

Turning stops 5 ticks before the blow. Health: 40 to 55 s of a diamond sword that never misses, per body. Below 45 % one roar, then he thinks less (`fury`). Open 28 to 45 % of the time, struck 3 to 15 times a minute, no opening missing for more than 14 s.

## Traps, each paid for once

**In the fight**
- "Caught" must mean **touched**. A long stab whose window shuts before the arm is out never hits.
- One move alone at a distance becomes the whole fight; a new set crowds out the old: count uses over ten fights.
- **Every rule needs a way out,** every place an answer. The card's three annoying players (at his belly, at his back, far off) found holes that five good ones never did: behind the last body nobody was hit once.
- A longer weapon needs its own table of distances. A sword on a chain is safe near the hand.
- A leap that aims all the way ahead cannot be escaped, one that aims at you never catches a shooter: 45 % ahead, and 5 more for each shot he has taken.
- State outlives a body: `ready()` forgets everything.

**In the drawing**
- **A blow can look right and pass over your head.** Of Nyarlathotep's first ten, six did: his hand is at three blocks, you end at 1.8. Print the height of the limb while it hits (`nyar_limb.mjs`) before the script, not after.
- A small helper that both circles and aims never does either: let it make up its mind first.
- A pose that is not there cannot be read (`pant`). Look for **sense**, not only beauty: a leap the wrong way passed all tests.
- Legs that run while the body stands: `slide.py`; the lab fails after 12 ticks.
- Drawings call right (-x) what the game calls left, everywhere alike; it bites only where a drawing must agree with a turn.
- A face turned by exactly 90 degrees round y lost its other two turns in the export, up to 2.6 units off; mended in `tools/ik/bedrock.py` (2026-12-30, Nyarlathotep). Humbaba's files are older: export again if a face of his looks wrong.
- A tentacle of four bones bends like the leg of an insect; six look soft and cost fewer faces, one ring each (Nyarlathotep, 2026-12-30). A limb that is torn off and grows again: slide its last bones back into the one before.
- A crest or neck of even thickness on top of a body reads as a scorpion's tail: make it as wide as the head where it leaves it, and let it taper. A rope that hangs between the legs reads as cloth. Something that shines (a throat) must stand in front of the skin round it, or a bigger head buries it (Nyarlathotep, 2026-12-30).
- Films were slow because of the floor and the shadow, not the body: work the floor out once (`sand_` in `moves.py`); the shadow in `mesh.py` is done in one go now.
- Cloth in several ribbons parts where two bones meet: let each face lie a third over its neighbour, pull neighbours together, and drop scraps that hang on nothing (`king.py`, `stance.py`).
- (x, y, z) and (x + 180, 180 - y, z + 180) are the same turn: take the nearer before subtracting. Yaw is never wrapped: `angle` of boss_brain.js.
- Blend joint by joint, never finished places. **The preview must draw what the game shows:** both bodies in a change, items, no ghost of what is gone.

**In the work**
- Lightning hurts and burns: `bolt()`, `spill()`.
- A comment at the end of a long line swallows the code after it. Count FAIL lines, not exit codes; a sweep must also count crashes. Real chance fails once in twenty: `SEED=n`.
- Splitting code out of a finished boss: record fights before, compare after, same to the last tick.
- Two chats, one main: list what others changed in your files since (`git diff --name-only`); not empty: three-way merge. Fetch again right before a release: the version may be taken. Optional help: `tools/others.py`, and [the board](boss-board.md).

## Learned on the pale hydra (2026-12-31), for any boss

- **Let him play it before the pack:** `tools/hydra/arena/` runs the real fight script and kit in a web page with touch controls; `world.js` stands in for the game, `build.mjs` bundles. Another boss needs its own names in `arena.js`. His first answer after playing was more exact than after any picture.
- **Read the hit window from the finished move,** not from the drawing: springs make a blow arrive 1 to 3 ticks late (`settle` in `tools/hydra/install.py`). Then print the table of reach and take `at` from it.
- **A test player must know where to hit.** The lab's bots walk to the middle of the body; a boss with a head 13 blocks ahead needs hunters of its own (`hydra_test.mjs`).
- **A flinch laid over any move:** a second controller with a short clip that ends at nothing, chosen by a property with two numbers per side, so that the next blow shows too. Not tried in the game.
- **Order in the file writer:** clips added after the save are silently missing; the page showed it, the tests did not.

## Learned on Ares (2027-01-01), for any boss

Mocks and his eyes on the page; nothing here is confirmed in the game.

- **Let him tell the whole story first,** with the end and what each phase means. One long message from him settled more than the eight questions of station 1. Write it down tidied, then mark it: newest counts.
- **A page of the boss alone, with a button for each scene** ("0 In his chains", "4 The end", "5 The nest"). Most of his corrections there were about time: too slow, too even, opens too early.
- **Two stages of one body are one health bar.** Same entity, parts shown by a property (`qol:dress`), second set of gaits under other names. Two bars felt like two bosses.
- **A false death works by silence:** sinking 6.5 s, bar gone, 3.2 s of nothing, then out in 1.2 s and at once a charge. What gives it away is a warning before, so it must come out of an ordinary move.
- **Use his own rule against him:** he only wants to run you over, so walls hurt him, and in the end the lava gets him. One trick, learnt in phase 1, pays until the end.
- **A fall of something heavy:** stiff as a stone until it strikes, limp 0.07 s later, neck first, then 2.5 s of nothing. Opening before it lands kills the weight. Know his outermost points (`points.py`) or he lies above the floor.
- **An ending without a fight** is one number, trust: it grows while one looks, falls to nothing when one hits. It needs something to look *at* (the lever).
- **The boss's place is a station of its own:** see [generation-handoff](generation-handoff.md#a-place-with-a-mechanism-the-factory-of-ares-2027-01-01).
- **After packing, read back what the packer adds last.** A shorter run once left out the last step: no property, no hidden parts, and every test was green. `install.py` also empties its texture folder: what others put there is gone.
- **Before a release, run every test, not only his own.** The last round found a recipe the game would have refused, a menu past `forms.js` and four timers past the ruler, none of them in a boss file.
