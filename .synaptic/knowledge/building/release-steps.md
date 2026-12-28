---
description: "Everything a new version of the pack needs, in order"
type: playbook
status: active
updated: "2026-12-27"
tags: [building, release]
---

# Release steps

**When:** every answer that changes the game, once, at the end. Never for notes alone.

1. **Zoo list:** `python3 QoL_BP/make_zoo.py`, after any generator (the zoo shows what it writes; `zoo_test` fails when it is stale).
   **Tests:** run the mock tests of what changed, and count the `FAIL` lines: [testing](testing.md).
2. **Version, the same in six places:** `QoL_BP/manifest.json` header, script module, data module and the dependency on the resource pack; `QoL_RP/manifest.json` header and module. **UUIDs never change.**
3. **`CHANGELOG.md`:** one line at the top, `- **X.Y.Z**: what changed. Untested in game.` It is the only release log.
4. **`FEATURES.md`** with real numbers and a picture if there is one. Version in `README.md`.
5. **The brain:** new or changed script in the [module map](module-map.md); decisions in the area's note; new checks in the area's row of [game tests](../../playgrounds/T3-game-tests/tasks.md); the task row.
6. **Check:** `python3 QoL_BP/handoff_check.py` must say ALL GOOD.
7. **Build** the `.mcaddon` with Python's `zipfile`: `QoL_BP/` and `QoL_RP/` at the top. The Babel structures must be there (`babel_gen.py`).
8. **Copy it to `download/Hortomans_Idiotic_Pack.mcaddon`**, always the same name: the link in the README depends on it. If the chat can send files, send it too.
9. **Commit and push**, then tell him what changed and why, what was not tested, and give the direct download link of the README: he should not have to look around GitHub.

Every script of mine starts with `set -e` and a checked `cd`: the work folder can be wiped halfway, and once that published a broken version (2.21.0).
Releases and the repository description on GitHub cannot be set from here.
