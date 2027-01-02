---
description: "Everything a new version of the pack needs, in order"
type: playbook
status: active
updated: "2026-12-31"
tags: [building, release]
---

# Release steps

**When:** every answer that changes the game, once, at the end. Never for notes alone.

0. **Did an old mob generator run** (`make_mantis.py`, `make_claws.py`...)? It writes today's body over a new one: `python3 tools/remodel/remodel.py apply` puts back every new body in `tools/remodel/applied.txt`. No such file: nothing to do. Then `python3 tools/trim_sheets.py`: those generators draw on a 1024 or 512 square sheet painted only at the top, and the game unpacks all of it in memory (`sheets_test` fails when one is left). Then `uv run --with pillow --with numpy python tools/light/repack.py`, which lays the paint of the animals closer, and `tools/light/same_paint.py HEAD`, which proves that every face still shows the same. The same two after `tools/looks_to_zoo.py`, which also writes the big sheets again.
1. **Zoo list:** `python3 QoL_BP/make_zoo.py`, after any generator (the zoo shows what it writes; `zoo_test` fails when it is stale). A new animal, or a new body: its row in `tools/roster.json` (place in the museum, page of Spawn Mobs, state), then `python3 tools/roster.py`, which writes [its table](mob-status.md).
   **A new boss:** also on the list of the zoo's court (`EXTRA` in `zoo_arena.js`); the hydra was forgotten there (2.93.1).
   **Its dance:** `tools/dance/make_dances.py` (5 minutes) after a new body or changed bones; `handoff_check.py` names every mob without a dance or a reason.
   **Icons:** every item icon is drawn in `QoL_BP/make_icons.py` and nowhere else; what is held, in `QoL_BP/design/held.py`. Pictures: `python3 tools/held_view.py`.
   **Tests:** run the mock tests of what changed, and count the `FAIL` lines: [testing](testing.md).
