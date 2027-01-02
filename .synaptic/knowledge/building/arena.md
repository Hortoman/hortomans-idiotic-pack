---
description: "The boss test arena: one page where he plays a player against any boss, or any boss fights any other or a team, on the real scripts; how to update it, add a boss, a beginning or a mob, and what the first odds say"
type: playbook
status: active
updated: "2027-01-02"
tags: [building, bosses, testing]
---

# The boss test arena

His order (2026-12-31): "a boss testing artifact that can pit any against each other or a team of mobs and players". His page: <https://claude.ai/artifact/SRpki41xN9stGQeUBHLJ3U> (he made it public on 2026-12-31 and wants it **updated after every step** (his answer, 2026-12-31), with `shared_live` public; slug `cdebbf05-0a77-46b9-a659-47277815806b`). Update that one, never make a second.

- **What it is:** red against blue, up to 20 a side: Humbaba, pale hydra, Nyarlathotep, Ares (from the beginning of the fight where that is built, from any body, or that body only), players (yourself, or six ways to play; four sets of gear), six mobs of the game, both Evil Fucking Skeletons and the Rock Troll. Watch it, scrub, or "Odds of 20 fights". A number (`seed`) makes each fight repeat exactly.
- **Real:** the bosses' own scripts, models, moves, sheets. **Made up:** court, mob and player heads, the box figures. So it is a mock test, never "tested in game".
- **Source:** `tools/arena/` (`page/sim.js` world and players, `page/roster.js` who may enter, `page/view.js` drawing, `figures.py` box figures). It replaces nothing: `boss_duel.mjs` and `boss_party.mjs` still write down single Humbaba fights.
- **After any change to a boss:** `python3 tools/arena/update.py` does it all; by hand: `python3 tools/arena/build.py`, then `node tools/arena/check.mjs /home/claude/arena 20` (needs a `package.json` with `"type":"module"` above the folder), then publish the changed files of `/home/claude/arena` to the same page. About 0.05 ms a tick: 20 fights take seconds, so use it for every change of numbers.
- **Sound** (2026-12-31): `page/sound.js`. Music by the real conductor from what happens in the fight, the bosses' own voices when their scripts ask, heard from the first player or the eyes one looks through; the clock of the sound leads the picture. Steps, thuds and thunder are stand-ins (`standins.py`): the game's own may not be on a page. Needs the rendered music in `tools/sound/out` (not in git: `make.py babel`, `make.py humbaba`) and `~/lab`. Slow and Fast are silent.
- **Humbaba "0"** starts with his whole ritual. **Babel** is any fight without a boss: `wave` on a unit brings it later, `floor` picks the music, players with "Guns". **Eyes** (his order): first person for each player and one of every other kind.
- **Ares** (T64) is on the page since 2027-01-01, on his word ("Just add ares to the boss fight sim"). In the pack since 2.110.0. The arena leaves out a boss whose scripts are not there.
- **No rendered music here?** `build.py` then takes `tools/arena/scores.js`, the list of sounds of the live page (`KEEP=folder`: another one); publish everything but `snd/`. Music or cries changed: render, and bring `scores.js` along.
- **Up to date, 2027-01-02:** the page shows Ares and the Black Phoenix as in 2.113.1. He hangs 17 blocks up in his real chains (body `qol:ares_5`), so the camera looks up at him until the lever is pulled (`hung` in index.html). A refused publish: list the live files, compare them with `published.json`, read the ones it names, publish again.
- **Known, no reason to wait:** the check says "LOOK far away: qol:nyar_worm" at Ares against Nyarlathotep. Late in the fight his leftover worms crawl slowly off the court, 120 blocks at most; nothing breaks. Only boss against boss on the page. Worth mending one day.
- **Odds against beasts and bosses:** `node tools/arena/odds.mjs /home/claude/arena 40`.
- **New boss:** its scripts in `BOSS` (build.py), a line in `KIT` (sim.js) and `ALL` (roster.js). **New mob:** a line in `MOBS`; one of the pack also in `PACK` (figures.py).

## One tool, and you are in it (his order, 2027-01-01)

The single "Fight Ares" and "Fight the pale hydra" pages were made one with this. He controls **only a player**, never a boss or a mob. The old pages stay until he says otherwise.

