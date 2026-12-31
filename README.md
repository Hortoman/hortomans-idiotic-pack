# Hortomans Idiotic Pack

## [DOWNLOAD the latest pack (.mcaddon)](https://github.com/Hortoman/hortomans-idiotic-pack/releases/latest/download/Hortomans_Idiotic_Pack.mcaddon)
Version 2.106.101 (needs Minecraft 26.0 or newer). Open the downloaded file with Minecraft Bedrock to install; turn on both packs for your world. Mars, the zoo and the kangaroo pouch need Minecraft 26.50 or newer. Testers welcome: part of it has never been tried in game, and the Tower of Babel has just been rebuilt; the scorpion sting is known to be broken; the ants have just been patched and are unfinished.

A Minecraft Bedrock add-on (behavior pack `QoL_BP` + resource pack `QoL_RP`), script API `@minecraft/server` 2.5.0, minimum engine 1.26.0. Current version **2.106.101**.

What is inside: quality-of-life tools, a religion system, random events on one shared timer (chocolate rain, Baal, ants, chicken jockey ...), custom mobs and the **Tower of Babel**, a 192-block-wide megastructure from bedrock to the build limit with 35 mazes under a dead cedar grove. See `ADDON.md`.

Mob Forge, the box-based mob builder that feeds this pack, lives in its own repository: https://github.com/Hortoman/Mob-forge-1.x

## Building the pack
- The tower's structure files (`QoL_BP/structures/`, about 325 MB) are NOT in git. Generate them with `cd QoL_BP && python3 babel_gen.py` (needs Python 3 and numpy), then `python3 tools/release.py`. GitHub does both by itself for every new version: [releases](https://github.com/Hortoman/hortomans-idiotic-pack/releases). `download/` keeps 2.52.0, the last one made by hand.
- Checks: `python3 handoff_check.py` must say ALL GOOD; mock tests: `sh tests/run_tests.sh <name>_test.mjs`.
- Read `CLAUDE.md` and then `.synaptic/BRAIN.md` first: tasks, ideas, release steps, module map and everything known about the pack live there.

Other documents: `DEVELOPMENT_TRIVIA.md`, `CHANGELOG.md`, `SCHIZO_REQUESTS.md`, `CLAUDE.md` (rules for Claude instances).
