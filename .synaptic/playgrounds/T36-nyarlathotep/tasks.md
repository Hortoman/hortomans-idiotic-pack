# Nyarlathotep

**Goal:** a boss like Humbaba, in the temple on Mars (the [Tomb of the Iron Pharaoh](../../knowledge/game/mars.md)). · **Row:** T36 · **Status:** skull options drawn; design only · **Recipe:** [mob recipe](../../knowledge/building/mob-recipe.md)

## His order (2026-12-29), tidied

- S1: its skull first.
- S2: summoning is propping the skull on an armor stand already in the temple, centred and surrounded by decoration.
- S2 changed by him, 2026-12-30: his body lies in a coffin in the temple; the summoning stand is in the [hell](../T41-hell/tasks.md) below, entered right in front of the coffin.
- The stand exists since 2.77.0: `SITES.stand` in `mars_hell_data.js`, 11 free blocks round it inside the needles.
- S3: phase 1 is skeletal, but not like a vanilla skeleton, and carries the skull.
- S4: the last phase is like Lovecraft's depiction.
- S5: the two phases between show the tendrils taking over the body.
- S6: order of work: skull, then phase 1, then phase 4, then the two between. The fight comes later.
- S7: skull options inspired by the remains of Captain Flint.

His pictures, described and not kept (not ours): a hooded, many-eyed, long-toothed reptilian face in red dark; a many-socketed skeleton in shadow; the same skeleton slumped on a throne of treasure.

**Mine, not his:** Flint is Disney's character, so the skulls are original designs with that mood, not copies.

## Skull

[Three options](../../../tools/nyarlathotep/pictures/skulls.png), source `tools/nyarlathotep/skull.py`: A crowned (five sockets, sabre fangs), B hound (three sockets, long muzzle, swept horns), C black pharaoh (one-sided swarm of sockets, drawn-back crown, gilt cracks; recommended, it suits the Pharaoh's tomb and Lovecraft's Egyptian one). Waits for his pick.

- **His pick (2026-12-29): C, the black pharaoh.** Finished with a gold circlet, lapis and a rearing serpent.
- **Phase 1 drawn** ([picture](../../../tools/nyarlathotep/pictures/phase1.png), `tools/nyarlathotep/phase1.py`): my reading of "carry the skull" is that he is headless and holds it at his hip. Bowed spine, too many open ribs, very long arms with doubled forearms, beast heels, broken gold collar, burial linen, a few red tendrils already at the neck stump and ribs. 552 boxes. Waits for his word, then phase 4 (Lovecraft's), then 2 and 3.
- **2026-12-30:** the temple was rebuilt (2.75.0) with a hall for this fight at the bottom: size and place in [mars](../../knowledge/game/mars.md). The armor stand for his skull belongs on its dais.
