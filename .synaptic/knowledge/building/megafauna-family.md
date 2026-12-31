---
description: "Megafauna on one page: what is in the pack today (seven harmless animals), and the design of their behaviour, not built: one trait each, six cycles, how they live together"
type: design
status: draft
updated: "2026-12-31"
tags: [building, mobs, megafauna]
---

# Megafauna, the family card

**State (2026-12-31): the bodies are in the pack, the behaviour on this page is not.**

| | Today | Proof |
|---|---|---|
| In the pack | all seven, as `qol:look_<name>_adult`: 40 health, stroll, look about, rest. No attack, no taming, no riding, no young. Tap: next move; crouch and tap: next of five coats | `QoL_BP/entities/`; in since 2.56.0, finished bodies in 2.71.0 |
| In the wild | born in the Overworld, also since 2.56.0, family `megafauna` in `spawns.js`, on unless somebody switches it off. All wear the first coat | `QoL_BP/spawn_rules/`, rows in `make_spawns.py` |
| Elsewhere | egg, Spawn Mobs, the museum, the Outback of the [safari](../game/safari.md) | |
| Tested | in mocks. On one phone ten Diprotodon stood in the performance hall ([figures](performance.md)). **Nobody has reported the other six, nor any of them in the wild**: T3.81 and T3.102 are open | [game tests](../../playgrounds/T3-game-tests/tasks.md) |

**All that follows is a design by a friend of the owner.** The risky mechanics ran on the real Bedrock server with plain boxes; nobody has played them on a phone. Nobody has ordered it here: do not build it unless he says so. Numbers are first guesses. How to make a card like this: [family page](family-page.md). **To see it move: [the films](../../../tools/megafauna/films.md).**

## One trait each

| | Its trait | Wild | You tame it by | You ride it to | Young |
|---|---|---|---|---|---|
| **Diprotodon** | never stops walking | hit it and it follows you for ever | walking the whole trip to water with the herd, then a honeycomb, in the mud, to the one you want | charge through leaves, fences and mobs, on its feet: heavy, hardly turns | falls over when it charges |
| **Megatherium** | stands up and reaches | opens your wall for honey | building one tower of honey, and climbing on when it is fully stretched | harvest or tear down, up to 8 blocks high | tries to stand, sits down hard |
| **Thylacoleo** | waits above | drops on you after a 2 second growl | meat on the ground, your back to the tree, and **not turning round** when it growls behind you | climb, hide and drop | growls when a hidden adult is near |
| **Whollydooleya** | makes a scandal | screams, and the whole group comes | carrying a pup home; an adult never tames | not ridden: with a bone you send the pack | screams at everything |
| **Palorchestes** | digs for its food | robs your garden | going into its burrow without a light, and letting it steal a root from your bag | dig a 3x3 tunnel in soft ground | ruins your lawn |
| **Giant pangolin** | closes, and nobody opens it | a ball that cuts whoever hits it | giving it an ant larva with your back against the ball: it closes again **with you inside** | **roll like a motorbike**, jump, tongue bugs from 8 blocks | closes late, one foot left out |
| **Giant echidna** | sinks, and pricks | only its big spines show; on stone it lies flat and raises them | crouching by the hole until its nose comes out with a bubble, then a spider eye | not ridden: told to wait, it is a trap | its bottom stays out |

Three armoured ones, three verbs: the Diprotodon **pushes**, the echidna **sinks**, the pangolin **closes**. Told to wait beside a chest, the pangolin curls round it: nobody opens it, and honey inside does not smell.

**One job each.** Megatherium harvests and does not carry. Diprotodon carries and does not dig. Palorchestes digs. Thylacoleo kills one thing by surprise. Whollydooleya guards a place. The pangolin keeps things safe and is the fastest on open ground; it goes over and round, and breaks nothing. The echidna makes the ground prick. Ants are the pangolin's food, termites the echidna's.

## Six cycles

What one leaves is what the next one needs.

**Honey**, in the forest

```mermaid
flowchart TB
  A[Bees fill nest] --> B[Megatherium empties it] --> C[Combs fall] --> D[Diprotodon eats] --> E[Dung cubes sprout] --> A
```

**Burrow**, on hillsides

