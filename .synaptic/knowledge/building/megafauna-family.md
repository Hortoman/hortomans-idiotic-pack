---
description: "Megafauna on one page: five animals, one trait each, five cycles, signals, what is not known"
type: design
status: draft
updated: "2026-12-28"
tags: [building, mobs, megafauna]
---

# Megafauna, the family card

**State: a design by a friend of the owner, not in the game.** The risky mechanics ran on the real Bedrock server with plain boxes; nobody has played them on a phone. Nobody has ordered it here: do not build it unless he says so. Numbers are first guesses. How to make a card like this: [family page](family-page.md).

## One trait each

| | Its trait | Wild | You tame it by | You ride it to | Young |
|---|---|---|---|---|---|
| **Diprotodon** | never stops walking | hit it and it follows you for ever | walking beside it, a honeycomb every 50 blocks, three times | roll through leaves, fences and mobs | falls over when it charges |
| **Megatherium** | stands up and reaches | opens your wall for honey | serving three hives, each higher, then climbing on | harvest or tear down, up to 8 blocks high | tries to stand, sits down hard |
| **Thylacoleo** | waits above | drops on you after a 2 second growl | looking at it in time, three times, with raw meat | climb, hide and drop | growls when a hidden adult is near |
| **Whollydooleya** | makes a scandal | screams, and the whole group comes | carrying a pup home; an adult never tames | not ridden: with a bone you send the pack | screams at everything |
| **Palorchestes** | digs for its food | robs your garden | staying crouched while it eats three of your roots | dig a 3x3 tunnel in soft ground | ruins your lawn |

**One job each.** Megatherium harvests and does not carry. Diprotodon carries and does not dig. Palorchestes digs. Thylacoleo kills one thing by surprise. Whollydooleya guards a place.

## Five cycles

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

## Signals

| Animal | Leaves | Reads |
|---|---|---|
| Diprotodon | dung cubes, a path, mud | combs on the ground, saplings, a scream |
| Megatherium | combs, stripped trunks, felled trees | bee nests, the smell of honey within 10 blocks |
| Thylacoleo | **leaf litter and bones under its perch** | bark to climb, prey passing below |
| Whollydooleya | bones and green ground at the den, a scream | empty burrow, meat, any monster in its territory |
| Palorchestes | burrows, turned soil | roots, mushrooms, anthills, ripe gardens |

Take one animal out and the rest must still work: without a burrow, a Whollydooleya scrapes a small den itself.

## Fair to the player

- You cannot see a hidden Thylacoleo, but you can read the ground: leaves or bones mean **look up**.
- Only natural ground changes, away from anything built. Logs and leaves count as nature, so a log cabin is exposed.
- Honey is safe behind stone, brick or adobe, under 3 of earth, or more than 10 blocks from the animal. A chest with honey can be smashed; any other is never touched.
- Strip the trunks round your house and nothing waits in those trees.
- A living animal is always worth more than a dead one.
- At most one Megatherium, one herd and one den near a player, for the phone.

## If he orders it

Diprotodon, Palorchestes, Megatherium, Whollydooleya, Thylacoleo: the burrows must exist before anybody can live in them, and climbing is the hardest part. One at a time, with the [mob recipe](mob-recipe.md); the next starts when he has played the last. Ask the designer for the full design and the models first.

**Not known:** how the mounts feel, the camera on ceilings, how many animals a phone can take. What the real animals were like, and what we invented: [science](../science/_index.md).
