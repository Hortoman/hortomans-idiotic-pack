---
description: "How to make a mob readable and alive: signature first, faces, coat, claws, skull under the head, footprints, checks"
type: playbook
status: draft
updated: "2026-12-28"
tags: [building, mobs, looks]
---

# Mob looks

Learned on five preview models of the [megafauna](../science/_index.md) and three rounds of corrections by the family's designer. Seen in pictures only, never in the game. Steps: [mob recipe](mob-recipe.md).

**Order of work**
1. **One signature part, bigger than life.** Say what it is before the first box: side blades, a grabbing tongue, long claws. Small and plain was the first thing rejected.
2. **Build one animal to the bar, get a yes, then the rest.** Five first drafts at once were five to redo.
3. **Judge at game distance first,** then close up. Fine grain that reads as noise is a fault: definition before detail.
4. **Corrections as before and after,** same camera, side by side.

**Face and coat**
- Teeth are the palest thing near a mouth. A pale coat next to them reads as more teeth: put a dark edge between, or move the pale back.
- Parts next to each other do not share one flat colour. Jaw, muzzle and legs all black went flat from the front; one step lighter gave depth.
- Living skin never uses the bone colours: from afar a white face looks like a skull.
- The eye must contrast with what is round it.
- Colour changes along a limb, not at the joint.
- A marking may repeat elsewhere, dimmer: strong on the tail, weak on back and neck.

**Parts that move**
- A tongue slides along the floor of the mouth and bends only past the chin, or it cuts through the jaw.
- Finger and claw are two parts with two colours. When claws get longer, check that left and right do not cross with both feet level.
- Two faces on one plane flicker: move one by 0.06 of a model unit.

**Detail and size**
- Model at 2 or 3 units per pixel and shrink with `scripts.scale` in the client entity (1/2, 1/3). Five animals of 239 to 288 boxes, each with its skull, fit textures of 256x128 to 512x512. Speed on a phone is not known.
- These went up to 1.5 times the real size, by choice of their designer.

**Skull and footprint**, for bones, the [zoo](../../playgrounds/T25-zoo/tasks.md) or a museum
- The skull sits under the head, on the same bones, with the same boxes for the teeth: it opens its mouth as the animal does. It may be deeper than the head if the fossil asks for it; write that down as a licence.
- The footprint comes from the parts of the foot that touch the ground. It is a drawing, not a copy: say if a real one is known, disputed, borrowed or invented.
- Whole skeletons: not made yet. They can hang from the same bones.
