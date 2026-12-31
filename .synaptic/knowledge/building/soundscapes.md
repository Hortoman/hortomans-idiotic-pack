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

## Learnt

- The first mix was a brick: everything loud, no blow stood out. `make.py` now fails under 11 dB from middle to top.
- Seed 3 of the fight test found a fourth way in which the halves meet that had no music: the quiet cave played in the middle of the end. The test now forbids that.
- How distorted a song is cannot be measured by `listen.py`; three ways tried. I go by what he says.
