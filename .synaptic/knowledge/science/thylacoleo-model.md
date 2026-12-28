---
description: "Thylacoleo in pixels: body table, how it walks, bounds and climbs, texture, the cub, and what the three versions may change"
type: knowledge
status: draft
updated: "2026-12-28"
tags: [science, mobs, megafauna]
---

# Thylacoleo: numbers for the model

Why each thing is so: [the sheet](thylacoleo.md). Side view with a pixel grid and a player: [scale plate](img/thylacoleo-scale.png). For the picture kit: the [body outline](img/thylacoleo-outline.png) from the side (both from Wells and Camens 2018, fig. 11, CC BY 4.0, cropped by us) and a [skull](img/thylacoleo-skull.jpg) in three quarters, with a kangaroo's foot bone laid in its jaws ([photo](https://commons.wikimedia.org/wiki/File:Thylacoleo_carnifex_skull.jpg) by David Hocking, Museum Victoria, CC BY 4.0, made smaller by us). **Careful:** the outline's tail is too short, by the paper's own bone lengths. **Top view and body width are missing: width is a calculation.**

## Body

1 block = 1 m = 16 px. "Cave" is bone only: the authors' drawing, **put together from several animals**, which I scaled to the leg bones of one, WAM 02.7.1 from the Nullarbor. **"Build" is what we model: 1.25 times that, plus flesh.** It reaches the museum's 75 cm at the shoulder, and a round body of that size weighs about 96 kg, near the published weights (my calculation). The largest published skull asks for only 1.16, and I read of no leg bone that big. So Build is the top of what is defensible, a **licence** taken because a player has to ride it.

| | Cave | Build | From |
|---|---|---|---|
| Height at the shoulder | 9 | **12** | drawing; museum, second-hand |
| Hip joint above the ground | 7.6 | 9.5 | drawing |
| Hip joint to shoulder joint | 9.3 | 11.5 | drawing |
| Nose to rump | 15 | 19 | drawing |
| Head, long x wide x high | 3.3 x 3 x 2.5 | 4.5 x 4 x 3.5 | published skulls (3.3 to 3.8 long, 3 to 3.2 wide), plus flesh; height from the drawing |
| Neck, long x thick | 2 x 3 | 2.5 x 4 | drawing |
| Body, deep x wide | 4.6 x 4.6 | 6 x 6 | drawing; width assumed round |
| Elbow above the ground | 4.4 | 5.5 | drawing |
| Knee above the ground | 3.9 | 5 | drawing |
| Hand, long x wide | 2.4 x ? | 3 x 2.5 | drawing with flesh; width guessed |
| Hind foot, long x wide | 3.1 x ? | 4 x 2 | the same; "narrow" is second-hand |
| Between left and right foot, centre to centre | ? | 4 | guessed; hip sockets 1.7 px apart, published |
| Tail, long | 10 | 13 | **published** bones, plus a tenth for the discs |
| Tail, thick, root to tip | 1.5 to 0.5 | 2 to 1 | drawing |
| Thumb claw | 0.5 | 1 | published, at most 28 mm; **enlarged** |
| Cheek blade, long | 0.8 | 1 | published |

**Error of the drawing:** four published leg bones give 0.54 to 0.64 mm per dot; I used 0.60, so **give or take 10 %**. The skull then comes out at 20.7 cm, against 20.6 to 24 published. The largest animal, by weight alone, would be 14 px at the shoulder.

**Licence:** thumb claw and front teeth are drawn one pixel big, more than life, because the player must read them in two seconds.

**Silhouette, in this order:**
1. Low and long, **highest over the loins**, sloping down to neck and tail: a slinking hump, not a lion's level back.
2. Short, square head, as wide as it is long, hanging a little below the back.
3. Thick forearms and big hands, with the thumb sticking out inwards.
4. Tail as a continuation of the body: no step at the root, tip curved up.
5. Bent knees and elbows, hind feet flat.

**Bones to name:** body in two pieces that barely bend (chest, loins), neck, head, jaw, ears, upper and lower part of each leg, four feet, **two thumbs of their own**, tail in three pieces (the first stiff), and a pouch bone opening backwards.

## Second build: x1.5, two units per pixel (2026-12-28)

**This replaces the "Build" column.** Every length above x1.5, so 18 px at the shoulder. Three parts go further, because their designer wants them seen in play:

| Part | Ours, px | A real one x1.5 | More than that |
|---|---|---|---|
| Head, long | 9 | 6.75 | x1.3 |
| Upper side blade, long | 3.5 | 1.2 | x3 |
| Thumb claw, along the curve | 4 | 0.7 | x6 |

