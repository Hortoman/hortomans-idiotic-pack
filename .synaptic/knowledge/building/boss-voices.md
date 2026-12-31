---
description: "The bosses' own voices: real people scream and nearly nothing is done to it; who plays whom, how it is measured against his files, how the scripts ask for a cry, and the first set he rejected"
type: playbook
status: active
updated: "2026-12-31"
tags: [building, sound, voices, bosses]
---

# The voices of the bosses

Work: [T60](../../playgrounds/T60-boss-voices/tasks.md) · code: `boss_voice.js`, `voice_data.js` (generated) · tools: `tools/sound/{throat,life,cast,roles,beast,cries}.py` · beside the [music](music-pipeline.md), never in it · other tools for a voice, and when: [tools tried](music-pipeline.md#tools-we-have-tried-and-where-each-fits). **Mock-tested; he hears it in the [arena](arena.md), nothing was heard in the game.**

## His words, tidied

- They replace the borrowed roars. Above all not "machine and generated". Very big inspiration from his four files (Orphan of Kos, Cleric Beast, Vicar Amelia, Fiddlesticks). None of their sound goes in.
- First set (2026-12-31, 22:09): **"they all sound pre-generated. I want them lively, like screeches."** Thrown away the same hour.

## The rule that came out of it

**Find a real performance and leave it alone.** The first set was real recordings too, but stretched, flattened, led along drawn lines of pitch, five layers thick, with a growl made of a sine. Every one of those steps kills the performance.

| Do | Do not |
|---|---|
| one actor for each throat, chosen by measuring | mix of many: it becomes a smear |
| play it slower like a tape (.45 to .95): size, tearing, cracks grow together | stretch, draw the pitch by hand |
| at most one more voice under it, quiet (.15 to .35) | a growl from a formula |
| start where the scream is at 42 % of its strength: there within .03 s | keep the actor's run-up |
| the tape sags in the last fifth: the fall all of his screams have | equaliser over 7 dB |

## What his files are made of (`cards/voice_*.json`, numbers only)

| | Long | Opens | Pitch | Build |
|---|---|---|---|---|
| Orphan of Kos | .7 to 1.8 s | .03 s | about 800 to 1,000 Hz, arch, then off a cliff | one torn human line, nothing under 200 Hz |
| Cleric Beast | 2 to 3.8 s | .08 | 800 to 1,600, nearly level | long, hoarse, a second line beside it |
| Vicar Amelia | 1.6 to 4.4 s | .08 | 400 to 1,000 | the clearest tone of all, wails |
| Fiddlesticks | .3 to 3 s | .05 | jumps from 150 to 1,500 | dry, close, spoken; several people cut together |

`life.py` measures what moves. The number that told the truth is **ridge**, how far one screaming line stands out of the rest: his 2.1 to 2.7, my smear 1.6, now 1.8 to 3. Look at it with every new cry.

## Who plays whom

Outcries: EmoGator (357 people acting rage, pain, fear; Apache 2.0, credit needed: `QoL_RP/sounds/qol/boss/CREDITS.txt`, it ships). Animals, breath, wood: ESC-50, only the clips marked CC0. `cast.py` auditions (3,600 of 10,700 heard so far), `roles.py` picks and freezes `cards/cast.json`.

| Throat | Character | Made of |
|---|---|---|
| h1 | wild | one snarler, pigs and a mad cat scream along, a growler below |
| h2 | decrepit | old groans, a cough in every blow, the roar ends in coughing, he begs |
| h3 | sinister | bits of strangers cut together at wrong speeds, creaking wood, laughter. Almost words, and five real lines |
| h4 | affront | the best screamer of all, other heads too early or too late, mutters |
| hy | hunger, two throats | clear women's wails; the twins are the same throat at 1.13 and .87 |
| ny | everybody he ate | seven people call at once, seldom (the old rule of one call in 30 seconds stays) |

## His words

He asked for them on 2026-12-31, 23:04; two are my choice (**"Look at me"**: in the old story the face of Humbaba is what kills; **"Come back here"**). Only bodies 3 and 4 can talk.

| Line | When |
|---|---|
| Fuck you! | he loses a limb, or his rage begins |
| I'll eat your guts! Hahahaha! | he has you in his hand |
| Worm! | he throws the worm, or you stand near him and he has said nothing for 23 s |
| Look at me! | body 3 begins to heave darkness |
| Come back here! | you are more than 13 blocks away for two seconds |

At least 7 s between two lines, 30 s before the same one; the line also stands on the screen. In mock fights one line every 20 s or so.

**How a scream says something** (`words.py`): a speaking model (Piper, LibriTTS, 904 readers) lends only the shape of the mouth and the consonants; the sound is a new real scream for each syllable. A speech recogniser (Whisper) is my ear: some 1,000 tries, kept only what it wrote down word for word and what is torn enough. The unreadable ones it called [SCREAMS], *roar* and *fart*. "Worm" was the hardest: one syllable of soft sounds, there the mouth's own overdriven voice is laid under it. Not perfect: "worm" in body 4 was read as "Worm them!". Models are in `~/lab/tts`, neither ships; `cards/words.json` holds the recipes, but the model rolls dice, so the finished files in the pack are the originals.

**The grab is a warning:** its cry must not be mistaken for a blow.

## In the script

- `cry(f, kind, { at, pitch, who, over })`. One mouth for each body: a small cry never talks over a great one, never the same twice running, and it does not touch `Math.random`, so seeds stay seeds. `chatter` lets him mutter in a quiet moment.
- `f.mouth.kind` and `.at` tell the music what was cried: it answers with a riff.
- Files must be mono, or the game does not place them in the world. Heard 44 blocks far, roars 72.
- Steps, thuds, bones stay the game's own.
- New cry: a line in `cries.py`, `python3 cries.py`, look at `life.py`, `python3 cries.py pack`, `boss_voice_test`.