- **You play:** a player with the way `you` (one at a time). The page then asks the simulation for one tick at a time and sends the fingers along (`yours()` in sim.js; worker.js `step`); he aims for you, hits on a stake or a plate of the lying hydra count. With it: Cannot die, Make him do a move, Nearly beat this body. Afterwards the fight can be watched like any other. Without a page `you` plays like `good`.
- **Animals are out** of the page (not of the pack), the **Evil Fucking Skeletons** and Marrow are in, on their own script. In the pack they go only for players; on the page also for mobs and bosses, whose nearest skin they then see. Few of them hurt a good player in iron (mock: he wins 11 of 12 against four).
- **Beginnings** ("0" as body): Humbaba's ritual, the sleeping hydra, Ares in his chains with the lever at his console. Nyarlathotep has none yet. **A new one appears by itself** if the boss's script has `export function arenaOpening(dim, base, { id, foes, yaw, mid, ring, reach })` that returns `{ f, wake }`: `wake()` is what the lever, or the clock, calls.
- **Ares's pit:** with him the court is his floor from `mars_factory.py` (constant `PIT` in sim.js: ring 30.6, lava one block lower out to 42, five stumps, lever, chains). Change the room there, change it here. He runs into the stumps, no longer into a wall; beaten he goes over the edge and comes out naked. Who falls in burns (4 every half second, less the armour) and can climb out; made-up players never walk in by themselves.
- **The Black Phoenix** (2.110.0) comes out of his back after the fight when no other boss of his side stands (`nest()` in sim.js): it wants to be looked at, then the lever works a second time; what falls from its flight lies there as a glowing box. Its files are called `ares_phoenix`, its body `qol:ares_4`.
- **Keeping up with the bosses:** `python3 tools/arena/update.py` compares main and the held branches with what is published (`published.json`), and only if something changed builds, checks and lists what to publish; `--done` afterwards. If the newest commits of a held branch do not load yet, it takes the newest that do and says so. A daily run (04:17, his time) does it too. A boss chat can do it at once after its step.
- Repaired on the way: a boss the hydra had carried in its jaws stayed five blocks up in the air afterwards.

## The armour rule (his word, 2026-12-31)

**"No boss should get past armour, just hit hard enough to make suited players feel it."** For every boss, also future ones.

- Humbaba's `pierce` (health taken past the suit) is gone. In its place `S.heft` in `boss_kit.js`: he swings harder at a suited player and the armour then does its full work. With t the share a suit lets through, `t ** heft` of the plain blow is felt, so better armour always means less. Why not simply a bigger number: Protection IV lets 7 % through, so a flat blow that it feels would kill iron at once.
- Set: Humbaba 0.48, hydra 0.4, Nyarlathotep 0.35 with `harm` 2.8 (his `beasts` 1.8, so mobs and bosses feel the same as before). Felt of a plain blow in bare / iron / diamond / best netherite: Humbaba 100 / 64 / 46 / 28 %, hydra 100 / 69 / 53 / 35 %, Nyarlathotep 100 / 76 / 62 / 45 %.
- A heavy blow on a raised shield still breaks it, and what little comes through now counts the armour too. Held by: `tests/boss_suit.mjs`.
- Decided (2026-12-31): the beheading kills only who is low (9 of 20 health or less), or at the end of a chain (13 or less).

**The bosses are late game (his word, 2026-12-31: "I can deal with the bosses being lategame").** Measure and tune them against the best netherite with Protection IV. That plain diamond or iron loses every time is right, not a fault: never soften a boss for it.

## Odds, 24 whole fights each (2.104.0; mock, not the game)

| Player | Humbaba | hydra | Nyarlathotep |
|---|---|---|---|
| good (has practised), best netherite | 11 | 16 | 7 |
| average, best netherite | 3 | 9 | 0 |
| careless (only hits), best netherite | 10 | 4 | 1 |
| good, plain diamond | 0 | 1 | 0 |
| two good, best netherite | 23 | 17 | 19 |
| four good, plain diamond | 3 | 4 | 4 |
| one good, three archers | 6 | 16 | 10 |

Harder than 2.103.0 (18, 15, 15 for the good one) because chains land. Open: the careless one does as well as the good one against Humbaba (trading blows works too well); the hit-and-run player never beats him; how often the wished chain happens: in bodies 3 and 4 the dung hits one time in four and the sword then follows, rarely caught by a good player.

**2.106.1:** Humbaba good 9, average 6; hydra good 19, average 10; Nyarlathotep good 7, average 0. **His word: all three almost equally hard**, they lead up to a Demiurge. **2.107.0:** tuned, 60 fights each: [the table](../../playgrounds/T59-boss-overhaul/tasks.md).

## Found and repaired on the way

- Nyarlathotep walked off for good when his enemy was out of reach for five seconds (every change of body): `lost` now waits when `f.foes` is set.
- Arrows did nothing to him, his health being counted by the script: `on.shot`.
- Two hydras never tore each other's stakes (rule: within 10 blocks, they are too long): 16 for bosses.

Related: [pipeline](boss-pipeline.md), where the numbers of a boss are first set · [combat system](boss-fights.md), the switches behind them