- **The blades are premolars, not molars** ([Werdelin 1988](https://publish.csiro.au/zo/ZO9880565), abstract, as given by a search; the molars behind them shrank). The lower one is modelled **inside** the upper one, so they pass like shears: how shears work, not a published measure.
- **The thumb is a true thumb, digit one**, unlike the panda's, which is a wrist bone. It closes against the palm.
- **Bones added:** two lips that lift to show the blades, a cheek that follows the jaw at half its angle, fingers apart from the hand, thumb in five pieces.
- **Mouth: 58 degrees, licence.** The paper says the opening was limited; the designer wants the teeth seen. Wide only to threaten and to drop; when it eats, 45.
- The preview model is kept outside this repo.

## Walk, bound, climb

Alexander's formula, v = 0.25 x g^0.5 x stride^1.67 x hip^-1.17, hip at 0.6 m. Checked: with the 1.31 m stride of the Victorian giant it gives 5.5 and 8 km/h for hips of 0.83 and 0.6 m, as [Carey and others](https://doi.org/10.1016/j.quascirev.2010.11.021) publish.

| Speed, blocks a second | When | One stride, blocks | Seconds for the four feet |
|---|---|---|---|
| 0.6 | stalking | 0.6 | 1.0 |
| 1.2 | **its own pace** | 0.9 | 0.75 |
| 2 | hurrying | 1.2 | 0.6 |
| 4.3 | a player walking: already a bound | 1.9 | 0.45 |
| 6.5 | the burst, faster than a sprinting player | 2.5 | 0.4 |

The last two rows are **a guess**: nobody has published a speed, and the formula is only checked for walks. A devil does nearly 7, being ten times lighter. Keep the burst to 2 or 3 seconds, then tired: that is what the bones allow.

- **Walk:** "awkward", says the paper; the diagonal order is my reading. Heavy on the hands, back still, thumbs off the ground.
- **Bound (half bound, as devils and koalas):** hind feet push together, hands land one after the other. **The back does not fold like a cheetah's.** Two animations tied to distance: walk 1 block a cycle, bound 2.
- **Climb (inferred):** arms spread round the trunk, thumbs hooked, one reach at a time, then both hind feet pushed up together, as koalas do. The tail leans on the trunk.
- **Perch:** lying along the branch, thumbs over the edge, tail hanging; it does not grip.
- **Drop:** arms open, thumbs out, mouth wide open (licence; a real one would keep it nearly shut until it lands). It falls, it does not glide.
- **Eating:** sits on hind legs and tail, holds the meat in both hands, cuts with the **side** of the mouth.
- Mouth: about 45 degrees when it eats (my choice; the paper only says "limited"); 58 to threaten, licence.

## Texture

- Short, dense coat, thinner on the belly. Koala or possum, not lion: **no mane.**
- Bare and dark: nose, palms, round pads.
- Eyes forward, set wide apart. The glow of the tell is ours.
- Teeth, closed: two pale points at the front. **No fangs at the sides of the mouth.** Blades show only from the side, with the mouth open.
- Hind foot: a blunt big toe, apart, without a claw; two joined toes; curved claws on the rest.

## Cub
- **Pouch, 5 minutes in the game:** the head shows **behind, between her hind legs**. The pouch is well supported, its opening inferred.
- **Cub:** 7 px at the shoulder, some 60 % of the adult. **Licence:** no size is published. Head at 75 %, not 60, larger ears, shorter tail and muzzle, by analogy with living marsupials.
- It climbs, clumsily: the small claw marks in the cave are thought to be the young.
- Softer coat, paler markings (ours).
- **Adult:** the table above. The sexes differed in size (second-hand); which was larger I did not find.

## The three versions he will choose from

| May change (nobody knows) | May not (there is a fossil) |
|---|---|
| **Coat:** A, bark grey-brown with short, broken, darker stripes on the upper back · B, rust with clear stripes and a tufted tail, as in the painting · C, plain grey with a pale chest, a meat-eating koala | low body, stiff back |
| **Ears:** A, small and round · B, pointed · C, big and furry | short, wide head |
| **Nose:** A and C, large, bare, dark · B, small | front teeth instead of fangs, a blade on each side |
| **Tail hair:** short · tufted · bushy at the root | long tail, thick at the root |
| Voice, eye colour, scars | hooked thumb held apart, flat hind feet |

**Our pick: A.** It lives by not being seen, and broken stripes on the upper back are what bark and shadow look like; they also nod to the painting without betting on it. B is the boldest and rests on a disputed picture. C is the least frightening.

Exported to the pack's format as a test, 2026-12-28, outside this repo: one 256 x 256 texture for animal and skull. Not seen in the game.

Third pass, same day: a dark edge at the corner of the mouth separates the teeth from the white cheek.

Final preview, 2026-12-28: A slightly longer exposed skull, a deeper lower jaw and a stronger ascending ramus. **Licence:** the extra length and depth are for the exhibit. The incisors and shearing teeth have not moved. Living geometry unchanged. Not tested in game.
