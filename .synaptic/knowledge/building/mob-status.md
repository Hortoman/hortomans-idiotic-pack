---
description: "Every animal of the pack by the state of its body: done with the new way, to redo, to repaint, left alone"
type: reference
status: draft
updated: "2026-12-29"
tags: [building, mobs, looks]
---

# State of each animal's body

Only the **body and the paint**; behaviour has its own rows in the [tasks](../../tasks/INDEX.md). The tables are written by `python3 tools/roster.py` from `tools/roster.json`: change the row there, not here. The same file gives the museum its order and Spawn Mobs its pages, so **a new animal needs a row** (without one it goes last, by its size).

**The new way** is [mob looks](mob-looks.md), with its notes for each part, and [coats and skin](coats-and-skin.md): one signature part, a head from the real skull, light, creases and lips painted on the boxes, a body that moves with the walk. An animal drawn before it is not "to be polished": it **waits to go through all of it**, keeping its behaviour, size and colours unless its owner says otherwise.

- **To repaint** is less: the body was accepted, only the paint is done again.
- When a new body takes the place of an old one, the old one goes whole to `tools/<animal>/archive/<round>/`. It is never deleted.
- **Which goes first or later, and who is left alone, is a proposal** of the megafauna's designer. The pack's owner has the last word on every row.

## To redo with the new way, first (16)

| Animal | Boxes | Sheet | Colours | Lives | |
|---|---|---|---|---|---|
| Therizinosaurus | 91 | 512x112 | 3 | events, places | its new body (Canon) took its place in the wild; the old one stays for the animals that exist |
| Baryonyx | 119 | 512x96 | 3 | events, places | two new bodies in the zoo (concept, fossil); one to be chosen |
| Deinocheirus | 111 | 512x160 | 3 | wild |  |
| Gigantoraptor | 114 | 512x96 | 3 | wild |  |
| Saurophaganax | 100 | 512x128 | 3 | wild |  |
| Maip | 131 | 512x112 | 3 | wild |  |
| Hatzegopteryx | 72 | 512x96 | 1 | wild |  |
| Mosasaur | 105 | 512x96 | 1 | wild |  |
| Elasmosaur | 107 | 512x96 | 1 | wild |  |
| Komodo Dragon | 93 | 256x64 | 1 | wild |  |
| Anomalocaris | 376 | 512x80 | 1 | wild |  |
| Jaekelopterus | 126 | 512x80 | 3 | wild |  |
| Mixopterus | 126 | 256x64 | 3 | wild |  |
| Trilobite | 81 | 256x48 | 1 | wild |  |
| Microraptor | 136 | 256x48 | 1 | wild |  |
| Sharovipteryx | 101 | 512x48 | 2 | wild |  |

## To redo with the new way, later (17)

| Animal | Boxes | Sheet | Colours | Lives | |
|---|---|---|---|---|---|
| Giant Mantis | 140 | 256x96 | 3 | wild | a new body is drawn in tools/remodel; waits for a yes |
| Giant Mantis (male) | 140 | 256x48 | 3 | wild | a new body is drawn in tools/remodel; waits for a yes |
| Giant Scorpion | 237 | 512x112 | 3 | wild |  |
| Giant Solifuge | 425 | 256x144 | 3 | wild | a new body is drawn in tools/remodel, light files in tools/light/models; an animal of its own with an egg, the museum shows this one; waits for a yes |
| Whip Spider | 288 | 512x48 | 3 | wild |  |
| Whip Scorpion | 250 | 256x112 | 3 | wild |  |
| Chupacabra | 188 | 512x48 | 3 | wild | a new body is drawn in tools/remodel; waits for a yes |
| Spitter | 145 | 512x48 | 1 | wild |  |
| Kangaroo | 34 | 128x64 | 1 | wild |  |
| Ant Queen | 102 | 128x208 | 1 | events, places | bodies finished in 2.48.0 |
| Soldier Ant | 95 | 128x128 | 1 | events, places | bodies finished in 2.48.0 |
| Worker Ant | 95 | 128x112 | 1 | events, places | bodies finished in 2.48.0 |
| Ant Larva | 4 | 64x32 | 1 | events, places | bodies finished in 2.48.0 |
| Pelican | 36 | 256x64 | 1 | wild |  |
| Frigatebird | 44 | 256x48 | 1 | wild |  |
| Seagull | 22 | 128x32 | 1 | wild |  |
| Shrew | 34 | 256x32 | 1 | wild |  |

## Good body, to paint again (7)

