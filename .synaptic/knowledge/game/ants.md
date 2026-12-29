---
description: "Ant colony, queen, natural anthills and My ANTagonist: how they work, his rules, what is left"
type: knowledge
status: active
updated: "2026-12-27"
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

## Colony he wants (not built)

Workers look for loose larvae, build a cell if none is free, and feed housed larvae; a fed larva gives off particles and grows after 30 seconds. Soldiers go out, carry any non-ant mob to the nest, idle ants kill it, workers take the organic drops to larvae or the queen; armour and minerals stay for the player. Eggs can be picked up and placed like turtle eggs.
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
