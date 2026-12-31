# T29: our side of the two kings

Ordered 2026-12-28, his words: "Dont add yet but lets get onto building our side of the two kings. See what makes the new therizino be new and tell me what do i need to tell you to flesh out baryonyx". **Design only: nothing goes into the pack yet.** "Our side" read as what the animals do, beside the looks the megafauna's designer drew (my reading).

What makes the new Therizinosaurus new ([its page](../../../tools/therizinosaurus/README.md)): a temper (snubs, goes soft with whom it trusts), a craft (combs a tree, winds a ball: rope, nets, saddles), young that copy the adults. The new [Baryonyx](../../../tools/baryonyx/README.md) has hunting moves (lurk, hook, strip, swim) but no temper and nothing it gives. Both are class "icon": [class, tier, looks](../../knowledge/building/mob-ranks.md).

- [x] T29.1 His answers (2026-12-28), below
- [ ] T29.2 Design of both, written here, for his yes
- [ ] T29.3 Build, one ability at a time, only on his yes

## His answers (2026-12-28), his words

- Character: "Pelican stork grizzly. Protective and uncannily bird like in behaviour, observant and ruthless, snapping its neck from a retracted position in quick lunges"
- Taming: "3: its so vicious only raiding one and feeding during each life stage ensures loyalty" (3 was "Raise a young one")
- Tamed: carries you in water. He did not pick fishing for you, scales, or ambush.
- The pair: "Let [Alfaromega] decide team effort". Open for Alfaromega; do not design it.

## Design of the Baryonyx, waits for his yes (T29.2)

From his answers:
- **Wild:** lives by water, neck drawn back, head following whoever is near (bird-like). Lunges and snaps fast from that pose. Guards its young ruthlessly.
- **Taming:** raid a family and take a young one; the parents come after you. Feed it at young, teenage and adult stage (fish or meat). Grown wild ones cannot be tamed.
- **Tamed:** carries you, fast in water, walks on land.

My proposals, not asked for (an icon should have 5 or 6 things):
- guards its rider and owner with the same lunge;
- lookout: draws its neck back and stares at a hostile thing before you see it.

Open: what happens if a stage is not fed (my pick: it stays, but turns wild again when grown).

Real animal: its neck could not strike like a heron's ([sheet](../../knowledge/science/baryonyx.md)). The lunge is game invention, by his order. It needs a new pose and lunge animation on the designer's look.

## His thematic references for the Baryonyx (2026-12-29), context for whoever takes T29 next

His words, spelling tidied: "The curved neck prepared to strike, the reptilian but bird-like cold calculating intelligence and malice. It would observe and be frigidly unpredictable. Berserk mode Eva is a relevant reference, as when babies are threatened the proud animal is desperate and lashes out with its mouth and voice, when the animal normally uses only precise calculated strikes to hunt and is unfazed by others, in contrast to Therizino's overt territoriality but nobler demeanor. Baryonyx is reserved but loses all dignity when desperate. Swan is reference for the cold gaze and unnatural and uncanny head (vertical) and eye position, with an unnerving tendency to look intensely at you with a turned head, alternating sides to gauge depth like a bird of prey. Lagiacrus is reference for a flexible curved neck that snaps forward from its resting position on a scaled animal. The animal would have its neck and arms tucked to its body, making it deceptively fast when finally snapping at prey or going berserk, compared to its usual observant nature."

**The three pictures he sent** (not kept here, they are not ours; take the idea, copy no design):

1. A frame of the purple Evangelion unit going berserk: head thrown up, jaws torn open as wide as they go, all teeth bared, a white blank eye. Take: **total loss of composure**.
2. Lagiacrus (Monster Hunter), sitting: a long scaled neck rising in a curve from a heavy body, head angled down at the viewer, forelegs splayed, tail curled high. Take: **how a flexible neck can look on a scaled animal, coiled before it shoots forward**.
3. A pencil drawing of two long-necked, swan-like creatures with long hooked forelimbs: necks in a tight S, small heads, round staring eyes, forelimbs folded to the chest, one looking sideways and one head-on. Take: **the uncanny cold stare and the folded, patient posture**.

