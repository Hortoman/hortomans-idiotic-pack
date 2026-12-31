---
description: "How the Nyarlathotep fight should play: what each kind of tendril always does, what each phase teaches, how the two bodies of phase 4 share the floor, and the numbers still to be measured"
type: plan
status: draft
updated: "2026-12-31"
tags: [bosses, nyarlathotep, fight]
---

# The fight

From his order "from [the pipeline] better the fight" (2026-12-31). Everything here is **my design, nothing of it is scripted, nothing tested**. The general laws are in the [combat system](../../knowledge/building/boss-fights.md); here is only what is his own. Bodies and moves: [tasks](tasks.md).

## 1. The flesh is the language

The tendrils look like different animals, so each kind does **one** thing, in every phase. You learn it on one arm in phase 1 and read it on twenty in phase 4. Nothing needs explaining on the screen.

| What you see | What it does | Your answer |
|---|---|---|
| **Pale worm** (grey white, a red line inside) | takes hold: every grab, and the small pale ones latch on | get out of reach; rolling *through* does not help |
| **Dark worm** (purple black, shining) | strikes: straight, quick, one point | roll to the side |
| **Gut** (red to green, fat on it) | is slow and heavy, and **bursts**: where it lies cut or lands, a puddle stays for some seconds | do not stand there; cut it far from your own ground |
| **Bloody cords** (red and white strings) | swing: wide and low, all across | step in, or jump |
| **Arteries, blue veins** | feed him: what was drunk runs home through them | **cut these**: healing stops, he staggers |
| **Parchment, white spines** | nothing. It is him, it is dead. But it hides what comes | watch the edge of the fan |

**Law:** a blow is made by an arm of its kind. Where a move breaks this, the arm is repainted or the move goes to another arm, never the table.

## 2. What each phase teaches

One new question per phase, and the old answer becomes a trap once.

| Phase | He is | New question | Old habit that is punished |
|---|---|---|---|
| **1** the mummy with the sceptre | slow, dry, exact; the arms on his back hang | distance: the sceptre reaches further than it looks | standing at his chest: the embrace |
| **2** the worm wears the skull | the neck strikes, the hands are free | height and line: it comes from above. The cold eye does not see: **his dark side is weaker, he turns slowly to it** | rolling early: `held`, `maul` |
| **3** the ropes walk | wide, the king dangles in front as a shield and as bait | the ground: roots, worms that carry blood home | chasing him: whoever ignores the fed worm fights two minutes for nothing |
| **4** the tower and the skull worm | two | attention | staring at one of the two |

**The change is a change of rhythm too.** 1 is even, 2 is early or late, 3 is long and in waves, 4 is one slow and one quick voice.

## 3. The blood account: the heart of the fight (his rules, 2026-12-31, 11:17)

He is made of worms, so every worm is a piece of him. More and more come, phase by phase.

| | His health | Whose rule |
|---|---|---|
| A worm comes out | he pays **S** | his |
| It leaps at you **up to three times**; each bite makes it visibly fatter and redder | nothing yet | his |
| Then it crawls home, the fatter the slower | nothing yet | his |
| It gets home | he gets **1.5 S** back: he has gained half a worm | his |
| You kill it, whenever | he pays **another half S**: he has lost one and a half | his |
| It never bit you | it creeps back in and brings nothing | mine |
| Enough is **one bite**; one bite brings the same 1.5 S as three, but three make it slower and easier to catch | | mine, from the numbers |

**Played some thousand times as pure arithmetic** (`tools/nyarlathotep/living/economy.py`), not in the game:
- Healing by how full it is (my first idea) breaks it: he loses on every worm even if nobody cares, so ignoring them is free. Thrown away.
- With all or nothing and one bite, whoever **ignores** them gives him a small gain and is bitten 5 times a minute in phase 1 and **22 in phase 4**: that kills. Whoever **hunts** them loses no time and shortens the phase.
- At S = 1.6 % in every phase the hunt halves phase 4, too much. So S goes down as the numbers go up: **1.6 · 1.2 · 0.9 · 0.7 %** of the bar. All worms together are then worth about a quarter of a phase.

