---
description: "The overhaul of the guns (T52): what Minecraft can do beside a real shooter, the design, what is built on the branch, what is only believed"
type: plan
status: active
updated: "2026-12-31"
tags: [game, guns]
---

# Guns overhaul

**His order (2026-12-31):** overhaul the gun system. The items stay as they are meant; how they look and how damage is dealt is redone from the ground up. Compare Minecraft with the standard of shooters. Feel: boomer shooter or hero shooter, a mix. Do not push: investigate, design, revise. (He wrote "biomer"; I read boomer.)

**Released in 2.95.0** (his word, 2026-12-31). Mock-tested only.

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
| Second button | A phone has none: every tap swings | a button of our own on the screen, or crouch while shooting |

From DOOM (2016) I take that going forward pays and nothing makes you stop; from Overwatch that each weapon is known by its sound and that the hit has a sound of its own.

## 3. The design

**Boomer half.** No reload, no sights. Each *kind* of gun has its own pause, so changing guns is faster than waiting (6 ticks in the hand); two guns of one kind share it. A kill within 6 blocks gives back half a nugget and brings the ability a second closer.

**Hero half.** One ability for each gun, a light on its side that says "ready", a chime when it comes back.

| Gun | Ability | What it does | Wait | Nuggets |
|---|---|---|---|---|
| Handgun | **Lance** | one thick ray, three times a round, through four bodies | 5 s | 1 |
| Shotgun | **Both Barrels** | both blasts at the same moment: no more damage than a burst, but it throws them and you. At your feet it is a jump | 4 s | 2, as a burst |
| Rifle | **Vent** | throws the heat out, at any heat: 1 to 12 damage to all in front, 3.5 to 7 blocks, more push the hotter; it shoots again at once, even when too hot | 3 s, and some heat | 0 |
| Postal shotgun | **Both Barrels + Fetch** | the shotgun's, and in the same moment the cat goes with them: claws four times for 3, and slows it | 5 s | 2, as a burst |
| Postal rifle | **Vent + Zoomies** | the rifle's, and with every vent, and only with a vent, no heat and you run: 1 s after a small one, 5 s after a full one | 3 s, as the Vent | 0 |

**Kept from him, not touched:** the 15 guns, recipes, nuggets, damage for each round, one pellet for all shotguns, bursts of two and their rhythm, two blasts up close worth a rifle for as long, copper strongest, colours, one straight beam that hits at once, no jam, heads 1.5, pets let through, help for thumbs, cats used up for good. The hydra's 40 % stays.

**Changed by me:** pellets fall in a fixed figure, one always in the middle; from 8 blocks they weaken, half at 24. Before, changing guns did not shorten the wait (my old rule).

**New look** ([side](guns_new.webp), [first person, a guess of the pose](guns_first.webp), [moments of a shot](frames.webp)): fat, few big shapes, one thing that moves on each: slide, pump, rotor and flap. The grip is where it was, so his pose holds. **Learned by drawing it:** in first person one sees one side and the top, never the back; the first light was on the back.

**Sounds:** 13 of our own, made by a script. Rifle high and short, handgun in the middle, shotgun low and long. I cannot hear them: only measured.

### Fourth round: simpler looks (his order, 2026-12-31, 12:32), he picks

"Simplify designs and base on FAMAS, SPAS and Deagle without being too on the nose, iterate a couple of versions and I'll choose a direction. Keep moving parts simple, only a slider that moves on shot and such." Testing 2.95.0 comes later (his word).

Three versions of each in `design/guns3.py`, drawn by `tools/guns_pick.py`: [pistol](pick-pistol.webp), [shotgun](pick-shotgun.webp), [rifle](pick-rifle.webp). 18 to 34 boxes in place of 38 to 63. One moving part, `slide`: the pistol's top, the shotgun's pump, a block in front of or under the rifle's handle. Rotor, flap and glowing barrel go; the heat is one strip. **A** is nearest to the real one, **B** short and fat, **C** lean with more light. Learned: a slider at the back cannot be seen in first person; it must stand forward. **He picked:** pistol A as fat as B, shotgun C, rifle B with C's barrel; the magazine in front since 2.97.0 (2.96.0 had it behind the grip, against his wish). In the pack since 2.96.0 (`design/guns2.py`), with blades, chainswords and cat fitted. The rifle's slider is the collar at the root of the barrel, because the longer barrel hid the one under the handle. What the older sections say of rotor, flap, bars and glowing barrel is history.

### Second round (his orders, 2026-12-31, 11:55)

- **The colours and the look stay:** "I like these colors."
- **Cats:** their ability comes on top of their gun's. Fetch in the same moment as Both Barrels, Zoomies after the Vent.
- **Metals.** Gold is his: faster reload and cooling. He was out of ideas for iron and bronze (the pack has copper, I took that). Mine:

