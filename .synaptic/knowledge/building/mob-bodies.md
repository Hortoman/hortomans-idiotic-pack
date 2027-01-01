---
description: "Bodies with weight: trunk without steps, legs, feet, claws, joints, and where detail pays"
type: playbook
status: draft
updated: "2026-12-31"
tags: [building, mobs, looks, performance]
---

# Bodies

From the seven megafauna and two dinosaurs. Learned on drawings and files; what a phone says of the cost: [the budget](performance.md#the-budget-of-one-animal). Ready pieces (`loft`, `haunch`, `claw`, `toe`): [pieces](../../../tools/remodel/pieces/README.md).

## Proportions first

- **Before polishing an old body, compare it with the source:** first count the limbs and the segments on the ground, then each part as a share of the length, never in pixels. Old bodies of the pack lacked a pair of legs, a hand, a segment of an arm, and run 1.2 to 1.4 times too long with heads about twice too big.
- If the old joints force wrong proportions, say so before drawing.
- A thigh cannot look strong under a deep belly: raise the belly behind and lengthen the femur before making it thicker.
- One clean, flowing outline beats many added details. No spikes for show.

## Shape

- **Look at the black silhouette first.** If the animal cannot be named by it, no paint will help. A new *look* needs another head and outline; colours are coats.
- **Weight goes to neck, thigh, shin and foot.** A big head on thin limbs reads as a toy, unless starving is the point: then let the joints be the thick part.
- **A trunk is rings joined by flat plates, not a pile of slabs.** Same number of boxes (48 against 56 on the Diprotodon), and the steps on the back are gone. Neighbouring rings keep the same slope at the corners, or the plates twist and gape.
- **Shoulder and thigh grow out of the body:** their upper edge drowns in the flank and takes its colour and light. Paint alone does not hide the edge of a board.
- **What names the animal is part of the body,** never patches on it, and keeps the lead after every repaint: measure it, old against new, at 5 blocks.

## Feet and claws

- The foot carries the picture: heel, a tendon as its own box with a hollow before the shin, toes that part with a dark crease. A flat slab under a thin shin floats.
- **A claw is a small roof:** two plates that lean on each other, a bright straight ridge above, the lower edge cut to a curve. Four plates for a long one, so that it bends. Solid bars, however many, stay piano keys.
- Horn is dark at the root and never brighter than the face. Plates at least .3 units thick, or the export drops their edge.
- Fingers spread and curl by different amounts. All parallel, it is a glove.

## Hands of a hunting dinosaur

Palms face each other, thumb on top, the hand in line with a forearm that points forward; fingers and claws close **inwards**. Fingers that hang and curl backwards are wrong and look dead. Look from the front. Source: the sheet of the [Baryonyx](../science/baryonyx.md).

## Tail, shoulder blade, plates

- **A swimming tail is deepest at the root** and tapers to a long point, as a crocodile's. Deepest near the end, it is a paddle. Low keel, a groove along the flank.
- **What rises through the skin** (shoulder blade, hip) is a fan round the joint of the limb it turns with, closed on all sides, both ends diving where the trunk narrows. Paint it as it lies when raised; at rest it drowns.
- **Horn plates:** ridges from the root, growth lines that follow the edge, uneven wear, a tone of its own for each. Shade the root only where another plate covers it.
- The top of a leg is a low hill. With the same middle in front and behind, the plate turns a full 90° and lies like a shelf: move one edge by .2.
- Shin plates end inside the foot, well above the sole: the empty corner of a cut plate counts as under the floor.

## Arms, neck and coat of a feathered animal

Learned redrawing the Therizinosaurus, 2026-12-31. **In the pack since 2.106.101, not seen in the game.**

- **The bare body first, the plumage on top.** Feathers hide a wrong limb.
- **Shoulder at the front corner of the trunk, under the neck**, not on the ribs. In front it melts into the breast; only behind there is a dark crease. Elbow back and low, the whole forearm in sight, .7 to .8 of the upper arm, narrowest at the wrist, falling forward 20 to 35°, the hand going on in its line.
- **Place and joint first, contrast second.** A lighter arm with pale rims is easy to see, and reads as a folded wing stuck on.
- **A limb must be seen, not only be there:** paint each one a loud colour and look from the side: shoulder, elbow and wrist must each show. One arm was whole inside the trunk, and no number said so.
- **The hand that names the animal has its own size.** Make the arm shorter and the hand loses its weight with it, unless each is scaled apart. The palm turns in a joint of its own under the wrist, so that a move that aims the hand does not undo it.
- **A long neck held out looks strained.** At rest fold it in an S, head carried back, and keep the length for reaching. Write each stance as angles over the ground, not as turns added to the rest. A bigger nape is an arch of short pieces, not a lump.
- **Feathers that stand on end may be square corners** of plates on a bent neck. Cut the corners round, lay the ends flat, and add a short row at half the angle on the outer side of the bend.
- **Lids and a throat sac can work by the scale of a bone:** a lid unrolls from its rim, a ball grows inside pleats. At scale 1 the eye is shut and the sac full, so every move, dance and still must write that scale.

## Joints that look alive

From Humbaba, 2026-12-30 (his remark: a heel that sticks out behind the foot "breaks the digitigrade effect"):

- **On toes, the heel is the hock, high up.** The foot starts right under the ankle; nothing shows behind it on the ground.
- **The heel bone goes on past the hock**, in line with the long foot, and tapers. Alone it looks like a hammer: a tendon must run from its tip to the calf, on the **upper** side of the shin, and leave a thin triangle of air. Give the tendon a bone of its own that aims at the heel tip.
- **A roller across every hinge** (knee, hock, elbow, wrist), a little wider than the limb: bent or straight, the joint stays round. Kneecap in front, with its cord to the shin.
- **The upper arm stops at the elbow;** the point belongs to the forearm. Fingers: thick at the knuckle, thin between.

## What it costs

The numbers: [the budget of one animal](performance.md#the-budget-of-one-animal). What follows is how to stay inside it.

- **More detail from single plates:** [lean bodies](lean-bodies.md). Bodies made that way came out at 600 to 1,300 faces.
- **Memory is the scarce thing for the whole pack:** each sheet counts width x height x 4, seen or not. Empty rows at the foot count too: cutting them saved about 30 MB. A side need not be a power of two.
- **Bones are joints, not boxes.** A box can carry its own turn inside a bone. Last of all, `tools/light/bones.py` folds those nothing moves and `tools/light/plain.py` says whether the animal may wear the plain material. The finished Thylacoleo has 293 boxes, 201 of them turned, on 58 bones.
- **Where detail pays:** texels per unit 3 on the head, 4 or 5 on eye and lids, 2 on hands, 1.25 to 2 on the body, 1 inside. In play 1, 2 and 3 look the same; close, 1 loses lip and nostril. Count by units a block: an animal drawn at 48 needs less than one at 32. Thin plates only on their **outer** side; they overlap by .3 units.
- **Faces that no pose shows** get one flat colour and cost one texel. Do it last, and look at sleep, bite and scream first.
- Left and right limbs in a mirror share their paint. Forms that share the sheet cost no memory; each coat is a whole sheet.
- A plain animal costs almost no script time. One with a script searches once a second, not every tick, within 16 to 24 blocks.

## Check

- Holes against a **magenta** ground, both sides of thin plates drawn (the game does), at 20 pixels a unit for the joints.
- **The worst picture, not the average:** an ankle came apart in a walk with a mean error of .29 units and a worst of 4.56.
- **Export the first day**, not the last: it takes seconds and shows what the drawing hides.
- **Name the animals you make anew.** `tools/looks_to_zoo.py` without names writes every one and undoes later work on the others. After the two kings, `tools/light/tidy.py` with their names; a coat drawn at birth is `any_coat` in its table since 2.81.1. **For a change of behaviour only** (a family, a health), keep `QoL_BP/entities` and restore `QoL_RP`: the packing of the sheets came after this tool, and a second run undoes it for the models and textures it writes.
- **Size is three numbers:** `scale`, `box` and `step` in that table. One alone and the feet slide (`kings_test`).
- **Keys of a move are seconds, not shares of a turn.** Five walks were written from 0 to 1 and lasted .7 to .9: the game cut each step and it jumped (`clips_test`). Mended by letting the clip last as long as its keys, so the pace he has seen stays.

## Baking a sculpt onto a plain body: what goes wrong

Learned on the pale hydra's head, 2026-12-30, drawn only ([`light.py`](../../../tools/hydra/light.py)).

- Let each face see **only its own part**, or the lower teeth end up in the picture of the upper ones.
- Neighbouring faces share the direction in which their common corners look, or cracks open between them.
- Where many rows meet few, the odd corner lies **on** the longer edge.
- What stands off the body needs a wall back to it; look from the front and from above.
- Look at sculpt and bake side by side from eight angles, and measure with `faults`, **before** he sees it.

- **Two tubes with different numbers of sides never meet exactly:** the crack shows the inside. Let one reach some units into the other. To find cracks and clipping, paint the inside loud and count its dots from all sides (`tools/hydra/poke.py`; hydra, 2026-12-31).

## One sculpt under one hide (Ares, 2027-01-01, drawn only)

Limbs made as tubes, each with its own paint, break at every joint, however good the paint. Melt trunk and muscles into **one** distance field on a grid, push the rings of each limb out to it, and ask **one** function for the colour of a point of the body (`Flesh`, `skinned`, `hide_at` in [`naked.py`](../../../tools/ares/naked.py)). Skin that only shows when a limb moves needs a sculpt without that limb. Quick: some 40 seconds for the whole animal.
