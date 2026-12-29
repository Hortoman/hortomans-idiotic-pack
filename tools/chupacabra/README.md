# Chupacabra, rebuilt on the megafauna kit

![Six views, three coats](pictures/chupacabra.webp)

**State: stage 1 of 4, a drawing only.** Not exported, not in the game, nobody has said yes. The game's chupacabra is unchanged. Source: `source/chupacabra.py` (`python3 chupacabra.py` draws `pictures/`). 272 boxes, 216 bones, three coats.

## Study card ([how](../../.synaptic/knowledge/building/mob-study.md))

- **Question:** does a player read "starved thing lunging at me" at a glance?
- **Never change:** id `qol:chupacabra`, health, damage, behaviour, his three coat colours, blood drinking from livestock.
- **Signature, bigger than life:** four long hooked fangs, the outer pair longer.
- **From his two book pictures** (described, not kept): turquoise hide, huge red eyes, spines from head to tail, torn bat wings, huge curved claws. The near view is foreshortened, so proportions follow the other one: small head, long limbs.
- **From his photo of his own hand:** thumb, pointer and middle finger stand apart in three directions and curl in on one point.
- **His words so far:** vile, skinny muscled, starved and wiry with clear gaps; two toe claws; wings clear of the arms; arm joined to shoulder; detailed and textured; uncanny, as the Baryonyx and Humbaba.
- **Folklore, not fossil:** every part is a choice.

## Stages

1. **Body, coats** (this one): own skeleton so no joint can gape, scaled hide, ribs, torn wing skin with veins.
2. Moves: idle with cocked head, walk, warning, pounce and bite, drink.
3. Skull under the head, footprints, young.
4. Export and a glass box in his zoo (`tools/looks_to_zoo.py`), then he judges it in the game.

**His verdict on stage 1** (2026-12-29): "now it's kind of further away from the idea". Do not start stage 2. Asked which version was closest.

**His pick** (2026-12-29): of four versions, **3, "hooked hands"** (the remodel drawing), is closest to his idea. Work goes on in `tools/remodel/mobs/chupacabra.py`, not in the rebuild here; the kit rebuild is parked and stage 2 waits. That file now has 3 plus joined arms, the grip from his hand photo, textured hide and long dark hooks (396 boxes, export checked, not in the pack).

**Hands** (2026-12-29, "not yet, the hands need work"): three kinds drawn, `HAND` in `tools/remodel/mobs/chupacabra.py`: `curved` (A, smooth thinning fingers), `curled` (B, plus two folded fingers as in his photo; set now, my recommendation), `talons` (C, thick fingers, long heavy claws). Waits for his pick.

**Hands accepted** (2026-12-29): "sufficient for now with c1" (short fingers, huge claws; set in the mob file). Not added to the pack.
