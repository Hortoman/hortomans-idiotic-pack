# Therizinosaurus, second round: one main look and three guests

![Four looks, the three coats and the claws of the main one, moves](pictures/therizinosaurus2.webp)

**State: in the zoo files, drawn from those files above. Not seen in the game nor on a phone yet.** `qol:therizinosaurus`, the living one, has not changed. These four replace the grown shapes of the [first round](../therizinosaurus/README.md) in the zoo; its female and young stay until they are redrawn, and its moves live on here.

| Look | Leans on | Coats | Boxes, bones |
|---|---|---|---|
| `canon`, the main one | bearded vulture; wild turkey for the pouch | `a_rust`, `b_tiger` (bare-throated tiger heron), `c_ocellated` (ocellated turkey) | 430 seen of 502, 66 |
| `condor` | Andean condor | `a_condor` | 422, 43 |
| `cassowary` | cassowary; the weight of *Gastornis* | `a_night` | 394, 44 |
| `crane` | common crane | `a_grey` | 432, 53 |

Sheets of 1024x1024, the cassowary 1024x512. Moves in all four: `idle`, `walk`, `warn`, `attack`, `snub`, `soft`, `comb`, `wind`, the names of the first round.

## In the zoo

`python3 tools/looks_to_zoo.py therizinosaurus`. Hand: next move. Crouch and hand: next coat, and in `canon` another set of claws by chance.

**Claws that change hands:** the model of `canon` carries three sets, bones `naila…`, `nailb…`, `nailc…`; the render controller shows one, by the property `qol:look_claw`. That is why it has 502 boxes and shows 430.

## Look at this first in the game

1. One set of claws at a time in `canon`, never three.
2. Left arm and leg: they use the texture of the right ones, mirrored.
3. Feet that slide: one turn of the walk covers 1.81 blocks, measured on the first round's body.
4. Hit box 2.6 x 4.8 (cassowary 2.4 x 4.7): chosen by eye.
5. Several of them at once on a phone.

## Real or made up

[Sheet](../../.synaptic/knowledge/science/therizinosaurus.md). **Real:** the arms and the three long claws. **From a relative** (*Erlikosaurus*): a tip of the snout without teeth, small teeth behind it. **Made up:** lips, pouch, crests, colours, folded skin on the fingers, the threat, combing trees. The birds lend colours and traits; none is an ancestor or a close relative.

A true terror bird, or *Gastornis* itself, is kept for a family of its own: do not spend more of it here.

The models are drawn by a Python program that is not in this repository.
