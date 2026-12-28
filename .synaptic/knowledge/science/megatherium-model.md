---
description: "Megatherium in pixels: body table, walking and standing up, speeds, texture, the three stages, and what the three versions may change"
type: knowledge
status: draft
updated: "2026-12-28"
tags: [science, mobs, megafauna]
---

# Megatherium: numbers for the model

Why each thing is so: [the sheet](megatherium.md). [Scale plate](img/megatherium-scale.png): the London cast on four legs, Ward 1866, free to use, tree removed. [The same animal upright](img/megatherium-upright.jpg): copy the pose from here. [The hand](img/megatherium-hand.png). **Front and top are missing: width is a calculation.** **Careful:** the foot is mounted too much on its edge, and one arm is lifted.

## Body, adult

1 block = 1 m = 16 px. Bone only: add 1 px of flesh, 3 or more under the belly. Paint the fur: 3 cm is half a pixel.

| | px | From |
|---|---|---|
| Height at the shoulder | 34 | published, 2.13 m |
| Length with the tail | 87 | published, 5.41 m; sets the scale |
| Nose to rump | 65 | plate |
| Hip joint above the ground | 23 | plate |
| Shoulder joint above the ground | 26 | plate |
| Hip joint to shoulder joint | 37 | plate |
| Knee / elbow above the ground | 12 / 16 | plate |
| Skull length | 12 | published, 76 to 79 cm |
| Visible neck | 6 | plate |
| Width at the hips | 24, with flesh 26 | published, "upwards of five feet" |
| Depth at the eighth rib, spines included | 14, with flesh and belly 18 | plate; flesh guessed |
| Width at the ribs | 20, with flesh 22 | my calculation: 11 feet round there, 0.89 m deep |
| Arm with the hand, stretched | 36 | published, 2.24 m |
| Tail, free part | 29 long, 9 thick at the root, 3 at the tip | plate; root from Ward's "six feet around"; tip guessed |
| Hind foot, long x wide | 14 x 8 | prints of the track-maker, 85 x 49 cm |
| Hand on the ground | 5 x 4 | prints, 33 x 27 cm |
| Claws, hand / foot | 3 / 2 | claw marks, up to 17 and 15 cm |
| Between left and right foot, centre to centre | 16 to 18 | my calculation from one track: 1.50 m outside, 0.78 m inside, foot 0.48 m |

**Error of the plate:** scaled by length, the shoulder comes out 2 to 6 % too low, the skull within 2 %, the thigh bone (68 cm) inside the published range. The skeleton is a composite: bones from two collections.

**Weight check (my calculation):** a trunk 22 px wide, 18 deep and 37 long is 2.8 cubic metres, about 2.8 of the 3.7 t. **Do not make it fatter.**

**Silhouette, in this order:**
1. A back almost level on four legs; the mass is at the hips.
2. A tail as thick as a leg, sloping down straight on from the back. On four legs the tip hangs some 12 px up; it touches only when the animal rears.
3. A small, narrow, long head on a sloping neck.
4. Short thick hind legs on very long feet.
5. Long arms, thinner than the legs, ending in hooks turned inwards.

**Bones to name:** body, chest (apart from the hips: it must rear), neck, head, jaw, lip, ears, upper arm, forearm, hand, **three claws a hand**, thigh, shin, foot, foot claw, tail in three pieces, and a seat on the lower neck for the rider.

**Feet.** Foot tilted about 35 degrees **from flat**, outer side and heel down, single claw pointing inwards, its tip barely touching or just clear. Hand: weight on the outer side, claws turned in under the wrist, bearing nothing, tips brushing the ground.

## Build: a big one, x 1.12

The designer wants it a little taller on four legs, and the bones allow it: thigh bones reach 78 cm, the London one is about 68, so the largest known were some 1.15 times bigger. **Multiply every length in this file by 1.12, stages and strides included.** No licence needed.

| | London | Build |
|---|---|---|
| Shoulder | 34 (2.1 m) | **38, with flesh 39 (2.4 m)** |
| Hip joint | 23 | 26 |
| Nose to rump / tail | 65 / 29 | 73 / 32 |
| Head, standing up | 4.1 m | 4.6 m |
| Claws, standing up | 5.5 m | 6.2 m |
| Weight, by size cubed | 3.7 t | about 5.2 t |

## Standing up

- Everything turns round the hip, 23 px up. Trunk at **45 degrees**, tail on the ground in a curve: a stool with three legs.
- **Head about 65 px (4.1 m), my calculation:** hip 1.45 m + 2.83 m from hip to skull base x sin(12.7 + 45 degrees) + 0.25 m of head.
- **Claws about 88 px (5.5 m) at most, my calculation:** shoulder joint at 1.45 + 2.34 x sin(5.9 + 45) = 3.3 m, plus the arm, 2.24 m. With the hand hooked, about 5 m.
- So the hive 4 blocks up and the trunk stripped 4 high are right. The blow at 8 blocks is licence: show things falling, **not longer arms**.
- Order (ours): thighs push, tail touches, a short sway, arms go up. About 2 seconds up, 1.5 down. Pulling: hook, bend the elbow, branch to the lip, tug. No tongue.

