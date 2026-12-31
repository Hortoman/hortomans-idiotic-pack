# Guns overhaul

**Goal:** guns that feel like a boomer shooter with one hero ability each. · **Owner:** him (feel, looks), me (building) · **Row:** T52 · **Design:** [design](design.md) · **Code:** on main since 2.95.0

## Tasks

- [x] T52.1 What Minecraft can do beside the standard · design, 2
- [x] T52.2 Design with the feel of both · design, 3
- [x] T52.3 All numbers in one place · `design/gun_specs.json`
- [x] T52.4 Damage at once, in whichever way the game works · `gun_damage.js`, `gun_rules_test`
- [x] T52.5 New models that move, light and heat on the gun · `design/guns2.py`, `tools/guns_view.py`
- [x] T52.6 Rays, burns, marks, 13 sounds · `make_gun_fx.py`
- [x] T52.7 Five abilities, quick change, pay for going close · `lasergun.js`
- [x] T52.13 Second round: cats on top, three traits, bayonet, ability button, guns on the chain · `gun_melee.js`, `lasergun.js`, `hud_buttons.js`, tests
- [x] T52.14 Third round: blade across the cat's mouth, vent at any heat, Zoomies with every vent, the kick after the pull · `chainsword_test`, `gun_rules_test`
- [x] T52.15 The five chainswords as bayonets, each as itself, and they go on degrading · `guns2.CHAIN`, `make_lasers.py`, `gun_rules_test`
- [x] T52.8 His yes: "Audit, conclude and push if all checks out" (2026-12-31, 12:16) · 2.95.0
- [ ] T52.9 Load the pack on the official server (its address was not allowed in this chat, so 2.95.0 went out without it); he shoots. If the strip on the rifle fills, take the old heat bar away (`BACKUP`)
- [x] T52.16 Three simpler versions of each gun · `design/guns3.py`, `tools/guns_pick.py`
- [x] T52.17 He picks (2026-12-31): pistol A as fat as B; shotgun C; rifle B "with a clip closer to the front or a bullpup shape and C's barrel"
- [x] T52.18 His picks in the pack · 2.96.0. The rifle went out as a bullpup, my choice of his two; he wanted the magazine in front and had said it first: 2.97.0
- [x] T52.19 No gun in his hand, button on the action button (his test, 2026-12-31) · 2.99.0: bone `kick` in place of `body`, no memory between frames, one plain material; button inside, three places. `[x]` for the work: only he can say that the guns are there (T3.135)
- [ ] T52.20 When he sees the guns: light that glows in the dark, the gun coming up when drawn, sway when turning. All three were taken out with the fault; bring them back one at a time, one version each
- [ ] T52.10 After his test: strength of kick, shake and sounds, by his words
- [ ] T52.11 Guns seen on others: both hands on the rifle. Icons in the new shapes. The aliens' gun with the new sounds
- [x] T52.12 With the release: `FEATURES.md`, `images/guns.png`, [guns](../../knowledge/game/guns.md)

## Questions

- [x] 1 What sets off the ability: a button on the screen (he, 2026-12-31); crouching while shooting stays too
- [x] 3 Metals: each its trait. Gold his, iron and copper mine, he may change them
- [x] 4 The look: "I like these colors"
- [ ] 2 This mix, or more of one side? A* this mix · B a sixth, huge gun · C a big ability that fills up with damage. Not answered
- [x] 5 May the work go to the repository: yes, 12:16

## Log

- L1 [2026-12-31] Two drawings of the guns: the first had the light on the back and barrels like stars; seen in the first-person picture, mended.
- L2 [2026-12-31] Both Barrels threw the gun out of the picture: 1.9 to 1.35. Rays of added light vanish before a bright sky: now blended.
- L3 [2026-12-31] Second round. A question the wheel asks (is there a gun in the hand) threw when the bag could not be read, and the whole wheel stayed shut: whatever menu.js or hud.js asks must catch its own faults.
- L4 [2026-12-31] Turning a bone 90 degrees about y makes its x and z turns the same turn: they add up. Two tries were lost on the cat's sword; set one of them to 0.
- L5 [2026-12-31] Audit before 2.95.0, three faults mended: crouching to steady a rifle spent the vent on a trifle; the gauge stayed lit half a second after cooling; a wire set to 0 ticks might be refused, now 1.
- L8 [2026-12-31] He asked for a spreadsheet of all weapons, to balance with: "Weapons spreadshit", https://claude.ai/artifact/VyEEdu8p25KEeATyshLAGy, numbers of 2.100.0 (typed from `gun_specs.json`, it does not follow the pack by itself). What it shows, no change made, he decides: best guns in a fight copper shotgun 35 a second and copper rifle 34 (26 with overheating); a full 20 s nail charge is 450, only 22.5 a second for the time held, less than just holding most copper and gold guns; the cursed chainsword as a bayonet while running is on paper the strongest of all, 45 a second.
- L7 [2026-12-31] Five new things at once in the held model (bones, memory, glowing material, second drawing, wires), never seen in the game: when nothing showed, nobody could say which. New ways of drawing go in one at a time, beside something that is known to show.
- L6 [2026-12-31] His words were "a clip closer to the front or a bullpup shape". When he names two, take the first, or ask.
