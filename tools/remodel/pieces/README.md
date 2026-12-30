# Ready pieces for any model

![Eyes, claws, teeth, trunk](pictures/pieces.webp)

Taken from the finished megafauna and the two kings. They run on [`paint.py`](../paint.py), like every model of [remodel](../README.md), and hold no measure of any animal. What to choose and why is in the brain: [eyes](../../../.synaptic/knowledge/building/mob-eyes.md) · [mouths](../../../.synaptic/knowledge/building/mob-mouths.md) · [bodies](../../../.synaptic/knowledge/building/mob-bodies.md) · [motion](../../../.synaptic/knowledge/building/mob-motion.md) · [coats and skin](../../../.synaptic/knowledge/building/coats-and-skin.md).

| File | Gives | Boxes |
|---|---|---|
| `live_eye.py` | `add`: both eyes, with socket, pupil that opens and shuts, gaze, lids, third lid. `whiskers` | 12 an eye |
| `mouth.py` | `fang`, `blade`: teeth cut to a curve. `bite("prong", picture)`: the numbers of one bite. `closing`, `food`: where a jaw meets | 2 or 4 a fang, 3 a blade |
| `paws.py` | `claw` (a roof of plates), `toe`, creases of the hand | 2, long ones 4 |
| `trunk.py` | `loft`, `ring8`, `lid`: a body without steps. `haunch`: a thigh that grows out of the flank. `lock`: mane. `quiet`: faces nobody sees | 8 a length |
| `flesh.py` | paint that knows its place on the animal: `skin`, `light` by areas, `fold`, `soft`, `shade` | none |
| `hair.py` | painted hair, plates of hair, scales | |
| `cadence.py` | `look`: a head with its own beat. `spring`, `flex`: a neck that gives from its base | none |

`uv run --with numpy --with pillow --with scipy python tools/remodel/pieces/show.py out.png` draws the picture above in a second.

## On a creature with a tilted, off-centre head

![The demon as drawn, and with these eyes and fangs](pictures/on_a_demon.webp)

A trial on Humbaba G, the binding rounded (2026-12-30): left as drawn, then the living eye with a needle pupil, then wide with half-shut lids. **A trial, not a change to it**; the small side fangs still need their place. 771 boxes became 799. Under the head the background still shows from the side: a dark gum has to close it.

`add` makes both eyes as mirror images across x = 0. So give the head one real bone and hang the pieces on it upright; the tilt and the offset belong to that bone:

```python
import live_eye as LE, mouth                       # by name, not *: body.py has its own skin, claw, over
m.bone("skull", None, (0, H[1], H[2]), [], LE.angles(TILT))
P = {"skull": ((0, 0, 0), (H[0], 0, 0))}           # how far the head stands off the middle
E = LE.add(m, (3.75, H[1] + 2.1, H[2] - 5.7), 1.8, IRIS, skin_of_the_face, par="skull", out=22, shape="slit", stand=.9)
P = E.pose(P, pupil=.05)                           # 0 needle, 1 wide; look=(degrees left, up); lids 0 to 1
```

**Not seen in the game.** The lids and the third lid use bones that shrink to nothing when away: tried only in the files.
