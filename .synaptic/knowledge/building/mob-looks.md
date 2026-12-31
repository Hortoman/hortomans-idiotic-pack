---
description: "How to make a mob readable and alive: signature first, faces, coat, claws, skull under the head, footprints, moves, checks"
type: playbook
status: draft
updated: "2026-12-31"
tags: [building, mobs, looks]
---

# Mob looks

Learned on six preview models of the [megafauna](../science/_index.md) and several rounds of corrections by the family's designer. Seen in pictures only, never in the game. Steps: [mob recipe](mob-recipe.md).

**What it must pass:** [the bar](creature-standard.md). **One note for each part:** [faces](mob-faces.md) · [eyes](mob-eyes.md) · [mouths and teeth](mob-mouths.md) · [bodies, feet, claws, cost](mob-bodies.md) · [motion](mob-motion.md) · [coats and skin](coats-and-skin.md) · [boss or imagined creature](boss-checks.md). Pieces ready to use: [pieces](../../../tools/remodel/pieces/README.md).

**What costs a round when it is skipped**
1. **One signature part, bigger than life.** Say what it is before the first box: side blades, a grabbing tongue, long claws. Small and plain was the first thing rejected.
2. **Build one animal to the bar, get a yes, then the rest.** Five first drafts at once were five to redo.
3. **Judge at game distance first,** then close up. Fine grain that reads as noise is a fault: definition before detail.
4. **Corrections as before and after,** same camera, side by side.

**Face and coat**
- **Paint before boxes.** What brought a face to life was light, folds and a lip painted on the same boxes. Add or move a box only when the outline is wrong.
- Teeth are the palest thing near a mouth. A pale coat next to them reads as more teeth: put a dark edge between, or move the pale back.
- Parts next to each other do not share one flat colour. Jaw, muzzle and legs all black went flat from the front; one step lighter gave depth.
- Living skin never uses the bone colours: from afar a white face looks like a skull.
- Colour changes along a limb, not at the joint.
- A marking may repeat elsewhere, dimmer: strong on the tail, weak on back and neck.
- **Look at the head from the front and from below:** a player looks up at a tall animal. Thin plates that seem right in profile hang loose from the front.
- Start a new head from the real skull: beak, mouth line, nostril. Lips and cheeks are seldom known: say so on its page. Cheek skin needs its own bone, moved in every film that opens the jaw.
- **Fierce or unsettling** are two different faces: [eyes](mob-eyes.md). A new coat on a calm head has no character: draw the head first.
- **A hooked beak in steps:** write it as a table (place, width, bottom, top), with slices that overlap, longer at the hook. Loose short steps come apart at the tip.
- Fur, feathers, lips, folds and scaly skin have their own note: [coats and skin](coats-and-skin.md).

**Parts that move**
- A tongue slides along the floor of the mouth and bends only past the chin, or it cuts through the jaw.
- Finger and claw are two parts with two colours. When claws get longer, check that left and right do not cross with both feet level.
- **A claw is seen by contrast, not by size:** pale outer half, slim, tapering, and held away from the legs. Longer and as thick as the hand, the claw of the Baryonyx could not be read as a claw.
- **How it holds its weapons tells its mood** before any attack: folded, calm; at its sides, watching; raised, last warning.
- Two faces on one plane flicker: move one by 0.06 of a model unit.

**Moves** (measured in the files of the megafauna and the two kings, 2026-12-28; not seen in the game)
- **An attack film is no longer than the pause between two blows,** or the animal hits while the film still threatens. Warning and blow are two films. Note the second at which the blow lands: the code needs it.
- **The body goes with the blow.** An arm that waves on a still trunk is a statue.
- Each animal its own walk: one walk for seven read as one animal in seven sizes.
- In a lunge the animal travels, not the drawing, or it leaves its hit box behind.
- Plan eyelids with the head, or it sleeps with its eyes open, as the first megafauna did.

**Detail and size**
- Model at 2 or 3 units per pixel and shrink with `scripts.scale` in the client entity (1/2, 1/3). Five animals of 239 to 288 boxes, each with its skull, fit textures of 256x128 to 512x512. What it may cost: [the budget](performance.md#the-budget-of-one-animal).
- These went up to 1.5 times the real size, by choice of their designer.
- **Measure the hit box against the drawing before the detail.** Blows go through whatever sticks out. A body upright over its feet fits one box (6 % outside); a long level one does not (Baryonyx: 72 % outside today, 48 % with the best single box). Several boxes: [Bedrock traps](bedrock-traps.md).

**A body made of one repeated part** (scales, plates, spines), learned on the giant pangolin
- Build it from a few numbers: width, length, step, tilt. Three sets of numbers gave three animals, and one can be the usual look and the others its [forms](mob-ranks.md).
- Few and broad beats many and small: 433 boxes became 299 and it reads better from afar. Let the edge stand off, with a dark root and a pale worn tip.
- Patterns go by part, not by pixel: every third row pale, one in four flecked, the tail in another tone.
- **Turning into another shape:** bend the animal most of the way, close the gap with the legs, and there swap it for the second model, which swells into place in a moment. The eye forgives the swap, not an open ring.

**Another form of an animal already accepted**
- **Do not spend another family's idea on a coat.** A nod is fine, but an animal that deserves its own body (terror birds, *Gastornis*) waits for it.
- **Something real behind it:** a painting, a debate, an old drawing. No fantasy: a garden on the back, bone plates and tusks were drawn and thrown out. One joke is allowed if it is very good, and the joke lives in the name, not in the body.
- **Nothing the fossils deny.** A Thylacoleo without a tail was drawn, and thrown out: the first complete tail is long.
- Modest beats big: huge round ears turned a hunter into a cartoon.
- **Long hair moves as ropes.** Each cord is three pieces hanging from one another. They fall straight down whatever the body does, and each swings a little later than the one above. Only sines. Drawn, not tried in the game.

**Skull and footprint**, for bones, the [zoo](../../playgrounds/T25-zoo/tasks.md) or a museum
- The skull sits under the head, on the same bones, with the same boxes for the teeth: it opens its mouth as the animal does. It may be deeper than the head if the fossil asks for it; write that down as a licence.
- The footprint comes from the parts of the foot that touch the ground. It is a drawing, not a copy: say if a real one is known, disputed, borrowed or invented.
- Whole skeletons: not made yet. They can hang from the same bones.