| Animal | Boxes | Sheet | Colours | Lives | |
|---|---|---|---|---|---|
| New Diprotodon | 330 | 512x352 | 5 | wild |  |
| New Megatherium | 292 | 512x473 | 5 | wild |  |
| New Thylacoleo | 297 | 1024x128 | 5 | wild |  |
| New Whollydooleya | 282 | 256x511 | 5 | wild |  |
| New Palorchestes | 309 | 512x251 | 5 | wild |  |
| New Pangolin | 308 | 256x320 | 5 | wild |  |
| New Echidna | 327 | 256x304 | 5 | wild |  |

## Done with the new way (27)

| Animal | Boxes | Sheet | Colours | Lives | |
|---|---|---|---|---|---|
| New Therizinosaurus: Canon | 577 | 1024x624 | 2 | wild | main look: two coats, three sets of claws, two tails, three bills |
| New Therizinosaurus: Condor | 422 | 1024x672 | 1 | zoo only |  |
| New Therizinosaurus: Cassowary | 394 | 512x912 | 1 | zoo only |  |
| New Therizinosaurus: Crane | 432 | 1024x528 | 1 | zoo only |  |
| New Baryonyx: Concept | 462 | 1024x576 | 3 | wild | the owner's concept, polished: three coats, ten moves |
| New Baryonyx: Fossil | 452 | 512x656 | 1 | wild | the animal the bones allow; five more readings in tools/baryonyx/fossil |
| New Solifuge: Redrawn | 469 | 512x272 | 3 | zoo only | the new body of the solifuge, to be compared with today's |
| New Termite: Queen | 90 | 256x176 | 1 | zoo only |  |
| New Termite: King | 81 | 128x80 | 1 | zoo only |  |
| New Termite: Jaw soldier | 72 | 128x80 | 1 | zoo only |  |
| New Termite: Glue soldier | 72 | 128x80 | 1 | zoo only |  |
| New Termite: Worker | 73 | 128x80 | 1 | zoo only |  |
| New Dung beetle | 96 | 128x160 | 1 | wild |  |
| New Dung beetle: With ball | 122 | 256x352 | 1 | zoo only |  |
| New Rhinoceros beetle: Male | 99 | 128x160 | 1 | wild |  |
| New Rhinoceros beetle: Female | 90 | 128x144 | 1 | wild |  |
| New Rhinoceros beetle: Grub | 18 | 128x64 | 1 | zoo only |  |
| Evil Fucking Skeleton | 1057 | 512x640 | 5 | events, places | one mob, five kinds: donkey jaw, snapped femur, his own arm, no legs, a head on legs |
| Marrow | 1052 | 512x592 | 5 | events, places | the burnt ones: the same five kinds, with a small one of them as a flail and a femur as a blowpipe |
| New Humbaba: Hung skeleton | 1727 | 1024x992 | 1 | zoo only | Humbaba, the boss of Babel, to look at only: hung on his post |
| New Humbaba: Starved | 2424 | 1024x992 | 1 | zoo only | Humbaba, the boss of Babel, to look at only: ten moves |
| New Humbaba: Flayed | 2610 | 1024x1008 | 1 | zoo only | Humbaba, the boss of Babel, to look at only: nine moves, falls apart |
| New Humbaba: Held by the shadow | 2632 | 1024x1024 | 1 | zoo only | Humbaba, the boss of Babel, to look at only: held by the shadow |
| New Humbaba: Whole | 2643 | 1024x1008 | 1 | zoo only | Humbaba, the boss of Babel, to look at only: the true demon, blade and chain |
| New Humbaba: Dying | 4136 | 2048x1024 | 1 | zoo only | Humbaba, the boss of Babel, to look at only: his flesh streams off |
| New Humbaba: Erased | 1707 | 1024x992 | 12 | zoo only | Humbaba, the boss of Babel, to look at only: twelve stages, crouch and tap |
| Gigatitan | 209 | 256x136 | 2 | events, places | first version; beside the mantis, which stays as it is |

## Another theme, left as they are (11)

| Animal | Boxes | Sheet | Colours | Lives | |
|---|---|---|---|---|---|
| Alien (gun) | 31 | 64x64 | 1 | events, places |  |
| Alien (dome) | 15 | 64x64 | 1 | events, places |  |
| Alien (cat) | 26 | 64x64 | 1 | events, places |  |
| Dead Astronaut (husk) | 40 | 512x512 | 2 | events, places |  |
| Old Astronaut (parched) | 34 | 512x512 | 2 | events, places |  |
| Tree Lurker | 44 | 128x128 | 1 | wild |  |
| Rock Troll | 9 | 64x80 | 1 | wild |  |
| Devils Horse | 11 | 64x64 | 1 | wild |  |
| Idiot | 1 | 64x64 | 1 | events, places |  |
| Worm of Nyarlathotep | 368 | 256x208 | 14 | events, places |  |
| Poop Worm of Nyarlathotep | 319 | 256x208 | 2 | events, places |  |
