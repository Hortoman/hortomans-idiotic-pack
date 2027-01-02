# Ares: how the body came to be

Rounds of 2027-01-01, kept for the reasons behind the shapes. Nothing here is a task. What is true today: [the fight](fight.md).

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

**2027-01-02, 06:28: the chat that built Mars 3.0 and its repairs (2.110.0 to 2.114.1) retired at his word.** Live: 2.114.1. Held back, for whoever releases next: T65 in the [tasks](../../tasks/INDEX.md). Nothing is half done. His tests: T3.162 to T3.166. Guesses that only the game can settle: where the camera stands (aim of the guns), whether `beforeEvents.entityHurt` gives the damage before armour (toughness), whether the table and the anvil take an item without wear (enchantments), and why the Tantalum Upgrades "werent there".
