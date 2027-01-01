# Soundscapes

Music and air for bosses and places, played on a real guitar, bass and kit that were given to everybody, through captures of real amps. No recording of anybody's song. What and why, his words, rules: [soundscapes](../../.synaptic/knowledge/building/music-pipeline.md).

| File | Does |
|---|---|
| `listen.py SONG` | listens to a song he sends and keeps only numbers in `cards/`: speed, key, brightness, how much it breathes, how loud it is over its length. `--truth` checks it on beats and keys that are known |
| `kit.py` | the instruments: filthy guitar, bowed string, choir, throat, breath, toms, bone, chain, gong, drips, wind, riser, boom, room |
| `score.py` | the palette (`Palette`, or `from_cards([...])` from his songs), scenes tied to a clip, one gesture for every event name of the game files |
| `scores/<name>.py` | one boss or place: `BEDS` (loops), `SCENES`, `WHEN` |
| `make.py <name> [sound ...]` | makes and checks: blows in their tick, no click at the seam, not flat, audible on a phone. Into `out/`, which git does not keep |
| `look.py <name>` | pictures of the sounds, for me: I cannot hear |
| `dissect.py SONG OUT.json NAME` | the song section by section, and `match`, the desk that lays its colour over a mix |
| `fetch.sh` | brings the real things (below) into `~/lab`, 700 MB, never into this repository. **Run it first**; for music alone `sh fetch.sh music`, without the voices (an hour less) |
| `real.py` | the strings, the amps (Neural Amp Modeler files, read here), the speakers, the drums |
| `audition.py` | which amp and speaker comes nearest to a song |
| `metal.py` | the band: guitars through one amplifier, bass, drummer, squeals, thunder; riffs written as words |
| `conductor.js` | `tower` (Babel, by enemies and floor) and `rite` (the summit). No game calls; page, test and later the pack use the same file |
| `cast.py` | voices of the bosses: see .synaptic/knowledge/building/boss-voices.md |
| `roles.py` | voices of the bosses: see .synaptic/knowledge/building/boss-voices.md |
| `life.py` | voices of the bosses: see .synaptic/knowledge/building/boss-voices.md |
| `beast.py` | voices of the bosses: see .synaptic/knowledge/building/boss-voices.md |
| `cries.py` | voices of the bosses: see .synaptic/knowledge/building/boss-voices.md |
| `throat.py` | voices of the bosses: see .synaptic/knowledge/building/boss-voices.md |
| `words.py` | what Humbaba says: see boss-voices.md |
| `forward.py SOUND...`, `theme.py` | does a mix stand in front or behind a blanket; is the hydra's theme still heard |
| `conductor_hydra.js`, `fight_hydra.mjs [seed] [player] [lazy]`, `page_hydra.py`, `page_hydra.html` | the same for the pale hydra: who plays when, a whole fight on the real scripts (`7 late` is the one on the page), its listening page |
| `fight.mjs [seed] [player]` | four gifts, waking, fight and death on the real scripts with the conductor listening, then crowds in the tower |
| `whole.py`, `walk.mjs` | everything end to end as two mp3: the ritual and fight, one walk up the tower |
| `page.py`, `page.html` | the listening page (`make.py babel`, `make.py humbaba`, `fight.mjs 1` first) |

**A new one:** `node game.mjs <boss>` prints the clips and their events · start from `scores/humbaba.py` (a boss) or `scores/babel.py` (a place with enemies), palette and pulse from the cards of his songs · a scene for each change, a bed for each body · `make.py`, `look.py`, a fight test, the page.

## Whose work it stands on

- Emilyguitar, Pastabass, Big Rusty Drums by Karoryfer Samples (D. Smolken): CC0 or free for any use, [sfzinstruments](https://github.com/sfzinstruments).
- Amp captures by the contributors of [NAM_models](https://github.com/pelennor2170/NAM_models), GPL-3.0: tools only, not redistributed.
- Speaker responses collected in [Speaker-Cabinets-IRs](https://github.com/orodamaral/Speaker-Cabinets-IRs), licence not stated: tools only, not redistributed.
