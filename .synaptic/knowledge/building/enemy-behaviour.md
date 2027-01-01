---
description: "How an ordinary enemy thinks here: see, weigh, strike, learn; a group that takes turns and surrounds; idle scenes with an audience. Numbers, code to reuse, and how a mock measures whether it is fair"
type: playbook
status: draft
updated: "2027-01-01"
tags: [building, mobs, enemies, code]
---

# Enemy behaviour pipeline

The mind for the [enemy class pipeline](enemy-pipeline.md), in the order it is built. Code to copy: `evil_skeleton.js` (one alone), `skeleton_squad.js` (a group), `skeleton_gang.js` (among themselves), `bone_homes.js` (where). **[P]** proved in mocks here, **[T]** general knowledge of mine, not looked up. Bosses have [their own system](boss-fights.md); the five parts of a blow are the same.

**In one breath:** he sees what you do, not what you press; he weighs two blows by where you will be; he is committed once he has begun; and when there are more of them, they take turns so that you can always do something right.

## 1. Alone

Build in this order; each step is playable.

| Step | Do | Number |
|---|---|---|
| **See** | distance, closing and sideways speed (smoothed, a jump is a teleport), do you face him, are you busy, shield, in the air, health | 18 blocks; loses you at 26 |
| **Weigh** | chance to land x harm, for each blow, at where you will be when it arrives. A pure function `judge(see, memory)`, tried without a game | a miss costs him 1.5 or 3 points |
| **Hunger** | what a blow must be worth falls while he waits: so he always strikes in the end, and there is no fixed beat | 3.6, one less every 25 ticks |
| **Commit** | he turns with you, then stops: after `lock` ticks he strikes where he thought you would be | 4 or 5 ticks before the hit |
| **Two blows, two answers** | light: quick, a shield stops it. Heavy: held over his head until you are in reach, half goes through a shield, then he is down | 9 ticks from sign to hit at least; 1.5 s down |
| **Learn a little** | what misses is used less, and forgotten again; after some light ones he wants the heavy one | 15 to 20 % a miss, back in 10 s |
| **Let go** | too far, or walls for too long | 12 s |
| **Not stupid** | never over an edge, into lava, fire or cactus | checked at every step of his own |

- **Two blows are enough** when the choice is good. Ten blows with a bad choice feel like dice. [T]
- **Character is what he leaves out.** No pain: no flinch, no guard, no step back. Write down three things he never does; they say more than three he does. [P: he recognised him by it]
- **Reach is measured in the clip,** never guessed: the jaw looked like 3.4 blocks and reached 1.4.
- **Stillness is the threat.** Stop dead, stare, then a jerk.
- The player needs at least half a second from the first sign on a phone ([why](boss-fights.md)).

## 2. Out of reach

Who stands on a pillar or shoots must be answered, or the mob is a toy: one throw each, then a state that plays differently (ribs as daggers). One clear sign, a shield or a sidestep stops it, and never through a friend.

## 3. The group

`plan(S, foe, now, G)` in `skeleton_squad.js` writes each one's turn and place; four times a second. Reuse it: a mind needs `m`, `s` (state), `see`, `kind`, `rank`, `hurt`; a new class changes `PLACES`, `turns` and who stands further out.

| Rule | Why | Number |
|---|---|---|
| **Turns** (attack tickets, as in many action games [T]) | more of them is more danger from all sides, not more blows at once | 2 after you: 1; 3 to 5: 2; from 6: 3 |
| a ticket not used runs out | nobody blocks the others | 60 ticks |
| **who has your back needs none** | it teaches to turn, and to look for a wall | facing under .2 |
| **Places** hang on the one you look at; the nearest takes each, and keeps it | hung on your eyes they ran after every turn of your head | 0, ±95, 180 for four |
| go **round** you, at a run | through you looks like a bug | .125 blocks a tick |
| **One opens, two follow** | makes a group more than a crowd | the two nearest, 45 ticks, heavy |
| **Ranks:** the highest sends the others, comes in when one falls or it takes too long; he falls: the rest go wild | the player gets a target worth choosing | 12 s; 6 s wild |
| one throws at a time; some of the waiting laugh, never all | what the waiting do must be seen | |
| **Word goes round** with a delay, the hidden ones last | a whole room that turns at once is a machine | 8 to 28 ticks, piles 60 to 110 |

**Not built, worth trying** [T]: a bark for each decision, so that the player hears the plan; a budget of harm per second for the whole room instead of tickets, when many classes mix; retreat of the last one to fetch others.

## 4. Nobody fights

- Little scenes need **an audience:** in view, within 40 blocks, no wall between; three seconds unwatched and it is over. Unwatched: nothing runs. [P: no call in a minute of mock]
- While they play they see you later (18, 12, 8 blocks): the joke is also a chance.
- The first of them who notices you ends the scene for all.

## 5. Where they are

A place the game itself built tells a story by who stands where: fire, bed, bell, chest. Look for it ahead of the player, one box a second; take the names of blocks from the game's own list; remember it when the first one stands there; nobody appears in sight nearer than 30 blocks.

## 6. Is it fair? Measure, then let him play

`evil_skeleton_test`, `skeleton_squad_test`. A mock player who stands, circles, steps out after the lock, looks at one only. Ask:

| Measure | Good |
|---|---|
| first sign to hit, the shortest | 9 ticks or more |
| stepping out after the lock | most heavy ones miss |
| time between blows | spread over 15 ticks or more, no clock |
| at once in a group | turns, plus two |
| widest gap round the player | under 190 degrees with four |
| share of time out of the fight | under 12 % (25 % with six) |
| blows a minute, 2, 3, 4, 6 of them on one who stands still | 26, 38, 36, 41: it must not double with the number |
| each of them strikes at some time | yes, also who is never looked at |

A chance in a test: demand half of what it usually gives, or it fails one run in five for nothing.

## Mistakes not to repeat

- A file's own timer, or the game's own pathfinding, fighting against the script: one of them leads at a time (`chase` the game, `stalk` the script).
- "Everybody keeps his distance" alone makes a heap in front of the player.
- A clock that resets with every blow never forgets a miss.
- Counting his own laughing friends as a gang: everybody laughs for ever.
- A rule for the class written by kind number (`kind === 1`): name it in the role sheet, or the next class inherits a spear it has not.
