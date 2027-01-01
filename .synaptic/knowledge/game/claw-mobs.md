---
description: "Scary clawed mobs: chupacabra, the three claw giants and the three claw hunters"
type: knowledge
status: active
updated: "2026-12-31"
tags: [game, mobs]
---

# Claw mobs

Asked 2026-12-27, **explicitly scary** and realistic. `python3 design/claws.py` (preview only) makes `images/<name>_options.gif`.

- **In the pack since 2.31.0** (`make_claws.py`, `scripts/claws.js`). He approved the behaviour and **all three colours of all seven** (2026-12-27). Looks shown: three per animal in `images/<name>_options.gif`. My recommendation (my choice): 1 for all seven.
- **Chupacabra:** after the two book pictures he sent in chat (not kept here, they are not ours): blue hairless skin, big red eyes, long yellow fangs, red tongue, spines on head and back, huge claws, long legs, bat wings.
- **New body, drawn 2026-12-28, waits for his yes** (not in the pack): `tools/remodel/mobs/chupacabra.py`, picture `tools/remodel/pictures/chupacabra.webp`. He sent the two book pictures again: heavy arms and thighs, a head as he wants it (2026-12-28: "more similar to the book, alongated and animal like, almost skull like in quality with bug eyes"; a domed head was rejected), egg-sized oval red eyes with NO pupils, four great fangs side by side on a square muzzle, ridge down the face, thin spines in a tuft, the face carried forward (his picture, "look closely at its qualities"), huge claws, tall wings, red spines. 188 to 363 boxes, same joints and moves, all three colours. His yes: `python3 tools/remodel/remodel.py apply chupacabra`, then a release. Body matched to the head: broad shoulders, thick arms, ringed fingers with dark bronze claws, long legs, wide reddish wings on dark struts.
- **Polish pass, 2026-12-29** (his words: "a vile looking skinny muscled creature, the head is fine it just needs some polish. Go all out"; better toned body, shading on teeth and spines): lean corded muscles each shaded on its own, rib cage, pinched belly, hip bones, four heavy hooked fangs with stained gums and pale points, needle teeth, smooth two-tone spines. 398 boxes (limit 430), same joints. **Still not in the pack; waits for his yes.**
- **His verdict on the polish pass** (2026-12-29): "you kind of made it better and worse". Do not apply it. My reading against [mob looks](../building/mob-looks.md): fine grain (fibres, veins) reads as noise, darker thin limbs merge, spines read as square blocks, fang tips as sticks. Asked him which parts; the earlier drawing is commit `719634b^`.
- **Wiry drawing, 2026-12-29** (his picks: the fangs and spines of the polish pass were worse; body "starved and wiry, clear gaps"): earlier fang and spine shapes back with lighter polish, ribs standing out over a dark hollow, waist and limbs thin, broad shading with no fine grain. 352 boxes. **Not in the pack; waits for his yes.**
- **Iteration of 2026-12-29** (his words: wings clear of the arms; hands less stiff, fingers closing toward the middle and more hooked; two toe claws; side fangs longer than the middle ones; take proportions from the goat picture, the lunging one is foreshortened; use what made Baryonyx and Humbaba uncanny): wings swept back 20, head at .77 size and cocked, arched fingers with deep hooks, two toes, heavy gums. Arm and hand joints are tipped at rest: draw in seen space and use `to_joint` in the mob file. 334 boxes, export checked and undone. **Not in the pack; waits for his yes.**
- **Claw giants** (his words: they go together in behaviour, each with its own model): Gigantoraptor, Therizinosaurus, Deinocheirus.
- **Claw hunters** (I read his list as a second group like the first; my reading): a megaraptorid after Maip, Baryonyx, Saurophaganax.
- Saurophaganax: a 2024 study says it was a mix of bones and names the hunter [Allosaurus anax](https://journals.library.ualberta.ca/vamp/index.php/VAMP/article/view/29404). I model it as that big allosaur and keep his name (my choice).
- Behaviour, approved 2026-12-27: giants rear up as a warning, then slash whoever stays; hunters stalk, then grab and slash. Chupacabra: night, drains farm animals, leaps with open wings.
- **The first Therizinosaurus and Baryonyx left the pack** (2027-01-02); the new bodies below are the only ones: [what went, and where it lies](../building/kept-designs.md).
- **A new look for the Baryonyx**, on his three colours, with animations: drawn by the megafauna's designer as a present: [start here](../../../tools/baryonyx/README.md). In the pack beside today's, harmless, also in the wild; it works, he says (2026-12-30, T3.45). It changes no behaviour, and which body stays is open. The same for the Therizinosaurus: [start here](../../../tools/therizinosaurus/README.md).
- He saw them moonwalk and have doubled claws (2026-12-27). Fixed in 2.31.0: knee phase, and claw tips are siblings, not children (`B.seg` rotations are not relative).

**Chupacabra on the new pipeline** (2026-12-29, his order: "maximum effort" through the megafauna designer's pipeline, over several "continue" turns): the work moved to [tools/chupacabra](../../../tools/chupacabra/README.md), which has the stages and his words. The remodel drawing is superseded.
