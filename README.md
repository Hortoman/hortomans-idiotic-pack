# Hortomans Idiotic Pack

## [DOWNLOAD the latest pack (.mcaddon)](https://github.com/Hortoman/hortomans-idiotic-pack/releases/latest/download/Hortomans_Idiotic_Pack.mcaddon)
Version 2.115.101 (needs Minecraft 26.10 or newer). Open the downloaded file with Minecraft Bedrock to install; turn on both packs for your world. Mars, the zoo and the kangaroo pouch need Minecraft 26.50 or newer. Testers welcome: part of it has never been tried in game, and the Tower of Babel has just been rebuilt; the same goes for Mars 3.0 with Ares, his factory and the Black Phoenix.

A Minecraft Bedrock add-on (behavior pack `QoL_BP` + resource pack `QoL_RP`), script API `@minecraft/server` 2.6.0, minimum engine 1.26.10. Current version **2.115.101**.

What is inside: quality-of-life tools, a religion system, random events on one shared timer (chocolate rain, Baal, ants, chicken jockey ...), custom mobs and the **Tower of Babel**, a 192-block-wide megastructure from bedrock to the build limit with 35 mazes under a dead cedar grove. Everything in it, with numbers and pictures: [FEATURES](FEATURES.md).

Mob Forge, the box-based mob builder that feeds this pack, lives in its own repository: https://github.com/Hortoman/Mob-forge-1.x

## Building the pack
- The tower's structure files (`QoL_BP/structures/`, about 325 MB) are NOT in git. Generate them with `cd QoL_BP && python3 babel_gen.py` (needs numpy and pillow), then, from the root, `uv run --python 3.12 --with numpy --with pillow --with pyoxipng==9.1.1 python tools/release.py`, which writes the pack into `dist/`. GitHub does both by itself for every new version: [releases](https://github.com/Hortoman/hortomans-idiotic-pack/releases). `download/` keeps 2.52.0, the last one made by hand.
- Checks, from the root: `python3 QoL_BP/handoff_check.py` must say ALL GOOD (without the tower's structures it names three missing pieces, and that is fine until you build the pack); mock tests, from `QoL_BP`: `PACK_ROOT="$PWD/.." sh tests/run_tests.sh <name>_test.mjs`.
- Read `CLAUDE.md` and then `.synaptic/BRAIN.md` first: tasks, ideas, release steps, module map and everything known about the pack live there.

## You want to help

- **Play and tell.** Most of the pack has never been tried in the game. Say which version, where, what you did, what came and what should have come; one picture says more than a page. What waits for a test: [game tests](.synaptic/playgrounds/T3-game-tests/tasks.md).
- **Install:** git, Python 3 (3.9 is enough for the check and the packing), Node (GitHub uses 22) for the tests. For what draws or builds, numpy and pillow: `pip install numpy pillow`, or without installing them, [uv](https://docs.astral.sh/uv/): `uv run --with numpy --with pillow python <script>`. No Minecraft is needed for the tests; Docker only for the check on the official server. To begin: `git clone https://github.com/Hortoman/hortomans-idiotic-pack`, then the first line under "Run" below.
- **Read first:** [FEATURES](FEATURES.md) for what is inside, [the brain](.synaptic/BRAIN.md) for how it is made: its table "What you want to do" leads from a job to one note. The rules in `CLAUDE.md` are written for the Claude that works here for the owner; "he" in the notes is the owner.
- **Run, before and after a change:** `python3 QoL_BP/handoff_check.py` (without the generated structures it names three missing pieces, and nothing else), then the mock tests of what you touched ([how](.synaptic/knowledge/building/testing.md)). They say that the logic holds, never that it works in the game.
- **Do not touch:** the UUIDs; files that a script writes, change the script ([which](.synaptic/knowledge/building/release-steps.md#what-to-run-after-what)); the version and `CHANGELOG.md`, which go up with a release. What goes into the pack is the owner's decision: ask before building something new.
- **Hand it in:** how he wants to receive work from others he has not said yet; it is his to say. Until then: a fault or an idea as an [issue](https://github.com/Hortoman/hortomans-idiotic-pack/issues); finished work in a fork of your own, with an issue that links to it and says what changed and what you ran. **Never a push to `main`:** a new version number there is published to everybody within minutes.

Other documents: `DEVELOPMENT_TRIVIA.md`, `CHANGELOG.md`, `SCHIZO_REQUESTS.md`, `CLAUDE.md` (rules for Claude instances).
