---
description: "The one place for everything about sound: music, voices, ambience, effects, and the tools tried (Walzer, Earshot). How music for a boss or a place is made here, from his songs to the game: stations with gates, the real guitar, amps and drums, the conductors, his words and every mistake already paid for"
type: playbook
status: active
updated: "2027-01-01"
tags: [building, sound, music, bosses]
---

# The music pipeline

Ordered by the owner (2026-12-31, 20:40: "consolidate every finding in this chat into a music pipeline in the brain"). Tool: [tools/sound](../../../tools/sound/README.md) · work and state: [T58](../../playgrounds/T58-soundscapes/tasks.md) · where it belongs in a boss: station 10 of the [boss pipeline](boss-pipeline.md). the voices of the bosses have [a note of their own](boss-voices.md). **In the scripts of the pack since 2.107.0, mock-tested only; nothing was ever played by the game.**

## What he wants, in his words, tidied

- A way to make soundscapes for bosses and areas **with his inspirations**, with parts that fit the crucial moments, timed.
- **No songs, no soundscape.** The first one (the hydra) came from my own taste: thrown away the same hour, never bring it back. Without files, ask for them.
- "No copying or anything, just something in the same style as those songs", analysed deeply.
- A place is written for **how it is played**: Babel like a boomer shooter, energetic, changing with the number of enemies near you.
- A boss: the spawn, each change, the theme of the place, the ritual, the death. **Each body has a character in a few words** (wild creature · decrepit, holding on to life · sinister and wrong · an affront to nature, mad, repulsive) and leans towards one song.
- He likes the music (2026-12-31, 20:33). **The guitar sounded like a piano, MIDI, an arcade:** hence the real strings below.
- **Real riffs of the songs:** he would like them (20:54). Not done, told him why: they belong to the bands, the download is public. Do not offer it again.
- **Voices of monsters are not part of the music** (21:00): a layer of their own, [T60](../../playgrounds/T60-boss-voices/tasks.md).
- He wants to hear the little parts **and** all of it in one go.
- **Second listening (21:43): "a bit too bouncy, a bit like surfer rock. Make some notes more sustained, some drones."** (22:27): **"the constant bass picking is too bouncy, a bit arcadey. The guitar does sound good."** See the bounce, below.
- He likes the riff when a limb comes off: riffs should play **together with screeches**. Moments that always follow each other should be **one sound**: cut apart they "cut out a bit weird".

## Stations

| # | Station | Gate |
|---|---|---|
| 1 | **Ask, once:** the songs as files; which song for which body or part; the character of each in three words; what he loves in a song ("the bit at 1:30") | files here, never in the repository |
| 2 | **Take the song apart:** `dissect.py SONG cards/<name>.json "Name"`. Cuts it where it turns into something else; for each part speed, loudness, 16 numbers of colour, width, blows a second, how long notes are held, how much rests on the lowest note. No note order is kept | I can say in one line how it is built |
| 3 | **Read the build**, that is what one recognises (table below) | a line for each body: what of the song it takes |
| 4 | **Read the game:** `node game.mjs <boss>` prints each clip with its events in ticks; read the script for what runs from one clip into the next | a list: which moment, how long, what falls in which tick |
| 5 | **Write.** `scores/<name>.py`: loops (`BEDS`), moments (`SCENES`), riffs as words, one word for each sixteenth. All riffs my own | |
| 6 | **Play it on the real band** (`metal.py`, `real.py`; first `sh fetch.sh`) | |
| 7 | **The desk:** `DESK` lays the colour and width of the song over my mix, like a mastering engineer with a reference | `make.py` shows the numbers beside those of the song; `!!` needs a reason |
| 8 | **Check by machine** (`make.py`) and **look** (`look.py`): I cannot hear | blows within one tick; join of a loop under 1.5; 9.5 dB from middle to top; not more than 14 dB lost on a phone |
| 9 | **Conductor and mock fights:** `fight.mjs` for many seeds and players, against what the script really did | every moment there, in order, never silent by mistake, changes only at the end of a bar |
| 10 | **Listening page:** the parts, the live tower, and the two whole tracks (`whole.py`, `page.py`), private | he listens |
| 11 | **Corrections:** his words into this note, then again from 5 or 6 | he says it is right |
| 12 | **Into the pack** on his word: conductor through `soundscape.js`, a switch in the menu, size weighed, release | he hears it in the game |

