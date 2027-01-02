---
description: "The combat system: how a boss reads, chooses, strikes and gives way, after FromSoftware's bosses, with the switch for each rule in our kit"
type: playbook
status: active
updated: "2026-12-31"
tags: [building, bosses, animation, code]
---

# The combat system

Principles of FromSoftware's bosses, no copies (his order, 2026-12-30), and **where each one lives in our kit**. **[S]** found in a source below, **[M]** my choice, to be tuned by play. How to build a boss with it: [pipeline](boss-pipeline.md); an ordinary enemy, and several at once: [enemy behaviour](enemy-behaviour.md); a shot he sees coming: [shooting and flying](piece-shoot-fly.md). Mock-tested on Humbaba; released in 2.90.0, his word on how it plays is still to come.

**In one breath:** he shows which blow, holds, strikes with the limb itself, hangs there, and is yours. Which blow is drawn by lot, but the lot knows where you stand. Every habit of yours has an answer that comes late and not always.

## 1. One blow has five parts

| Part | What the player gets | Length |
|---|---|---|
| **Pose** | *which* blow: one silhouette per move, no two alike at full size | 9 to 20 ticks [M] |
| **Hold** | *when*: everything still but the head | 3 to 10; the late twin 12 more [M] |
| **Signal and hit** | the dodge. Together never under 340 ms: seeing 100, thinking 70, acting 70 [S1] | 7 ticks at least |
| **End pose** | bait: two or three frames that bite, then the weight hangs there | 5 or more [S1] |
| **Return** | **the player's turn,** the longest part [S1]; the heavier the blow, the longer | 15 to 50 |

- He turns with you in the pose and **stops before the signal**. That one number decides whether rolling works: `lock`, 5 ticks.
- He aims at where you **will** be (`lead`), then locks. Without a lead whoever runs in circles is never hit; without a lock nobody gets away.
- A phone adds delay: nothing quicker than half a second from first sign to hit [M].

## 2. Random, but fair

A table of **weights** at each decision, by distance, side, health and body; one is drawn; what he has just done is rare, not forbidden [S2, S3].

| Rule | In the kit |
|---|---|
| distance first, then side, then memory | `at`, `behind`, `all`, `any`; `cd`; never the same more than three times |
| measure the distances, never guess them | `REACH=1` |
| strings, asked again at every link: step back and the rest does not come [S2] | `to`, `from`, `link`, `ender`, `stop`; `strings`, `on`, `lets` |
| begins alike, ends apart: early or late | a late twin; at most one late blow in a string |
| what he answers, he answers late and not always [his rule] | below |

**Your habits and his answers.** Each counts up slowly and only then changes the lot:

| You | after | he |
|---|---|---|
| shoot from far | three shots, or 3 s far away | leaps after you, aims further ahead with each shot (`far`, `shots`, `learns`) |
| cling to his back | 1.1 s | kick, backhand (`behind`); after 2.3 s he breaks out in a run and comes about (`glued`) |
| lean on his belly | 2 s | the few blows that reach there (`close`): grab, frenzy, a stamp from above, the whirl |
| run round him | always | leads you, and turns against you |
| fly or stand on a pillar | at once | only what reaches far |

**None may be empty.** The report card plays the first three and says how long one was safe. Safe because you play well is right; safe because of a **place** is a hole.

## 3. Time to breathe

- Between moves he decides, **and it shows:** he circles, sways, looks. Slow in the first body, hardly any in the last (`think`, `stand`, `prowl`) [S4].
- **A budget of breath** [M]: every move costs (`cost`, `breath`); spent, he stops and pants, drawn so that it is read from far. No one waits more than some 14 s for an opening.
- A miss costs him more than a hit. Heavy moves that hit nothing leave him bent.
- **Stillness is a warning too:** he stops swaying before the grab [S5].

## 4. Hit boxes that are true

- **His blows:** the limb as capsules between joints, swept from tick to tick, against your body. What does not touch does not hurt. A limb that falls is dangerous until it lies on the floor.
- **Yours:** the game knows one upright box, so the script follows your gaze at every swing and asks which limb it meets.
- **A part can break** (arm, leg, head): he staggers, and what that limb does is weaker until the next body [S6].

