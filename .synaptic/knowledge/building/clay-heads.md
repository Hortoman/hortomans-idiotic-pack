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

## A smooth head from a drawn outline (Ares, 2027-01-01, drawn only)

- He draws a side view: **trace it** (pixels to numbers), make a depth table of the line (`Trace`), and **swell** it into a cushion with a breadth for each place (`swollen`). Ridges he drew become soft additions to the breadth. Two tries with `beam` and `join` gave bars glued together; this gave his drawing at once.
- **Lay the faces in rings along the line** (`rings_`), from a point of the upper edge to one of the lower. `thin` tears thin parts (beak tips, a bridge over a hole).
- **A hole right through:** push the rings out to the solid shape, cut the hole in the paint only (`hole=True` for the faces next to it), and give it a **dark** wall. A pale wall is an eye.

## One skin without edges (Ares, 2027-01-01)

He saw "the textures cut off at the edges of boxes". Five causes, all cured by `dress(..., weld="near")` and what goes with it; use it for every new soft body:

1. **The colour depended on the face.** Each face looked at the sculpt along its own direction. Now every point takes the nearest point of the sculpt (`weld="near"`; `weld=True` keeps the look for bodies with holes).
2. **The relief light stopped at the rim of the picture.** The slope of the height is now measured on the sculpt itself (`lit(..., slope=)`).
3. **The game gives each flat face one tone.** `plate(N, n)` paints exactly the opposite into it. Right at rest; a limb that turns far shows a little of it again. Round lofts: `paint.even = True`.
4. **Where one part dives into another** both must show the common sculpt near the surface (`over=`), and no corner may follow the surface far past its own flesh (`near_to` in `skinned`), or it lies on the neighbour like a flap.
5. **Fine dark lines:** the rim picks up the neighbour on the sheet. `bedrock.INSET = .04`. Slits of light: a twisted face must overlap more.

Measure it, do not only look: the jump across a shared edge against the change over the same distance inside a face. `mesh.GAMELIGHT = True` gives pictures the light of the game.

## A skull with a story (Ares against the hydra, 2027-01-01)

The hydra's head is painted coarser than Ares's (3.3 points a unit against 5) and still looked far better: **it is not the number of points, every mark has a reason and a place.** `skulllook` in [naked.py](../../../tools/ares/naked.py) lays them in this order: bone with dark hollows and pale ridges, stain, pores in clusters, seams along drawn lines, horn with a broken rim, holes of nerves, knife cuts, flesh that is left (fibres run to the joint), blood that runs down from the flesh. First try was too much: even zigzag seams look like a zip, long even cuts like a tattoo, flat red on a blade like camouflage. Break every line with noise, let it fade out in places, halve what you first put down.

## One hide instead of tubes (Ares, round 9, 2027-01-01)

Limbs as tubes that run into the trunk always show their ends, however well they are painted. **For a naked body cut the whole hide as one mesh**: `onehide` in [naked.py](../../../tools/ares/naked.py): `Clay.mesh(..., twin=True, even=.012, fit=f, off=.75)` (`even`: faces of equal size; `fit`: no face may cut through the body, the plain thinning went right through a thigh), each face on the bone it is nearest to, tubes only as a lining, always below (`under`), and those never seen thrown out.

- **The pattern comes from the place itself (P), the light from the sculpt below (H).** Both from H stretched the pattern into smears: that was the low-fi look.
- A face is flat, its four corners seldom are: `dress` works out the exact place on the crooked face.
- `mesh.finer(1.4)`: more points everywhere. `B.twins(middle=...)`: right wears the paint of left; that pays for it.
- `free=True` overlaps go round corners, or sharp triangles stick out like thorns.
- **Trap that cost two rounds:** the paint of a face runs later than the loop that made it. Whatever it uses must be bound (`def f(q, W=W, mid=mid)`), or every face gets the corners of the last one.
- Judge by the page at phone size and close up (zoom .2), not by small pictures.

## Joints that do not clip (Ares, round 10, 2027-01-01)

Every bone is stiff, so parts must be cut so that turning does not show. All in [naked.py](../../../tools/ares/naked.py):

- **Neck or tail:** many short rings (`sleeve`), each running on a little below the next; give the neck a share of every turn of the head.
- **Jaw, or anything on a hinge:** cut both sides as circles round the hinge itself (`fan`, `rope`): they slide like a fan, however far it opens. Never a sheet that hangs on one side only.
- **Shoulder, hip, elbow, knee:** small pieces of hide near the joint on a bone of their own that turns half as far (`HALF`, `JOINT`; the turn is worked out in `pose`). Only small ones: a long one swings out like a thorn.
- **Sockets:** a ball round the joint, never as far out as the hide (`ballhide`).
- **Look at the widest moments of each move, close up.** At rest everything looks whole. The page draws both sides of a face, the game one: check that faces look outwards.

## Armour on a sculpt (Ares, 2027-01-01)

[armour.py](../../../tools/ares/armour.py): `axis(points, outwards, sculpt)` gives the surface round a limb, `plate(bone, surface, stations, angles, thickness, keel)` stands a casting on it: flat top faces, flanks down to the skin. Snug comes by itself, because the corners lie on the sculpt.

- **Few and large, edge to edge.** Small plates with gaps, bolts and bright rims read as crates. A bolt only where something turns.
- **Flat faces stay flat** (no `even`): that is what makes it look like metal. The body below is soft, the iron is hard.
- **A second layer stands on ONE flat face of the first** (`stack`), never on the round body, or the two cut into each other.
- **Two tones:** great castings lighter, the bands between them darker.
- Neck and tail: `lames`, rings that lift over each other. Throw out of the body below what nobody can see (`seen`): body and armour together cost no more than the naked one.
- **Trap:** a paint runs when the picture is made, not when the face is laid. Whoever swaps a function for a while (`naked.hide_at`) must have the face keep the one it was laid with.

**Pistons that work (Ares, [exo.py](../../../tools/ares/exo.py), 2027-01-01):** `ram(S, B, name, bone A, point, bone B, point)` makes two bones that always look at each other; `moves.pose` turns them. Measure before you show: length between the two eyes in every frame, divided by the length at rest. One barrel and one rod cover .62 to 1.2; beyond that `stage=True` puts a tube in the middle (to 1.6). A piston that hardly changes its length is set wrong: its two eyes must lie on lines that stand crosswise at the joint.
- **One casting, no outlines:** worn edges and shadows round every flat face turn a large casting into bricks; he called it "split". Outline only real pieces, and let a raised part slope into the one below, a steep flank goes black and reads as a gap.
