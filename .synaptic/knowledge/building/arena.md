---
description: "The boss test arena: a private page where any boss fights any other, or a team of mobs and players, on the real scripts; how to rebuild it, add a boss or a mob, and what the first odds say"
type: playbook
status: active
updated: "2026-12-31"
tags: [building, bosses, testing]
---

# The boss test arena

His order (2026-12-31): "a boss testing artifact that can pit any against each other or a team of mobs and players". His page: <https://claude.ai/artifact/SRpki41xN9stGQeUBHLJ3U> (he made it public on 2026-12-31: update it only when he says so, with `shared_live` public; slug `cdebbf05-0a77-46b9-a659-47277815806b`). Update that one, never make a second.

- **What it is:** red against blue, up to 14 a side: Humbaba, pale hydra, Nyarlathotep (from any body, or that body only), players (five ways to play, four sets of gear), six mobs of the game, nine of the pack. Watch it, scrub, or "Odds of 20 fights". A number (`seed`) makes each fight repeat exactly.
- **Real:** the bosses' own scripts, models, moves, sheets. **Made up:** court, mob and player heads, the box figures. So it is a mock test, never "tested in game".
- **Source:** `tools/arena/` (`page/sim.js` world and players, `page/roster.js` who may enter, `page/view.js` drawing, `figures.py` box figures). It replaces nothing: `boss_duel.mjs` and `boss_party.mjs` still write down single Humbaba fights.
- **After any change to a boss:** `python3 tools/arena/build.py`, then `node tools/arena/check.mjs /home/claude/arena 20` (needs a `package.json` with `"type":"module"` above the folder), then publish the changed files of `/home/claude/arena` to the same page. About 0.05 ms a tick: 20 fights take seconds, so use it for every change of numbers.
- **New boss:** its scripts in `REAL` (build.py), a line in `KIT` (sim.js) and `BOSSES` (roster.js). **New mob:** a line in `MOBS`; one of the pack also in `PACK` (figures.py).

## The armour rule (his word, 2026-12-31)

**"No boss should get past armour, just hit hard enough to make suited players feel it."** For every boss, also future ones.

- Humbaba's `pierce` (health taken past the suit) is gone. In its place `S.heft` in `boss_kit.js`: he swings harder at a suited player and the armour then does its full work. With t the share a suit lets through, `t ** heft` of the plain blow is felt, so better armour always means less. Why not simply a bigger number: Protection IV lets 7 % through, so a flat blow that it feels would kill iron at once.
- Set: Humbaba 0.48, hydra 0.4, Nyarlathotep 0.3 with `harm` 3 (his `beasts` lowered to 1.7, so mobs and bosses feel the same as before). Felt of a plain blow in bare / iron / diamond / best netherite: Humbaba 100 / 64 / 46 / 28 %, hydra 100 / 69 / 53 / 35 %, Nyarlathotep 100 / 76 / 62 / 45 %.
- A heavy blow on a raised shield still breaks it, and what little comes through now counts the armour too. Held by: `tests/boss_suit.mjs`.
- Open, his decision: Humbaba's caught-and-beheaded scene still kills whatever you wear.

**The bosses are late game (his word, 2026-12-31: "I can deal with the bosses being lategame").** Measure and tune them against the best netherite with Protection IV. That plain diamond or iron loses every time is right, not a fault: never soften a boss for it.

## Odds, 24 whole fights each (2.103.0; mock, not the game)

| Player | Humbaba | hydra | Nyarlathotep |
|---|---|---|---|
| good (has practised), best netherite | 18 | 15 | 15 |
| average, best netherite | 12 | 11 | 7 |
| careless (only hits), best netherite | 12 | 0 | 10 |
| good, plain diamond | 0 | 1 | 0 |
| two good, best netherite | 24 | 18 | 23 |
| four good, plain diamond | 3 | 1 | 1 |

Among themselves (12 each): Humbaba 12 : 0 hydra, Humbaba 0 : 12 Nyarlathotep, hydra 0 : 11 Nyarlathotep. Open: the hit-and-run player never beats Humbaba (0 of 24); archers alone never finish Nyarlathotep.

## Found and repaired on the way

- Nyarlathotep walked off for good when his enemy was out of reach for five seconds (every change of body): `lost` now waits when `f.foes` is set.
- Arrows did nothing to him, his health being counted by the script: `on.shot`.
- Two hydras never tore each other's stakes (rule: within 10 blocks, they are too long): 16 for bosses.

Related: [pipeline](boss-pipeline.md), where the numbers of a boss are first set · [combat system](boss-fights.md), the switches behind them
