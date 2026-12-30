# Nyarlathotep

**Goal:** a boss like Humbaba, in the temple on Mars (the [Tomb of the Iron Pharaoh](../../knowledge/game/mars.md)). · **Row:** T36 · **Status:** first body and seven moves drawn and exported, not in the pack; waits for his word · **Recipe:** [mob recipe](../../knowledge/building/mob-recipe.md)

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

## First body, second round (2026-12-30, evening)

**His order:** start the whole fight, "first the first model", and iterate with the boss and mob pipelines. Then, on the skull (second round): "resemble this kind of narrow skull or the look of General Grievous and dont take the current models too literally, i want an angular strong evil face".

Grievous and Flint are other people's characters: taken is what he wants from them (narrow, hard planes, cruel; heavy cloth, slumped), not their masks or clothes.

**His word on the second round (2026-12-30, 21:16):** "The moves are cool". The look needs polish: no clothing, a skeleton that is easily seen and biotechnic in the manner of Giger, and more of the thing in his chest, for it must take over in the last body. For that he sent two paintings (not ours, not kept): a faceless giant whose head is one long arm with an upright screaming mouth in it; and a many-armed one, ribbed arms everywhere, embers down the middle of the chest.

**What he is now, third round** ([both poses](../../../tools/nyarlathotep/living/pictures/king.png), [cage shut and open](../../../tools/nyarlathotep/living/pictures/cage.png), [face](../../../tools/nyarlathotep/living/pictures/face.png), [film](../../../tools/nyarlathotep/living/pictures/moves.mp4)). My choice until he says so:
- **Signature:** the place of his head is empty, framed by a broken gold sun. He carries the skull by its own torn spine, stiff as a sceptre or soft as a flail. In one move (crown) he lifts it into the sun and is whole for as long as it stays there.
- **Skeleton:** bone that somebody has built: stretches polished like a gun and stretches ribbed like a windpipe, round bearings at the joints, sliding rods, hoses. All cloth, the collar and the shoulder plates are gone; gold is only sun, crown, wrists and claws.
- **Skull:** a long wedge cut from flat planes, slit eyes that burn, needle teeth, pointed chin; hoses plugged in behind the cheek.
- **The lodger:** wound round his spine from the pelvis up, embers between its rings. Its head has no eyes, only an upright mouth, and looks out between two rails of glowing vertebrae: the ribs are a gate of two leaves (`ribR`, `ribL`). It breathes, he does not. The gate opens in the crown and gives way when he is out of breath.
- **Five of its arms** hang asleep from his back and are dragged, where a king wears a mantle. More of it stands at the shoulders and out of the neck.
- Some 5 blocks to the shoulder before scaling. 3212 faces (guide 2500: over, to be cut once he likes the look), 97 bones, one sheet 1024 x 1024.

**How it takes over (my plan, not drawn):** body 2: the gate is torn off, the sleeping arms wake and strike by themselves. Body 3: it carries the skeleton, the legs hang, he no longer rules his hands. Body 4: the middle arm of the neck has become the long head, the mouth of the cage has climbed into it, the skull is dropped or swallowed; ribbed arms for legs. Everything it needs is in the first body already, only small.

**Moves:** idle (only the skull is awake), walk, rake, mace, flail, crown (the look that burns), pant (skull hangs upside down and still looks at you).

**Files:** `tools/nyarlathotep/living/`: `king.py` body, `skull.py` face, `stance.py` pose and cloth, `moves.py`, `slim.py` (after every change of shape or move), `game.py` (writes `models/game/phase1`, reads it back: 0.55 of a unit off at worst), `film.py`. The first drawings (`../skull.py`, `../phase1.py`) stay as history.

**Next, in this order:** his word on the look; then a string in stances `a` and `b`, a leap, a blow for his back and one for his belly, stagger, roar; then the reach and the script. Not tried in the game, not even in a mock fight.
