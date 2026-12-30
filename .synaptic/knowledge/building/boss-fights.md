---
description: "How to program a boss: attack windows, random but fair moves, weight, phases, hit boxes. Learned from FromSoftware's bosses and large animals"
type: playbook
status: draft
updated: "2026-12-30"
tags: [building, bosses, animation, code]
---

# Boss fights, the manual

Ordered by the owner for Humbaba (2026-12-30): principles, no copies. **Marked [S]: found in a source below. Marked [M]: my choice, to be tuned by play.** First user: `QoL_BP/scripts/humbaba.js`; what any boss can use is `boss_brain.js` and `boss_kit.js`.

## 1. One blow has five parts

| Part | What the player gets | Length |
|---|---|---|
| **Pose** | *which* blow: one silhouette per move, no two alike at full size | 9 to 20 ticks [M] |
| **Hold** | *when*: the body stops, everything still but the head | 3 to 10; a late version 12 more [M] |
| **Signal and hit** | the dodge. Together never under 340 ms: seeing takes about 100 ms, thinking 70, acting 70 [S1] | 7 ticks at least |
| **End pose** | bait. Two or three frames that bite, then the weight hangs there | 5 or more (240 ms) [S1] |
| **Return** | **the player's turn.** The longest part [S1]. The heavier the blow, the longer | 15 to 50 |

- The part that bites is tiny: 2 to 4 frames of 30 [S1]. Here: only while the limb is fast.
- **He turns with you in the pose, stops turning before the signal.** That one number decides whether rolling works. Here 5 ticks before the bite [M].
- A phone adds delay: nothing quicker than half a second from first sign to first hit [M].

## 2. Random, but fair

How these games choose [S2, S3]: at each decision a table is filled with **weights** (shares, not per cent) by distance, side, health and phase; one move is drawn; a move used shortly before does not vanish, its weight falls to almost nothing.

1. **Bands of distance** first (near, middle, far), then side (in front, behind), then what he remembers.
2. **Cooldown by weight.** Drawn again it is rare, not impossible.
3. **Strings, not single blows.** At marked pictures (`links`) he may go on, stop, or change to another move. Each link asks the distance again: step back and the rest of the string does not come [S2].
4. **Moves that begin alike and end apart** (early or late, one more blow or none): that is what makes a player look instead of count.
5. **What he answers, he answers late and not always.** To shots from afar or somebody at his back: only after it has lasted a second or more, and by a better chance, not by certainty [owner].

## 3. Time to breathe

- **Between moves he decides, and it shows:** he circles, sways, looks. Slow and careful in the first phase, hardly any in the last. The Blood-starved Beast mostly walks sideways while above 70 % health, runs at you below, and chases without rest under 30 % [S4].
- **A budget of breath** [M]: every move costs; when it is spent he must stop and pant. No player should wait more than some 12 seconds for a real opening.
- **A miss costs him more than a hit.** Heavy moves that hit nothing leave him bent.
- **Stillness is a warning too:** that beast stops its swaying and stands even before its grab [S5].

## 4. Hit boxes that are true

- **His blows:** the limb itself, as capsules between joints, swept from tick to tick, against the player's body. What does not touch does not hurt.
- **Your blows:** the game knows one upright box. So the script hears every swing, follows the player's gaze, and asks which limb it meets at that very picture.
- **A part can break** (arm, leg, head): enough damage there and he staggers. In Bloodborne that opens the beast to more [S6].

## 5. Phases

- Each phase changes **how it feels**, not only the numbers: another walk, another rhythm, another reach.
- The change itself is a gift: long, safe, spectacular. Nobody is hurt during it.
- Health cannot run out by itself: a sensor stops the killing blow and raises a flag; the script then plays the change.

## 6. Weight, or why a giant looks like a puppet

- **What carries him decides.** The point where weight presses must lie over the feet that stand. Measured on Humbaba: up to 31 units (3 m) outside before, 0 to 3 after (`tools/humbaba/living/balance.py`).
- Big animals hardly bob: an elephant's middle moves some 3 cm up and down, slow or fast [S7]. A giant that bounces looks small.
- **He shifts before he lifts.** The correction is spread in time to both sides, so it begins early by itself.
- Coming down: hips give, chest follows a tick later, head last, and it swings out.
- Rest is never even: one hip carries, then he heaves himself over to the other.
- Speed of the ground under the feet = speed of the mob. The script knows both.

