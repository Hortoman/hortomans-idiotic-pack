# T45: the boogie bomb

**Goal:** a bomb that makes every mob near it dance. · **Row:** T45 · **Tool:** [tools/dance](../../../tools/dance/README.md)

## Specs

His request of 2026-12-30, tidied:

- S1: add the boogie bomb.
- S2: a base rig for dances. For now: the Fortnite default dance, Gangnam Style and the Carlton, if possible exactly as Vilemaw (the League of Legends spider; he wrote "billemaw") did it when somebody danced near him.
- S3: the rig fits any mob by inverse kinematics, without a dance made for each: only its hands and feet are told. Without arms, every leg but the last pair counts as arms, so an animal dances standing up.
- S4: order: rig and dances until they are good, then the inverse kinematics, then a test on Humbaba, a whip spider and a vanilla humanoid.

## Tasks

- [x] T45.1 Base rig and three dances · `tools/dance/steps.py`, `dances.webp`
- [x] T45.2 Inverse kinematics for any body · `fit.py`; `check.py` says ALL GOOD on 4 bodies x 3 dances (2026-12-30)
- [x] T45.3 Humbaba, whip spider, vanilla zombie · film sent to him 2026-12-30
- [x] T45.3b His second round: a hip of its own, assigned like hands and feet · `fit.py`, `check.py` ALL GOOD, new film sent 2026-12-30
- [x] T45.4 He looked at the films: "works great"; asked for solifuge, new Baryonyx, new Therizinosaurus and a kippah alien, sent 2026-12-30
- [x] T45.5 The bomb · `scripts/boogie.js`, `items/boogie_bomb.json`, `tests/boogie_test.mjs`
- [-] T45.6 One vanilla mob on the official server first: its download is not allowed from here, and a server draws nothing anyway. It goes to his test, T3.107
- [x] T45.7 All other mobs · `guess.py` finds hands, feet and hip alone; `make_dances.py`: 82 mobs, 62 skeletons, 5 MB (about 1 in the download)
- [x] T45.8 Release · 2.85.0, effects and song 2.86.0
- [ ] T45.9 (him) T3.107: does it work in the game

## Decided (2026-12-30)

- **No recipe for now:** too strong (his word).
- **Each mob its own random dance, done twice** (his word; replaces my "everybody the same, five seconds").
- **Music:** three beats of ours in the spirit of "Alvin the chipmunk is getting skinned alive"; he asked for the three in one, then for its end only: `beats.py`, `party`, 132 beats a minute. All dances were set to that pace, so everybody is on the beat whatever he dances.
- **2.86.0:** he asked for the energetic end of `boogie` as the whole song with the harmony extended (`party` in `beats.py`), and for icon, behaviour and effect to be ready to ship. Effects are mine: `boogie_burst`, `boogie_floor`, `boogie_note`.
- My choices: 8 blocks, 40 dancers, the thrower does not dance, hits do not stop it.

## Why there is a clip for each skeleton

He wanted none. The game has no inverse kinematics and scripts cannot turn a bone, so a move must be written for the names and lengths of each body. Nobody draws them: a dance is written once, `make_dances.py` writes the files. A new mob or a new dance: run it again (5 minutes).

## If it fails in the game

- Arms stretched out, or walking inside the dance: `override_previous_animation` does not reach what the mob's own file plays. Then the clip has to subtract it.
- Nothing moves: `playAnimation` wants other options; try it without `controller`.
- **No clip, so they hop:** ours, each with its reason, in [hops.json](../../../tools/dance/hops.json); vanilla: the ones in `APART`, and whoever has a skin drawn lying down (`bind_pose_rotation`).

## Log

- [2026-12-30] Vilemaw's own video does not play from here. A list of League dances names his as the Carlton; the steps come from clips of Alfonso Ribeiro, so "Vilemaw exactly" is not proved.
- [2026-12-30] The pack was not touched: no new version.
- [2026-12-30] His words on the first film: "It works great"; the assigning could improve with inverse kinematics on an assigned hip. Done. The Carlton's hip swing was made about 1.7 times wider (my choice).
- [2026-12-30] His order: every new mob gets its dance. Step 5 of the mob recipe, and `handoff_check.py` fails on a mob without a dance or a reason, or whose dance moves bones it no longer has. Three more dance with one line each: old Baryonyx, fossil Baryonyx, Humbaba phase 4.
