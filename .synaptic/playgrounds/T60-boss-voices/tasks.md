# The voices of the bosses

**Goal:** the bosses' roars, screams and words as a layer of sound of their own: it goes with the music, neither pushes the other about, and nothing in it sounds like a machine. · **Owner:** him (taste, examples), me (the rest) · **Row:** T60 · **How the music is made:** [music pipeline](../../knowledge/building/music-pipeline.md)

## His order (2026-12-31, 21:00), tidied

Analyse four videos, above all the one with the subtitles, and make a separate sound system that goes together with the music, but neither should influence the other too much. It replaces the monster roars the bosses have now: instead of machine and generated, they should imitate these. Take very big inspiration from them, or iterate until learnt.

| Video | What it is |
|---|---|
| youtu.be/1AIQXqTHWmA | **Fiddlesticks, English, with subtitles** (10:02): the one that matters most to him |
| youtu.be/PjHeGQlcf-A | Bloodborne, Cleric Beast (1:23) |
| youtu.be/FT023IG28Gg | Bloodborne, Vicar Amelia (2:24); its maker writes that most screams seem pitched up rather than female |
| youtu.be/Uia0Gwm8rJc | Bloodborne, Orphan of Kos, screams alone |

He sent the sound of all four as files (2026-12-31, 21:31). They are not in the repository.

## Tasks

- [x] T60.1 The four as files
- [x] T60.2 Taken apart · `cards/voice_*.json`, `throat.py`, `life.py`
- [x] T60.3 Real material · EmoGator (acted outcries) and ESC-50 (animals, only CC0)
- [-] T60.4a First set, bent into shape · thrown away: "they all sound pre-generated"
- [x] T60.4b Second set, 111 cries, one actor for each throat · `cries.py`
- [x] T60.5 Room for both: his cries have no low end, and the music answers them with riffs instead of making way
- [x] T60.6a To listen: in the arena, with sliders for music, voices and thuds, and every cry alone
- [ ] T60.6b `(him)` He listens and names the bad ones (the page shows the name of each)
- [x] T60.7 In the scripts of the three bosses in place of the borrowed throats · `boss_voice_test`, all boss tests clean
- [ ] T60.8 A version of the pack, on his word or with the next one of T59
- [ ] T60.9 Audition the rest of the actors (3,600 of 10,700 heard) if one throat does not please him
- [x] T60.10 Real words (he said yes, 23:04): five lines, 16 takes, bodies 3 and 4 · `words.py`, `speak` in `boss_voice.js`

## Log

- [2026-12-31] The roars he heard in the soundtrack were synthetic throats of mine: taken out of the music the same evening.
- [2026-12-31, 21:31] The files. First set and the arena with sound the same hour.
- [2026-12-31, 22:09] "They all sound pre-generated as if for the first iteration of voices. I really want them to sound lively, like screeches." Second set from real performances.
- [2026-12-31, 22:35] A button to see the fights through the eyes of the fighters: in the arena.
- [2026-12-31, 23:04] Words: "fuck you", "I'll eat your guts hahahaha", "worm!" and two of my choice. Then: "After alfaro will spike and push all together".
- [2026-12-31] "Alfaro will push, just prepare." So **Alfaro makes the release, I do not.** (Before, I had misread that sentence as "afterwards we talk".) Voices, words and music are on main and ready as one version.

## Ready for Alfaro: 2.107.0

1. Everything is on main: voices of the three bosses, five lines of Humbaba, music of Babel and Humbaba with a switch.
2. `python3 tools/raise_version.py 2.107.0` writes the number everywhere and the text from `tools/NEXT.md` into the changelog.
3. Commit `2.107.0: music and voices`, push to main. GitHub tests, builds and publishes it.
4. Anyone else who raises the version on main before that publishes all of this too, only without its text: so raise it with the tool.

Rehearsed in a copy (2026-12-31): ALL GOOD, all mock tests clean, download 100.6 MB, of which about 17 are new.

**Not tested in the game.** What to listen for: T3.145 and T3.146 in the [game tests](../T3-game-tests/tasks.md).