**What this asks of the build** (my reading):
- Resting and watching: neck pulled back in an S, arms tucked, very still. The head follows you, tilts, and swaps which side faces you.
- Hunting: one precise snap from that pose, then back to it. It ignores bystanders.
- Young threatened: a separate berserk state, wild repeated lunges, gaping mouth, loud calls, none of the usual control.
- Contrast to keep: the Therizinosaurus shows its territory openly and stays noble; the Baryonyx is reserved until it breaks.

## For the build: the rhythm of the new attacks (measured 2026-12-28)

From the megafauna's designer, with the files of both looks. The attack film lasts 5.3 s and today's kings hit every 1.6 s: used as it is, the animal hits while the film still threatens.

| | Until | The blow |
|---|---|---|
| Therizinosaurus | threat until about 2.5 s | two slashes after it |
| Baryonyx | hidden until about 1.8 s | bursts out at 2.0 s |

The designer's proposal, not an order: cut it in two, a long warning or lurk and a snap that fits in the pause. That suits the still neck and the sudden lunge asked for above. Rules for moves: [mob looks](../../knowledge/building/mob-looks.md). Fur and scaly skin, when either body is touched: [coats and skin](../../knowledge/building/coats-and-skin.md).

## The look, reworked (2026-12-29), waits for his yes

His words: "Of course you have to irterate in the model with the ideas in mind. With really soulful eyes and with malice behind it". Done in `tools/baryonyx` (not in the pack): six-piece neck coiled in an S, arms folded, large forward eyes (round pupil, two lights, lid line and brow slanting down to the snout), moves `watch`, `snap`, `berserk`. Up to 495 boxes (mud); the heaviest mob of the pack has 425: trim before it replaces today's. The zoo still shows the first version.

## A new creature from concept (2026-12-29), waits for his word

His words on the reworked model: "Better but not quite. Take seriously my long descriptions and referenced in style. It has to be uncanny and cruel, disregard in some way the existing model to flesh out from concept. Try and make it to the quality levels of therizino and the humbaba project that the other lamarck instance is carrying out".

Drawn: `tools/baryonyx/concept/baryonyx_concept.py`, pictures beside it (a drawing only: no bones for films, not exported, not in the pack). Swan S neck and small high head with a fisher's jaws and lipless grin, huge ringed eyes that face you, pale plated throat and black side stripe (heron colours), slack pouch, grizzly hump and arms with bloody hooks on stork shanks, old claw scars. Poses: calm, gaze, stare, snap, berserk (white eyes). 281 boxes. The earlier reworked model stays in `tools/baryonyx/models` untouched by this.

If he says yes: give it joints and films, then export. River and mud coats after.

### Head, second pass (2026-12-29), waits for his word

His words: "The concept is much better represented i like this direction, the head needs some work as the eyes break the immersion completely for now. I like the chaotic teeth . The eye position has to be fixed and shape polished so its resting vertical head posture is menacing, heres more references for that effect. The sideways gaze is achieved more from pitching the head to the sides rather than pointing the muzzle to the side, more like a horse than a dog would". References (not kept): a shoebill facing the viewer, small pale eyes under a heavy brow over a hanging bill; a drawn dinosaur head-on, small red forward eyes on a broad hanging face.

Kept: the concept, the chaotic teeth. Done: smooth tapering skull, small sunken forward eyes under a V brow, horn-coloured muzzle, head hangs near vertical at rest; the sideways look swivels the head about the muzzle (muzzle stays down). Eyes pale now; red offered (`pictures/eyes.png`).
- Eyes, third pass (2026-12-29). His words: "Im still not sold on the eyes. Its a bit too goofy and looks almost relaxed instead of intense". Round ringed eyes and two dark brows dropped. Three offered in `pictures/eyes.png`: A hooded (in the drawing now, my pick), B pinpoint, C hollow. Waits for his pick.

## Handed to Alfaromega (2026-12-29)

His words: "Alfaromega has taken up fleshing baryonyx out." So the Baryonyx is no longer my task; the drawing stays here for Alfaro to use or drop.

His last word on the eyes, not yet acted on (2026-12-29): "Still not yet, b is closest though, i feel like maybe it doesnt follow the skeletal features enough, too forward pointing. Maybe s naturalistic spproach on the skull may yield a sideward sunken enough eye for the side look effect to work for me". B is `pinpoint` in `pictures/eyes.png`. Read: build the eyes from the real skull, set in the sides of the head and sunken, not turned forward.
