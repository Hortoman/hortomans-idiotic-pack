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
- [ ] T45.4 (him) He looks at the film and says what to change
- [ ] T45.5 The bomb: item, throw, reach, seconds, sound. Questions Q1 to Q3
- [ ] T45.6 One vanilla mob dances in the game on the official server, before making the rest: see "To prove"
- [ ] T45.7 One line in `bodies.py` for every other mob, ours and vanilla. Bodies with the same skeleton share one clip: humanoids first
- [ ] T45.8 Release

## To prove before T45.7

- My plan: a script calls `entity.playAnimation` with the clip of that mob, so no vanilla file is replaced. The clips carry `override_previous_animation` so that walking does not add itself to the dance. **Neither tried in the game.**
- Players could dance too, by the same call. Not tried.
- Vanilla bodies turned at rest (cow, pig, spider) are not covered: whether the game adds or multiplies a rest turn and a moving one is not proved, and `fit.py` stops on them on purpose.

## Questions for him

- Q1: how long: A* 5 seconds, as in Fortnite · B one whole dance (6 to 7) · C 10 seconds
- Q2: which dance: A* one at random for everybody, together · B each mob its own
- Q3: music: he attaches the three songs, or A* a beat of ours until then

## Log

- [2026-12-30] Vilemaw's own video does not play from here. A list of League dances names his as the Carlton; the steps come from clips of Alfonso Ribeiro, so "Vilemaw exactly" is not proved.
- [2026-12-30] The pack was not touched: no new version.
- [2026-12-30] His words on the first film: "It works great"; the assigning could improve with inverse kinematics on an assigned hip. Done. The Carlton's hip swing was made about 1.7 times wider (my choice).
