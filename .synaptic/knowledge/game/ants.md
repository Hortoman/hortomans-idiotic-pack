---
description: "Ant colony, queen, natural anthills and My ANTagonist: how they work, his rules, what is left"
type: knowledge
status: active
updated: "2026-12-31"
tags: [game, mobs, events]
---

# Ants

**Now:** worker and soldier are red fire ants (his pick A, 2.26.0), and all three have new bodies: long, low and with thin legs (below). The queen has no crown (his pick, 2.27.0). Anthills rise by script on wild ground as you explore (2.25.0) and finding one starts **My ANTagonist**.

**Left for later, by him (2026-12-26), task T9:** the queen does not move; workers do not carry larvae to the cells or feed them; riding soldier ants.

## His rethink (2026-12-27, replaces the event design; task T9)

His words, typos fixed: "I prefer doing away with the anthill entrance block, rethink the anthill structure and make them naturally generating, not tied to an event, with the event simply entailing an ant raid independent of a nest. The naturally generated nest would then have the preestablished nest dynamic where workers care for larva and soldiers kidnap mobs into the nest for group dispatch and then allotment of the mobs drops."

So: no entrance block; a new anthill structure that generates by itself; the event is only a raid, without a nest; the nest life is the colony below. He also answered: the queen does not move.

## How it works (2.35.0, 2026-12-27, untested in game)

- **Anthill:** 60 % of the 320-block regions raise one anthill, only on grass, dirt or sand with nothing built within 4 blocks. No entrance block: a 3-wide stair comes out on the north side of the mound and leads to the nest. The numbers are my choice.
- **Nest:** digs and fills itself when its whole area is loaded (in practice the player is about 40 blocks away). Built blocks in the way: it is not dug and the mound stays empty. Shape from a real nest cast: spiral, larva rooms above, queen at the bottom (y 0), lined with dirt.
- **Raid (My ANTagonist):** random daytime event, no anthill. The last ant always drops **pheromone**: ants ignore you for 5 minutes, unless you hurt an ant, a larva or a cell within 15 blocks.
- **Mound look:** leafcutter craters, his pick (2026-12-27, `design/anthills.py` 2), in 2.36.0.
- **Bedrock limit:** the mound is placed by script, not by world generation: a generated structure could not be found again by scripts to dig and fill its nest.
- **Larval cells:** 1 to 4 holes, only on dirt-like ground. A larva grows inside: 90 % worker, 10 % soldier. Breaking a cell drops cell and larva. A larva always drops exactly one larva item.
- **Queen:** strolls within 8 blocks of where she appeared; eats thrown food, lays eggs that hatch, hits back, calls soldiers at half health; when hungry she hits the nearest creature hard. Players are hurt, not killed in one blow.

## Anthills, version 3 (T40, 2026-12-30; released in 2.82.0)

**His answers:** outside "By biome"; inside "A real colony", with Alfaro's notes on how the megafauna and the ants belong together.

- **Outside, `mound.js`:** craters of soil on grass (30 wide), a clay tower 10 to 14 high in desert, savanna and badlands, a needle heap 7 high in woods. Follows the ground column by column. `styleOf` asks the game for the biome, else looks at sand, podzol and trees. Pictures: `python3 tools/ant_view.py OUTDIR`.
- **Inside, `planNest`:** the old spiral stays the trunk (3 wide, 4 high, tested; the stair, the links and the mouths are 3 high and tight: walked by a script on 200 plans, not in the game, a body 3 wide and 3 high reaches 327 of 1,600 rooms, one 1 wide reaches all. If ants get stuck, look there). Off it winding tunnels to 6 to 9 rooms: gardens, larva rooms, a store with a chest, a rubbish room low down, the queen at y 0; up to two tunnels from room to room; two more mouths. Rooms that would touch something are tried again elsewhere.
- **The cycles of the [megafauna](../building/megafauna-family.md):** *Ants carry leaves, fungus grows*: a trail leads to a real tree, `forageStep` in `nests.js` takes a leaf every half minute near a player (24 at most) and a mushroom comes up in a garden. *Fewer ants, saplings recover*: under 3 ants a leaf grows back. *Black earth stays*: a patch of it with flowers near every mound. **Left to Alfaro's animals:** the Palorchestes that opens a mound, the giant pangolin that eats ants. They need only change how many ants there are; `n.t` is the tree, `rooms` in the nest's record says where the gardens are.
- **Mended:** nest walls used `rooted_dirt`, a name the game does not know (its own is `dirt_with_roots`), so some wall blocks were never set.
- Nothing is raised when something built lies within 28 blocks. Old anthills stay as they are.

