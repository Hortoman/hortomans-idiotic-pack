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

## 4. Phase 4: two, and one of them grows

His rule (11:31): in phase 4 **the small skull worm is the goal of all fed worms.** It grows into another full mouth giant, and falls again, for ever if nobody looks after it.

| Step | What happens | What you can do |
|---|---|---|
| Small | runs, bites, and **waits for food**. Every fed worm that reaches it is swallowed: it gets a tenth bigger, one more of its ribs lights up | kill the carriers; it is weak now, this is when it dies |
| After **3** meals (mine; with 5 good players never saw the giant), or at once when the tower is dead: that is its rage | `bloom`: stands still, swells, the skull sinks into the flesh | the last chance: it takes double while it swells (4 s) |
| Giant | a second tower, four fifths as large, **the skull stuck in its open mouth**: that is its weak place. Its health is what the meals gave. 40 s | hit the skull when the mouth opens |
| Falls | empty or beaten: it folds up, the skull worm crawls out of the heap, small again, 3 s helpless | go for it |

- While it is a giant, fed worms go to the first tower instead and heal that one, so killing carriers always counts.
- The first tower pays for the worms (S). So **it feeds the other one with itself**: whoever never touches the skull worm sees tower one shrink and tower two come again and again. It ends only when both are dead; the one that is left rages.
- **Without cheating:** one ticket for heavy blows between them, changes hands after each blow, at least 1.2 s apart. Never together: a grab with anything, `forest` with `bore`, `scream` with `spit`. Whoever turns his back to one for 3 s gets from it only blows that are heard first. The skull worm comes 12 s after the tower, not at once.
- A worm never leaps in the same second as a heavy blow lands.

**Phase 4 played as arithmetic** (400 times each): worms ignored: the giant comes again and again and one is bitten some 17 times a minute; a good player ends it in about two and a half minutes and sees the giant in only one fight of five, for he kills the food and then the small one. **His answer (13:00): yes,** beaten small for the first time it grows instead of dying. Nobody got stuck.

## 5. Warnings, measured

`tells.py 1|2|3|4|heir` draws his outline from four blocks in front and says how long it really differs from standing still before each blow, and which other blow it can be mistaken for. **Found with it:**

- `spears` (phase 2) had **no** visible warning, though the numbers said twelve pictures. Now all arms stand up like a crown first, and the next one leans back.
- `strike`, `maul`, `rend`, `rake`, `reap` came quicker than half a second after the first sign. They now hold for 4 or 5 pictures (`SLOW` in `moves.py`).
- The skull worm bit, spat and grabbed with **no** sign one could see from the front, because it only drew its head straight back. Now: tilted and to the side for the bite, reared high for the spit, flat and spread for the grab.
- Open: on the giants `gather` (a grab) and `forest` look 81 % alike before they start and need different answers. Change one when the script is written.
- `rake` and `reap` begin alike on purpose: one opener, one or two cuts.

## 6. The script (2026-12-31, on his word "start work on the combat logic")

Files: `nyarlathotep.js` (him), `nyar_blood.js` (account), `nyar_worms.js` (worms), data written by `tools/nyarlathotep/fight/install.py` and `install_worms.py`. Tests: `nyar_test.mjs` (promises), `nyar_blood_test.mjs`, `nyar_card.mjs` (REACH=1, FAIR=1, or whole fights), `nyar_limb.mjs` (how high does a limb pass). **All mock. Not in `main.js`, not in the pack, never seen by the game.**

**What he wants, besides the lot of the kit** (`favour`): a fat worm on its way home: wide blows, to keep you off it · on the side of the cold eye (body 2) he turns at half speed and chooses badly · no grab while worms are about to leap · in phase 4 one ticket for heavy blows, 1.2 s between them, never two grabs, two fires or two things out of the floor · no heavy blow lands together with a bite. A worm: at most two leap at one player at a time; full, it lies there gulping for a second and a half: that is the moment to kill it.

**Found by measuring, mended:** rake, reap, flail, stab, maul and the tower's maw passed **two to three blocks above your head**: drawn lower. The leaps landed wrong (`aim`, found by trying seven values). The ring of fire had no way out: now two waves that run outwards, safe at his chest, and one can jump them. The king's stare stays where he aimed it. An empty grab stops at once.

**Played by made-up players** (diamond sword; whole boss, from the first body to the end): good 6 to 7 min, one who hunts worms 5, one who ignores them 6, archer 9 to 11. Struck 9 to 17 times a minute, half of that by worms. Everybody sees the giant.
Health now: 660, 700, 780, 860; skull worm 280, giant 420 (first guesses).

## 7. Still to do, in this order

1. A page in the cheat menu and the start in `main.js`, so that he can try him: only when it may go to main. 2. The place in the Mars temple, the summoning, the reward. 3. Sound: each kind of flesh one sound of its own; now borrowed from the game. 4. Colour law checked against every move. 5. `gather` and `forest` of the giants look alike. 6. His test.