## How a song is built (measured)

| Song | Speed | What makes it that song | Used for |
|---|---|---|---|
| Raining Blood | 172 | thin and bright, little bass, twice the low blows of the others, notes of a quarter second, half tones; begins and ends in noise | the wild Humbaba, Babel 12 to 26 |
| Blood and Thunder | 184 to 199, felt 92 | a wall: 1.5 dB between loud and soft, half its energy under 150 Hz, always back to the lowest string, minor thirds and tritones | the decrepit one (half speed, beats missing, sagging), Babel 1 to 11 |
| Repulsive in Its Splendid Beauty | 123 to 136, felt 65 | the widest of all, chords held up to a second, root, half tone, fifth, slows and pulls | the sinister one |
| Through Silver in Blood | 116, 129, then 108 | drums alone, five minutes from nothing to everything, 60 to 75 % bass, a half tone rubbing on the root, breaks down into a slow end | ritual (a gift is a minute of it), the mad one, the crippled one, Babel 27 to 35 |
| Yekteniya V | 120 | half a minute of men alone, then a wall that moves only 1 dB; notes creep a half tone and a tone over the lowest string; voices on top | the hydra asleep, four-way mouth, twins |
| Rebirth | 72, surges at 115 | wide as a cave, notes held 1 to 2 s; twice it falls away to one note of 7 s; one grinder with 72 % under 150 Hz | the hydra whole, two heads, open chest, the climb |

## A guitar that is a guitar

**Why the first ones failed:** I built strings from sums. Missing: the pick that scrapes before the string speaks, partials a little too high that die each at its own speed, two strokes never alike, an amplifier that answers to what it has just played, a loudspeaker. No equaliser puts that back.

- **Strings:** a real electric guitar recorded dry (Emilyguitar, CC0): 18 pitches, 6 strong strokes each, played up or down to the note. Never the same stroke twice running. A bend is read faster and slower from a recording at twice the rate.
- **A stroke:** strings of a chord 1 to 6 ms apart, down and up in turn, some 14 % difference in strength, timing off by 2 to 3 ms; the next note chokes the one before.
- **Palm mute** was not recorded: highs die in .02 s, middle in .055, lows in .15.
- **One whole part, dry, through one amp.** Never finished notes side by side. Played twice, by "another hand", on another amp and speaker, left and right: that is the width.
- **Amps** are captures of real ones (Neural Amp Modeler, read in `real.py` without any library, .15 s for a second of music); **speakers** are measured ones. These flat wound strings are dull: `edge` gives the pick back before the amp, a filter there takes off mud, as a pedal does.
- **Choosing amp and speaker is measuring:** `audition.py` plays a riff through ten amps and seventy speakers against the colour of the song. Best: .8 dB off Blood and Thunder, 1.2 Repulsive, 1.3 Through Silver, 2.2 Raining Blood, before any correction. Boosted high gain amps won everywhere; the fuzzy Sovtek and HM-2 captures lost, even for the sludge.
- **Leads, squeals, sirens, risers, feedback** are the same string bent or picked faster, a cymbal backwards. A pure sweeping tone is an arcade machine.
- **Bass** real (Pastabass, picked), its low half clean, its dirt on top. **Drums** real (Big Rusty Drums, CC0): close and overhead microphones mixed, eight strokes a drum in turn; the 22 inch tom carries the ritual. The beater is lifted at 2.5 to 7 kHz or guitars swallow it.
- **Choir, creaking strings and screams** are guitars too: strokes without their beginnings laid over each other (`hold`, `swell`, `bow`, `howl`).
- **A chant without singers** (`chant` in `scores/hydra.py`): held strings pushed a little, then through the shape of a mouth, a new vowel on each syllable, every man a little late, two more who stay on one low note. Waits for his ears.
- **A blast is not a bounce:** the snare after every foot at half strength melts into a surface. Waits for his ears.
- **Hands:** now and then the left one slides into a chord from two half tones below, it shakes what it holds, a hard stroke starts a little sharp; the drummer is heavier on the beat.
- Still made of sums: music box, thunder, wind, breath, bones, deep booms. **First suspects if something still sounds fake.**

