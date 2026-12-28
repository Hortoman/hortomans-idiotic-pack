---
description: "Diprotodon in pixels: body table, how it walks at each speed, texture, the calf, and what the three versions may change"
type: knowledge
status: draft
updated: "2026-12-28"
tags: [science, mobs, megafauna]
---

# Diprotodon: numbers for the model

Why each thing is so: [the sheet](diprotodon.md). Side view with a pixel grid and a player: [scale plate](img/diprotodon-scale.png). For the [picture kit](../building/model-from-picture.md): [skeleton](img/diprotodon-skeleton-1907.png) and [restoration](img/diprotodon-restoration-1907.png), both from the side, 1907, free to use. **Careful:** that skeleton was mounted with bent hind legs. Copy its proportions, not its pose; for straight legs look at the [Perth skeleton](img/diprotodon-skeleton-perth.jpg) ([photo](https://commons.wikimedia.org/wiki/File:Diprotodon_optatum_display_WA.jpg), CC0, cut out by us). **Front and top are missing: width is a calculation.** Legs bend, so build it with the generators in `design/`, not with the kit alone.

## Body

1 block = 1 m = 16 px. "Medium" is the Adelaide skeleton; "big male" is 9 % more. Bone only: add 1 to 2 px of flesh to the trunk, more to the belly.

| | Medium | Big male | From |
|---|---|---|---|
| Height at the shoulder | 27 | 29 | published |
| Hip joint above the ground | 20 | 22 | published ratio |
| Hip joint to shoulder joint | 24 | 26 | published |
| Nose to rump | 50 | 55 | photo |
| Skull length | 12 | 13 | photo; published 10 to 16 |
| Neck | 8 | 9 | photo |
| Elbow and knee above the ground | 9 | 10 | photo |
| Width of the body | 18 | 20 | my calculation, from the weight |
| Between left and right foot, centre to centre | 9 | 10 | published ratio |
| Hind foot, long x wide | 6 x 4 | 7 x 5 | photo; width from a relative |
| Front foot, long x wide | 6 x 4 | 6 x 5 | photo; width guessed |
| Tail, free part, long x thick | 10 x 2 | 10 x 2 | photo; thickness guessed |
| Front teeth showing | 1 | 1 | second-hand |

Photo measures are mine, give or take 10 %: hip to shoulder came out 6 % too long and the hip 8 % too low against the published ones.

**Silhouette, in this order:**
1. Back almost level, highest at the shoulder or just behind it, then a round fall to the rump.
2. Head big, long, carried level with the back or below it, never raised like a horse's.
3. A lump of a nose at the very tip.
4. Straight pillar legs under the body, and feet that look too small.
5. A thin tail to the knee.

**Bones to name:** body, neck, head, jaw, nose (it moves alone), ears, upper and lower part of each leg, four feet, tail in two pieces, and a pouch bone for the young. The hand needs its heel: a small box behind the wrist. Toes: 1 px claws at the front, pointing slightly inwards, a little above the ground.

## Walk

Order: left hind, left front, right hind, right front, **four even beats**, a quarter of the cycle each. Elephants tend to that [a] and living ground marsupials are close to it [b]. With a stride of 2 blocks the hind foot then comes down on the print of the front one, as in the Callabonna tracks: a check for the animation.

| Speed, blocks a second | When | One stride, blocks | Seconds for the four feet |
|---|---|---|---|
| 0.8 | grazing | 1.2 | 1.5 |
| 1.7 | **its own pace**, as in the footprints | 1.9 | 1.1 |
| 3 | hurrying | 2.7 | 0.9 |
| 4.3 | a player walking | 3.3 | 0.8 |
| 5 to 6 | the most an animal built like this might reach, by analogy with elephants | 3.7 to 4.1 | 0.7 |

Alexander's formula, hip at 1.3 m. It gives back the two published speeds, so it is applied right. [a] [Hutchinson 2006](https://cob.silverchair.com/jeb/article/209/19/3812/16362/The-locomotor-kinematics-of-Asian-and-African), [b] [Cartmill 2020](https://doi.org/10.1002/ajpa.23959): abstracts and extracts only.

- **Tie the animation to distance, not to time**, so that the feet do not slide: `query.modified_distance_moved`, as the game's own four-legged animals do. That fixes one stride per animation, so make two: **walk, 2 blocks a cycle**, up to about 2.5 blocks a second, and **hurry, 3.5 blocks a cycle**, above that. From the documentation, not tried; there is an old report of these queries misbehaving on babies.
- **At least one foot always on the ground.** No gallop, no jump, no trot with a hop. Faster means longer strides and more sway.
- Legs swing from shoulder and hip, almost straight. Wrists and ankles hardly bend.
- The weight shows in the trunk: a slow side to side roll, belly half a beat late, head nodding a little with each front foot.
- Standing: shifts its weight from one leg to another, moves the nose and lips all the time, chews **up and down**.
- Eating: head to the ground without bending the front legs, front teeth close, a tug.
- It does not dig, sit up, or take anything with its hands.

## Texture

- Short, dense, dark fur. Not shaggy: a big body in a hot plain does not need it (inferred), and the drawing by the man who dug it up is short-haired. Tufts only on the tail tip and along the back, if any.
- Bare and dark: nose, lips, soles. Wrinkled hide where the leg meets the body, thinner hair on belly and groin.
- To make it look alive (ours): dust to the knee, dried pale mud on the lower legs, a rubbed patch on the rump.
- Eyes small and dark, set far back. No tusks: the teeth only show when it eats or threatens.

## Calf
- At weaning, about 270 kg by a model that gives its mother 1,000 kg: **some 65 % of her length**, and less than half of a big male's. **13 to 17 px at the shoulder**; my pick is 15. That is our "young" in the wild.
- In the pouch the head shows **behind, between her hind legs**, facing back. She walks with her hind feet further apart: the footprints in Victoria may show exactly that.
- Its look is free: rounder, bigger head, softer coat, shorter nose, by analogy with living marsupials.

## The look we are after

The designer's pick, 2026-12-28, so that it is not "a bear with fat lips". Shapes, not a skeleton: the tables above still rule.

- **Rounded, heavier behind:** trunk in 8 slices, 15 px wide at the chest, 21 over the hips, back arched, belly hanging. The hips are flesh, our choice: the bones give 18 to 20.
- **Face:** ochre head, dark broad muzzle; big nose with two large nostrils, and under it **one long wrinkled lip** in three pieces that swing one after the other, split in two at the tip, ending about 6 px below the jaw. Pale ring round a small eye. Pointed ears, dark at the tip, wide apart.
- **Coat:** ochre on head, shoulders and back, breaking up into blue-black on belly, legs and muzzle, grey under the chest. Colour is unknown, so free.
- **Rump:** four worn, bald plates, two over two, with the thin tail in the groove. **Licence**, after the wombat; see the sheet.
- **Sitting:** upright on the rump, belly out, soles forward, hands hanging. Ours: nothing says it sat so, nothing against it.
- **Not the Palorchestes:** that one is a thin **pale** spike under a rising back; this one is broad, **dark**, on a level body.

## The three versions he will choose from

| May change (nobody knows) | May not (there is a fossil) |
|---|---|
| **Nose:** A, big bare dark nose over long pale lips that hang and never stop moving · B, big hanging lips, small nose · C, short trunk, the weakest of the three | size, level head, long hollow skull |
| **Colour:** dark brown · grey · sandy | straight legs under the body |
| **Coat:** short all over · short with a mane on the back (leaving out shaggy is my choice: it is not ruled out) | small feet, pads, a heel on the hand |
| **Ears**, voice, markings | a thin tail, not a stump |

**Our pick: A, as in "The look we are after": the nose is what you see from far away, the lip is what moves.** Nose 8 px wide and 6 high, lip a little narrower. Drawn on the same body, lips alone turned into a lump. Most good reconstructions have the big nose too.

**Size variants, almost free:** big male and smaller female, one body at two scales (100 % and about 90 %, the second is my guess).

## Second build (2026-12-28)

Preview model, kept outside this repo: 267 cubes, 26 bones, 2 units per px. Nose, hanging lip and rump plates as approved, at twice the density. The nose is soft: the skull keeps only the opening. Real prints are published; the drawing is ours.

Head and skull share bones and teeth. A preview: nothing of it is in the game.

Second pass, same day: lip one ring (3 units) shorter.
