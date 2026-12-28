# The small ones: dung beetle, termites, rhinoceros beetle

**Only their looks are in the game: they stand in the zoo, stroll and show their moves.** They do nothing yet. Nobody has opened them in the game.

| | Moves, beside standing and walking |
|---|---|
| Dung beetle | digs itself in, tosses a rival, lands on its back and rights itself |
| Dung beetle with its ball | rolls it backwards; carves a cube into a ball; climbs on top and turns once, looking at the sky |
| Termite worker | gnaws |
| Glue soldier (nests in trees) | squirts from the nose, drums its head |
| Jaw soldier (clay mounds) | snaps, drums its head |
| Termite king, queen | he bows; she lays, and never leaves her place |
| Rhinoceros beetle, male | gets the horn under and lifts |
| Rhinoceros beetle, female | digs herself in |
| Its grub | crawls on its side, coils up |

- `models/<animal>/<shape>/`: geometry, animations, client entity, texture. Written by `source/small.py` from the bodies in `source/insects.py`; it uses the shared files of `../megafauna/source` and leaves its output in `../megafauna/source/export/looks`.
- In the zoo: `python3 tools/looks_to_zoo.py`. Tap one for its next move.
- With the ball, the beetle walks with its back to the front: the animal of the game goes forwards and the drawing is turned round, so no code has to walk backwards.
- The ball turns once every 2.59 blocks, its own circumference, and only the front feet walk: ten steps for each turn, measured to cover the same ground. The steps of the others are measured too, except the grub's, which slides a little.

## The three ants of the colony

`source/ants_game.py` writes the bodies and moves of worker, soldier and queen, and these are in use: `python3 ants_game.py --pack <folder of the pack>` puts them in. What changed and how to go back: [ants](../../.synaptic/knowledge/game/ants.md).