## 7. How short blows grow into long strings

Read about, not guessed; then built for Humbaba (mock-tested, never in the game).

- The Souls way is simple: he does not pick a string, he picks a **first blow**, then zero to a few **links**, then an **ender**. The chained version of a blow winds up shorter than the same blow from standing.
- **The same opener has different ends.** So you cannot count to three and then hit. That is most of what makes a hunter's beast feel clever.
- **Where you stand decides the end:** still close, another link or the slam; you stepped back, the long reach; you slipped to his side, he lets go and steps away.
- One end is sometimes **late**. Never more than one late blow in a string.
- What makes it a string and not a row of blows is the **stance**: a blow ends with the arm crossed over, and that is where the next begins. No return to standing in between. Humbaba has two: `a` (right arm has crossed) and `b` (the other way round).
- Each link carries him about one block forward, a foot under every blow.
- Lengths: the slow body mostly 1 or 2 links, the wild and the last one 2 to 5. After each string he is open.

## 8. Going is half of the weight

- **He goes where his body points.** He turns first, and gathers speed as he comes about. Never sideways on legs that walk forward.
- **The legs go exactly as fast as he does,** each tick. Turning on the spot is stepping. Going backwards is a gait of its own (the walk, seen from its end). At the edge of his ground he goes along it.
- He begins to run out of the walk, once he has the speed, and keeps a gait at least half a second.
- Two gaits a body: near and far. Now and then he circles you in the far one, low. That says "he is choosing" better than any thought in the code.
- The speed he had goes into the blow.

## What the first fight built by these rules taught (Humbaba, 2026-12-30, mock-tested)

- **Measure the reach of every move, do not guess it.** Stand made-up players at 1 to 13 blocks and count who is hit; the distances in the table of moves come from that. Several of my guesses were wrong, and two blows meant for his back touched nobody there.
- **A limb that falls is dangerous until it lies on the floor.** The window of the blow closed while the hand was still over the player's head.
- **The fairness test:** standing still must be hit; starting to run 11 ticks before must have several ways out. Below 2 of 12 it is unfair, 12 of 12 it is decoration.
- **Aim ahead, then lock.** Without a lead whoever runs in a circle is never hit; without a lock nobody can get away.
- **One lonely move at a distance becomes the whole fight.** Every distance needs two moves or a way to leave it. Never the same move more than three times.
- **Play the script and draw it** (`replay.py`). Dead time, repetition and wrong distances are seen at once.
- How to make the next one, with the shared kit and lab: [boss pipeline](boss-pipeline.md).

## Sources

- S1 [Anatomy of an Enemy Attack in Dark Souls 3](https://www.gamedeveloper.com/game-platforms/anatomy-of-an-enemy-attack-in-dark-souls-3), measured in milliseconds.
- S2 [How the 26 bosses of Dark Souls 3 choose](https://github.com/xiangchi7/ds3-boss-ai), only its explanations were used. S3 the function list of [Souls AI](https://eladidu.github.io/readable-ds-lua/d1/d81/class_ai_func.html).
- S4 [Blood-starved Beast](https://www.bloodborne-wiki.com/2015/03/blood-starved-beast.html) · S5 [a breakdown of it](https://parryeverything.com/2022/02/18/boss-breakdown-bloodbornes-blood-starved-beast/) · S6 [Cleric Beast](https://bloodborne.wiki.fextralife.com/Cleric+Beast)
- S7 [How elephants move their weight](https://pmc.ncbi.nlm.nih.gov/articles/PMC2705974)
- Nobody has looked at Bloodborne's own files: what is said of its beasts comes from players' guides.
- [The low-tech AI of Elden Ring](https://bittide.aicompass.dev): first blow, repeat, finisher, and the faster chained version
- [Bloodborne, the attacks of the dungeon bosses from the files](http://www.bloodborne-wiki.com/2020/01/data-mined-dungeon-boss-attacks.html): one opener, several ends
- Vereecke and others 2006, how gibbons go: on three limbs one hand stays planted while both legs swing past it
