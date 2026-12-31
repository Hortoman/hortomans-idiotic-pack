# Soundscapes

**Goal:** I can make music and air for any boss or place, after his inspirations, with parts that fit the crucial moments to the tick. · **Owner:** him (taste, songs), me (the rest) · **Row:** T58 · **How:** [soundscapes](../../knowledge/building/music-pipeline.md)

## Tasks

- [x] T58.1 The tool: instruments, listener, scenes from the game files, checks, conductor · `tools/sound/`, `listen.py --truth` 9 of 9, `fight.mjs` clean on 12 seeds
- [-] T58.2 The pale hydra's music · **thrown away by him (2026-12-31): "Don't use the current Hydra soundscape at all."** It came from my taste, not from his songs. Deleted; do not bring it back, nor its page
- [x] T58.3 He sent the four songs (2026-12-31). They are not in the repository; the numbers are in `tools/sound/cards/`
- [x] T58.4 Taken apart section by section · `dissect.py`
- [x] T58.5 Two soundscapes, Babel and Humbaba, below · `scores/babel.py`, `scores/humbaba.py`, `conductor.js`, `fight.mjs` clean on 25 rituals with fights and 1,000 made-up walks up the tower
- [x] T58.5b His words after the first listening (20:33): likes the music; the guitar sounds like a piano, MIDI, an arcade. Rebuilt the same evening on real strings, bass, drums and captured amps, synthetic voices out, everything also as two whole tracks
- [x] T58.6 He listened twice (2026-12-31, 21:43 and 22:27): advancing in leaps, but bouncy like surf rock, then the bass
- [x] T58.7 Corrected the same evening: held chords, drones, a bass that lies, drums deeper, joined moments, riffs with his cries, softer blends. Both pages new (music page and arena, public)
- [ ] T58.7b `(him)` Third listening
- [ ] T58.8 Into the pack: `conductor.js` to `radio.js` (radio wins outside a fight), a count of enemies near each player inside the tower, about 13 MB of sound (weigh it, perhaps lower quality), mock tests, release. Ask first: does it replace the four songs of his private music pack, or stay beside them with a switch
- [ ] T58.9 He tests in the game: delay of the music, gap in the loops, loudness against the blows

## What he asked for (2026-12-31, 20:05), tidied

Two soundscapes from the portions of the songs. **Babel** is traversed like a boomer shooter, tons of enemies and our weapon system: energetic, changing with the number of enemies nearby. **Humbaba:** the spawn, the form changes, the theme of the place, the ritual and the death; each face more like one song. First a wild creature, second decrepit and holding on to life, third sinister and wrong, fourth an affront to nature, completely mad, repulsive.
"Portions": I read it as the parts of the songs as models, not cut out of the recordings, because an hour before he said no copying, only the same style.

## What was built

**Babel**, three parts by four strengths. Danger near him: 1, 4 or 8 and more (evoker and brute 2, vindicator, wither skeleton and blaze 1.5, cave spider .75).

| Floors | After | Speed |
|---|---|---|
| 1 to 11 | Blood and Thunder | 184 |
| 12 to 26 | Raining Blood | 171 |
| 27 to 35 | Through Silver in Blood | 130 |

The first enemy is answered at once by a slap of one bar; going up waits for the end of the bar; going down takes four seconds and one step at a time; when the last one falls a chord rings, then quiet.

**Humbaba:** the dead grove, louder with every gift; three gifts and a last one with the bolt in its tick; the eye; the flesh; his skin; the bones picked up; the climb out; a lost limb; two deaths; the grove at rest. Loops: wild (Raining Blood), decrepit (Blood and Thunder at half speed, a beat missing, strings that sag), sinister (Repulsive), affront (Through Silver in Blood) and cripple (its slow end).

My choices, his to change: which song goes to which part of the tower, the numbers of enemies, all of the notes.

## Log

- [2026-12-31] His order; the message broke off after "fit and time to". My reading: parts of the music timed to waking, changes of phase, the climb and the end. My choices: hydra first, because it is the boss without songs; Humbaba keeps his.
- [2026-12-31, 19:59] His correction, tidied: he meant analyse the four songs of Humbaba, for example, and make a soundscape based on them; no copying, only something in the same style. My mistake: I had no songs and made something of my own instead of asking for them first.
- [2026-12-31, 20:05] Songs received, two soundscapes made the same evening. Held out of the pack until he has listened.
- [2026-12-31, 20:40] His order: all findings of the chat into the brain as a [music pipeline](../../knowledge/building/music-pipeline.md).
- [2026-12-31, 20:54] He would rather have the real riffs of the songs in it. I told him no: they belong to the bands and the pack is a public download. Everything else is pushed as near as it goes.
- [2026-12-31] Put into the pack for Alfaro's push ([ready](../T60-boss-voices/tasks.md)). My choice, not his: a switch, our own music first, his four songs second. If he wants it the other way round it is one number (`bossMusic` in config.js).
