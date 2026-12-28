---
description: "Whollydooleya in pixels: a borrowed devil body scaled to 20 to 25 kg, its three-beat lope, scars, the pup, and what the three versions may change"
type: knowledge
status: draft
updated: "2026-12-28"
tags: [science, mobs, megafauna]
---

# Whollydooleya: numbers for the model

Why each thing is so: [the sheet](whollydooleya.md). Side view with a pixel grid and a player: [scale plate](img/whollydooleya-scale.png). **The outline on it is a living Tasmanian devil made bigger** ([Margot Michaud, CC0](https://www.phylopic.org/images/b511b4fa-c6c4-437e-b286-3c67c3b1aaac)). No skeleton of this animal exists, so there is nothing to copy: **every number here is borrowed**.

## From devil to Whollydooleya

Same shape, more weight: lengths grow with the **cube root** of the weight. My calculation, from 8.2 kg, a published mean for male devils [4]:

| To | Lengths x |
|---|---|
| 20.3 kg (third molar) | 1.35 |
| **22.5 kg, the middle, used below** | **1.40** |
| 25.5 kg (second molar) | 1.46 |

Soft spot: the source gives the lengths of 37 males but not their weight. If they weighed 10.2 kg, its other mean, 1.40 becomes 1.30. Real animals also get stouter legs as they grow: thick rather than thin.

## Body

1 block = 1 m = 16 px. "Real" is the devil x 1.40. **"Build" is Real x 1.25. Licence, for the player:** the six war wounds must be read in play, and at real size an ear is 1.4 px, too small to have a notch. At 1.25 it is 2. It then looks like a 44 kg animal (my calculation).

| | Devil, mm | Real, px | Build, px | From |
|---|---|---|---|---|
| Height at the shoulder | 300 to 340 | 6 to 7.6 | 9 | 300 second-hand, x 1.23 if that was a 12 kg male; 340 the outline |
| Nose to tail base | 568 | 12.7 | 16 | published |
| Tail | 256 | 5.7 | 7 | published |
| Tail, thick at the base | over 50 | 1.1 | 2, then 1 | published, plus hair |
| Head, long | 138 (skull) | 3.9 | 5 | outline; skull published |
| Head, wide | 111 (skull) | 3 | 4 | skull published, muscle added |
| Head, high | | 2.9 | 4 | outline |
| Ear, high | 64 | 1.4 | 2 | published |
| Body, deep | | 4.2 | 5 | outline |
| Body, wide | | 3 | 4 | my calculation, from the weight |
| Hip joint to shoulder joint | 328 | 7.3 | 9 | photo |
| Hip joint above the ground | | 4.8 | 6 | leg bones, bent; my estimate |
| Upper arm / forearm | 117 / 107 | 2.6 / 2.4 | 3 / 3 | photo |
| Thigh / shin | 109 / 106 | 2.4 / 2.4 | 3 / 3 | photo |
| Hind foot, long x wide | 91 | 2 | 3 x 2 | published; width guessed |
| Front foot, long x wide | 87 | 1.9 | 2 x 2 | photo; width guessed |

The photo is a [devil skeleton in Cambridge](https://commons.wikimedia.org/wiki/File:Em_-_Sarcophilus_harrisii_-_6.jpg) (Emőke Dénes, CC BY-SA, not stored here), measured by me with its skull as the ruler. Against published lengths: hind foot 4 % too long, nose to tail base 3.5 % too long, tail 14 % too long.

**Silhouette, in this order:**
1. A head too big for the body, on a neck as thick as the head.
2. Low, with a slightly arched back; the front heavier than the back.
3. Short snout, square end, bare nose.
4. Round ears standing up.
5. A fat, carrot-shaped tail, held out straight.

**Bones to name:** body, chest, neck, head, jaw, two ears (each: whole, notched, gone), upper and lower part of each leg, four feet, tail in two pieces (the second hides for the stump), and a pouch bone at the back. The jaw needs its own bone and must open very wide: the gape is its face.

## Gait

Below, for Build, hip at 0.375 m. Strides from Alexander's formula, v = 0.25 x g^0.5 x stride^1.67 x hip^-1.17. Check: stride 1.5 m and hip 0.9 m give 6.3 km/h, as published for the [Callabonna Diprotodon](https://doi.org/10.1671/039.029.0316). A start, not a measure: I found no published strides of a devil.

| Speed, blocks a second | When | One stride, blocks | Seconds |
|---|---|---|---|
| 0.8 | sniffing, stiff-legged threat | 0.5 | 0.65 |
| **3.3** | **its own pace, the lope** | 1.2 | 0.35 |
| 5.6 | a player sprinting: "angry" | 1.6 | 0.3 |
| 8 | the most, a short burst | 2 | 0.25 |

3.3 and 8 are the devil's 10 and 25 km/h times 1.18, the square root of 1.40 (my calculation; the 25 is second-hand). So the spec's "about sprinting" is fair for a charge.

- **The lope, three beats:** right hind · left fore · **left hind with right fore**. Order published [4], timing not: start with even beats, and let the body rock. This limp is the devil's signature.
- **Slow walk:** four beats, one foot at a time. The hind print falls partly on the front one ([footprint guide](https://tasland.org.au/wp-content/uploads/Footprint-Guide.pdf)). The order is not given: use left hind, left fore, right hind, right fore.
- **Charge:** a bound, both hind feet pushing almost together.
- **It hardly ever walks.** Going somewhere means the lope.
- Tie the animation to distance, not to time (`query.modified_distance_moved`): one for the walk, one lope of 1.2 blocks a cycle, one bound of 1.8. Not tried.

**Poses worth having, all from devils:** the gape, held still for seconds · one front paw up, frozen · stiff legs with tail hair on end · two of them upright, paws on each other's shoulders, jaw against jaw · the loser running tail up, the winner at its rump · sitting back on its tail to tear meat.

## Texture

- Short, shiny coat, longer on the tail. Bare: nose, lips, ears, soles. Whiskers: two thin planes, back past the ears.
- Use twice the usual pixels on the head only, if the pack allows it: the wounds live there.
- **Ears turn red when it is angry** (devil, second-hand). Seen from far.
- Teeth: long upper canines and a row of narrow blades. **No flat grinding teeth.**

**Wounds, where devils really get them** [5]: muzzle 48 %, rump and tail 29 %, ears about 7 %, eyes none. If the game rolls dice, use those weights. A stump is 1 to 2 px, bare. A split muzzle shows teeth; surviving it is **licence**, and so is the white eye. Leave the flank plain, or its scar will not read.

## The two stages

| | Pup, px (Build) | Adult |
|---|---|---|
| Shoulder | 6 | 9 |
| Nose to tail base | 12 | 16 |
| Head, long x wide x high | 4 x 3 x 3 | 5 x 4 x 4 |
| Hind foot | 2 x 2 | 3 x 2 |
| Tail | 5 | 7 |
| Ear | 2 | 2 |

- From devils of 9 months [5]: legs 72 %, head 74 % long but only 66 % wide, feet 81 %. So **a narrow face and big feet**, not a small adult. Ears as big as the adult's are **licence**, to look young.
- No wounds, ever: true of devil pups.
- In the pouch the head shows **behind**, under the tail: a devil's pouch opens backwards. Then the den, not her back.

## The three versions he will choose from

| May change (nobody knows) | May not |
|---|---|
| **A, the devil:** black, white chest band, legs as in the table | the size class |
| **B, its own animal:** legs 1 px longer, snout 1 px longer and slimmer, dark red-brown, pale bars on the rump, red ears | blade teeth, not crushing ones |
| **C, the big quoll:** brown, pale spots, longer tail, small head | four legs, and room for the six wounds |
| Voice, ears, markings, how shaggy | |

**My pick: B.** The tooth says "not a devil": another branch, and a slicer without the devil's bone-cracking wear, so a lighter snout is the honest guess. Keep the devil's lope, gape and scars: they are the character. Pale rump bars are also Uchytel's idea, so draw our own. C is the weakest: a small head cannot carry the wounds.

[4], [5]: sources in [the sheet](whollydooleya.md).

## Second build (2026-12-28)

Preview model, kept outside this repo: 268 cubes, 37 bones, 3 units per px. Rust coat, cream bars, black crest that rises, red ears. Each one differs: notched or torn ear, blind eye, split lip, scars, a stump. Skull borrowed from the devil (one tooth is known). Print borrowed too.

Head and skull share bones and teeth. A preview: nothing of it is in the game.

Second pass, same day: pale bars off the face, so that only the teeth are pale near the mouth. They stay on back and tail.

Third pass, same day: muzzle and jaw a step lighter than the legs, for depth. Dim stripes from neck to back, weaker than the tail's and away from the teeth.

Final preview, 2026-12-28: Darker rump and tail behind the bands. A taller sagittal crest and a stronger lower jaw, joined at the chin. **Licence:** these shapes are invented for readability, not inferred from the tooth. Living geometry unchanged. Not tested in game.