```mermaid
flowchart TB
  A[Roots grow] --> B[Palorchestes digs burrow] --> C[It moves on] --> D[Whollydooleyas move in] --> E[Bones become bone meal] --> A
```

**Trail**, from nest to water

```mermaid
flowchart TB
  A[Herd walks to drink] --> B[Path forms] --> C[Everybody uses it] --> D[Thylacoleo waits above] --> E[Bones and cubes] --> F[Plants by the water] --> A
```

**Bark**, on trunks

```mermaid
flowchart TB
  A[Megatherium strips bark] --> B[Thylacoleo cannot climb] --> C[Herd rests there] --> D[Cubes fall] --> E[New trees grow] --> A
```

**Fungus**, at the anthills the pack already has

```mermaid
flowchart TB
  A[Ants carry leaves] --> B[Fungus grows] --> C[Palorchestes opens mound] --> D[Black earth stays] --> E[Plants, herd grazes] --> A
```

**Ants**, at the same anthills

```mermaid
flowchart TB
  A[Ants strip leaves] --> B[Colony grows] --> C[Giant pangolin feeds, one minute] --> D[Fewer ants] --> E[Flowers and saplings recover] --> A
```

## With their own kind

Loners know each other **by what they leave, never by meeting**: only one has to be loaded.

| | Lives | Relation | You can |
|---|---|---|---|
| **Diprotodon** | herd, at a wallow | the oldest female leads and knows the road; without her the herd is lost for a day. Big males push rump to rump | tame the one that knows the way |
| **Megatherium** | alone, in a wood with nests | the height of its mark on a trunk: the taller stays. Two heights: a pair | strip a trunk 6 up, and none settles there. Honey still brings them |
| **Thylacoleo** | alone; cubs in a cave | courts by leaving its kill under the other's perch | read its gift at your door: you are family |
| **Whollydooleya** | pack in one den | the ugliest eats first and leads | see who to keep busy |
| **Palorchestes** | alone, one hill | a pair digs until they meet: a burrow with two mouths | use the tunnel |
| **Giant pangolin** | alone, a round of anthills | a shed scale on a mound: here today. Two: a pair | know which mounds are quiet |
| **Giant echidna** | alone, at dead trunks and termite mounds | males in a train behind a female, then a ring in the ground (real) | find the ring, find the young |

## What lasts between them

- **The giant and its herd.** A herd takes up with one Megatherium. Tame it, and its herd comes to graze at your fence.
- **The feud.** After an ambush the herd goes round that tree for 3 days: the bend in the path tells you where the cat is.
- **The landlord.** A pack in an old burrow respects who dug it, and keeps the cats off that hill.
- **The ant keeper.** Mounds on the pangolin's round send out half the ants. A line of ants that ends at a tree means a cat eats up there.

## Colours and sizes

One body, one texture per colour, drawn at birth: **four colours each, three adult sizes, and an opal one, 1 in 256**. Another family can have a rare coat of its own. Colour and size are drawn apart. The young take a parent's colour. Colour changes nothing but the look. Size changes the body it bumps with, not its numbers: those belong to its [tier](mob-ranks.md), where each animal also has a proposed class. **The giant pangolin also has three forms** (broad plates, pine cone, polished), so 36 looks from one set of bones: cheap when the signature is one part repeated many times. Each form is its own geometry, picked by variant, and needs its own textures. The owner agrees to different bodies in one species (2026-12-28). **The giant echidna has forms and pieces**: needles, thorns or crest, and on any of them a broken or bald flank, a crest on the neck, a white tuft. 432 looks from 15 textures. **Five more forms are drawn and wait for his yes**, two for the Thylacoleo, two for the Megatherium, one for the Palorchestes: [what they are](../../../tools/megafauna/README.md#new-forms-a-proposal). For small changes, [pieces that show or hide](mob-ranks.md) are the cheap way: the Whollydooleya's wounds work like that. The pack's [variants](piece-variants.md) do the colours; sizes go through the growth script, which already sets the scale.

## Balance

**No mechanic needs another one, and they still help each other.** The systems work alone; that is what lets a piece be switched off or moved to another pack.

