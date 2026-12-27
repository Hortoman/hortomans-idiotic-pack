---
description: "Ant colony, queen, natural anthills and My ANTagonist: how they work, his rules, what is left"
type: knowledge
status: active
updated: "2026-12-27"
tags: [game, mobs, events]
---

# Ants

**Now:** worker and soldier are red fire ants (his pick A, 2.26.0). The queen has no crown and stands on six legs (his pick, 2.27.0). Anthills rise by script on wild ground as you explore (2.25.0) and finding one starts **My ANTagonist**.

**Left for later, by him (2026-12-26), task T9:** the queen does not move; workers do not carry larvae to the cells or feed them; riding soldier ants.

## His rethink (2026-12-27, replaces the event design; task T9)

His words, typos fixed: "I prefer doing away with the anthill entrance block, rethink the anthill structure and make them naturally generating, not tied to an event, with the event simply entailing an ant raid independent of a nest. The naturally generated nest would then have the preestablished nest dynamic where workers care for larva and soldiers kidnap mobs into the nest for group dispatch and then allotment of the mobs drops."

So: no entrance block; a new anthill structure that generates by itself; the event is only a raid, without a nest; the nest life is the colony below. He also answered: the queen does not move.

## How it works (today, to be replaced)

- **Anthill:** 60 % of the 320-block regions raise one mound, only on grass, dirt or sand with nothing built within 4 blocks. Within 14 blocks the event starts, once. The numbers are my choice.
- **Event:** ants come out of the mound. The last one always drops **pheromone**. With it (5 minutes) ants ignore you, unless you hurt an ant, a larva or a cell within 15 blocks: those stay angry until they die.
- **Nest:** pheromone + tap on the entrance digs it. It warns before breaking buildings and offers to move the anthill. Shape from a real nest cast: spiral, larva rooms above, queen at the bottom (y 0), all lined with dirt.
- **Larval cells:** 1 to 4 holes, only on dirt-like ground. A larva grows inside: 90 % worker, 10 % soldier. Breaking a cell drops cell and larva. A larva always drops exactly one larva item.
- **Queen:** eats thrown food, lays eggs that hatch, hits back, calls soldiers at half health; when hungry she hits the nearest creature hard. Players are hurt, not killed in one blow.

## Colony he wants (not built)

Workers look for loose larvae, build a cell if none is free, and feed housed larvae; a fed larva gives off particles and grows after 30 seconds. Soldiers go out, carry any non-ant mob to the nest, idle ants kill it, workers take the organic drops to larvae or the queen; armour and minerals stay for the player. Eggs can be picked up and placed like turtle eggs.
Known limit: scripts cannot make a mob walk to a place, so ants in the nest need a saved route, and passages wide enough for two.

## Watch out

- **Never run `mob_import.py` for the ants:** it overwrites what `make_ants.py` writes.
- The menu for these tests is Cheats > Trigger events and Spawn mobs.
- Never place a mound closer than 20 blocks or inside a building.
- Cells placed by a player also grow hostile ants.

**Tested in game:** only 2.1.0, long ago: models too big, ants stuck in the narrow spiral. **On 2026-12-27:** the queen does not move; the anthills he cannot describe because the event has to be rethought (above).

Original, with the full colony plan (sizes, waypoints, jobs): [ANTS](../../references/raw/2026-12-26/docs/ANTS.md)
