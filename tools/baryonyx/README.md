# Baryonyx, king of the lakes: a new look, as a present

**Newest first, 2026-12-29:**

| | |
|---|---|
| [`polished/`](polished/README.md) | the owner's own [concept](concept), finished and exported, 10 animations |
| [`fossil/`](fossil/README.md) | the animal the bones allow, six readings to go on from, 4 animations |
| the rest of this page | the looks made before his concept |

**In the zoo since 2.66.0:** the concept (three coats, ten moves) and the fossil `mix`, at life size, one metre one block. Harmless. The first Baryonyx left the pack on 2027-01-02 ([where it lies](../../.synaptic/knowledge/building/kept-designs.md)). Hand: next move. Crouch and hand: next coat. The rest is only here, not in the game.

![Three shapes, the threat, swimming, the young](pictures/baryonyx.webp)

**State: reworked 2026-12-29 after the owner's references (neck coiled in an S, big forward eyes, watch, snap and berserk); waits for his opinion. The first version loaded and spawned on a real Bedrock server; this one is only checked by the export. Nobody has seen it in the game.** It is not in the zoo now; the [first version](archive/first-round/README.md), which was, is in the archive. It comes from the designer of the megafauna and is only a look. Use it whole, take pieces, or throw it out: what the animal does, how it is tamed and how it ends up looking is for the owner to decide ([P28](../../.synaptic/proposals/INDEX.md), class "Icon" in [class, tier, looks](../../.synaptic/knowledge/building/mob-ranks.md)).

## See it in the game first

`python3 tools/looks_to_zoo.py baryonyx` puts the concept and the fossil in the zoo; `baryonyx_river` (or `_mud`, `_heron`) one of the shapes of this page. Then a release: they stand in his zoo, harmless, beside today's, as those of the [Therizinosaurus](../therizinosaurus/README.md) do. How it works, and how to take them out: [there](../therizinosaurus/README.md).

## What is here

| Shape | Coats | Boxes, bones | Texture |
|---|---|---|---|
| `river`: a ridge along the back | **river**, pike | 406, 68 | 1024x512 |
| `mud`: crocodile plates | **mud**, pale (the rare one) | 495, 68 | 1024x512 |
| `heron`: thin plumes | **heron** | 418, 73 | 1024x512 |
| `young_river`, `young_mud`, `young_heron` | the same | 398, 68 · 487, 68 · 410, 73 | 512x512 |

River, mud and heron are his three approved colours. Pike and pale are only an offer. The heaviest mob in the pack today has 425 boxes and 61 bones, today's Baryonyx 119 and 49.

- `models/<shape>/`: geometry, textures, animations, client entity, skull.
- `source/baryonyx.py`: the model and its moves. Change a colour, a size, a tooth there. It uses the shared kit in `tools/megafauna/source`.
- `source/bedrock.py`: writes `models/` again. Both run with `uv run --with pillow --with numpy python <file>`, a few seconds.

**Animations:** `idle`, `walk`, `lurk` (low, stalking), `attack` (waits, rears, snaps), `hook` (the thumb claw goes in and comes out), `strip` (scrapes a fish held in one hand), `swim`, `watch` (one eye on you, then the other), `snap` (1.5 s, the blow lands at 0.75 s: the fast strike from the coil), `berserk` (young in danger, loop). The young have `idle`, `walk` and `swim`.

## Before putting it in the pack

1. **Look only.** `qol:baryonyx` stays as id, with its health, damage and behaviour. The `.entity.json` files here carry other ids: copy the pieces, not the file. Change `make_claws.py`, never the generated files by hand.
2. **Size:** client scale 0.71 gives today's size, about 13 blocks long. The young are drawn as large as the adult: scale them down, about a third of it when newly born.
3. **Holes in the texture** (ridge, plates, plumes, webs) need the material `entity_alphatest`.
4. **Hit box.** With today's 1.6 x 2.6, 72 % of the body you see is outside the box: blows go through. One bigger box still leaves 48 %. [`minecraft:custom_hit_test`](https://learn.microsoft.com/en-us/minecraft/creator/reference/content/entityreference/examples/entitycomponents/minecraftcomponent_custom_hit_test?view=minecraft-bedrock-stable) takes a list of boxes. **Not known: whether they turn with the animal.** Try that first. Measured on the drawing.
5. **Not in the animations:** the fish, the scales, and rising out of the water. `attack` moves the body, not the animal.
6. **Too heavy for a phone?** One row of plates on the back in place of two, then the ridge.

## Ideas, his to take or leave

- It waits with only two eyes above the water, then bursts out.
- It hooks a big armoured fish, strips it and leaves the scales on the bank. They could make plates that do not slow you down in water.
- The young ride on its back in the water, as young gharials do.

## Real or made up

What is known of the real animal: [sheet](../../.synaptic/knowledge/science/baryonyx.md), so no new research is needed. **Made up:** longer teeth, bony brow, all colours, plates, plumes, webbed hands. It is also larger than the fossil.

## Refining it bit by bit

Made for [light mode](../../.synaptic/knowledge/building/light-mode.md): in `beast()` a comment marks each part (body, neck, head, tail, arm, leg), the colours are in `COATS`, and each move is a function of its own. Change one, run both files, look at the picture.