- **Every cycle has a second way in.** Few nests: the giant strips crowns, and what falls still feeds the herd. No anthills: the pangolin goes for fallen logs. It gets poorer, it does not stop.
- **A small push where the land falls short:** a flower wood with no nest gets one. Once per region, only on wild land nobody has seen.
- **Later:** one small record per region (flowers, trees, prey, ants), moved a little each day by their traces, that slightly changes who turns up. Only after three of them have been played.

**A home where it all fits, begun:** the redwood valley. Giants with hollow feet on the slopes, perches on dead stumps, fallen trunks, ferns and fog. A first version exists as a pack of its own, and the official server grows it **without experiments**: [tools/redwood](../../../tools/redwood/README.md). Still to do: the edge with nests, the meadow with the herd's path. A favourite place, not a condition.

**The owner's idea, a dry outback** for this family alone, with termite mounds, and two hunters of his own design (*Varanus priscus*, *Quinkana*). These animals only say `prey` and leave paths that end at water; a hunter at the shore needs to know nothing else.

## The idiot meter

Proposed lines, each ending "idiot you ...". Only what you do to yourself. The animals only say what happened; one small file of the family gives points, so either can be taken out. In the end the meter may be an add-on of its own, with these lines used only when both are installed. Fits a switch with three positions: off, **vanilla idiot**, **advanced idiot** (with what the pack adds).

| | You did | *idiot you ...* |
|---|---|---|
| Diprotodon | hit its rump | *attacked the end with the armour* |
| Megatherium | lost honey through a wooden wall | *built the house from the second little pig* |
| Thylacoleo | turned round | *had one job* |
| Whollydooleya | died with the pup | *stole a baby and expected no feedback* |
| Palorchestes | entered past the bones | *read the bones as decoration* |
| Giant pangolin | punched it | *lost a fight to a pinecone* |
| | killed it for its scales | *could have bitten your own nails* |
| | rolled into a wall | *asked a pangolin for brakes* |
| Giant echidna | stepped on it | *found the pointy side* |

## Signals

| Animal | Leaves | Reads |
|---|---|---|
| Diprotodon | dung cubes, a path, mud | combs on the ground, saplings, a scream |
| Megatherium | combs, stripped trunks, felled trees | bee nests, the smell of honey within 10 blocks |
| Thylacoleo | **leaf litter and bones under its perch** | bark to climb, prey passing below |
| Whollydooleya | bones and green ground at the den, a scream | empty burrow, meat, any monster in its territory |
| Palorchestes | burrows, turned soil | roots, mushrooms, anthills, ripe gardens |
| Giant pangolin | shed scales, turned soil, a rolled track in tall grass | anthills, ant raids, fallen logs |
| Giant echidna | scratched dead trunks, a ring, spines | termite mounds, dead trunks, leaf litter |

Take one animal out and the rest must still work: without a burrow, a Whollydooleya scrapes a small den itself; without anthills, the pangolin goes for fallen logs.

## Fair to the player

- You cannot see a hidden Thylacoleo, but you can read the ground: leaves or bones mean **look up**.
- Only natural ground changes, away from anything built. Logs and leaves count as nature, so a log cabin is exposed.
- Honey is safe behind stone, brick or adobe, under 3 of earth, or more than 10 blocks from the animal. A chest with honey can be smashed; any other is never touched.
- Strip the trunks round your house and nothing waits in those trees.
- A living animal is always worth more than a dead one.
- At most one Megatherium, one herd, one den, one pangolin and one echidna near a player, for the phone.

## If he orders it

The behaviour, that is: the bodies are in.

Diprotodon, Palorchestes, Megatherium, Whollydooleya, Thylacoleo: the burrows must exist before anybody can live in them, and climbing is the hardest part. The giant pangolin can move up: only the rolling needs a test first. The echidna fits anywhere and is the smallest job: a good first one. One at a time, with the [mob recipe](mob-recipe.md); the next starts when he has played the last. **The models of all seven are here**, with the order of work: [tools/megafauna](../../../tools/megafauna/README.md).

**Not known:** how the mounts feel, the camera on ceilings, how many animals a phone can take, and several of the new rituals (coming down behind you, stealing from a bag, closing round you, rolling with you inside). What the real animals were like, and what we invented: [science](../science/_index.md).
