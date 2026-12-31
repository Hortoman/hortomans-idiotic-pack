---
description: "The boss test arena: a private page where any boss fights any other, or a team of mobs and players, on the real scripts; how to rebuild it, add a boss or a mob, and what the first odds say"
type: playbook
status: active
updated: "2026-12-31"
tags: [building, bosses, testing]
---

# The boss test arena

His order (2026-12-31): "a boss testing artifact that can pit any against each other or a team of mobs and players". His page: <https://claude.ai/artifact/SRpki41xN9stGQeUBHLJ3U> (private, slug `cdebbf05-0a77-46b9-a659-47277815806b`). Update that one, never make a second.

- **What it is:** red against blue, up to 14 a side: Humbaba, pale hydra, Nyarlathotep (from any body, or that body only), players (five ways to play, four sets of gear), six mobs of the game, nine of the pack. Watch it, scrub, or "Odds of 20 fights". A number (`seed`) makes each fight repeat exactly.
- **Real:** the bosses' own scripts, models, moves, sheets. **Made up:** court, mob and player heads, the box figures. So it is a mock test, never "tested in game".
- **Source:** `tools/arena/` (`page/sim.js` world and players, `page/roster.js` who may enter, `page/view.js` drawing, `figures.py` box figures). It replaces nothing: `boss_duel.mjs` and `boss_party.mjs` still write down single Humbaba fights.
- **After any change to a boss:** `python3 tools/arena/build.py`, then `node tools/arena/check.mjs /home/claude/arena 20` (needs a `package.json` with `"type":"module"` above the folder), then publish the changed files of `/home/claude/arena` to the same page. About 0.05 ms a tick: 20 fights take seconds, so use it for every change of numbers.
- **New boss:** its scripts in `REAL` (build.py), a line in `KIT` (sim.js) and `BOSSES` (roster.js). **New mob:** a line in `MOBS`; one of the pack also in `PACK` (figures.py).

## First odds, 20 fights each (wins)

| Red | Blue | Red : blue |
|---|---|---|
| Humbaba | hydra | 20 : 0 |
| Humbaba | Nyarlathotep | 7 : 13 |
| hydra | Nyarlathotep | 5 : 9, 6 undecided |
| warden | Humbaba | 0 : 20 |
| warden | hydra | 16 : 4 |
| warden | Nyarlathotep | 18 : 2 |
| good player, best netherite, 3 archers | Humbaba | 6 : 14 |
| the same | hydra | 20 : 0 |
| the same | Nyarlathotep | 20 : 0 |
| two bows | Nyarlathotep | nobody in 8 minutes: unattended worms heal him |

**What it says:** hydra and Nyarlathotep hit a player in the best armour 5 to 15 times a minute, but take only 4 to 20 health in a whole fight, because that armour lets 7 % through. Humbaba has `pierce` and `guard` in his kit for exactly this; the other two do not. Even the careless player beats them. Not changed: it is his choice.

## Found and repaired on the way (branch `nyarlathotep-iterating`)

- Nyarlathotep walked off for good when his enemy was out of reach for five seconds (every change of body): `lost` now waits when `f.foes` is set.
- Arrows did nothing to him, his health being counted by the script: `on.shot`.
- Two hydras never tore each other's stakes (rule: within 10 blocks, they are too long): 16 for bosses.
