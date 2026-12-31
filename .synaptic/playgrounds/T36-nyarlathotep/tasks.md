# Nyarlathotep

**Goal:** a boss like Humbaba, in the temple on Mars (the [Tomb of the Iron Pharaoh](../../knowledge/game/mars.md)). · **Row:** T36 · **Status:** all four phases, the skull worm and the small worms drawn and exported with their moves; in the pack as a beta since 2.103.0, from the cheats only (T3.141) · **Recipe:** [mob recipe](../../knowledge/building/mob-recipe.md)

## His order (2026-12-29), tidied

- S1: its skull first.
- S2: summoning is propping the skull on an armor stand already in the temple, centred and surrounded by decoration.
- S2 changed by him, 2026-12-30: his body lies in a coffin in the temple; the summoning stand is in the [hell](../T41-hell/tasks.md) below, entered right in front of the coffin.
- The stand exists since 2.77.0: `SITES.stand` in `mars_hell_data.js`, 11 free blocks round it inside the needles.
- S3: phase 1 is skeletal, but not like a vanilla skeleton, and carries the skull.
- S4: the last phase is like Lovecraft's depiction.
- S5: the two phases between show the tendrils taking over the body.
- S6: order of work: skull, then phase 1, then phase 4, then the two between. The fight comes later.
- S7: skull options inspired by the remains of Captain Flint.

His pictures, described and not kept (not ours): a hooded, many-eyed, long-toothed reptilian face in red dark; a many-socketed skeleton in shadow; the same skeleton slumped on a throne of treasure.

**Mine, not his:** Flint is Disney's character, so the skulls are original designs with that mood, not copies.

## Skull

[Three options](../../../tools/nyarlathotep/pictures/skulls.png), source `tools/nyarlathotep/skull.py`: A crowned (five sockets, sabre fangs), B hound (three sockets, long muzzle, swept horns), C black pharaoh (one-sided swarm of sockets, drawn-back crown, gilt cracks; recommended, it suits the Pharaoh's tomb and Lovecraft's Egyptian one). Waits for his pick.