| Metal | Trait | What it does | Good for |
|---|---|---|---|
| Gold | **Quick** | 15 % less wait between bursts, heat gone twice as fast, ability 30 % sooner | pace |
| Iron | **Hammering** | each hit on the same body makes the next worth a tenth more, up to half; lost after 3 s | one big enemy |
| Copper | **Conducting** | 40 % of a hit jumps to the nearest monster within 4 blocks, 8 if the first is wet | a crowd |

- **Melee.** The attack button strikes with the weapon in the off hand as a bayonet: its damage, Sharpness, Smite, Bane, Fire Aspect, Knockback, and it wears. Nothing there: the butt, 3. Running or hanging from the chain: half as much again. A kill with it pays like any close kill. The attack button is therefore no ability button any more. Auto tool no longer swaps a gun for a sword at a hit.
- **Which weapon (his order, 2027-01-02):** Quick Wheel > **Bayonet**, while a gun is held, asks which weapon of the bag. It stays there, the gun remembers it (`gun_melee.js`). A totem or shield is left alone; then the blade is not drawn.
- **One damage for every metal (his order, 2027-01-02):** "the iron, gold, and copper versions should do the same damage but have different abilities". I took the middle one, that of gold; the traits stay.
- **The blade is seen** on the gun, in its material. The cat holds it across its mouth, blade out to one side (his picture of it: sideways between the teeth), a little down so the crosshair stays free; its blow is a slash. [Picture](bayonets.webp), [the cats](cat-bayonets.webp)
- **Ability button** in Alfaro's style: his plate, black signs with gold. [Picture](buttons.webp) Gold when ready, dark when not. Right edge, a little under the middle. It uses slot 8 while a gun is in the hand; the map button then opens the wheel, which has the map. One tap leaves the trigger: hold again to go on shooting.
- **Chain and guns.** The swing never depended on the hand; now a test holds that. New: when it begins, the strongest gun of the hotbar comes into the hand if there are nuggets (measured at ten blocks: copper rifle first); a gun he already holds stays. Crouching lets go, and that crouch sets off no ability.

- **Chainswords under the barrel** (12:13; he wrote "chainguns"): all five show as themselves, plain, with the eye, cracked, falling apart, cursed: it is the very model and paint of the hand, held by two bands, or across the cat's mouth. 10 damage, the cursed one 15. The one with the eye goes on counting its blows there, so it opens, cracks and breaks under the barrel too. In the left hand it is not drawn a second time; an ordinary sword may be, that is the game's own drawing. [Picture](chainsword-bayonets.webp)
- **The kick** (12:09): being pulled by the chainsword to an enemy ends an arm's length before it with a kick: 4 damage, it flies back, is slow and weak for 1.5 s, and you hop away. What does not move (bosses) throws you back farther instead. Numbers: `KICK` in `chainsword.js`; the leg: `kick.animation.json`, seen by others and in third person.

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
| ~~A script may put a sword into the off hand~~ | `setEquipment`, and packs that do it | **False in his game** (2027-01-02). Since 2.112.0 the weapon stays in the bag and a sign of ours (`qol:fixed_1` to `12`) lies in the off hand |
| An item of ours with `allow_off_hand` can be put there by a script, and a model with no cubes draws nothing | the necklace and the Phoenix Down carry the same component | the blade is not seen; it strikes all the same |
| Shooting goes on while the chain moves the player each tick | nothing | the trigger may be let go; then the swing needs another way to move him |
| The place of the new button is free | **it was not** (his test, 2026-12-31): moved in 2.99.0 | `GUN_PLACES` in `hud_gen.py`, and a setting |
| A held model may draw a second model over itself, only at times (`part_visibility` in its render controller) | the game's files do it for mobs | the sword is missing or always there: then the blade needs its own boxes in the gun |
| The glowing material works with these bones | the chainsword uses it, untested too | the light does not shine in the dark |

The official server could not be loaded from this chat (its address is not allowed here). 2.95.0 went out without it: load it there at the next chance.

## The page for him (2026-12-31)
"The Idiotic Arsenal", an artifact in his account: guns by metal, nail charge, bayonets, thrown poop, bombs, stink, the turd. Source `tools/arsenal_page/` (artifact https://claude.ai/artifact/EyWW2kfeEDUeCfGohnttZz; `mkdir -p /tmp/page; python3 tools/arsenal_page/pics.py; python3 tools/arsenal_page/build.py`). Its numbers are typed in: after a change of `gun_specs.json` or the worm, change them there and in the Sheet "Weapons spreadshit" (updated to 2.102.1).
