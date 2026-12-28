---
description: "Palorchestes in pixels: body table, bent arms, how it walks and digs, texture, the calf, and what the three versions may change"
type: knowledge
status: draft
updated: "2026-12-28"
tags: [science, mobs, megafauna]
---

# Palorchestes: numbers for the model

Why each thing is so: [the sheet](palorchestes.md). Real bones on a pixel grid: [scale plate](img/palorchestes-scale.png), **our assembly, not a skeleton**; the pose and everything dashed is worked out or guessed. [Skull photo](img/palorchestes-skull.jpg). Build it with the generators in `design/`: the arms bend and spread.

## Body

1 block = 1 m = 16 px. "Buchan" is the best set of bones, not fully grown. "Adult" is that × 1.25: against bigger animals I get 1.21 (weight), 1.25 (girth of the thigh bone) and 1.31 (arm length). **Build the adult.** Skull, claws, feet and tail come from other animals and are not scaled.

| | Buchan | Adult | From |
|---|---|---|---|
| Hip joint above the ground | 12 | 15 | bones, my sum (a) |
| Top of the rump | 15 | **19** | hip + the hip bone above it, on the plate |
| Shoulder joint above the ground | 7 to 9 | 9 to 11 | bones, my sum (b) |
| Back over the shoulder | 13 | **16** | (b) + a shoulder blade nobody knows |
| Elbow above the ground | 6 | 8 | bones |
| Hip joint to shoulder joint | 16 | 20 | **borrowed**: 1.25 to 1.38 × hip height in two relatives (c) |
| Nose to rump | 29 | 36 | my sum; Wikipedia's 2.5 m "in length" is 40 |
| Skull, long x deep at the back | | 7 x 5 | photo; size of that animal unknown |
| Head with flesh, long x deep x wide | | 8 x 6 x 5, tip 3 x 3 | photo + guess |
| Neck | | 4, thick | guess; described as short |
| Width of the body | 11 | 13 | my calculation, from the weight (d) |
| Width over the elbows | | 18 | upper arm half spread, guess |
| Between left and right hand / hind foot | | 13 / 7 | wide / narrow is published, the numbers are mine |
| Hand, long x wide | | 3 x 3, claws apart | *P. parvus* × 1.67 (e), wrist guessed |
| Hind foot, long x wide | | 5 x 3, claws apart | Keilor bones, toes borrowed from *P. parvus* |
| Claws, long x deep x wide | | 2 x 1.5 x 0.5 | bone + horn, 8 to 12 cm |
| Tail, long | | 14 | guess; the first 7 are bone |
| Tail, thick at root / tip | | 5 / 2 | bones / guess |

