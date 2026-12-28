# Redwood valley, first version

A separate pack that adds one biome with giant redwoods, for a **new world**. It is not in the big pack. Two files matter: `make_redwood.py` writes everything, `redwood-valley-probe.mcaddon` is the result to open and walk in. The picture `redwood_valley.png` is ground that the game itself generated (only camera and flat colours are ours).

## What is known

Official Bedrock server 1.26.71, new worlds, one seed, 2026-12-28. **Nobody has walked in it yet, and never on a phone.**

| Question | Answer |
|---|---|
| Does a biome of our own appear without experiments? | **Yes.** No switch, no error in the log. It appears only in land nobody has visited |
| Can it have its own land shape? | Not tried. It takes land the game already made; the slopes and streams in the picture are the game's |
| Can you walk into the hollow trunks? | 11 of 12 found in six places, from the outside to the middle, computed from the blocks |
| Do trees stand in each other, in water or on sand? | No: a tree is only placed where it touches ground, plants or leaves |
| Is it heavy? | In one place, 19 % more visible block faces than the giant taiga the game puts there. Another place had more. Phone: unknown |

## What there is

- **Trees:** three giants (5 wide, 41 to 52 high), two of them with a burnt room to walk into; three tall ones (3 wide); two dead stumps with branches 4 to 8 up, the perches of the Thylacoleo; two fallen trunks with moss.
- **Ground:** grass, podzol, mud near the water, many ferns, now and then an oak with bees at the edge of things, a termite mound of packed mud.
- **Air:** light fog, dull green leaves, dark water (in the resource half; not seen yet).
- Vanilla blocks only: mangrove for the red bark. The leaves never rot, so they cost no work.

## Numbers to play with, at the top of `make_redwood.py`

- `SHARE`: which land it takes. Now 80 % of the giant taigas and 35 % of the plain taiga, in big patches. Taking bits of normal forest left scraps of two trees.
- `CHANCE`: how many of each per chunk.
- `TREES`: height, width, crown, hollow, branches of each tree.

## Learned

- `minecraft:replace_biomes` wants full names (`minecraft:mega_taiga`). The wiki still says without. **One wrong name throws the whole biome away**, and the log names only the first.
- `query.heightmap` in the height of a feature rule, minus 5, buries the foot: no trunk floats on a slope.
- `block_intersection` with a list of allowed blocks keeps trees apart without any script.
- `getTopmostBlock` does not see leaves.

## Next, in this order

1. Somebody opens the `.mcaddon` in a new world, `/locate biome rwp:redwood_valley`, and walks: is it beautiful, is it too dark, does the phone hold it?
2. If yes, into the big pack: `biomes`, `features`, `feature_rules`, `structures/rwp` and the two resource folders; change the prefix `rwp` to `qol` in the generator; leave `scanner.js` out. Then `handoff_check.py` and the release steps. It changes new land for everybody, so it needs a clear yes.
3. The edge (small trees with nests, flowers) and the floor (a meadow by the stream, wallows). Now it is one wood all over.
4. Animals: `spawn_rules` with the tag of the biome, once the first of them exists.

## The test bench (needs Docker)

`tools/fresh.sh` makes a new world with the current files, `tools/scan.sh` reads 96 x 96 blocks of it, `tools/check.py` measures, `tools/draw.py` draws. Start the container first: `docker run -d --name redwood-probe --memory 4g --cpus 4 -e EULA=TRUE -e LEVEL_NAME=w1 -e ALLOW_CHEATS=true -e LEVEL_SEED=20261228 -e CONTENT_LOG_CONSOLE_OUTPUT_ENABLED=true -e EMIT_SERVER_TELEMETRY=false itzg/minecraft-bedrock-server`.