| Phase | Worms at a time | Every | Never more than | Where from | New species |
|---|---|---|---|---|---|
| 1 | 1 to 2 | 22 s | 3 | arms of his back (`shed`) | earthworm, long pale one |
| 2 | 2 to 3 | 18 s | 5 | thrown (`shed`), one coughed up at half health | vein, entrail |
| 3 | 2 to 4 | 14 s | 8 | the four nests | rot, turd |
| 4 | 3 to 5 | 12 s | 10 (6 if two players' phones groan) | rain from above, the floor | the arm; all of them mixed |

Under 12 % of a bar he sends no more: he shall not die of his own worms.

**Seven species, one skeleton** (`worms.py`; each its own outline): earthworm (plain, straight leap) · long pale one (leaps further) · vein with twigs (quickest) · arm with suckers (holds on for a second) · entrail with its apron of fat (leaves a puddle where it dies) · rotting flesh with splinters (a stink that slows) · **the turd** (corn for teeth; its bite blinds for a moment and you smell of it: other worms turn to you). Fat is a scale on bones `f0` to `f6`, the red is a second sheet: no second model.

**To be read without a word:** hungry ones are the colour of what they are, full ones glow red and drag their belly. The way home is a wet trail. When one gets home the arm it enters swells and pales; when one dies he flinches, and the vein that led to it goes black.

## 4. Phase 4: towers without end, and one skull that goes round

**His intent (2026-12-31, 18:35): "if unattended infinite towers may spawn."** Since 2.107.0 with his new order: **there is always exactly one skull.** Every number and state: [the skull goes round](skull-cycle.md).

| Step | What happens | What you can do |
|---|---|---|
| Tower with the skull in it | swallows three times, bends back, spits the skull at a player; the tower stays, without a skull | step aside |
| On you | hangs on, three bites are its first meal | strike it off |
| Worm | a fed worm that reaches it is one step, at most one every 3.4 s: body 2 of tendrils only, body 3 of tendrils only, a new tower | kill the carriers, kill it |
| Beaten as 2 or 3 | lies helpless for 7 s; living worms and towers come to help it | go for it: it takes 1.6 times the damage |
| The first tower falls | leaves his skeleton; a skull in need runs to it and is body 3 with bones | reach the skull first |
| Killed as a worm | the very first time it grows instead of dying; later, as long as a tower stands, another grows in it after 25 s | bring the towers down in that time |
| Nothing stands, no skull | he is dead | |

- **How many towers come has no end; how many stand at once is 6**, because each is 2500 faces on a telephone (`RULE.towers`). Then a meal heals all of them instead.
- **Several towers without cheating:** one hard blow falls at a time, two when more than three stand; whoever has waited longest is next; the nearest one presses, those behind it send things out of the floor; they push each other apart (8.5 blocks).

## 5. Warnings, measured

`tells.py 1|2|3|4|heir` draws his outline from four blocks in front and says how long it really differs from standing still before each blow, and which other blow it can be mistaken for. **Found with it:**

- `spears` (phase 2) had **no** visible warning, though the numbers said twelve pictures. Now all arms stand up like a crown first, and the next one leans back.
- `strike`, `maul`, `rend`, `rake`, `reap` came quicker than half a second after the first sign. They now hold for 4 or 5 pictures (`SLOW` in `moves.py`).
- The skull worm bit, spat and grabbed with **no** sign one could see from the front, because it only drew its head straight back. Now: tilted and to the side for the bite, reared high for the spit, flat and spread for the grab.
- Open: on the giants `gather` (a grab) and `forest` look 81 % alike before they start and need different answers. Change one when the script is written.
- `rake` and `reap` begin alike on purpose: one opener, one or two cuts.

## 6. The script (2026-12-31, on his word "start work on the combat logic")

Files: `nyarlathotep.js` (him), `nyar_blood.js` (account), `nyar_worms.js` (worms), data written by `tools/nyarlathotep/fight/install.py` and `install_worms.py`. Tests: `nyar_test.mjs` (promises), `nyar_blood_test.mjs`, `nyar_card.mjs` (REACH=1, FAIR=1, or whole fights), `nyar_limb.mjs` (how high does a limb pass). **All mock. Since 2.103.0 in the pack as a beta, only from the cheats; never seen by the game.**

**What he wants, besides the lot of the kit** (`favour`): a fat worm on its way home: wide blows, to keep you off it · on the side of the cold eye (body 2) he turns at half speed and chooses badly · no grab while worms are about to leap · in phase 4 one ticket for heavy blows, 1.2 s between them, never two grabs, two fires or two things out of the floor · no heavy blow lands together with a bite. A worm: at most two leap at one player at a time; full, it lies there gulping for a second and a half: that is the moment to kill it.

**Found by measuring, mended:** rake, reap, flail, stab, maul and the tower's maw passed **two to three blocks above your head**: drawn lower. The leaps landed wrong (`aim`, found by trying seven values). The ring of fire had no way out: now two waves that run outwards, safe at his chest, and one can jump them. The king's stare stays where he aimed it. An empty grab stops at once.

**Played by made-up players** (diamond sword; whole boss, from the first body to the end): good 6 to 7 min, one who hunts worms 5, one who ignores them 6, archer 9 to 11. Struck 9 to 17 times a minute, half of that by worms. Everybody sees the giant.
Health now: 660, 700, 780, 860; skull worm 280, giant 420 (first guesses).

## 6b. His moves and his voice (2026-12-31, his word: "he roars too much")

Measured: he stood still shedding worms for 17 to 20 % of every body, roared once in each, screamed at each birth, and every heavy blow was announced by a ravager's roar. Real blows were a fifth of phase 1.

- **One voice, rare:** never twice in 30 s, whoever of them it is (`voice`). The roar in every body is gone; births are wet, only the tower announces itself. Heavy blows are heard as dry joints (bodies 1, 2) or wet ropes (3 to 6).
- **Worms come out of his blows:** the end of the limb that has just struck comes off and lives. He stops for `shed` only when he has not struck for ten seconds.
- Shorter pauses, seldom the same move twice, the stare (`crown`) only at somebody who keeps 9 blocks away, a grab for whoever hides behind a shield. Blows are now about a third of phase 1.
- Each further player near him makes every blow count for less (`crowd`): four in plain diamond used to win 20 of 20.

**Arena, 20 whole fights, best netherite:** good 5, average 4, careless 10; two good ones 10 of 12, four 12 of 12; four in diamond 3 of 20. **Open:** the careless one, who only hits, still does better than the one who dodges, though he is hit a sixth more. Partly my made-up player. Next: longer real openings for whoever stands right.

## 7. Still to do, in this order

1. Done: he can be tried from the cheats. 2. The place in the Mars temple, the summoning, the reward. 3. Sound: his voice is his own since 2.107.0; bites, slime, wood and fire are still borrowed from the game. 4. Colour law checked against every move. 5. `gather` and `forest` of the giants look alike. 6. His test.
