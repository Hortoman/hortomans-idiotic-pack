---
description: "How music for bosses and places is made here: his songs as inspiration, scenes that fit the ticks of a change, loops between them, and what the game can and cannot do"
type: playbook
status: active
updated: "2026-12-31"
tags: [building, sound, bosses]
---

# Soundscapes

**His order (2026-12-31), tidied:** develop a way to generate soundscapes for bosses and areas for myself, with his inspirations, meant so that some parts are used in crucial moments, fit and timed. The message broke off after "time to". Tool: [tools/sound](../../../tools/sound/README.md). Task: [T58](../../playgrounds/T58-soundscapes/tasks.md). **Nothing of it is in the pack yet.**

## The idea

- **Scene:** one sound for one clip of the game (waking, a change, the fall, the end), exactly as long as the clip. It asks the game files in which tick the roar falls. A move drawn again: make the sound again, it fits again.
- **Bed:** a loop for each body, or for a place. The scene covers the change from one to the next.
- **Conductor:** bed until something happens, scene from its first tick, next bed when the clip is over. A clip that ends early (all stakes out) cuts its scene.

## Rules

- **His songs come first: no songs, no soundscape.** He wants music in the style of songs he gives, analysed deeply (2026-12-31). Without the files, ask for them; do not make something of my own taste.
- **They are inspiration, never material.** `listen.py` keeps numbers only; no riff, no melody, no audio in the repository.
- The pulse is a whole number of ticks, the nearest one to the speed of the song.
- **Before the greatest blow, a hole:** 3 to 5 ticks without anything. It costs nothing and makes the blow twice as big.
- The music says what the screen says: in the climb the heart doubles twice, so one hears how much time is left.
- Places have no beat and are 9 dB quieter than fights.
- Low notes alone are nothing on a phone: `make.py` measures what is left above 250 Hz.

## What the game can and cannot do

- A sound cannot start in its middle, and two sounds are never exactly together. So nothing depends on either.
- Beds go through `playMusic` with `loop` (follows the player, music slider), scenes through `player.playSound`. **Not known until it is tried:** how late `playMusic` begins, and whether the loop has a gap.

## From a song to a soundscape

1. `dissect.py` cuts the song where it turns into something else and writes for each part: speed, loudness against the loudest, 16 numbers of colour, width, how much stands out, blows a second, how long notes are held, how much rests on the lowest note.
2. Read the **build**, it is what one recognises. Raining Blood: fast, thin, little bass, twice the low blows. Blood and Thunder: never louder or softer than itself, all on the lowest string. Repulsive: long wide chords. Through Silver in Blood: five minutes from nearly nothing to everything, drums first; then it breaks down to a slow end.
3. Write riffs of my own in `metal.py` (one word for each sixteenth).
4. `DESK` lays colour and width of the song over my mix, as who masters a record does with a reference. `make.py` prints the comparison with the song.

## Learnt

- **Guitars:** a whole part goes dry through ONE amplifier and is played twice. Single finished notes put side by side sound like a toy.
- Without the desk my mixes had too much bass, half the brightness and half the width of the records.
- A denser horde than the songs is on purpose: more blows a second, same colour.
- A change of a loop at any other place than the end of a bar is heard. The game counts in ticks, so a bar is a whole number of them (26, 28, 37), the beat need not be.
- Measure against what the script did, not against the clip table: the made-up ritual showed it for all scenes.

- The first mix was a brick: everything loud, no blow stood out. `make.py` now fails under 11 dB from middle to top.
- Seed 3 of the fight test found a fourth way in which the halves meet that had no music: the quiet cave played in the middle of the end. The test now forbids that.
- How distorted a song is cannot be measured by `listen.py`; three ways tried. I go by what he says.