## Walk

Alexander's formula: v = 0.25 x 9.81^0.5 x stride^1.67 x hip^-1.17, hip at 1.45 m. **Checked** on four tracks of [Mazzetta and Blanco 2001](https://www.app.pan.pl/archive/published/app46/app46-235.pdf), table 1: 1.36, 1.72, 2.56 and 0.47 m/s against their 1.4, 1.7, 2.6 and 0.5.

| Speed, blocks a second | When | One stride, blocks | Seconds for the four feet |
|---|---|---|---|
| 0.5 | feeding | 1.0 | 2.0 |
| 1.2 | wandering | 1.7 | 1.4 |
| 1.7 | **the pace of the footprints** (2.3 at most) | 2.1 (2.5) | 1.2 (1.1) |
| 3 | angry; the most a walk gives (a player walks at 4.3) | 2.9 | 1.0 |

The paper says a stride of "about 2.50 m", but its 35 prints in 35.5 m, and its pace angle and width, give about 2.1: I use that. The whole table is inferred. "Slower than walking" fits.

- Left hind, left hand, right hind, right hand, four even beats. **The weight is behind**; the hands touch lightly.
- **A check** (my calculation): with 2-block strides the hand print stays some 0.8 blocks ahead of the hind print, much as in the real track.
- Tie the animation to distance, not time: `query.modified_distance_moved`. **2 blocks a cycle** serves all speeds up to 2.3.
- Hips roll slowly, the tail swings half a beat late. No gallop, no hop.

## Texture

- Dense short fur, a little longer on forearms and neck (ours). Bare and dark: tip of the muzzle, lip, soles, outer edge of hands and feet.
- Claws horn-coloured, worn and pale at the tip. No front teeth, even with the mouth open.
- Ours: dust to the knee, a rubbed patch on the back, a worn strip under the tail.

## The three stages

No young skeleton is known for certain. Sizes below are ours, except the newborn.

| | Baby | Youngster | Adult |
|---|---|---|---|
| Size against the adult | 35 % (**inferred** at birth: 29 %, from 86 kg) | 60 % (free) | 100 % |
| Shoulder | 12 | 20 | 34 |
| Nose to rump | 23 | 39 | 65 |
| Free tail | 8 x 3 | 13 x 5 | 29 x 9 |
| Skull | 6 | 9 | 12 |
| Hind foot | 5 x 3 | 9 x 5 | 14 x 8 |
| Length of a hand claw | 1, blunt | 2 | 3 |
| Weight, by size cubed | about 160 kg | about 800 kg | 3.7 t |
| Shape | big head, short muzzle, round belly, arms as long as legs | thin, big feet and claws, tail **too short to prop it** | hips first |

- **Baby:** rides **on the back**, as a giant anteater's does, belly down, claws in the fur behind the shoulders. When she rears it needs its own pose, holding on. Softer, longer coat (free).
- **Youngster:** the short tail is our reason for its falls: it rears, finds no stool, sits down hard.

## The three versions he will choose from

| May change (nobody knows) | May not (there is a fossil) |
|---|---|
| **Coat:** A, dense and short, 3 cm · B, long and shaggy, as in old drawings; the heat model finds it too hot · C, almost bare and wrinkled; too cold by the same model | hips wider than the chest, a thick tail long enough to prop it |
| **Colour:** sandy brown · dark brown · grey | three claws a hand, one a foot, turned in |
| **Lip:** slightly or clearly pointed, on its own bone | small narrow head, deep jaw, no front teeth, no trunk |
| **Ears** (small in most drawings), voice, markings | the foot tilted, heel down |

**Our pick: A.** Sandy brown, darker arms and back, paler throat, a bare dark pointed lip that never stops working. It is the only coat with a calculation behind it, it gives hair to the shears, and hips, tail and claws stay visible.

## Second build (2026-12-28)

Preview model, kept outside this repo: 239 cubes, 55 bones, 2 units per px. Sloth eye mask, cone lip, three hooked claws bigger than life, tail as a stool. Skull without front teeth. Prints of the track-maker are published (hind foot 85 x 49 cm); the maker is inferred.

Head and skull share bones and teeth. A preview: nothing of it is in the game.

Second pass, same day: bigger honey-coloured eye (licence: eye colour is unknown). Skull jaw deeper than the head allows. Hand print shortened towards the published size.

Third pass, same day: 245 cubes, 61 bones. Each claw now has a visible finger. The middle claw is about 1.05 blocks from base to tip (0.69 before): **licence**, asked for by the designer; the longest claw mark known is 17 cm. Claws turn in 25 degrees instead of 34, so the two hands do not cross when level.

Final preview, 2026-12-28: Shorter-looking fur on the trunk and limbs. A wider socket and a more pronounced descending cheek process. **Licence:** the relief is exaggerated; the deep lower jaw still extends below the living head. Living geometry unchanged. Not tested in game.
