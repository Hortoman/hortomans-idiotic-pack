---
description: "The overhaul of the guns (T52): what Minecraft can do beside a real shooter, the design, what is built on the branch, what is only believed"
type: plan
status: active
updated: "2026-12-31"
tags: [game, guns]
---

# Guns overhaul

**His order (2026-12-31):** overhaul the gun system. The items stay as they are meant; how they look and how damage is dealt is redone from the ground up. Compare Minecraft with the standard of shooters. Feel: boomer shooter or hero shooter, a mix. Do not push: investigate, design, revise. (He wrote "biomer"; I read boomer.)

**Where the code is:** branch `guns-iterating`, not on main, so no other chat ships it by mistake. Mock-tested only: all 83 test files pass.

## 1. What was wrong

- **Kills came late.** A hurt mob is protected for half a second; since 2.87.0 rounds that landed in that time were saved up and dealt at its end. Played through with the released code: a zombie that has taken enough after 0.70 s fell at 1.00 s (handgun, rifle); an enderman under both blasts at 0.50 s in place of 0.10.
- **The gun in the hand guessed.** It kicked in the rhythm of the button: an empty gun kicked too, and heat was a line of text.
- **Each pellet was an entity** set into the world and removed: 20 for a copper burst.
- **The pellets fell by dice,** so the same good shot was worth different damage.
- All sounds were borrowed: a blaze, a firework, an orb for the hit.

## 2. Minecraft beside a real shooter

| Standard of shooters | In Bedrock | What I do |
|---|---|---|
| Shot answers in the same frame | A script runs 20 times a second; the press travels to it | the hand kicks by a wire that costs a tick or two; a press up to 5 ticks early is remembered |
| Every hit counts at once | Half a second of protection | ask for the sum of the burst, so the game deals the difference |
| The camera kicks and comes back | A script cannot turn the player's view without taking the camera away | the gun kicks hard, the screen shakes a little. No recoil that must be fought |
| Aiming down sights | Possible (field of view), but slow with thumbs | none: boomer shooters have none either. P3, the scoped gun, stays an idea |
| Hit marker, head, kill | No crosshair of our own | a small cross only he sees, put just before the target and as big as the distance |
| Ammunition and heat on screen | Room on the HUD is full | on the gun itself: bars and a light, on the side he sees |
| Traces, burns, sparks | Particles with numbers of ours | one long particle for the ray, a burn for 6 s where it hits |
| Enemies freeze a moment when hit | No | knock-back, sparks, sound |
| Second button | A phone has none: every tap swings | crouch while shooting; attack button too on keyboard and pad |

From DOOM (2016) I take that going forward pays and nothing makes you stop; from Overwatch that each weapon is known by its sound and that the hit has a sound of its own.

## 3. The design

**Boomer half.** No reload, no sights. Each *kind* of gun has its own pause, so changing guns is faster than waiting (6 ticks in the hand); two guns of one kind share it. A kill within 6 blocks gives back half a nugget and brings the ability a second closer.

**Hero half.** One ability for each gun, a light on its side that says "ready", a chime when it comes back.

| Gun | Ability | What it does | Wait | Nuggets |
|---|---|---|---|---|
| Handgun | **Lance** | one thick ray, three times a round, through four bodies | 5 s | 1 |
| Shotgun | **Both Barrels** | both blasts at the same moment: no more damage than a burst, but it throws them and you. At your feet it is a jump | 4 s | 2, as a burst |
| Rifle | **Vent** | throws the heat out: up to 12 to all in front within 7 blocks, and it shoots again at once, even when too hot | 3 s, and a third of the heat | 0 |
| Postal shotgun | **Fetch** | the cat lands on it, claws four times for 3, and slows it | 6 s | 1 |
| Postal rifle | **Zoomies** | 5 s without heat, and you run | 20 s | 1 |

**Kept from him, not touched:** the 15 guns, recipes, nuggets, damage for each round, one pellet for all shotguns, bursts of two and their rhythm, two blasts up close worth a rifle for as long, copper strongest, colours, one straight beam that hits at once, no jam, heads 1.5, pets let through, help for thumbs, cats used up for good. The hydra's 40 % stays.

**Changed by me:** pellets fall in a fixed figure, one always in the middle; from 8 blocks they weaken, half at 24. Before, changing guns did not shorten the wait (my old rule).

**New look** ([side](guns_new.webp), [first person, a guess of the pose](guns_first.webp), [moments of a shot](frames.webp)): fat, few big shapes, one thing that moves on each: slide, pump, rotor and flap. The grip is where it was, so his pose holds. **Learned by drawing it:** in first person one sees one side and the top, never the back; the first light was on the back.

**Sounds:** 13 of our own, made by a script. Rifle high and short, handgun in the middle, shotgun low and long. I cannot hear them: only measured.

## 4. How it is made

- `design/gun_specs.json`: every number once. `make_lasers.py` writes script, models and texts from it.
- `gun_damage.js`: a blow bigger than the one being shrugged off deals the difference. It is measured on the first mobs: if the game does it otherwise, it changes to one of two other ways by itself. All three give the full damage in the test, also through armour.
- `gun_feel.js`: a script cannot speak to a held model, but can start a named cooldown, and the model can read how much is left. Cooldowns that belong to no item are the wires: shot, ability, heat (its length is the heat, and runs down as the barrel cools).
- `tests/gun_rules_test.mjs` works out the model's formulas frame by frame.

## 5. Believed, not proved

| Belief | From | If false |
|---|---|---|
| A held model reads a cooldown that belongs to no item | Microsoft's list of queries says "for specified cooldown type" | kick falls back to the old rhythm; bars and light stay wrong, so the old heat bar still shows (`BACKUP`) |
| A bigger blow deals the difference in Bedrock too | written about the game in general, not Bedrock by name | found out by itself, then as before |
| The long particle lies along the shot | Bedrock's particle page, `direction_x` | if refused, the old beam. If it lies wrong or is half as long, his eyes must say so |
| The glowing material works with these bones | the chainsword uses it, untested too | the light does not shine in the dark |

The official server could not be loaded from this chat (its address is not allowed here). Before a release: load the pack on it.
