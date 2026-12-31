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

## 3. Two at once, without cheating

- **One at a time to begin with.** The tower rises first. The skull worm breaks out of its foot after 12 s or at nine tenths of its health, does two moves alone while the tower only sways, then they share.
- **One ticket for heavy blows.** Whoever holds it may do a blow that needs a roll; the other may walk, threaten or spit. The ticket changes hands after each blow, never quicker than 1.2 s.
- **They stand apart.** The worm keeps to the side of you the tower is *not* on, so that both fit in one look. If you turn your back to the tower for more than 3 s it takes only blows that are heard first (`crush`, `scream`).
- **Never together:** grab with anything · `forest` with `bore` (both from the ground) · `scream` with `spit` (both fire).
- **When one is dead** the other rages once, and drops the ticket rule because it is alone: quicker, no new blows. The tower swallows the skull or the skull climbs the tower: one thing it did not do before, seen from far.

## 4. The worms are the clock

- Never more than 5 on the floor (3 in phase 1). Skins at random: dark, pale, gut, blood (same model, four sheets); what each does follows the table above.
- Fed ones are swollen and bright red: **the brightest thing on the floor**. They crawl slower than you walk, some 6 s to get home. Killed on the way: he staggers and is open. Home: he heals 4 %, never above what he had when the phase began.
- They wait while a heavy blow is under way: a worm never leaps in the same second.

## 5. Warnings, measured

`tells.py 1|2|3|4|heir` draws his outline from four blocks in front and says how long it really differs from standing still before each blow, and which other blow it can be mistaken for. **Found with it:**

- `spears` (phase 2) had **no** visible warning, though the numbers said twelve pictures. Now all arms stand up like a crown first, and the next one leans back.
- `strike`, `maul`, `rend`, `rake`, `reap` came quicker than half a second after the first sign. They now hold for 4 or 5 pictures (`SLOW` in `moves.py`).
- `rake` and `reap` begin alike on purpose: one opener, one or two cuts.

## 6. Still to do, in this order

1. Reach, measured (`REACH=1`), then the script. 2. The colour law checked against every move. 3. Fairness and report card with two bodies: the card must also say how often **both** were in their warning at once (goal: never two that need different answers). 4. Sound: each kind of flesh one sound before it moves (dry creak, wet suck, a drip). 5. His test.