## The bounce, and what cures it

It was measurable each time (`make.py` shows it beside the song):

| Cause | Cure |
|---|---|
| snare between the beats (`..x...x.`) is surf and polka; too many snare hits | snare on two and four, or half time |
| gallops of muted notes | held chords; a run only as the way into the next one |
| bass struck with every stroke of the guitar | `lies()`: it holds, only held notes move it; no click, even in loudness, more dirt. Alone it took the wild face from .29 to .70 s a note |
| nothing lies still | `drone()` under every loop, `lead()` for lines that slide |
| drums 15 dB over the middle, his songs 11 to 13 | `DEEP` sinks the kit in loops |

## The blanket, and what cures it

His word for the first hydra (2027-01-01, 17:07): **"too ambience ... muted ... a cursed background drone"**; he wants **"an overwhelming onslaught"**. The cure below waits for his ears. Measure: `forward.py`, clear strikes a second between 1.5 and 6 kHz. Rebirth 3.6 to 6.8, my loops 1, and louder did not help: a wall sawn without a gap measured .4.

| Cause | Cure |
|---|---|
| the desk copies the colour of an old, dark record | half of it, then forward by hand: up 4 to 6 dB at 1.4 to 5 kHz, down at 200 to 400 (`NEAR`) |
| drums go through the same saturation as the guitars | a bus of their own, closest; guitars step aside for 45 ms after each blow, deep above 1 kHz, little below (`Stage`) |
| an amp of high gain holds every pick equally loud | half the gain, and each stroke falls away after the amp (`strike`) |
| held chords are the picture | they are the wall behind; in front the same chord is struck again and again. Never muted gallops: see the bounce |
| one room for all | far (choir, large room), band (almost dry), drums (closest): depth is that difference |
| hissing cymbals fill the gaps | half as loud |

Then look again: more layers hid the theme (`theme.py`: 1 of 8). Let the choir sing it with the guitars, and nothing else on top.

## Time

- A tick is 2205 samples. **A bar is a whole number of ticks, the beat need not be:** 26 (184), 28 (171), 36 (133), 37 (130), 41 (117), 44 (109), 52 (92).
- **The game can neither start a sound in its middle nor lay two exactly on each other.** So: a moment is one sound as long as its clip; a loop begins where it ends; strengths of a place share speed and bar.
- **Scene:** asks the clip itself when things happen (`s.at("roar")`). A move drawn again: make the sound again and it fits.
- **A change must peak, not stop** (his word, 2027-01-01): "every change and climax halts the inertia". Open: T58.14. Until it is solved, doubt the next line.
- **A hole of 2 to 6 ticks before the greatest blow** doubles it. Longer ones after a death.
- Things one sees running out are heard running out: the beat doubles.
- **Place with enemies** (`tower`): first enemy at once with one bar of its own, up at the end of the bar, down after four seconds and one step at a time, last one dead: a chord that rings, then quiet. Evoker counts more than a spider.
- **One sound for what always follows itself:** `awake` (last gift, eye, climb, leap: 24 s under one rising string), `second` (skin tears, the old one roars). The conductor knows when each part is due (`PART`) and lets go if it comes at another time.
- **Riffs with his cries:** `<face>_hit` with a heavy blow or grab (at most every 7 s), `<face>_cry` under a roar, on the next eighth of the bar, on top of the loop.
- **Blend:** an old loop rings out for .3 s under the new sound; what a moment leaves ringing goes on into the loop.
- **Boss** (`rite`): ritual by gifts, moments by clip, loops by body; a lost limb is a blow on top, not instead. If a clip ends early its moment is cut.
- Compare with the ticks the script really produced. That found a way of ending without music, and a test that was itself three ticks wrong.
- A loop: what rings over the end lies over the beginning (`Bus`); an amped part is already playing three seconds before the start, and its continuation is blended over the first 15 ms, or it clicks.

