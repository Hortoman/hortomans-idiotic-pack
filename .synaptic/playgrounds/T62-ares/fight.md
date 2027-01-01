# Ares, the fight

**The plan and the state of this fight.** How a boss is made: [pipeline](../../knowledge/building/boss-pipeline.md). Why it is made so: [combat system](../../knowledge/building/boss-fights.md).

**Row:** T62 · **Status:** station 2, bodies: round 2, naked and in steel, after his sketches; waits for his look. Lives on the branch **`hold/ares`** (notes too): "do connect but dont merge to live until specified" (2027-01-01, 00:56). Never opened in the game.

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
