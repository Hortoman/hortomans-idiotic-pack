# Guns overhaul

**Goal:** guns that feel like a boomer shooter with one hero ability each. · **Owner:** him (feel, looks), me (building) · **Row:** T52 · **Design:** [design](design.md) · **Code:** branch `guns-iterating`, no version until he says so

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
- [ ] T52.8 `(him)` His yes to a test version
- [ ] T52.9 Load the pack on the official server; then a version; then he shoots. If the bars on the rifle move, take the old heat bar away (`BACKUP`)
- [ ] T52.10 After his test: strength of kick, shake and sounds, by his words
- [ ] T52.11 Guns seen on others: both hands on the rifle. Icons in the new shapes. The aliens' gun with the new sounds
- [ ] T52.12 With the release: `FEATURES.md`, `images/guns.png`, [guns](../../knowledge/game/guns.md)

## Questions

- [x] 1 What sets off the ability: a button on the screen (he, 2026-12-31); crouching while shooting stays too
- [x] 3 Metals: each its trait. Gold his, iron and copper mine, he may change them
- [x] 4 The look: "I like these colors"
- [ ] 2 This mix, or more of one side? A* this mix · B a sixth, huge gun · C a big ability that fills up with damage. Not answered
- [ ] 5 May the work go to the repository? Asked four times

## Log

- L1 [2026-12-31] Two drawings of the guns: the first had the light on the back and barrels like stars; seen in the first-person picture, mended.
- L2 [2026-12-31] Both Barrels threw the gun out of the picture: 1.9 to 1.35. Rays of added light vanish before a bright sky: now blended.
- L3 [2026-12-31] Second round. A question the wheel asks (is there a gun in the hand) threw when the bag could not be read, and the whole wheel stayed shut: whatever menu.js or hud.js asks must catch its own faults.
- L4 [2026-12-31] Turning a bone 90 degrees about y makes its x and z turns the same turn: they add up. Two tries were lost on the cat's sword; set one of them to 0.