- **The body can write the theme:** cut it, deal it out, give each half its own (the hydra). He then hears which phase it is. Check it by machine: read the pitch of each note and which side is louder.
- **Leave the warnings of the fight alone:** what the player must hear to dodge (chattering teeth) is kept out of the music.
- **A roar inside a scene belongs to the scene:** else the next loop answers it with a riff in its first tick.

## Loudness

Fights -15.5 to -17.5 LUFS (the hydra since its second version -13 to -14.5: against the blows and voices of the game not tried), few enemies -20, places without beat -26 to -30, moments about -15, ritual from -30 up 3 with each gift. My raw mixes had too much bass, half the brightness, half the width of the records. A horde has more blows a second than the songs, on purpose.

## What may be shipped

- Our own music made with these: yes. Guitar, bass and drum recordings are CC0. The amp captures are under the GPL and the speakers come from a collection without a clear licence: **both are used as tools, never put into the repository or the pack.**
- His songs: never in the repository, not a second of them; only the numbers in `tools/sound/cards/`.

## Into the pack

`python3 tools/sound/pack.py` after `make.py`: 52 sounds, 14.5 MB, names `music.qol.score.*`, `score_data.js` and a copy of the conductor (never edit the copy). `soundscape.js` asks the game and obeys the conductor: loops by `playMusic`, moments and riffs by `playSound` with category music and a `min_distance` of 200, because a sound stays where it started. **Nothing was removed:** his four songs are the second choice of the switch, and they need his private pack; without it the tower and the fight were silent until now. Test: `soundscape_test.mjs`.

## Not known until the game plays it

How late `playMusic` begins, whether its loops have a gap, whether 13 MB are too much for his phone (lower quality first, then fewer strengths), how loud it is against the blows. Beds are meant for `playMusic` with `loop` (follows the player, obeys the music slider), moments for `player.playSound`.

## Tools for me

`fetch.sh` real band, 700 MB outside the repository · `dissect.py`, `listen.py` songs · `audition.py` amps · `real.py`, `metal.py`, `kit.py` instruments · `score.py`, `scores/` · `make.py` make and check · `look.py` pictures · `forward.py` near or muted · `theme.py` is the hydra's theme heard · `conductor.js`, `conductor_hydra.js` · `fight_hydra.mjs`, `fight.mjs`, `walk.mjs` · `whole.py`, `page.py`, `page_hydra.py` (one page for one boss: copy this one; no loop may bear the name of the whole track). All sounds take some 15 minutes on two cores; give names to make only a few.

## Tools we have tried, and where each fits

**One place:** every finding about music, voices, ambience or effects goes in this note, whoever makes it. A tool gets one row here. Work and its state stay in its task (T58 music, T60 voices, T33 radio).

**How far this goes:** one evening of first tries (2026-12-31) on calls for an animal, two ambient beds and four effects. Not a deep study. Judged by one pair of human ears where it says so, the rest by numbers; nothing played in the game. No hurry: finish the boss themes first, then go deeper type by type.