2. **`python3 tools/raise_version.py X.Y.Z` does this step and the next** (2026-12-31): write what players read into `tools/NEXT.md` first; work that waits for a release keeps its text there. **A big release** (two or more new things to try; never a preview, a fix or a test) also gets its whole text there, below a line `---`: [how it is told](release-text.md). Commit `tools/ANNOUNCEMENT.md` with the version, or the page shows only the one line. By hand it would be: the same version in seven places: `PACK_VERSION` in `QoL_BP/scripts/pack_diag.js`; `QoL_BP/manifest.json` header, script module, data module and the dependency on the resource pack; `QoL_RP/manifest.json` header and module. **UUIDs never change.**
3. **`CHANGELOG.md`:** one line at the top, `- **X.Y.Z**: what changed. Untested in game.` It is the only release log.
4. **`FEATURES.md`** (his order, 2026-12-31: a boss stands under the place it lives in, `####`, its moves gathered in one table by kind, no row for each variant; a place shows its banner, linked straight from `QoL_RP/textures/ui`) with real numbers and **a picture of its own** (a line in `tools/feature_pictures.py`, then `python3 tools/feature_pictures.py <name>`; places have their `tools/*_view.py`; the check fails without one, and for a picture nobody shows). A changed look: draw its picture again. **Inside the section of its type**: 1 mobs (mounts, pets, wild, monsters), 2 items and crafting, 3 dimensions and places, 4 events, 5 religion, 6 menu, HUD and quality of life. Change the thing's own entry; no new top-level sections and no "what's new" on top (the check fails on one). Version in `README.md` and in the first line under the title.
5. **The brain:** new or changed script in the [module map](module-map.md); decisions in the area's note; new checks in the area's row of [game tests](../../playgrounds/T3-game-tests/tasks.md) (not those of a contributor's work: [whose task](../../tasks/INDEX.md#whose-task-it-is)); the task row.
6. **Check:** `python3 QoL_BP/handoff_check.py` must say ALL GOOD.
7. **The official server,** whenever an entity, item, block, recipe, spawn rule or structure changed. The game drops a faulty file without a word and no mock sees it: six creatures never loaded until 2.74.
   - **A file to test, before the push:** `git add` the new files (the tool packs only what git knows, but as it lies on the disk), then `uv run --python 3.12 --with numpy --with pillow --with pyoxipng==9.1.1 python tools/release.py`. It writes `dist/Hortomans_Idiotic_Pack.mcaddon` and publishes nothing: git ignores `dist/`, and only step 8 publishes. It needs the changelog line of step 3 and the structures: `cd QoL_BP && uv run --with numpy --with pillow python babel_gen.py`, some seconds, 325 MB, also ignored by git. Without them step 6 names three missing pieces. **Run it again for every version:** old structures lie there unseen, and a file made here for 2.111.0 lacked the 59 pieces of the factory. The published one had them.
   - Where there is Docker, `bash tools/check/server.sh dist/Hortomans_Idiotic_Pack.mcaddon` ([what it says](../../../tools/check/README.md#the-server-check)) does the next three lines.
   - By hand: the server as in "The official server runs here", [Bedrock traps](bedrock-traps.md); there too how the world is told to use the pack. A player made of script, if the change needs one: [testing](testing.md).
   - Summon every file of `QoL_BP/entities` marked `is_summonable` and count: as many alive as asked.
   - Read its log to the last line. One line is news.
   - It cannot run here today: write "not loaded on the official server" in the changelog line and tell him. It never replaces his test: it draws nothing.
8. **Commit and push to main.** GitHub sees the new version number, makes the Babel structures, runs the mock tests, builds the `.mcaddon` and publishes it as a Release with the changelog line as its text, or the whole text of a big one (`.github/workflows/release.yml`, `tools/release.py`). The download leaves out what the game never opens (`WORKSHOP` in `tools/release.py`: generators, designs, tests, notes). The file it publishes is always its own: the one of step 7 stays in `dist/`. Do not copy any to `download/`: 35 copies there had put 320 MB in the history.
9. **Some eight minutes later** (2.111.0: eight; the packing is most of what grew), **look** at `https://github.com/Hortoman/hortomans-idiotic-pack/releases/latest`: the new version must be there. It is not: something failed, and the page of the Action says what. Until it is mended, build with the command of step 7 and put the file in `download/`.
10. **Then tell him** what changed and why, what was not tested, and give the direct download link of the README: he should not have to look around GitHub.

## What to run after what

Each writes files the next one reads, so the order counts. **Look at `git diff --stat` after every one:** a file you did not mean goes back with `git restore <file>` before the next.

| You changed | Run, from the root, in this order | Shouts when forgotten |
|---|---|---|
| An entity or a spawn rule through a generator | that generator, `QoL_BP/make_growth.py`, `QoL_BP/make_arena.py`, `QoL_BP/make_zoo.py` | `growth_test`, `arena_test`, `zoo_test` |
| `make_spawns.py` | it, `QoL_BP/make_growth.py` (it holds the weights of its animals) | `spawns_test`, `growth_test` |
| A body, by an old generator | step 0 above, all of it, then the row above | `sheets_test`, `roster_test` |
| A body, by the new way (`remodel`, a drawing of its own) | `tools/light/repack.py`, `tools/light/same_paint.py HEAD`, `tools/dance/make_dances.py`, a picture for the book and one for `FEATURES.md` | `handoff_check.py`, `lean_test` |
| `tools/roster.json` | `tools/roster.py`, `QoL_BP/make_zoo.py` | `roster_test`, `zoo_test` |
| A figure of the museum | `QoL_BP/make_stills.py`, `QoL_BP/make_zoo.py` | `zoo_test` |
| A model, a sheet or a resting clip | last of all `QoL_BP/make_pantheon.py` (`make_zoo.py` runs it where there are numpy, pillow and scipy, else it says so): its figure is measured from them | `pantheon_test`, `handoff_check.py` |
| An icon | `QoL_BP/make_icons.py` | the eye |
| The game screen | `QoL_BP/hud_gen.py` | `hud_buttons_test` |
| The wheel | `QoL_BP/make_wheel.py` | `hud_buttons_test` |
| A picture of Zoo Map | `QoL_BP/make_zoo_icons.py` | `zoo_doors_test`, the eye |
| A recipe | its first file, then `make_recipes.py` for the two other formats: it is locked, see below | the official server |
| Trails of Mars (before the tower and the factory) | `make_trails.py`, from inside `QoL_BP` | `trails_test` |
| The tower | `babel_gen.py`, from inside `QoL_BP` | `babel_test` |

**"Last" means last of those that write animals:** `make_growth.py` comes after every generator of an entity, `make_arena.py` after it, and `make_zoo.py`, which only reads, at the very end.

**Tried on a copy, 2026-12-31** (spawns, growth, arena, zoo, roster, one after the other): nothing changes, except that `make_arena.py` puts its fighting groups into `entities/hydra.json`, which has none today. That entity is the hydra's egg. `arena_test` passes with them and without them, so which of the two is right is **open**: look at the diff, and ask before it goes into a version.

**Locked:** 21 old generators stop with "out of date". `AGAIN=1` opens them ([`guard.py`](../../../QoL_BP/guard.py)); then the diff is not optional.

Every script of mine starts with `set -e` and a checked `cd`: the work folder can be wiped halfway, and once that published a broken version (2.21.0).
The repository description on GitHub cannot be set from here.

## Commits and version numbers

One line, what changed and where: `kind(mob or area): what`. The kind says which number goes up; several commits may share one version, and the highest wins.

| Kind | For | Version |
|---|---|---|
| `feat` | something new to play with | 2.**53**.0 |
| `model` | a new or better look, a move, a colour | 2.**53**.0 |
| `fix` | something broken now works | 2.52.**1** |
| `balance` | health, damage, spawns, recipes | 2.52.**1** |
| `docs`, `brain`, `tools`, `test` | nothing the player notices | none |

The commit that raises the number keeps its old form, `2.53.0: what changed`. The first number moves only when he says so.
