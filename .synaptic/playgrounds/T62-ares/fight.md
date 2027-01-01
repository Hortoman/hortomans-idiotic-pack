# Ares, the fight

**The plan and the state of this fight.** How a boss is made: [pipeline](../../knowledge/building/boss-pipeline.md). Why it is made so: [combat system](../../knowledge/building/boss-fights.md).

**Row:** T62 · **Status:** station 2, bodies: naked body, **round 5**, and what the species was before; waits for his look. **No metal until he says the naked one is done** (2027-01-01, 01:38). Lives on the branch **`hold/ares`** (notes too): "do connect but dont merge to live until specified" (00:56). Never opened in the game.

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
- Still to ask: which world the factory stands in, songs, how he ends and what he leaves, once or again, size (six blocks now).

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
- [ ] 2. Bodies (naked: round 1 drawn; armour after his yes to the naked one)
- [ ] 3. Moves
- [ ] 4. Export and pack
- [ ] 5. Reach
- [ ] 6. Script
- [ ] 7. Fairness
- [ ] 8. Report card
- [ ] 9. Look at a fight
- [ ] 10. Senses
- [ ] 11. Edges
- [ ] 12. Changes and the end
- [ ] 13. Cheats and court
- [ ] 14. Release, on his word
