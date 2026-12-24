# ALIEN TOWNS (2.14.0, step 4; owner 2026-12-23 17:52)

**2.16.0:** towns are fitted to the ground (`blend.js`): each house at its own height, paths that step one block, no platforms. Tamed aliens show it (bone `tamed`, `part_visibility` on `query.is_tamed`): gun = glasses, dome = kippah, cat = blood on the face. Follow: `follow_owner` now priority 3 from 4 blocks away, base speed re-added on taming / waking (why they did not follow is NOT proven).
His words: alien towns on Mars, cliff-face, plain, polar and mountain variants, houses traversable to them, iron trapdoors with pressure plates as doors for one block entities; aliens neutral on Mars, tamed with glasses / kippah / dead bat "respectively" (read as gun / dome / cat), seek beds and houses when neutral, aggro when attacked, sit/wait like dogs and cats. Glasses: 2 sticks + 2 glass, atheist version of the kippah (same boost), wearers are nerd idiots, tamed gun alien aims better and never jams.
Design:
- Towns: `scripts/mars_towns.js` (pure data, deterministic), built with the land. One-block-high doorway per house.
- Doors: a powered iron trapdoor swings UPRIGHT (= shut), so a plain plate would close the door on whoever steps on it. `scripts/aliens.js` works the trapdoors: shut, folds down when an alien or player is near; the plate is the doormat.
- Pets: the game's own `tameable` / `sittable` / `follow_owner`. Neutrality: component group `qol:colonist` (no target but whoever hurts them). Beds: `minecraft:home` + `go_home` at night, the script lays them on the bed (vanilla `behavior.sleep` needs a village, not relied on).

## As built (2.14.0), mock-tested only
- Towns: grid of 24 x 12 cells, about half hold one; kind from latitude and relief (about 50 plain, 58 cliff, 35 polar, 12 mountain). 41 x 41, 6 to 10 houses, aliens in turn gun / dome / cat. Only in land not yet built.
- Jumps: Cheats > Mars > Jump to a plain / cliff / polar / mountain alien town. Glasses: Cheats > Give items.
- UNPROVEN: `home` / `go_home` positions, beds set by /fill, trapdoor script, pathing to a shut door, sit and sleep poses, taming items, the glasses on the head.
- Limits: saucer raiders stay hostile; pets do not follow between dimensions; players do not fit through the doors.
