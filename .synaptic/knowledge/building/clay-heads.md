---
description: "How to sculpt a head in the round and bake it onto few faces: steps, what each trick does, the seven mistakes, costs, and three skulls made with it"
type: playbook
status: draft
updated: "2027-01-01"
tags: [building, mobs, bosses, looks]
---

# Heads sculpted in clay

For a head with sockets, cheekbones, brows and jaws: any mob or boss. Learned on Nyarlathotep's skull, 2026-12-31, from the pale hydra's idea of the [photographed sculpt](mob-bodies.md). **Drawn only, never in the game.** Tools: [`clay.py`, `brush.py`](../../../tools/ik/README.md). Working example: [`skull.py`](../../../tools/nyarlathotep/living/skull.py).

[Three skulls made with it](../../../tools/nyarlathotep/pictures/clay_skulls.jpg): A the blade, B the usurped (something has broken out through half the face), C the seam (the face is an upright mouth). He liked the direction but found them **insect-like**; they stay as finished ideas for others.

## Steps

1. **Forms as sums.** `beam` (a bar with an edge) for anything bony and angular, `cap` for round tubes, `ball`; `join` melts, `cut` takes away. Draw one half with `half(P)`, then what is lopsided.
2. **Know where the surface is before you put anything on it.** Write the profile as numbers (front line, width, slope by height) and place brow, cheek and eye from them, a third sunk in. Or let `onto` find the surface.
3. **Materials by name**, each its own field; the nearest wins. Fire and lights are left unshaded.
4. `mesh`: a fine skin first, then thinned to about 240 faces for a skull, 95 for a jaw; loose crumbs fall out.
5. `dress`: each texel looks inwards, finds the sculpt, and asks for colour, height, wetness, **edge** and **hollow**.
6. **Edge pale, hollow black.** That one rule makes it readable small and from afar. Dark bone (tone .37) with worn ivory edges beats evenly brown bone.
7. Long fangs are bodies of their own, for the outline; small teeth are a cut-out strip.

## The mistakes, so that nobody makes them again

| Seen | Cause | Mended by |
|---|---|---|
| brows and cheekbones like sausages held on with glue | round tubes placed in front of the surface | `beam`, centre sunk in, joined over .35 |
| daylight through the temples | socket and temple hollow met | more width there, shallower cuts |
| holes in the thinned mesh | each face asked for itself which way it looks, and in a socket the answer is wrong | ask once for the whole skin |
| 960 faces instead of 460 | thinning stopped at strict rules | the rules loosen in three steps |
| weak, thin jaw | drawn as a wire | bars 2 units high, spurs behind, chin forward |
| eyes like small lamps | even discs of light | a pupil, a ring, a dark rim, a wet spot; light falls off outwards |
| **insect** | small slit or round eyes, narrow planes like shell plates, several eyes in a row, rays like feelers | for fish or beast: one great eye each side, long mouth, gill plates, soft hide between the bones |

## Second use: a king from deep water (the same night)

[His head](../../../tools/nyarlathotep/living/pictures/face.png), [body](../../../tools/nyarlathotep/living/pictures/king.png), source [`abyss.py`](../../../tools/nyarlathotep/living/abyss.py).

- **`twin=True`** sculpts one half and mirrors it. Without it the thinning made the two sockets different and mangled their bones. The seam in the middle keeps its own line, or a peak grows on the skull.
- **A ring of bone in a round socket is an owl; a bright ring is a cat.** Emptiness needs: a slanted hole pointed at both ends, a heavy brow across its upper third, nothing lit in it but one small cold point far back.
- Fangs that pass **outside** the own face say viperfish at once, more than any texture.
- Give the grid room: a brow cut off by its edge became square corners.
- **One temperature for the whole body.** The skull was cold and the limbs butcher-red: two creatures. Red only in the gills, fire only in the chest.

**Third round, "less on the nose":** when he names an animal, take its **proportions and its feeling, not its props**. Lure, fins, gills and glow spots made a costume. Kept: sockets too large, jaw too long, teeth that do not close. Without the props three things had to carry it, or it turned into a grey alien (high dome, round eyes, small chin): a low crown swept back, a brow that cuts the socket, heavy cheekbones and jaw. Cut the nose **after** all joins, or a brow fills it again.

## Third use: a pig from a photo (2027-01-01)

[Three versions](../../../tools/pig/pictures/options.jpg), source [`pig.py`](../../../tools/pig/README.md). Drawn and read back, not seen in the game.

- **Measure the photo in distances between the eyes** and write each part in them, undoing the tilt of the head first.
- **The part that names the face gets faces of its own.** Thinned with the rest, the nose plate melted into a point: a fox. An even ring of 41 faces, painted from the same clay, and it was a pig.
- **Hair runs away from the nose** in lanes round it. Measure the lanes in the front view, or they turn to blots behind the cheeks.
- Loose locks and ears are painted `raw`: the baked shadow turns them black.

## Fourth use: a man's skull with a stare (2027-01-01)

[Picture](../../../tools/jawbone/pictures/jawbone.jpg), source [`jawbone.py`](../../../tools/jawbone/README.md). Drawn and read back, not seen in the game.

- **A stare is the skull bowed and the eyes turned up by as much,** so that the brow cuts the iris. One eye a little lower than the other, a lit bow under each socket, the rest of the hole black.
- **Look at it at 4 pixels a unit too:** the ring that was right close up was gone at ten blocks.
- **A high round forehead caves in along the seam** with `twin`: `mesh(..., hold=4 to 12)` keeps the profile of the seam.
- **Half under the brow from every side** (his word): a brow alone fails from below. Give the eye a lid, a shell with the same middle as the ball, its edge through the middle of the iris; dark, so that it reads as the shade of the brow. The eye then turns only sideways.
- **A photo in black and white is not an order for a black and white animal:** take its shapes, and the colours from what he carries or where he lives.

## Brushes with height

Colour alone looks like printed cloth. Each brush also gives a height: rings, veins, fibres, pits. The light is worked out from it once and baked. Three things do most of the work: **blood red in the half shade** (never grey), **two glints** (a broad faint one, a small hard one) only where it is wet, and **materials far apart in tone**: pale joints, dark meat, near black hide. Before, all three were the same mid brown and nothing could be read.

A tentacle is not a hose: folds that come and go at uneven distance, a pale belly with two rows of small mouths, veins that lie on top.

## Cost

A skull of 460 to 500 faces with teeth, some 240,000 texels at 6 a unit; about 50 seconds to make. Half the faces than that is possible for a common mob: `triangles` 120 and no fangs of their own.
