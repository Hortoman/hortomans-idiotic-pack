# The pale hydra, the fight

**The plan and the state of this boss.** **Row:** T50 · **Status:** head C, the grin, in its fifth round, with a light version of 454 faces for all phases together (2026-12-30); not exported, not in the pack. **Body: he picked C, the starved; then asked for less lizard: third round, the unborn; "looks pretty good"; fourth round, one skin, new mouths, ready to be parted, drawn (2026-12-30); waits for his word.** How a boss is made: [pipeline](../../knowledge/building/boss-pipeline.md). Why so: [combat system](../../knowledge/building/boss-fights.md). When station 6 comes, `tools/boss/new_boss.py` makes the script; this page stays.

**Its music (2027-01-01):** made from his two songs, not in the pack, waits for his ears: [T58](../T58-soundscapes/tasks.md).

## Released in 2.92.0 (2026-12-31)

- **His word (09:03):** "Continue everything and commit to push only stop when all is done and update is live". I took it as his yes to the release, cave included; the shaft went out in the deeper, thinner form he asked for at 03:56, which he had not seen before.
- With it: the lasers ([guns](../../knowledge/game/guns.md)), the zoo's court ([zoo island](../../knowledge/game/zoo-island.md)), the view from behind (T51).
- **The cave:** `cenote_plan.js` draws, `cenote.js` chooses, digs and lays the hydra in it; `tools/hydra/game/cave.html` shows it (`node tools/hydra/arena/build.mjs`), `cenote_test.mjs` digs twelve and walks through them. My choices: 640 by 640 blocks for each wish, half of them; any dry land; the shelf; also in land that is already explored, never where something is built.

**2.93.1:** he missed it on the arena's list; I had forgotten it. A new boss goes on that list (`EXTRA` in `zoo_arena.js`) and needs an answer to "who fights it when nobody can climb": here the script lets each beast beside it bite once a second (`gnaw`), beasts tear at the stakes, the twins lose patience after 11 s instead of 28, and boss against boss counts double and more (`RIVAL`). My choices. `court_hydra_test.mjs`.

**2.94.0, his report (2026-12-31, 09:55):** "no spawn egg nor couldni locate a cenote innthe given coordinates". Right both times; since 2.92.0 no cave could be dug in a real world, and my mock never noticed, because its land was always loaded and free of ore. Causes: (1) a ticking area may hold 100 chunks, I asked for 120, so the land never came; (2) the words that tell a house from nature matched `copper_ore`, raw iron and mineshafts; (3) the menu named wishes, not caves. Now: chunk-aligned areas (81, then 4 x 49), a word list of its own for below ground, four places to each region, old refusals forgotten (`qol:cenotes2`), and the menu names only what is dug. The mock world now keeps the game's limits (100 chunks, ten areas, unloaded land). **Lesson: a mock that is kinder than the game proves nothing; build its limits in.** The egg is an entity without a body (`qol:hydra`); `hatch` in `hydra.js` lays the real one down. It is left out of the museum's lists on purpose (`BOSSES` in `make_zoo.py`): no diorama, my choice.

## The entire set of moves and the behaviour (his order, 2026-12-31, 01:25)

