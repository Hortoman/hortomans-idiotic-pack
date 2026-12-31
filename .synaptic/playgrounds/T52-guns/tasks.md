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
- [ ] T52.8 `(him)` The questions below, and his yes to a test version
- [ ] T52.9 Load the pack on the official server; then a version; then he shoots. If the bars on the rifle move, take the old heat bar away (`BACKUP`)
- [ ] T52.10 After his test: strength of kick, shake and sounds, by his words
- [ ] T52.11 Guns seen on others: both hands on the rifle. Icons in the new shapes. The aliens' gun with the new sounds
- [ ] T52.12 With the release: `FEATURES.md`, `images/guns.png`, [guns](../../knowledge/game/guns.md)

## Questions, with my choice built in

1. **What sets off the ability?** A* crouch while you shoot · B only on the attack button, never by crouching (no ability on a phone) · C a button on the screen, like the compass
2. **How much of each feel?** A* this mix · B more boomer: a sixth, huge gun, slower and louder · C more hero: a big ability that fills up with damage dealt
3. **Do metals differ in more than strength?** A* no, colour and damage as now · B each its own trait (iron pushes, gold burns, copper jumps to a second mob)
4. **The new look?** A* fat and simple as drawn · B new inside, old outline · C one of them again, he says which

## Log

- L1 [2026-12-31] Two drawings of the guns: the first had the light on the back and barrels like stars; seen in the first-person picture, mended.
- L2 [2026-12-31] Both Barrels threw the gun out of the picture: 1.9 to 1.35. Rays of added light vanish before a bright sky: now blended.