- **His pick (2026-12-29): C, the black pharaoh.** Finished with a gold circlet, lapis and a rearing serpent.
- **Phase 1 drawn** ([picture](../../../tools/nyarlathotep/pictures/phase1.png), `tools/nyarlathotep/phase1.py`): my reading of "carry the skull" is that he is headless and holds it at his hip. Bowed spine, too many open ribs, very long arms with doubled forearms, beast heels, broken gold collar, burial linen, a few red tendrils already at the neck stump and ribs. 552 boxes. Waits for his word, then phase 4 (Lovecraft's), then 2 and 3.
- **2026-12-30:** the temple was rebuilt (2.75.0) with a hall for this fight at the bottom: size and place in [mars](../../knowledge/game/mars.md). The armor stand for his skull belongs on its dais.

## First body, second round (2026-12-30, evening)

**His order:** start the whole fight, "first the first model", and iterate with the boss and mob pipelines. Then, on the skull (second round): "resemble this kind of narrow skull or the look of General Grievous and dont take the current models too literally, i want an angular strong evil face".

Grievous and Flint are other people's characters: taken is what he wants from them (narrow, hard planes, cruel; heavy cloth, slumped), not their masks or clothes.

**His word on the second round (2026-12-30, 21:16):** "The moves are cool". The look needs polish: no clothing, a skeleton that is easily seen and biotechnic in the manner of Giger, and more of the thing in his chest, for it must take over in the last body. For that he sent two paintings (not ours, not kept): a faceless giant whose head is one long arm with an upright screaming mouth in it; and a many-armed one, ribbed arms everywhere, embers down the middle of the chest.

**His word on the third round (2026-12-30, 21:56):** "More biologically grown into something only tangentially mechanic, give it a move that drops some tentacles that start moving as their own mobs, that lunge at the player after recoiling like the worms in Bloodborne, the move improves each phase. Reiterate the design and start building more moves, then phase 2."

**What he is now, fourth round** ([both bodies](../../../tools/nyarlathotep/living/pictures/bodies.png), [worm](../../../tools/nyarlathotep/living/pictures/worm.png)). My choice until he says so:
- **Signature:** the place of his head is empty, framed by a broken sun. He carries the skull by its own torn spine, stiff as a sceptre or soft as a flail. In the crown he lifts it into the sun and is whole for as long as it stays there.
- **Skeleton:** grown, not built: twisted strands, sinew at both ends, meat that clings, torn skin between ribs and between the bones of forearm and shin, double knuckles. Of the machine only faint rings here and there. The sun is bone with gold leaf coming off. No cloth.
- **Skull** (his word: narrow, angular, strong, evil): a long wedge of flat planes, slit eyes that burn, needle teeth, pointed chin.
- **The lodger:** wound round his spine, embers between its rings, a head that is one upright mouth, behind a gate of two rib leaves (`ribR`, `ribL`). It breathes, he does not. Five of its arms hang asleep from his back.
- **Second body:** the gate is torn off, the ribs are stumps. The head is out on a long neck and half as big again. The five arms are awake; the outer two walk along like legs. It has wound itself round the arm he does not use, and that arm hangs.
- After his answers (22:40): darker, wet, and every limb by the rules of [mob bodies](../../knowledge/building/mob-bodies.md): rollers in the hinges, kneecaps, a heel with its own tendon (`heelR`, `heelL`), cords over the hand.
- Weight: 3734 and 3817 faces (guide 2500: over, to be cut once he likes the look), 109 and 111 bones (135), a sheet of 1024 x 1024 each. Worm: 281 faces, 9 bones, 256 x 256; the fed one (`leech_fat`) is the same worm in another skin.

**Moves.** Both bodies: idle, walk, rake, reap (rake and back), mace, late (the mace held longer), flail, stab (reach), leap (for whoever keeps away), lash (behind him), embrace (at his belly: the chest bites), shed, roar (once, half spent), stagger, pant. Only the first: crown. Only the second: birth (the change), spears (four arms one after the other, the last one late).

**Shed, and how it grows** (the rules of bodies 3 and 4 are my plan):

| Body | How they come | Worm |
|---|---|---|
| 1 | two arms rise, slam down, hold on; he tears himself away. The stumps grow again | crawls, one spring, lies there emptied: your turn |
| 2 | three, thrown at you | a fifth bigger; trembles longer before it springs (`late`), so a roll by habit comes too early |
| 3 | four, they go into the floor and come up under you | one that has bitten and drunk from you crawls back fat and heals him; one that has not cannot (his rule) |
| 4 | he sheds with every heavy blow | they join: two worms make a bigger one |

The spring: gathers (0.6 s), rears and trembles (0.6 s, the warning), goes (0.3 s, some 5 to 6 blocks before scaling), lies emptied (0.8 s). All in `leech.py`. Since 22:40 also `feast` (hangs on you and swallows, two gulps a round) and `home` (fat, slower than you walk: kill it now or he gets it back).

**How it takes over:** body 3 (my plan, not drawn): it carries the skeleton, the legs hang.

**Body 4, drawn 2026-12-30, 23:20** ([both](../../../tools/nyarlathotep/living/pictures/last.png), [faces](../../../tools/nyarlathotep/living/pictures/last_faces.png), [film](../../../tools/nyarlathotep/living/pictures/phase4.mp4)). Ideas from the two paintings, the design is mine:
- **The thing** (`chaos.py`): walks on six tentacles, 11 blocks high. A long head with nothing in it but one upright mouth with fire behind; the crest bends back into a ring with rays, the sun it broke. Four arms that remember his, his ribs bent open to hooks, fires down the chest, splinters of the gold sun in its neck. 3186 faces, 95 bones. Moves: idle, walk, sweep, stomp (two front legs), bite (head to the floor), scream (a pillar of fire dragged across), shed, pant.
- **His skull on its cord** (`orphan.py`): ropes of the thing, braided into a crude body, 5 blocks high, held by a cord out of the back of the skull. The cord moves first, then the head, then the rest. 1560 faces, 26 bones. Moves: idle, walk, slash, yank (thrown at you by the cord), drop, rise.
- **The rule between them (mine):** when the thing is down (`pant`), nobody holds the strings: he drops and lies there. That is the great opening of the last body.
- The cord between the two and the fire are only drawn in the film (`film4.py`); in the game they must be particles or a model of their own.

**His answers (2026-12-30, 22:40):**

| Asked | He said |
|---|---|
| The skull in body 4 | It fights beside the creature: **tendrils control it and give it a body** |
| How body 4 moves | It **walks on tentacles** |
| Worms of body 3 heal him? | Yes, **but they can only return after feasting on you** |
| Bodies 1 and 2 | **Darker and wetter**; and "apply the joint and tendon logics to polish it, as it's a bit less detailed and clean than it could" be |

**His words (2026-12-30, 23:21 to 23:36):** not body 3 yet; iterate on the designs, no moves; use the newest way of texturing; reimagine the skull. Then: he likes the new direction of the head (three skulls in clay) "but make it more **anglerfish, viperfish, with giant abyssal eyes rather than insectoid**, and build **phase 1** from there. Max effort on phase 1, focus only on it." And: save what the insect face taught, for the mob texturer and the boss pipeline (done: [clay heads](../../knowledge/building/clay-heads.md)).

**Then (23:39):** "It should still be a skull and the eyes should be void and cold."

**Then (23:53), on the first abyssal king** (lure, fins, gills, small lights): "Iterate again, less on the nose, especially no lure light." All of that is out; do not bring it back.

**First body, sixth round, the hollow king (2026-12-31)** ([front](../../../tools/nyarlathotep/living/pictures/king.png), [round](../../../tools/nyarlathotep/living/pictures/king_round.png), [skull](../../../tools/nyarlathotep/living/pictures/face.png), [details](../../../tools/nyarlathotep/living/pictures/details.png)). Head: `abyss.py`, paints: `tools/ik/brush.py`, pictures: `stills.py`. My choice until he says so:
- No animal is quoted. Of the deep only proportions are left: sockets far too large, slanted, empty but for one faint cold point; a jaw too long; teeth that never quite close.
- Skull: low crown drawn out backwards, heavy brow, big cheekbones and jaw, narrow nose cavity. A seam of gold along the crest is all the crown there is; no serpent, no light.
- Body: cold bone and dark sinew, short bone spurs instead of fins, black arms from his back with small mouths barely seen. Fire only in the chest.
- **His word (2026-12-31, 00:00): "Good, continue or ask as needed."** So this is the look of body 1.
- **Slimmed and moving:** 3614 faces (4490 before; compared side by side, same look), 109 bones, one sheet of 2048 x 1024, some 8 MB in memory: over the guide of 5, to be brought down with the last bodies. His 16 moves run on the new shape, exported, read back 0.7 of a unit off at worst.
- `clash.py 1` measures whether the skull meets floor, chest or sun: he rests the hand further out, holds the head clear of the sand when he pants, and in [the crown](../../../tools/nyarlathotep/living/pictures/crown.png) it slides into the sun from the front.
- The two old films are deleted: they showed the old look, and he wants no films.

**His order for bodies 2 and 4 (2026-12-31, 00:28), tidied; it replaces what stands above about them:** in phase 2 the **worm controls the skull**, he no longer carries it as a sceptre. By phase 4 that **worm takes the skull and is a new creature of its own**, while the **skeleton is taken by the Nyarlathotep built of many tendrils**.

What follows from it (mine): body 2 has both hands free, so mace, flail, stab and reap with the sceptre fall away there and need new blows. In body 4 the braided puppet body (`orphan.py`) falls away: the skull's body is the worm itself. The many-tendril one (`chaos.py`) carries the headless skeleton.

**Second body, rebuilt on his order (2026-12-31, 01:00)** ([whole](../../../tools/nyarlathotep/living/pictures/two.png), [skull](../../../tools/nyarlathotep/living/pictures/two_face.png), [four key poses](../../../tools/nyarlathotep/living/pictures/two_poses.png); `stills2.py`). My choice until he says so:
- The worm comes out of the torn ribs in a long S (`maw0` to `maw6`) and wears the skull; his own neck stays empty behind it. His backbone rides along on the worm's back, its roots hold the skull from outside.
- **One eye burns, the other is still his and cold.** That is the state of the takeover, to be read in one look.
- Both hands are free and hang; the body is a carrier. In a pose, `bite` is where the neck ends (world), `face` where the skull looks.
- 3652 faces after `slim.py`, 107 bones, sheet 2048 x 1024. Exported, read back 0.85 of a unit off at worst. No move sinks the skull deeper than half a unit into the floor.

**Its moves** (2026-12-31, 01:20; `moves2.py`, [a still of each blow](../../../tools/nyarlathotep/living/pictures/two_blows.png); I chose them, he said "continue" on the look). Idea: the worm fights, the body is what it drags along.

| Move | What it does | For whom |
|---|---|---|
| strike · held | neck folds back, bites; `held` waits half a second longer first | in front |
| maul | bites right, then left | who rolls too early |
| scythe | skull swung round at chest height, all the way across | at the sides |
| anvil | rears up, drops the skull like a stone | who stands still |
| spew | jaws open, the inner mouth breathes fire across the floor for 1.5 s | middle distance |
| haul | bites the ground far out, pulls the body after it, both claws land | who keeps away |
| behind | the neck goes over his shoulder and bites behind him | at his back |
| seize | his hands catch and lift you, it feeds twice, throws you | at his belly |
| rend | both claws crossed | close, quick |
| spears, shed | as before, from the arms on his back | |
| roar, stagger, pant | in `pant` the skull lies in the sand: the great opening | |

**From body 1 to 2:** `given` (last move of body 1: he holds up his head, the worm climbs into it) ends in the pose where `birth` (body 2: it tears the head out of his hand) begins. The model changes between them, behind blood and one blink of dark.

Not done: strings in stances `a` and `b`, reach, script, sound. Not tried in the game.

**His answers (2026-12-31, 00:55); they replace the older ones on the same points:**

| Asked | He said |
|---|---|
| Body 3 shows | **The body is dragged:** his legs dangle, the tendrils of the back walk, both eyes burn, worms feast on you and heal him |
| The headless skeleton | In phase 3 the tendrils **wear it in the chest** like a trapped puppet, arms still clawing at you. In phase 4 it is **completely buried**: nothing of it is seen |
| The worm with the skull, phase 4 | **Grows its own legs:** many small tendrils, it runs like a centipede. Careful: he does not want it insect-like in the face |
| Winning phase 4 | **Both must die, in any order; the survivor rages** |

**Third body, drawn (2026-12-31, 02:00)** ([standing](../../../tools/nyarlathotep/living/pictures/three.png), [close](../../../tools/nyarlathotep/living/pictures/three_details.png), [blows](../../../tools/nyarlathotep/living/pictures/three_blows.png); `thrall.py`, `moves3.py`, `stills3.py`). My choice until he says so:
- A hump of ropes on six root arms, no two alike. The first drawing had six equal arched ones and was a spider: a root goes out, down and away over the ground (`arch`), it has no knee, and lifted for a blow it curls up.
- He hangs in front of it like a figure on a bow, held by ropes over shoulders, waist and hips; toes drag, arms claw. Splinters of the sun stick in the hump; four nests in it, where worms come out and fed ones go home.
- The worm comes out of the hump, thicker, both eyes burn.
- Moves: idle, walk, snap and `later` (held longer), puppet (his own claws), pillars (both front arms fall), sweep (low, one arm), roots (arms into the floor, four times the ground under you), fall (leaps on you), ring (fire all round, safe at his chest), offer (holds you out to him, then feeds), kick (behind), shed (out of the nests), `fed` (one came home: it heals and forgets you, your turn), roar, stagger, pant, birth.
- 4292 faces, 120 bones, 2048 x 1024.

**The worms, mended (2026-12-31, 01:30; "make sure the worms"):** skin as his, splinters of backbone, torn roots, jaws that open sideways. New for bodies 3 and 4: `burst`, up out of the floor under you.

**Fourth phase, both drawn (2026-12-31, 02:40)** ([both](../../../tools/nyarlathotep/living/pictures/four.png), [faces](../../../tools/nyarlathotep/living/pictures/four_face.png), [the giant's blows](../../../tools/nyarlathotep/living/pictures/four_blows.png), [the skull worm's](../../../tools/nyarlathotep/living/pictures/heir_blows.png); `stills4.py`). They replace `chaos.py` and `orphan.py`, which stay as history. My choice until he says so:
- **The tower** (`tower.py`, 2685 faces, 86 bones): no bone, no gold, no head. Braided ropes that end in one long arm; down the front a seam with teeth, and the seam is the mouth. Moves: idle, walk, sweep, crush, maw (bows and shuts on you like a book), scream (a turning wall of fire), rain (worms from above), gather (four arms, then the seam), forest (arms out of the floor, ring after ring), rage, stagger, pant (sinks back, seam open), birth, death.
- **The skull worm** (`heir.py`, 1899 faces, 71 bones): his skull, his backbone along its back, a burning belly, fourteen small soft arms, six long ones round the neck for hands. Moves: idle, run, snap, twice, whirl (tail), spring (leap), bore (into the floor, up under you), spit (three burning lumps), clutch (holds and chews, heals), roar, rage (the other one is dead), stagger, pant (belly up), birth, death.
- **Changes:** `birth` of 3, tower and skull worm begin folded or fallen; as from 1 to 2 the model changes behind blood and a blink of dark. Looked at side by side: 2 to 3 meets almost exactly; 3 to the tower meets in height and mass, not in detail, so it needs the dark. 3 to the skull worm not compared yet.

**Live page** (real files, no film): [Nyarlathotep, live](https://claude.ai/artifact/Es2M9moECj2Twxm7L3xMaj), private, made with `tools/ik/live.py` from `models/game/` (phase1 to 4, heir, leech, leech_fat). Update that one.

**Where it is saved:** he said "don't push to main yet" (2026-12-31, 01:54), so everything after a7da369 lay on the branch `nyarlathotep-iterating`. It came to main with 2.103.0; nothing waits on the branch.

**Three looks for the whole boss (2026-12-31, 04:00)**, on his order "iterate all designs, 3 versions with some ideas to make it more appealing". Pictures: phase [1](../../../tools/nyarlathotep/living/pictures/looks_one.png), [2](../../../tools/nyarlathotep/living/pictures/looks_two.png), [3](../../../tools/nyarlathotep/living/pictures/looks_three.png), [tower](../../../tools/nyarlathotep/living/pictures/looks_tower.png), [skull worm](../../../tools/nyarlathotep/living/pictures/looks_heir.png); all in `styles.py`, drawings only, the exported bodies are untouched. My own criticism of the old look: one blue and red mottle over everything hides the shapes and makes the phases alike.
- **Gilded:** black and old gold, a whole sun behind him, a collar of gold, rings, fire. Many black and yellow bands made it a wasp: few and dark ones.
- **Eclipse** (my recommendation): ink-black flesh, moon-white bone, a crescent in place of the sun that becomes horns on the skull worm; the fire is cold and blue.
- **Flayed:** pale drowned skin, crimson membranes: his ribs grown outwards as a fan, a hood on the skull worm, a flower round the tower.
- The new parts add 100 to 1400 faces, to be won back by `slim.py`. Waits for his pick.

**His pick (2026-12-31, 09:03):** look **Flayed**, keep the big shape behind the head and the white spines down the back. "Flayed as in parchment mummyfied human skin, make advanced gore textures fitting to a mummified creature and the tendrils diverse, from earthworm light and dark colors to rotting gut and bloody strings and arteries. Investigate deep ... iterate again and again on the idea of flayed mummy and worm takeover ... better the pipeline and from it better the fight." Research: [flesh and slime](../../knowledge/building/flesh-and-slime.md). Paint: `tools/ik/gore.py`.

**The idea, my words:** a dry thing eaten by wet things. He is parchment, amber, dust and string; what lives in him shines. Phase by phase the wet wins: 1 dry with a wet heart · 2 the skin splits where the worm comes · 3 he is a dry rag on a wet body · 4 nothing dry is left on the tower, only the skull is.

**His orders of 2026-12-31, 11:17 and 11:31** (they replace what I had planned for the worms):
- "Make the flayed skin look as such and the tendrils and worms like different types of worm, vein, tentacle, artery, rotting flesh or entrails etc, have even some worms of animated feces."
- "Rethink the fight around there being more and more worms that do take a bit of the boss health on spawn but can potentially heal it once they engorge on the player enough and return to him, worms will lunge up to three times at the player getting a bit fatter each and when done crawl slower than before engorging back to nyarlathotep, healing for 1.5 sacrificed hp. When a worm dies nyarlathotep also takes .5 worm spawn damage so that its also fair."
- "Make the small skull tendril creature in f4 the main target for all fed worms in that fase so it can grow into another fully grown mouth creature and then fall again, indefinitely if left unattended."
How it is built: [the fight](fight.md).

**State 2026-12-31, 13:00** (everything on the branch; nothing scripted into the pack, nothing tested in game):
- Look: all bodies in the flayed skin ([1](../../../tools/nyarlathotep/living/pictures/king.png), [2](../../../tools/nyarlathotep/living/pictures/two.png), [3](../../../tools/nyarlathotep/living/pictures/three.png), [4](../../../tools/nyarlathotep/living/pictures/four.png)), [seven worm species](../../../tools/nyarlathotep/living/pictures/worms.png), [the grown giant](../../../tools/nyarlathotep/living/pictures/grown.png).
- Fight: his blood account, phase 4 and the measured warnings in [the fight](fight.md).
- **His word, 13:00:** the look is approved. Everybody sees the second giant once. "Commit to brain but not to main yet, start work on the combat logic, use all the new info we have to optimize animations and AI."

**Order of work now:** [the fight, 7](fight.md): cheat menu and start (needs main), place and reward, sounds · faces of 1, 2, 3 and the grown giant down towards 2500.

**Files:** `tools/nyarlathotep/living/`: `king.py` both bodies (`King(phase=1|2)`), `skull.py` face, `stance.py` pose, hanging and waking arms, `moves.py`, `leech.py` the worm, `slim.py 1|2` (after every change of shape or move), `game.py 1|2` and `leech.py game` (write `models/game/`, read it back: 1.2 of a unit off at worst), `film.py out.mp4 1|2 [moves]`; `chaos.py` and `orphan.py` have their own bench (`slim`, `game`, or names of moves for sheets), `leech.py game [fat]`, `film4.py out.mp4`. The first drawings (`../skull.py`, `../phase1.py`) stay as history.

**Next:** his word on the looks; then weight, strings, reach, script. Not tried in the game, not even in a mock fight.