- **His words, tidied:** "We basically have it. Make the parts answer each other more, as if they hit each other; remember there are four phases plus the twins; you can build the entire set of animations and the behaviour now."
- **After he played it (2026-12-31, 02:10), tidied:** "The animations and attacks look cool." He locks on too well: **just a little less**. The twins should **visibly chew, the player and each other, with the holes in their backs**. The death should be better than sinking into the ground: **dissolving into red goop, bile or pus**.
- **Built from it, the same night, waits for his word:** lips of teeth round the hollow (`tu`, `tr`, 16 bones, 91 in all) that chew in a wave from front to back; the back chews you after the snatch; one that bites the other's back is held in it by the head for two seconds (`snagged`, `chomp`); at the end both backs chew both heads, then the necks slump, the flesh turns red and flattens into a puddle of goop and pus with blisters (`goop.py`, an entity of its own, gone after 17 s). Lock-on: turns 13 % slower, leads its aim 19 % less, stops turning 2 ticks earlier.
- **"Some animations trigger in the wrong phase and do not respect how far the seam is open" (his, 02:29).** Right. The script never mixed phases (now tested in every tick); the moves themselves did: the roar of phase 1 opened the sewn neck by 1.4 blocks, phase 2 shut its four-way head again when it lay, panted or charged, single bites of phase 3 pulled the laced chest open by a block. Cause: a sideways sway of its own for each half, and springs that moved each half alone. Mended at the root: `stitched` in `attacks.py` holds what is sewn, and `seam.py` measures every tick; `install.py` refuses a move that breaks it.
- **What the goop costs (his question):** 378 faces against 2,462 of the hydra, 29 bones against 85, its sheet a 32nd as big, no script while it lies, gone after 17 s. Dearer was the blood: each puff of `qol:gore` is 12 drops and up to 30 puffs came in one tick; now a third. Not measured in the game.
- **His next order (2026-12-31, 02:40), tidied:** a couple of deaths for the twins, for different angles at which they meet, so that it flows; their leg joints go haywire at times: polish the gait; when they cross paths they should **slam into each other and bicker** instead of passing through each other without weight.
- **Built from that:** four ways into the end (`pass`, head on, right hunts left, left hunts right; the shortest from how they stand is taken, and they run into it along a curve) and three meltings (both together, or the hunter chews on for two seconds longer). Legs: the knee direction was fixed in the world and nearly in line with the limb, so the smallest sway spun it round, up to 173 degrees in a tick; and the body hung so low that knees folded to 7 degrees. Now `legs` in `moves.py` takes the knee's plane from the way it goes, the body stands 11 units higher, feet leave and land with the speed of the ground (`stride`), heels peel off. `joints.py` measures it: at worst 48 degrees a tick, knees swing at most 23. Twins: `jostle` in `hydra.js` pushes them out of each other every tick and starts a slam, a quarrel or skull on skull; inside each other 0.1 % of the time in the lab. A slam does not make them angrier (mine, to be changed if he wants).
- **His next order (2026-12-31, 02:59), tidied:** rethink most moves and give the **chattering of the teeth** more prominence; above all a move in which it **chatters over the player when he is right under it, and then chews him**.
- **Built from that:** teeth are now its voice. `SCORE` in `attacks.py` says for every move which teeth clap, how fast (every 2nd, 3rd, 4th tick) and when they stop: chatter, silence, strike. Phase 2 claps with all four quarters; in phase 3 one head asks and the other answers, and in the feint the loud one is not the one that bites; phase 4 and the twins clap with chest and back too. While it only watches or walks, the teeth go faster the nearer you are (`qol:chat`, a clip laid over the walk). New move `mince`: the head comes over whoever stands within 8 blocks before it, chatters lower and lower, falls silent, drops; if he got away it chatters after him along the ground for a second; caught, it chews him (`gnaw`; phase 4 feeds him to the chest, a twin to its back). Who runs when the chattering stops gets away.
- **Weight:** the clips are 5.7 MB now, jaws need a mark in every tick. If it is too much on his phone: the chatter is the first place to thin out.
- **His next order (2026-12-31, 03:22), tidied, in his order:** (1) the halves must never cross, in the scissor and other moves; (2) the player dissolves too if he dies while this boss holds him; (3) laser weapons, see [below](#lasers); (4) then its home: a **large round cave like a cenote, randomly generated**, full of pillars, with a **single sinkhole right over the middle where the boss lies, so that light falls straight on it**; arena and pillars are solid ground, but there is some water: one cave brings a small river in from upstream, another takes it out downstream; **both should join naturally generated caves**. He asked: "Any questions?"
- **On the cave (03:53):** "Cave is much too shallow for how big the boss is, chamber size okay but hole should be a long tunnel down not just an opening". Done the same hour: a shaft of 42 to 52 blocks above the hall (was 10), with a shelf that winds down along its wall (my choice, so that one can walk), roots with vines for the last stretch. At 03:56: "Id rather it be even deeper and thinner": now the hall's floor lies at y -48 to -42, just over the deepest rock, whatever the land; the shaft is some 80 to 95 blocks long and 12 to 14 wide, the free middle 8 to 10. Page: `tools/hydra/game/cave.html`.
- **His order of 03:44 (2026-12-31), the zoo's track, after the cave:** Humbaba stands on **his own side** of the battle arena, facing the bell, not in the middle with his back to it; the arena fills **the whole inside of the running track**; the stands go **outside the track**; move the whole racing and battle ground outwards if needed, so that the rafters keep clear of the museum; **bell and race clock next to each other**.
- **His answers (2026-12-31, card):** caves about **as frequent as Babel**; **one hydra per cave**, it does not come back; it wakes when you **come close or hit it**; reward: at least a **nondescript item, not yet built**, that will combine with Humbaba's eye and the items of two more bosses to enter the last arena, the demiurge's dimension; **held until he has an idea**; possibly also something like the broken hilt in use and theme. **Into the pack only when everything is done, and he must approve the cave first.**
- <a id="lasers"></a>**Lasers, his words tidied:** the lowest tier must do more damage than today's highest, so all get stronger; less ammunition used, by making all of them **fire in bursts** (every weapon of today: two rounds close together, the rate of fire as before or a little lower, the damage of a bullet raised for it); each **shows its damage per bullet like swords do**; all shotguns deal the **same damage per pellet, the better ones only shoot more pellets**; a shotgun blast close up is devastating, comparable with what a rifle or pistol deals in the time a shotgun needs until its next shot.
- **How it is made now:** `rig.py` → `attacks.py` (every move; `react.py` lays springs over it, so a head that is thrown moves the body, a landing foot shakes the neck, jaws that shut kick the skull) → `install.py` (reads from the finished move when a blow can hit, writes models, clips, entities, `hydra_data.js`) → `node arena/build.mjs` (the page to play it: the real `hydra.js` and `boss_kit.js` in a browser). `sheet.py`: many poses on one picture, for me.
- **Mine, not his:** heads flinch when hit; a blow that meets dripstone costs it its feet; seven dripstones laid by the cheat menu; health 420, 340, 420, 420; 16 s to climb; the twins find each other after seven bites (or slowly by themselves).
- **Mock-tested only:** `hydra_test.mjs`, whole fights of 5 to 8 minutes with four kinds of players. Never opened in Minecraft: the solid plates to climb on, the colour laid over it at the end, the weight of 3.8 MB of clips on his phone.
- The page to play it, private: https://claude.ai/artifact/QiN99aNYT2XCoEPkstyWZ6. He made the first simulation and the first playable page public: do not change those without his yes.
- **Not for the hydra:** limbs that come off, with a gait, blows and a death for every combination. He took it back at 01:51: it was meant for Humbaba (T11). It keeps its four limbs in every phase.

## His words (2026-12-30), tidied

- S1: a pale hydra, a Frankenstein, Cenobyte-like creature. Horselike head, whited-out eyes, skin peeled back from the face and tied, showing teeth that go far up the face. Uncanny realism with grotesque exaggeration.
- S2: the teeth go **higher still than in his drawing**, preferably only drawn in the texture, so that the solid face works better.
- S3: hydra because the entire head and long neck are cut in half lengthwise, all bones and pipes visible inside, held together by staples, stitches or stakes.
- S4: huge, solid to walk on. Baited into attacking stalactites it is staggered, and must be walked on to burst its stitches.
- S5: phase 2: two heads, each half a head.
- S6: phase 3 begins after the player gets in from the back or along one of the necks and bursts more stakes on its back. The entire chest opens as a huge maw, cut upright in the same plane as the neck; the two necks are tendrils that bring you into it.
- S7: it dies when the stakes at the back are destroyed in this phase: sliced entirely in half, the two halves fight each other, tangle and turn to muck.
- S8: only the head is equine. Neck like Baryonyx or Lagiacrus, able to snap, curved over a flattish body with splayed legs.
- S9: order of work: first whether a Shadow of the Colossus style fight can occur at all, then the look, with every feature the fight needs in mind.

**His drawing, described** (side view, looks left): long low head; upper and lower front teeth very tall, the upper ones to the height of the nose, set apart by a bare toothless bar; lips gone; a small oval in the middle of the face, a large oval far back inside a panel of cheek whose skin is pulled to knots at its upper front and lower back corner; thin lower jaw; the neck leaves from the back of the skull. The large oval is the eye (his answer).

**Mine, not his:** Lagiacrus and the Cenobites belong to others. We take posture and mood, our own design.

## Can it occur? Yes, standing still; not while it moves

| Part | Verdict | How, and why |
|---|---|---|
| Walk on it while staggered | **yes** | `minecraft:is_collidable`. Microsoft: unreliable on a moving mob, use it on a still one. Our server test of 2026-12-27/28 says the same. The happy ghast obeys the same rule: it stops when somebody stands on it |
| Walk on it while it walks | **no** | whoever stands on a moving back is left behind (our test) |
| Hold on while it thrashes (he chose: no, it always throws you off) | yes, by a trick | crouch at a stake and you **sit** on it; the seat moves with the body, not with a bone: a seat on a wildly drawn neck will float |
| A long, bent body | yes, in pieces | a collision box is one upright box and does not turn. So the collapsed body lays down a row of invisible solid plates that follow back and neck, taken away again before it rises. Slopes are steps of half a block |
| If plates feel bad | plan B | invisible barrier blocks for the length of the stagger: surely solid, but only whole blocks |
| Stakes to break | yes | each one a small target of its own with health |
| Dripstone bait | yes | the script follows the head in its lunge; if it meets dripstone, that falls and staggers him |
| Phase 2, half heads | yes | two necks in one model, each choosing its blows |
| Phase 3, grabbed into the maw | yes | our grab piece; the player's body goes where the script says |
| Halves fighting, then muck | yes | two bodies, a drawn duel. The most animation of all |

**Never tried:** how plates feel under a player's feet (stepping up from one to the next, jitter on a phone), and several plates side by side. The official server could not be reached from this chat. So the first thing to build is a grey dummy to walk on, before any animation depends on it.

**What this asks of the look:** it falls the same way each time, belly down with the neck laid out as a **ramp**; a broad flat back at least 3 wide; stakes big enough to be read from above on a phone; the seam visible from the first minute; the inside drawn (bones, pipes) for both halves and the chest; teeth painted, only their tips in the outline.

## His answers and corrections (2026-12-30)

- Dummy to walk on first, while we design; 24 blocks long; one animal cut in half; a cavern made for it; **when it wakes with you on top it always throws you off** (so no seat on a stake). He then asked for the heads first.
- **The eye is not inside skin:** it sits bare in the empty space between the peeled skin and the string. His colour code: grey pale skin, yellow peeled skin drawn back, red bare gored bone. Not final colours.
- **"Pipes" are its organs.** The cut through the middle shows everything, as in Damien Hirst's halved cow and calf (his reference photo, not kept): skin, bone, brain, nose, tongue, spine, windpipe.
- **Feeling:** a congenitally deformed, blind, albino creature that was *made* into this living nightmare, **not a jumble of parts**.
- **Skin:** pale, very detailed, light seeming to pass through it: slight redness, veins, arteries, capillaries, slimy wet, dirt on the underside and limbs, old dried blood and pus along the cut, most detail round the head.
- **After the first look** ("truly strong start"): more horse, less vulture; less pink; teeth angular, less rounded, jumbling over each other a bit.

## The order of the fight, as he has it now (2026-12-30, 22:05; replaces S4 to S7 where they differ)

1. **Phase 1, crack the head.** Only the head can be hurt. Hit it until it splits; then it acts as **one four-way mouth** (he names a creature of a famous show; ours is our own: two halves, each with its upper and lower jaw, round one throat).
2. **Phase 2, the first climb.** Staggered by enough blows to the head, or baited into walls. On its back you unleash the hydra: the neck parts.
3. **Phase 3, two heads that think for themselves.** Each has to be staggered, by blows or into a wall, to climb the body again and split the chest.
4. **Then again, but together:** the heads work as one to bring you into the hollow of the chest. How it dies: S7 still stands.

"Only info for now", he says: nothing of the fight is built.

**The tongue** (his answer, 2026-12-30): goes limp when the **neck** splits; the four-way mouth still has two living tongues.

## It moves (2026-12-31)

- **His words, tidied:** animate your idea of the changes and put them in order in a simulation. It lies limp first; then: back to life and the fight begins, idle and watch, walk, circle and watch, lock on, chatter and snap, change, idle, change, idle, change, run and wailing, last animation and death. (He counted three changes, my draft has four: all are in, an idle between each.)
- **Not a film:** `tools/hydra/game/` holds the real game files (`hydra.geo.json` 75 bones and 2,462 faces, `hydra.animation.json` 17 clips, `hydra.png` one sheet of 2048 x 1024) and `index.html`, a page that plays them live by the game's rules. His private page: https://claude.ai/artifact/RFiQGTPhPDmCuA6t7herEu (update the same one)
- **How it is made:** `rig.py` (each face to one bone, sleeves at the joints; run it after the paint changes) → `moves.py` (stances, engine, clips) → `story.py` (writes the files, who walks where, what the player does) → `flow.py` (jumps, sliding feet, floor).
- **Clips:** limp, wake, watch, walk, circle, strike, crack, idle_four, neck, idle_two, chest, idle_open, tear, run, bite, feast, death. 115 s in all.
- **Mine, not his:** the bite that misses you while they run; the withered arm twitches first; it breathes in before the chest mouth is ready; the ring turns faster and faster.
- **Limits, honestly:** never opened in Minecraft. The fight in the simulation is a fixed story, nobody chooses anything. Flying staples, muck and all sounds belong to the page: the game needs its own. After the parting each half must be an entity of its own.
- **Waits for his word:** what to change in which move.

## The last coat (2026-12-31)

- **His words, tidied:** do a final optimisation and repaint to improve the look, "but I think it's almost perfect". I take the changes of phase as accepted with that (my reading; told him).
- `python3 tools/hydra/final.py` is **the hydra to export**: [waiting](../../../tools/hydra/pictures/final_1.jpg), [side](../../../tools/hydra/pictures/final_2.jpg), [head and neck](../../../tools/hydra/pictures/final_3.jpg), [back](../../../tools/hydra/pictures/final_4.jpg), [open](../../../tools/hydra/pictures/final_5.jpg), [the hollow](../../../tools/hydra/pictures/final_6.jpg), [the twins](../../../tools/hydra/pictures/final_7.jpg), [a twin from behind](../../../tools/hydra/pictures/final_8.jpg); [the sheet](../../../tools/hydra/sheet.png).
- **One body for all phases:** 2,478 faces, laces included (hidden once it opens). Faces nobody ever sees, in five stances from all sides, are gone (`prune`).
- **One sheet, 2048 x 1024, 95 % full** (`pack`), about 8 MB in memory. It replaces the hope for one of 1024: that would have cost half the detail. Pictures are drawn from the packed sheet, so they show what the game would get.
- **Paint:** raw holes with rust and blood running down round every stake, shade where parts meet (`shade`), grain and veins follow the neck, neck paler, pores, one glaze over head and body (`grade`).
- **Mended:** neck teeth came out through the hide; and a hairline crack where the ten-sided neck met the fourteen-sided body showed the inside. `python3 tools/hydra/poke.py` looks for both: nothing left waiting or lying down, a few dots in the squeeze and the strike.

## The changes of phase, drawn as stills (2026-12-31)

- **His answers:** teeth **A, the grinders**. The twins turn on each other because **you bait them**: each bite that hits the other instead of you makes them angrier, so good dodging ends it sooner. **They eat each other**: "a double accidental head in the woodchipper, or an ouroboros disaster", both sink into muck. The transformations: "show them so I can decide".
- `python3 tools/hydra/changes.py` draws two moments of each: head [stitches snap](../../../tools/hydra/pictures/change_1.jpg), [one mouth, four ways](../../../tools/hydra/pictures/change_2.jpg); neck [parts under you](../../../tools/hydra/pictures/change_3.jpg), [throws you off](../../../tools/hydra/pictures/change_4.jpg); chest [parts under you](../../../tools/hydra/pictures/change_5.jpg), [breathes in](../../../tools/hydra/pictures/change_6.jpg); parting [both fall](../../../tools/hydra/pictures/change_7.jpg), [one stands](../../../tools/hydra/pictures/change_8.jpg); [the end](../../../tools/hydra/pictures/change_9.jpg).
- All nine are the same model in other poses: no phase needs a body of its own. Side by side and head to tail, each neck reaches the other's back.
- **Waits for his word.** Then: bones, export, and the changes as game animations.

## The twins: three designs of the last phase (2026-12-31)

- **Body round four: accepted** ("Yes but"). His words, tidied: the twins look at the player with their eye as in phase 1; the head's tilt a bit less, it is on the right side now but too far over. **They want to grab the player with their jaws lying sideways, like mandibles, and drop him into their open back.** Vertebra and rib teeth nearer in size; neck and body teeth more intricate. Three designs, only the fully split version shown, as all phases are one body in different stages.
- **Standing:** teeth to the sky, as drawn.
- **How this phase is fought, his answer:** they are so chaotic that there is **no hope of hitting the head; you only survive long enough for them to turn on each other.** (It replaces my three proposals. Whether one is left, and how it dies, is still to ask.)
- He could not see the draft of the transformations behind the card; sent again as text, **still waits for his word**.
- `python3 tools/hydra/twins.py` draws, for A, B and C: [the twins](../../../tools/hydra/pictures/twins_A_1.jpg), [back and neck A](../../../tools/hydra/pictures/twins_A_2.jpg), [B](../../../tools/hydra/pictures/twins_B_2.jpg), [C](../../../tools/hydra/pictures/twins_C_2.jpg), [the drop](../../../tools/hydra/pictures/twins_A_3.jpg).
- **A, grinders:** a horse's teeth, chipped slantwise, a crooked small one behind; 2,483 faces. **B, barbed bone:** the vertebra itself grown out, a wing each side, thorns inwards; 2,611 faces, some 110 must go. **C, forked fangs:** one root, two prongs of unlike length, skin hanging between them; 2,474 faces.
- **Sizes:** spine teeth of the chest 12 to 14, ribs 13 to 15 (they were 6 to 10 and 12 to 18). Neck teeth stay shorter: they may not be longer than the thin other half they fit into.
- **How it stands:** the neck arches sideways like a swan's, so nothing is twisted, the eye faces the player and the jaws open left and right. `aim` turns the last bones to the player by itself.

## One skin, two lives: body round four (2026-12-30)

- **His words, tidied:** pretty good, but future-proof it. After it is completely split there is **one more phase: each half goes sideways and moves on its two legs, like the runner of Darwin 4 that has only a front and a back leg**. Keep the overall shape. Blend head and body, texture and idea, without altering either much. The right side had broken vertebral teeth and ribs, too short here, too long there. Polish the neck and chest mouths. Cord, grease and tail stub may stay; **heart and guts in the chest: not chosen, gone.**
- `python3 tools/hydra/hydra.py` draws [waiting](../../../tools/hydra/pictures/hydra_1.jpg), [one skin](../../../tools/hydra/pictures/hydra_3.jpg), [open](../../../tools/hydra/pictures/hydra_5.jpg), [the mouths](../../../tools/hydra/pictures/hydra_6.jpg), [the inner side](../../../tools/hydra/pictures/hydra_7.jpg), [on two legs](../../../tools/hydra/pictures/hydra_8.jpg).
- **The broken side, why:** halves were opened face by face, so a tooth could be torn between two places. Now every tooth hangs on one place of the spine and follows one rule of length (`reach`); `check()` counts 14 spine teeth and 6 ribs **on each side**, none broken, none longer than the other half is thick.
- **The cut** is one painting from nape to tail (`Section`), and the chest is a closed hollow with a lip: each half is whole by itself.
- **Neck painted straight, bent afterwards** (`straight`): painted in its S it showed streaks.
- **Limbs** find their own joints for any foot (`Leg`): on two legs they are stretched 40 to 50 %, so there is room for long strides.
- **My reading of "sideways", to be confirmed:** rolled a quarter turn, outer arm and leg underneath, cut and teeth to the sky, neck up.
- **Weight:** 1,560 faces whole, 2,181 open, of 2,500. Paint: .8 million dots whole, **1.7 open, too much for one sheet of 1024**; to shrink at export. Nothing is a game file yet.

### The transformations, first draft (mine, for him to change)

Only as game animations, never as film. Order as in his fight above.

1. **Shut to four-way mouth.** Stitches of the snout snap one by one from the nose back, the eyes drift apart, the shut grin opens along the wrong line. Two tongues.
2. **The neck parts,** you on its back. Staples fly from the nape down towards you; both halves peel away; vertebra teeth unlock left, right, left; tongues fall limp. It throws you off.
3. **The chest parts,** you on it again. Laces tear, stakes lean outwards, ribs open like a jaw; it breathes in once, and the hollow becomes a mouth.
4. **The parting.** The hips tear last. Both halves fall over, outwards, and lie still; one twitches, puts a hand down, gets up on two legs. Then the other.

## The Unborn: body round three (2026-12-30)

- **His words, tidied:** less lizard, more malformed foetus. The head tilted so that it **crosses over to the other side of the neck**; it was receding to the same side.
- **The warning before the strike, his order:** first the teeth chatter, then the neck squeezes tighter. Then it strikes.
- `python3 tools/hydra/unborn.py` draws `tools/hydra/pictures/unborn_1.jpg` to `unborn_8.jpg`: [waiting](../../../tools/hydra/pictures/unborn_1.jpg), [warning](../../../tools/hydra/pictures/unborn_5.jpg), [the climb](../../../tools/hydra/pictures/unborn_7.jpg), [open](../../../tools/hydra/pictures/unborn_8.jpg).
- **What said lizard:** long tail, elbows above the back, claws, cracks like scales. Gone. **What says foetus:** head 16 % bigger, spine as beads, ribs and organs seen through thin skin, limbs drawn up, paddles with grown-together digits, white grease, a torn cord. It goes on elbows and knees; the left leg is dragged.
- **Mine, not his:** the cord, the grease, the tail as a curled stub.
- **Weight:** 1,813 faces whole, 2,450 open: at the limit of 2,500. Before anything is added something must go (staples and stakes, 550, are the first place).
- **Pictures for him:** single ones of 1200 x 560 to 860. Tall sheets glitched on his phone.

## The Starved, misborn: body round two (2026-12-30)

- **His words, tidied:** iterate on the third; limbs deformed in development, ankles that point backwards and such. In the test: long limbs with every joint wrong, **but not so gangly**; backwards ankles, fused or missing fingers, an extra withered limb. It lurches and drags. **The neck is curved so that the asymmetry of the face makes it almost hug the neck, teeth pointing down, that one eye looking straight at the player, until the neck lunges forward. That position is not kept when the face splits.** The climb goes **over the neck, while it is staggered and lies completely on the ground**; flatten it a bit.
- `python3 tools/hydra/misborn.py` draws [the look](../../../tools/hydra/pictures/misborn_look.jpg) and [the poses](../../../tools/hydra/pictures/misborn_poses.jpg). `pose` bends the finished body along new rows (x, z, y, roll) with the same paint; the head hangs with a roll of 93 degrees, one side to the player.
- Back 3.9 blocks high standing, 4.2 wide; lying, the neck rises from about 1.6 blocks to a back of 2.2.
- Hands: right two fused claws (each fused digit keeps both nails), left stumps; feet: right seven digits, left fused. Withered limb under the left of the chest.
- **Weight:** 1,738 faces whole, 2,375 open, head included. Budget 2,500.
- **Test format:** he wants questions as a real multiple-choice card, not letters in the text.
- **Not done:** `faults`, bones, walk, textures cut to size.

## Neck and body, round one (2026-12-30)

`python3 tools/hydra/body.py` draws [A the crocodile](../../../tools/hydra/pictures/body_A.jpg), [B the bloated](../../../tools/hydra/pictures/body_B.jpg), [C the starved](../../../tools/hydra/pictures/body_C.jpg): side, from above, three quarters, and the chest open. One recipe, three sets of numbers (`B`): a line from nape to tail with width, height, depth and flatness, four legs, how much rib, fold and rot.

| | A | B | C |
|---|---|---|---|
| back above the floor, blocks | 3.4 | 3.6 | 4.8 |
| widest, blocks | 4.8 | 6.5 | 3.4 |
| for the climb | easy | easiest | hard, high and narrow |

- **All three:** neck a true S; the cut from nose to tail; sixteen great iron stakes on the back, laced, the ones to break; dirt from below; wounds with a dying rim; one crippled hand.
- **Last phase:** the halves part from the hips forward, necks out as arms, ribs cross over from alternate sides, a wet hollow with heart and gut. The neck bones follow the rule of the head.
- **Weight:** 1,674 faces whole, 2,260 to 2,310 open, head included. Texture 1.4 to 1.75 million texels open: more than one sheet of 1024, to be cut down at export.
- **Mine, not his:** heart and gut in the hollow, the lacing, the crippled hand, the player figure in the pictures.
- **Not checked:** `faults` was not run; no walk, no bones, no plates to stand on yet.

## The Grin, round five: mended (2026-12-30)

- **His words:** great, but it needs to be rebaked, some parts clip and float.
- **What it was:** the upper teeth had taken the lower ones into their picture; the gum behind them cut corners; the skin never touched the head in front and above; its strings were painted on the skull; staples were two fences seen through each other; where three rows of faces meet two, a slit.
- **Now:** a face looks only at its own part of the sculpt; neighbours share the direction in which they look (`NK`); skin is closed with a wall in front and a skirt above; strings are strips of their own; staples a low roof, half on each side.
- **Meter:** `faults` in `light.py` compares light head and sculpt from 21 sides. Hanging in the air .03 % (four-way .2 %), sticking out 1.8 to 2.8 %, see-through 1.0 to 1.4 %. The worst view is the front, where the light head is simply plainer. Use it for the body.
- **Weight:** 343 shut, 411 four-way, 422 split, **454 for everything**, some 663,000 texels: one sheet of 1024. Pictures: [eight angles](../../../tools/hydra/pictures/grin_angles.jpg).

## The Grin, round four (2026-12-30)

- **His words:** make the pulled skin bigger and more evident, and optimise even more.
- **Skin:** a hide on a frame. The upper sheet reaches from the crown to the corner of the mouth and is tied in three places to the string behind the head, the lower in two; between ties the edge draws in; it stands off the head, so it shows from the front; thick pale lip, vessels, folds to each tie. It must leave the eye free (his rule of the empty space).
- **Second diet:** 300 faces shut, 368 four-way, 380 split, **411 for everything in one model**, some 560,000 texels (one sheet of 768 x 768, just). How: fewer rings, `visible` drops what is not seen from any side in any pose, `tight` cuts the empty border off faces with holes. The 411 count one tongue: the limp one must be the living one, posed.
- **Known, to mend at export:** thin slits between the strips of the front teeth.

## The Grin, round three (2026-12-30)

- **His words, tidied:** the pulled skin clips itself, clean it; vertebrae a bit like teeth: each side alternates which one stands out and which is missing a bit, so they close together like a bigger mouth, **and so will the ribs later**; polish muscles and tendons; then shrink the detail into texture, so that the head is small enough to go with a long S-shaped neck and a large decrepit body.
- **Pictures:** [look](../../../tools/hydra/pictures/grin_look.jpg), [skin](../../../tools/hydra/pictures/grin_skin.jpg), [neck](../../../tools/hydra/pictures/grin_neck.jpg), [inside](../../../tools/hydra/pictures/grin_inside.jpg), [four-way mouth](../../../tools/hydra/pictures/grin_fourway.jpg), [light head](../../../tools/hydra/pictures/grin_light.jpg).
- **Clean skin:** `field` measures how far out the head reaches at each place, `drape` lays a sheet over it and never under. Use it for every cloth, string and flap of the body.
- **Spikes:** `VERT` in `anatomy.py` lists each neck bone with its outline; even numbers stand out on one half, odd ones on the other, the partner has the hole. Ribs: the same rule.
- **Light head** (`light.py`): plain faces look at the sculpt and take its colours. 348 faces shut, 421 as four-way mouth, 466 split; about .9 million texels, so one sheet of 1024. Strings, sockets and vessels are paint; teeth, staples and cheek are cut-out strips. It leaves some 2,000 of 2,500 faces for neck and body.
- **Four-way mouth costs no new model:** the cut and the jaw are the four quarters; only bones that turn, and the throat behind.

## The heads, round one

`python3 tools/hydra/head.py` draws [A the patient](../../../tools/hydra/pictures/head_A.jpg), [B the stillborn](../../../tools/hydra/pictures/head_B.jpg), [C the grin](../../../tools/hydra/pictures/head_C.jpg): side, front shut, front split, inside. One model, three warps and sets of teeth.

- **Mine, not his:** torn horse ears, a deep round jowl and a straight nose: they are what turned the vulture into a horse. Rusty staples along the seam.
- **Vulture, what caused it:** drooping snout tip, bulging crown, pink ringed neck, thin jaw without a jowl.
- **Weight, to solve before export:** 1,944 to 2,148 faces and some 1.7 million texels for head and piece of neck, cut included. The budget of a whole boss is 2,500 faces. So: fewer rings, cords and knots painted or far simpler, a coarser sheet on the neck. Then write it as game files and read it back.

## The Grin, round two (his pick, 2026-12-30)

- **His words, tidied:** iterate from the third; teeth curve sensibly and grow out of the receded socket, so that most of the mouth is tooth; lean into the grin, a bit twisted; no more pumpkin teeth; sensible detail in the inside, which was mostly a placeholder; a split tongue, serpentine in phase 1, hanging limp from each mouth from phase 2 on.
- `python3 tools/hydra/grin.py` draws [the look](../../../tools/hydra/pictures/grin_look.jpg) and [the inside](../../../tools/hydra/pictures/grin_inside.jpg); the organs are in `tools/hydra/anatomy.py`, after a horse's middle section.
- **Why pumpkin:** stripes painted on one round shell. Now each tooth is its own curved plate, shape cut by its paint, with a second crooked row behind. Still mostly paint, as he asked; the plates give the outline.
- **Mine, not his:** the twist is wry nose, a real birth defect of foals; torn cheek cords at the corner of the mouth; the fork of the tongue **is** the cut going on, so phase 2 only has to let the halves go.
- **Weight:** 2,800 to 3,200 faces and 3.4 million texels, more than a whole boss may have. Before export: bake to a simple body, teeth beyond the front eight a side as strips of several, strings and staples thin, the cut one flat sheet.

## Asked and still to ask

Waiting: his word on the moves, seen in the simulation. Still to ask before the fight: songs, death and leaving, loot, what wakes it.

## Stations

- [ ] 0. Grey dummy: plates laid out like a collapsed body, to walk on in the game
- [ ] 1. Ask him (first round answered 2026-12-30)
- [ ] 2. Bodies: head first, three versions drawn, he picked C; round two drawn, waits for his word; then neck and body
- [ ] 3 to 14: see the [pipeline](../../knowledge/building/boss-pipeline.md)