## Anthills, more alive (2026-12-31)

His answer on where to begin with the nests: "Por lo pequeño, en los de hoy". Tested on the stand-in and on the official server, **not seen in the game**. Only anthills dug from now on (`c: 1` in the record); older ones stay as they are.

- **Crumbs (`crumbs.js`):** the floor says which room is near: green moss, garden · white calcite, larvae · red terracotta, larder · black soul soil, rubbish. Dots on the main way, a line in the tunnel, the whole floor at the door. No crumb leads to the queen. About 180 blocks a nest.
- **Larder (`porter.js`):** soldiers bring all prey to the one store. What is not food goes into its chest, for the player.
- **Feeding you can watch:** a worker takes a piece of meat on its back and walks the tunnels to a cell with a larva; the larva grows. The way is worked out from the nest's plan, since no script can send an animal to a room. Half of the meat is the queen's, as before.
- On the server a worker walked from the larder to a cell 19 blocks deeper in about 35 seconds.
- **Weak:** without pheromone the worker lets go of the meat when you come within 10 blocks; meat that nobody fetches is gone after 5 minutes, and so is the memory of who carried what when the world closes. An iron golem brought in alive blocks the hunt for minutes, as before.

## Colony he wants

Mostly built since (2.24.0 to 2.48.0, only mock-tested). **Still missing** (read in the code, 2026-12-31): a worker that builds a cell when none is free (it only adds holes to one that is there) · a route for the hunters: they go straight, and one that keeps getting stuck is teleported. Feeding one can watch is built: [above](#anthills-more-alive-2026-12-31).

His wish: workers look for loose larvae, build a cell if none is free, and feed housed larvae; a fed larva gives off particles and grows after 30 seconds. Soldiers go out, carry any non-ant mob to the nest, idle ants kill it, workers take the organic drops to larvae or the queen; armour and minerals stay for the player. Eggs can be picked up and placed like turtle eggs.
Known limit: scripts cannot make a mob walk to a place, so ants in the nest need a saved route, and passages wide enough for two.

## Watch out

- **Never run `mob_import.py` for the ants:** it overwrites what `make_ants.py` writes.
- The menu for these tests is Cheats > Trigger events and Spawn mobs.
- Never place a mound closer than 20 blocks or inside a building.
- Cells placed by a player also grow hostile ants.

**Tested in game:** only 2.1.0, long ago: models too big, ants stuck in the narrow spiral. **On 2026-12-27:** the queen did not move (changed in 2.35.0, untested).

Original, with the full colony plan (sizes, waypoints, jobs): [ANTS](../../references/raw/2026-12-26/docs/ANTS.md)

**2.47.0 (2026-12-28):** the hunt is built (`scripts/colony.js`). Only nest ants hunt; named and tamed creatures are safe (my choice). Rideable soldier (2.48.0): his pick, pheromone then sugar.

**New bodies and moves (2026-12-28, untested in game):** worker, soldier and queen, made by `tools/small/source/ants_game.py`.
- **As before:** red, spines, sting, length of worker and soldier, health, damage, taming, colony, and the hit boxes of worker and soldier.
- **The queen lies low now**, about 6 blocks long and 1.5 high. When she strikes she lifts her chest and two front legs and snaps. **Gone:** her reared body, the two extra arms, the teeth and the yellow eyes of his 2.27.0 pick.
- Because of that, her hit box is 1.7 high (was 3.0), and the seat on the soldier is at 1.14 (was 1.3).
- Legs follow the ground covered; worker and soldier bite once for each blow; all three move their feelers when they stand.
- **Back to the old ones:** revert the commit. `make_ants.py --old` writes only the old shapes, not their sizes. Mob Forge sheets (`mobspecs/`) still hold the old bodies: that format cannot paint box by box.
