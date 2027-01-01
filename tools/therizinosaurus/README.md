# Therizinosaurus, king of the forest: one main look and three guests

**State: in the zoo files. Measured and drawn from those files, tried on the official server; not seen in the game nor on a phone yet.** `qol:therizinosaurus`, the old clawed one, left the pack on 2027-01-02; the three guests stay as [ideas](../../.synaptic/knowledge/building/kept-designs.md). `canon` is the third body (2026-12-31): hair in locks over a smooth body, a pouch that swells, eyes that shut. The one before is in [second round](archive/second-round/README.md), the seven of the [first round](archive/first-round/README.md) too: its female and young until they are redrawn on this body. The three guests are still those of the second round.

| Look | Leans on | Coats | Boxes, bones |
|---|---|---|---|
| `canon`, the main one | junglefowl and tragopan; hair after *Beipiaosaurus* | `a_jungle` (Bankiva), `b_tragopan` (Tragopan) | 449 seen of 577, 113 |
| `condor` | Andean condor | `a_condor` | 422, 43 |
| `cassowary` | cassowary; the weight of *Gastornis* | `a_night` | 394, 44 |
| `crane` | common crane | `a_grey` | 432, 53 |

`canon`: sheet 1024x624, 2.44 MiB a coat, 4.88 both. The limit for one animal is 5: a third coat does not fit.

## The moves of `canon`

| Clip | Seconds | Who plays it today |
|---|---|---|
| `idle`, `walk` | 12, 2.4 | by itself. The walk goes by the ground covered: 1.82 blocks a turn, so the feet hold at any speed |
| `run` | .9 | when he comes for you, and by hand. 4.36 blocks a turn. It goes by the ground covered, so the feet hold on the flat and uphill: `run=` in `looks_to_zoo.py` is that length |
| `warn`, `attack` | 5, 3.8 | when he defends himself, and by hand. The claws come down at 1.75 and 2.30 s; one blow hurts each victim once |
| `slash` | 1.2 | the quick slap after a heavy blow, and by hand. Also meant for under a rider; he cannot be ridden yet |
| `snub` | 8 | when you step back from his warning, and by hand |
| `soft`, `comb`, `wind` | 5.8, 4, 5 | the hand only |
| `turn`, `turnr`, `turnl` | 14.4, 1.2, 1.2 | the hand only. The last two are for a body the game turns 87 degrees a second; nothing tells the controller so yet |

**At scale 1 the eye is shut and the pouch full.** Lids, `wattle` and `puff` work by scale, so every new clip, dance or still must write them. `make_stills.py` and `make_dances.py` do; a clip by hand must too.

**How he defends himself:** `QoL_BP/scripts/claws.js`, from `KING` on; its test is `king_fight_test.mjs`. He starts nothing. In this order:
1. **Warning,** on the spot. Step back and he turns his face away.
2. **The shove.** Stay or hit him and he runs at you; the first touch throws you about 7 blocks and takes a heart at most. With a drop, lava or fire behind you it is only a nudge. Then he stands 3 seconds with his claws up.
3. **The heavy blow** for who is still there or hits again, when the claws come down. Hearts lost without armour: 3 on Easy, 5 on Normal, 7 on Hard (`KING_TAKES`).
4. **Two seconds** in which he does nothing: the way out. Who steps back and comes straight in again before his face gets, one time in two, a slap of half a heart, half a second after its first sign.

On the flat he is a little faster than a sprint (6.2 blocks a second against 5.6), uphill slower than who climbs (1.4 to 2.1 against 2.2): read on the official server with `tools/check/king_harm.js`, as the law in [mob motion](../../.synaptic/knowledge/building/mob-motion.md) foretold. The script decides and lands the blows; the groups `qol:hold`, `qol:chase` and `qol:chase_player` of his file only stand, run and look for you, and end by their own clock; `qol:flat` and `qol:hill` hold his pace, never both. Written by `guard()` in `tools/looks_to_zoo.py`: any other look gets it with `chase=`, `hill=`, `run=` and `health=`, but the script knows only this one. An animal of the zoo never defends itself, unless it also carries the tag `qolzoo_wild`.

**A clip he lacks:** a shove of his own (chest and forearms forward, half a second). Today the end of `run` and then `warn` stand in for it.

**His voice,** five calls made from public-domain recordings of real animals (among them a lion, alligators and a grizzly bear), closed by ear before they came in; not heard in the game yet. `calm`, `warn`, `snub` and `soft` are called by their clips (`sound_effects`), so they fit the jaw; `hurt` comes from `claws.js`. The calm call hangs on the idle, which turns every 12 seconds: `sound_definitions.json` lists it twice, four parts in five at volume 0, so that it is heard about once a minute.

## In the zoo

`python3 tools/looks_to_zoo.py therizinosaurus_canon`, then `tools/light/tidy.py look_therizinosaurus_canon` (it only parts the eyes: these clips come thinned), `QoL_BP/make_stills.py`, `tools/trim_sheets.py` (after the stills, which share the sheet), `tools/dance/make_dances.py add look_therizinosaurus_canon`, `tools/light/short.py look_therizinosaurus_canon`; then a [release](../../.synaptic/knowledge/building/release-steps.md). Hand: next move. Crouch and hand: next coat, and claws, tail and bill by chance.

**Pieces that change hands:** every set is in the model and the render controller shows one of each: `qol:look_claw` (`naila`, `nailb`, `nailc`), `qol:look_tail` (0 hanging: `setb_`, `cu`, `cv`, `ce`; 1 straight: `seta_`), `qol:look_bill` (0 pincers, 1 hook, 2 blunt). 36 animals from two sheets. How: [piece variants](../../.synaptic/knowledge/building/piece-variants.md).

**An old world:** the second round had three coats. The property still goes to 2 and the third is drawn as the first, so an animal saved with it wears a coat that exists.

## Look at this first in the game

1. One set of claws, one tail and one bill at a time.
2. Eyes open and pouch small, also when it dances and in the museum.
3. Left arm and leg: they use the texture of the right ones, mirrored.
4. Hit box 2.13 x 4.3: chosen by eye.
5. Several of them at once on a phone: 113 bones where there were 66.

## Real or made up

[Sheet](../../.synaptic/knowledge/science/therizinosaurus.md). **Real:** the arms and the three long claws. **From a relative** (*Erlikosaurus*): a tip of the snout without teeth, small teeth behind it. **Made up:** lips, pouch, crests, colours, the hanging tail, folded skin on the fingers, the threat, combing trees. The birds lend colours and traits; none is an ancestor or a close relative.

A true terror bird, or *Gastornis* itself, is kept for a family of its own: do not spend more of it here.

The models are drawn by a Python program that is not in this repository.
