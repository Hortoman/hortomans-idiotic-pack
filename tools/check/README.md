# Checks on the finished files

They read the pack and change nothing. What the game itself does with it, none of them sees.

| Run | Asks | Needs | What it says today (2026-12-31, 2.103.0) |
|---|---|---|---|
| `python3 tools/check/client_lint.py` | does every name a client file uses exist: body, picture, clip, state, bone, material, property, variable, particle | nothing, 3 s | clean. **`handoff_check.py` runs it and fails on a fault** |
| `python3 tools/check/prove_client_lint.py` | does the check above catch what it says | nothing, 1 s | 25 faults put in, 25 caught. A new rule there gets its fault here |
| `python3 tools/check/clip_lint.py` | keys out of order or after the end, numbers that cannot be meant, clips without a length, faces off their sheet | nothing, 2 s | 3 clips, none a fault one sees: below |
| `uv run --with pillow python tools/check/texture_budget.py` | what the pictures take in memory, by kind, and the largest | pillow | 357.5 MB in 654 pictures |
| `uv run --with numpy python tools/check/draw_audit.py` | view boxes too small or too large, work off screen, clips always on, materials | numpy, half a minute | 10 animals at full scale with a view box smaller than their body: below |
| `uv run --with numpy --with pillow python tools/check/repainted.py NAME` | where a repaint landed, bone by bone; `--only` fails if it landed elsewhere | numpy, pillow | how to use it: [colour by regions](../../.synaptic/knowledge/building/colour-regions.md) |
| `bash tools/check/server.sh <pack.mcaddon>` | does the official server load the pack and summon every creature | **Docker**, 2 to 3 minutes | not run in this form: below |
| `king_harm.js`, a probe | what a script's blow takes on each difficulty, how far a shove throws, the king's real pace flat and uphill | **Docker** | run 2027-01-01: below |

Where there is no `uv`: `pip install` the library and call `python3`.

## What they found, not mended

**Real, worth a look in the game**
- **View box smaller than the body at rest, at full scale:** Baryonyx (the first body), Deinocheirus, Maip, Saurophaganax, Komodo, trilobite, uropygid, and Nyarlathotep's bodies 3, 4 and 6. The game stops drawing a mob when that box leaves the screen, so a tail or a head may vanish at the edge while it is still in view. **Worked out from the files; nobody has reported it.** The box is `visible_bounds_width`, `_height` and `_offset` in the model.
- The same for the figures (`still_`) of those animals.
- **357.5 MB of pictures** in all, against the 150 MB Microsoft names for a whole add-on on weak devices ([the budget](../../.synaptic/knowledge/building/performance.md#the-budget-of-one-animal)). 302 are creatures. The largest: the two sheets of the idling idiot on the screen (`qol_idle_smoke`, 14.5; `qol_idle_drink`, 12.3), then the sheets of Nyarlathotep, Humbaba and the hydra. Whether a phone holds them all at once is not known.
- `humbaba_dying`: 141 bones go on flying for 3.5 seconds after they have shrunk to nothing. Nobody sees it; it is only keys in the file. The same clip stands twice, for him and for his figure.

**False alarms, so that nobody mends them**
- Numbers over 2,000 in `humbaba_dying`: those same pieces, already too small to see. In `humbaba_phase2.run`, a drop of blood that spins six times.
- View boxes too small on animals drawn large and shrunk by the entity (ants, termites, jaekelopterus, megafauna, Therizinosaurus): whether the game shrinks the box too is not known here.
- View boxes far too wide (Humbaba, the beam, aliens, chupacabra, shrew, seagull): nothing disappears, they are only drawn a little more often.
- Work off screen: only the three bosses and the astronaut have it. Why is not written down; ask before taking it away.

## The server check

It takes the finished `.mcaddon`, summons all that is marked `is_summonable`, and ends with 1 when one is missing. Read its lines to the last: "Cannot place block outside of the world" is the script itself, asking with its first block whether the land is there yet; any other is news. The commands come from runs that worked here; **this script as it stands was only tried with a stand-in for Docker.** Whether a cloud session has Docker is not known: without it, the way in [Bedrock traps](../../.synaptic/knowledge/building/bedrock-traps.md), "The official server runs here".

## The blow of the king

`king_harm.js` is the script of a small pack of its own, loaded beside ours on the official server (`@minecraft/server` and `@minecraft/server-gametest`, both "beta", Beta APIs on). `scriptevent probe:king`, a minute and a half, or `probe:king shove` and `probe:king race` for one part, lines that begin with `KING`.
- **Damage:** if Easy, Normal and Hard take the same from `asked 10`, the game does not change a script's blow with the difficulty: in `claws.js` set `GAME_SCALES = false`. One word, nothing else. As it stands (`true`) it expects 6, 10 and 15: **so it was.** The heavy blow asks 10, 10 and 9.34 and takes 3, 5 and 7 hearts.
- **Shove:** the first should be near 7 blocks and lose nothing. Force 1 threw only 2 blocks, so `KING_PUSH.far` became 3.5.
- **Race:** flat between 5.7 and 6.6 blocks a second (a sprint is 5.6), uphill under 2.2. Read: flat 6.2, one up in 1 or 2 blocks 1.4, one up in 3 blocks 2.1. If not: `chase` and `hill` in `tools/looks_to_zoo.py`.