| For | First choice | Why |
|---|---|---|
| Boss themes, heavy music | the band of this note (`metal.py`, `real.py`) | real strings, amps and drums. Neither tool below was tried for it |
| Quiet themes, musical ambience | **Walzer** | a loop of 32 to 40 s from a few lines; the listener liked its ambients a lot |
| Nature beds (wind, night, marsh) | **Earshot**, under Walzer's music | textures learned from real recordings. Passed by ear |
| Steps, claws, wood, pick up | **Earshot**; Walzer for simple ones | passed by ear |
| Roars, anything long and loud | the recordings themselves: `beast.py`, or public domain ones slowed down | long warnings made with Earshot were turned down as "canned and synthetic" |
| Short or soft voices (call, snort, purr, pain) | **Earshot** is enough | four passed by ear, "decent enough to ship" |
| Checking without ears | **Earshot** `realness`, `describe` | see the warning below |

| | [Walzer](https://github.com/DominikScholz/walzer) | [Earshot](https://github.com/Leonxlnx/earshot) |
|---|---|---|
| What | music written as code, JavaScript with Rust | 922 sound designs as JSON recipes, plus models that listen; Python, processor only |
| Tried | 0.2.0, commit `45fb9de` | 1.0.0, commit `613c867` |
| Licence | MIT. Bundled sounds CC0, MIT or Unlicense: keep the notices of the MIT ones. Do not ship its Dirt-Samples | MIT. Learned from 692 public domain recordings, listed in its `CREDITS.md`; what you render is yours |
| Install | `npm ci --ignore-scripts` | a Python 3.12 environment with the extras `listen` and `measure`; models 1.1 GB, never into this repository |
| Run | `npx tsx scripts/render.ts <abs path>.music.js --wasm` | `earshot.make.make(recipe=..., out=...)`; `EARSHOT_OFFLINE=1` once the models are there |
| Watch out | very young: pin the version | its `llm` command sends the sound to an outside service: do not use it |

**Neither runs inside Bedrock.** Both make a file; the file goes in the pack.

### Lessons

- **Earshot does not play recordings.** It keeps numbers (56 bands and their levels) and draws fresh noise on them each time. In a short grunt nobody notices; in a roar of four seconds it is the first suspect for the canned sound: the same warning made from the recordings themselves passed by ear. For a roar take the recording: its credits list says where each came from.
- **Start from a real animal,** slowed 3 to 6 half tones, one in front and at most one well under it, laid on the timing of the clip. No saturation. A throat made only of sums was turned down every time, by two listeners.
- **Listen for damage in the source:** one free lion had holes eaten by a noise filter. That sounds synthetic before you touch it.
- **Alligator bellows** (Wikimedia Commons, public domain) are a living relative for dinosaurs, and clean.
- **A cry longer than its recording:** do not stretch it. Chain several cries of the same animal, each read at the speed that keeps one line of pitch, joined where the waves agree, under one swell. Only the first keeps its attack, or it is heard as a second cry. Do not level it hard: it turns into an engine.
- **To find what spoils a sound, change one thing at a time** and let an ear compare: as recorded, slowed, mixed.
- **Slow whole cries.** A cry cut short and dulled turns into a gust of wind.
- **Look for the voice inside the recording:** in one bear it only speaks from 2.3 to 4.6 s, the rest is air.
- **Earshot cuts the silence at the start:** put it back, or the call comes before the mouth opens.
- **Mix a well-known animal:** a dulled cow is still a cow.
- **Loudness by meaning:** the warning loudest, tender calls 4 to 5 dB under it.
- **The listening models tell made from real, not good from bad.** Twelve coded calls scored .10 to .55 and a real crane .99, but they preferred the call the listener disliked. Later they gave .81 and .92 to two warnings the listener called synthetic. Use them to throw out, never to choose.
- **Check the licence of each recording, not of the collection.** ESC-50 as a whole is non-commercial, each clip has its own: the 20 in the bosses' voices are all CC0 in its `LICENSE` file (checked 2027-01-01) and named in `QoL_RP/sounds/qol/boss/CREDITS.txt`. A new clip needs the same look.
- **Later:** a throat described by its larynx, mouth, nose and neck, so that another animal is other numbers. A first version exists outside the pack.