## 5. How short blows grow into long strings

- He does not pick a string. He picks a **first blow**, then zero to a few links, then an ender; the chained version winds up shorter [S].
- **The same opener has different ends,** so nobody can count to three. Where you stand decides: close, another link or the slam; stepped back, the long reach; at his side, he lets go.
- What makes it a string is the **stance**: a blow ends with the arm crossed over, and there the next begins. Two stances, `a` and `b`. Each link carries him about a block.
- Slow body one or two links, wild and last two to five.
- **A string needs an end that nothing can skip** (2026-12-31, his word: he "wails for dozens of hits sometimes"). Cancels, links, springs back and answers to drinking each looked fine alone; together they made strings of 18 moves. Now a number of BLOWS is drawn first (1 to 3 fresh, up to 6 nearly dead: the counts of the [Abhorrent Beast](https://bloodborne.wiki.fextralife.com/Abhorrent+Beast) and the Blood-starved Beast) and every way on asks `spent` before it goes on. After it he stands 0.6 s + 0.3 s a blow **[M]**. Fewer blows then have to hurt more.
- **A bolt is only on time if picture, body and sound change in its own tick.** Put the wind-up into the old body, the roar into the first tick of the new one; and aim the bolt at where he IS (`trunkOf`), not where he stood: a cripple lies beside it.
- One blow may **open** for another: the dung slows, the hand comes. The second must still leave a way out.

## 5b. One hit costs, a chain kills (his order, 2026-12-31)

**His rule:** measured on a player with full health in the best netherite: no simple move kills, not even a grab. Falling for a whole string does: dung, thrown sword, teeth. Held by `boss_chain_test.mjs` (`PRINT=1` lists every move).

- **`sets`**: per body, what a landed move opens (`to`), how long the victim is `slow`, and how often he takes the chance (`p`). The follow-up is owed (`f.owed`) and begins by itself three ticks after the last strike.
- **`combo`**: each MOVE that hits the same player within the window is one link; each link hurts `step` more. Blows of one flurry are one link. What is done to someone in his hand keeps the count.
- **Openers must be cheap.** The dung does 1 of 20. Its worth is what it opens.
- **A follow-up that misses makes the whole rule empty.** Three things made it land: aim with the limb and not the chest (`lane`: claws land a block to the side), an opener throws you back only a third as far, and the slowness lasts until the second blow lands. Still a coin's toss in whole fights, 30 to 70 %.
- **One dodge ends it.** Never let a follow-up come that nobody could dodge from a standing start.
- What FromSoftware does, from players' guides (they give no damage per hit): [Malenia](https://www.gameskinny.com/tips/elden-ring-boss-guide-how-to-beat-malenia-blade-of-miquella/) ends strings with a grab, and a weak kick opens her longest ones; the [Orphan of Kos](https://bloodborne.wiki.fextralife.com/Orphan+of+Kos) throws, and if it knocks you down he leaps; the Blood-starved Beast's grab leaves a poison that weighs more than the bite.

## 6. Weight

- **What carries him decides:** the point where weight presses lies over the feet that stand. He shifts before he lifts. Coming down, hips give, chest a tick later, head last. Big animals hardly bob [S7].
- **He goes where his body points;** the legs go exactly as fast as he does; the speed he had goes into the blow (`heft`, `pace`).
- A near gait and a far one, each kept at least half a second. Now and then he circles you low in the far one: that says "he is choosing" better than any code. The rest: [motion](mob-motion.md).

## 7. Bodies, changes, the end

- Each body changes **how it feels**: another walk, rhythm, reach, song. Not only the numbers.
- The change is a gift: safe, spectacular, tied to one bolt. Health cannot run out by itself: a sensor stops the killing blow and raises a flag.
- **The end is told, not only won:** he is stripped, he pleads, he goes. Quick, and with a feeling. Rules: [pipeline](boss-pipeline.md#changes-and-the-end).

## 7b. What every boss has in his kit since 2.103.0

Switches of `boss_kit.js`, for each new boss too. All mock-tested (`boss_engine_test.mjs`, `boss_suit.mjs`); numbers are guesses from the [arena](arena.md).

| Switch | What it does | Humbaba · hydra · Nyarlathotep |
|---|---|---|
| `heft` | never past armour (his rule): harder blows at a suited player | 0.48 · 0.4 · 0.35 |
| `earn` | a great blow dodged at close range: he pants, `ticks` longer, and is `soft`. While a blow is on its way he is `brace`d | 34, 1, 0.6 · 38, 1.45, 0.6 · 40, 1.5, 0.5 |
| `counter` | who is hit in his own swing is hit harder | 1.35 · 1.35 · 1.4 |
| `learn` | habits (`boss_habit.js`): leans to the side you always take, late blows for who jumps at once, goes after who backs off, quick ones for the greedy. After three blows, every second time, forgotten when you change | on, all |
| `heals` | he answers drinking and eating | old · on · on |
| `crowd` | tougher for each further player | 0.6 · 0.8 · 0.75 |
| `sets`, `combo` | chains, see 5b | window 50 to 54 ticks, +20 % a link, cap 1.7 |
| fair turns | whom he has not looked at for a while is due | all |

Humbaba's health is the game's own, so brace and crowd are worn as Resistance (steps of a fifth), and `soft` cannot be given to him.

## 8. Is it fair? Three questions, each with a command

1. Who stands still is hit; who starts to run 11 ticks before has at least 2 of 12 ways out; 12 of 12 is decoration. `L.fairness()`
2. How often struck, how long safe, how much open, what never comes, for each body and habit. `boss_card.mjs`
3. Does it make **sense** to look at? `boss_look.mjs`, `replay.py`

**What no mock can say:** whether it is fun, whether the tells are read on a small screen, whether the damage is right. That is his, and it goes on top of this page.

## Sources

- S1 [Anatomy of an Enemy Attack in Dark Souls 3](https://www.gamedeveloper.com/game-platforms/anatomy-of-an-enemy-attack-in-dark-souls-3), measured in milliseconds.
- S2 [How the 26 bosses of Dark Souls 3 choose](https://github.com/xiangchi7/ds3-boss-ai), only its explanations were used. S3 the function list of [Souls AI](https://eladidu.github.io/readable-ds-lua/d1/d81/class_ai_func.html).
- S4 [Blood-starved Beast](https://www.bloodborne-wiki.com/2015/03/blood-starved-beast.html) · S5 [a breakdown of it](https://parryeverything.com/2022/02/18/boss-breakdown-bloodbornes-blood-starved-beast/) · S6 [Cleric Beast](https://bloodborne.wiki.fextralife.com/Cleric+Beast)
- S7 [How elephants move their weight](https://pmc.ncbi.nlm.nih.gov/articles/PMC2705974)
- Nobody has looked at Bloodborne's own files: what is said of its beasts comes from players' guides.
- [The low-tech AI of Elden Ring](https://bittide.aicompass.dev): first blow, repeat, finisher, and the faster chained version
- [Bloodborne, the attacks of the dungeon bosses from the files](http://www.bloodborne-wiki.com/2020/01/data-mined-dungeon-boss-attacks.html): one opener, several ends
- Vereecke and others 2006, how gibbons go: on three limbs one hand stays planted while both legs swing past it

## Where a boss can be hit (2.113.3, mock only)

The game knows one upright box; the script knows the limbs (`FLESH` in each boss's script, along the joints of the drawing). In `boss_kit.js`: `limbUnder` for the hand and for beams, with `AIM` = 0.4 blocks of room; `rays` for every boss (`limbs` says whether a beam passes by the box, `owns` only whether the script counts the health); `arrows` looks a tick ahead for arrows and tridents. Before, `rays` was only there for a boss with `own`, so guns missed Ares' head. **For a new boss:** measure it, points of the drawn skin against `limbUnder`; below nine in ten, widen a limb.
- **Ares falling (his order, 2027-01-02, 05:18):** `crushes` in `ares.js`: twice the damage of an anvil from the same height to everybody under him, once each, cause "anvil".
