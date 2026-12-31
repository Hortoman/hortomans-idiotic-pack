# Soundscapes

Music and air for bosses and places, made from sums and noise: no recording, no sample. What and why, his words, rules: [soundscapes](../../.synaptic/knowledge/building/soundscapes.md).

| File | Does |
|---|---|
| `listen.py SONG` | listens to a song he sends and keeps only numbers in `cards/`: speed, key, brightness, how much it breathes, how loud it is over its length. `--truth` checks it on beats and keys that are known |
| `kit.py` | the instruments: filthy guitar, bowed string, choir, throat, breath, toms, bone, chain, gong, drips, wind, riser, boom, room |
| `score.py` | the palette (`Palette`, or `from_cards([...])` from his songs), scenes tied to a clip, one gesture for every event name of the game files |
| `scores/<name>.py` | one boss or place: `BEDS` (loops), `SCENES`, `WHEN` |
| `make.py <name> [sound ...]` | makes and checks: blows in their tick, no click at the seam, not flat, audible on a phone. Into `out/`, which git does not keep |
| `look.py <name>` | pictures of the sounds, for me: I cannot hear |
| `conductor.js` | decides in every tick what plays. No game calls; page, test and later the pack use the same file |
| `fight.mjs [seed]` | a whole hydra fight on the real scripts with the conductor listening |
| `page.py`, `page.html` | the listening page (`fight.mjs 16` first: that fight has nearly every moment) |

**The first score, the hydra's, was thrown away by the owner (2026-12-31).** `fight.mjs`, `page.py` and `page.html` were written around it and must be turned to Humbaba before they run again.

**A new one:** `node game.mjs <boss>` prints the clips and their events · start from `scores/mars.py`, palette and pulse from the cards of his songs · a scene for each change, a bed for each body · `make.py`, `look.py`, a fight test, the page.