- (a) (457 + 275) × 0.95 for a slight bend + 70 for the heel = 0.77 m; adult 0.96.
- (b) hand 60 + forearm 330 + 235 between the arm's two joints (on the photo) × sin 10° to 35° = 0.43 to 0.52 m; adult 0.54 to 0.66.
- (c) Diprotodon and Zygomaturus, [Camens and Wells 2009](https://doi.org/10.1671/039.029.0316). A third, smaller one gives 0.92.
- (d) 1,160 kg, three quarters of it in a trunk 1.55 m long and 0.85 deep: 0.84 m wide.
- (e) the same foot bone, fourth metatarsal: 88.9 mm (Keilor) against 53.4 (*P. parvus*). The claws differ much less.

**How good are the photos?** By their own scale bars, against the published lengths: humerus +4 %, ulna +4 %, hip bone +5 %, thigh −2 %, shin 0 %. The skull has none: I used its lower teeth against [Woods 1958](https://archive.org/details/biostor-233910), 38 to 42 cm without the missing front teeth.

**Silhouette, in this order:**
1. **Low in front, high behind**, the opposite of the Diprotodon. Inferred, my sum: the arms are low, but the back over them hangs on the missing shoulder blade.
2. **Elbows out, like a push-up**, hands wide apart, big pale claws.
3. A long, narrow wedge of a head held low, thin at the tip, **with no lump of a nose**.
4. A thick tail that carries on the line of the back.
5. Straight, narrow hind legs close together.

**Bones to name:** body, neck, head, jaw, upper lip (it moves alone), tongue in two pieces, ears, upper arm, forearm, hand, claws as one bone per hand, upper and lower hind leg, hind foot, tail in three pieces, pouch.

**Elbow:** 100° at rest, 69° to 125° when it moves. Never straight: the step comes from the shoulder.

## Walk

No footprints, so nothing is known. Order of the feet borrowed from [the Diprotodon](diprotodon-model.md).

| Speed, blocks a second | When | One stride, blocks | Seconds for the four feet |
|---|---|---|---|
| 0.5 | feeding | 0.7 | 1.5 |
| 0.9 | **its own pace**, my guess: a slow walk | 1.1 | 1.2 |
| 2 | hurrying | 1.7 | 0.9 |
| 3 | the most I would show | 2.2 | 0.7 |
| 4.3 | a player walking; **licence**, if the game needs it | 2.7 | 0.6 |

Alexander's formula, v = 0.25 g^0.5 stride^1.67 hip^−1.17, hip 0.96 m. Check: stride 1.5 m, hip 0.9 m gives 6.3 km/h, as published for Diprotodon. **It is made for upright legs**; with spread arms the real strides were probably shorter.

- Tie the animation to distance, as in the Diprotodon: **walk, 1.1 blocks a cycle; hurry, 2**.
- Each arm swings out and round, not forward like a pendulum. The chest dips over the planted hand; the hips stay level.
- Hands and hind feet flat, claws clear of the ground. No gallop, no jump.
- Standing: sniffs all the time, lip feeling about. Eating: the tongue goes out, curls, pulls; the lip closes over it.
- **Digging (licence):** one hand after the other hooks in and **pulls back**, chest low, hind legs braced. It rakes; it does not shovel.

## Texture

- All free: nothing is known. Fur short on the head, longer on arms, back and tail: reasonable in a cool forest, and unlike the Diprotodon.
- Bare: lips, tip of the snout, soles. Eyes tiny and dark, 1 px, far back. No tusks.
- Ours: earth up to the elbows, worn claw tips.

## Calf

- **Nothing published on its shape.** Size borrowed from the Diprotodon's calf, itself calculated: a bit over half its mother. **Rump 11, back over the shoulder 10**, head 5 long.
- Shorter snout, bigger head and hands, softer coat: by analogy with living marsupials. Same bent arms (no study of a young elbow found).
- In the pouch the head shows **behind, between her hind legs**: inferred from wombats. Claws 1 px.

## The three versions he will choose from

| May change (nobody knows) | May not (a fossil, or the authors' reading of one) |
|---|---|
| **Face:** A, no trunk: long bare muzzle, loose grasping upper lip, long tongue · B, short trunk, 3 px past the jaw, the older idea, still defended · C, wide soft nose at the tip, small lips: possible, but nearest to the Diprotodon | long, narrow, tapering snout. Keep the eyes small: second-hand, from *P. painei* |
| **Colour:** dark brown · rust · grey, with or without a pale muzzle | bent arms, never straight |
| **Coat:** short · shaggy on arms and back | blade claws; on hands and the two outer hind toes, as in *P. parvus* |
| **Ears**, voice, markings, length of the tongue | straight, narrow hind legs; thick root of the tail |

**Our pick: A.** The thesis on near-complete *P. azael* skulls supports it (we read its abstract), and it is the face least like the Diprotodon's. To read it from 20 blocks: dark brown body, **muzzle pale from the eyes to the tip**, no dark nose pad, only two small nostrils and a dark edge to the lip. Lip: 3 wide, its last 2 px a loose tip on its own bone. Tongue: 1 px wide, dark pink, 5 px out at most (our length). Diprotodon: dark lump on a level body. This one: pale spike under a rising dark back, something thin flicking at its end.

## Second build (2026-12-28)

Preview model, kept outside this repo: 288 cubes, 72 bones, 2 units per px. Face A: pale muzzle, no trunk. Tongue of 6 pieces, knife claws, bent arms. Claws and tongue bigger than life. Print is ours: none has been found.

Head and skull share bones and teeth. A preview: nothing of it is in the game.

Second pass, same day: face sand-coloured, not bone-coloured. The tongue slides along the floor of the mouth and bends only past the chin.

Third pass, same day: shoulder brown like the back; the orange starts halfway down the arm and is duller.

Final preview, 2026-12-28: A dark nose pad above pink lips. The exposed skull has a broader nasal opening with stepped rims and stronger cheek arches. **Licence:** the rims and sockets are exaggerated to read at a distance. The soft nose and tongue leave no bone. Living geometry unchanged. Not tested in game.
