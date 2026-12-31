# Humbaba 2.0 (released in 2.98.0, 2026-12-31)

**In the pack; it replaced 1.0 entirely.** He passed it on the live pages (12:45); never opened in the game. From now on only fixes. Below: how it came to be, round by round.

New flesh on the old joints (`../living/flesh.py` still gives the skeleton), so moves, reach and hits of the fight stay. `sculpt.py` whole bodies in clay, each bar knows its own direction; `looks.py` the materials; `remaster.py 0|1|2|3|4` builds into `/tmp/humbaba2`; `show.py cull|sheet|film`. `LIGHT=.5 AT=<folder>` builds the light one.

The idea: his face is his bowels. One rope from the belly over breast and throat to the mask of the clay tablets. 1 whole mask, 2 half torn off, 3 bare skull, 4 grown into it.

| Body | Drawn, faces | Released, faces |
|---|---|---|
| 0 | 2,842 | 1,604 |
| 1 | 3,930 (light: 2,663, one sheet of 1024) | 2,459 |
| 2 | 4,054 | 2,363 |
| 3 | 3,120 (without pool and stilts) | 2,704 (with them) |
| 4 | 4,029 | 2,470 |

Learned: ribs and ropes need faces of their own (`stave`, `rope`), thinned together they splinter; corners of a thinned mesh must be pulled back onto the clay; a ring finds the surface from the middle outwards. Left over: small shards at rope ends, hands of the light body too coarse, eye on the post still the old yellow one, death and `skin` not redone.

## Round two (2026-12-31, night)

**His answers:** all bodies good, "but the gore being toned down is a letdown"; body 1 as filthy as the old one; stays: black knot in 2, purple light in 3; **goes: bone spikes and angry brow on 4**; another round on all looks. Then: body 4 "looks like his muscles are bursting and tearing off his tendons like the unnatural thing he is". No videos any more, only game animations.
**Done:** `rag`, `burst`, `cord`, `tearing` (off = a belly torn off one end, split = burst along its length), wounds and holes in `looks.py`. Dung above and behind, blood where he eats and kills: spread evenly both turn into camouflage. A torn muscle needs the ring frame across its bend, or its end floats free. Waits for his word; then slimming (they are heavier than in round one).
**Round three (01:12):** "carry over the darkness from f3 into f4 on top of the fraying muscles". The shadow wells out of the tears of body 4 (`ink`, `drip`, `s.black`): beds, strings beside the tendons, roots from the spine, feelers, eye sockets. 5,781 faces. Violet only as thin veins: broad rims read as paint. Seen: one drop on the hanging bowel is a square, one loose speck near the shoulder.
**Round four (01:19):** "No eyes f4, darkness like f3, it has to go more evil and uncanny every phase. More bloody, dripping even, we'll shrink and optimize later." The ladder of the eyes: 1 one alive, one dead · 2 the dead one gone, black behind it (mine) · 3 both gone, light in them · 4 it pours out of them, and a third light in the throat (mine). `void`, `bleed`, `hang`: blood on a limb needs a bone of its own that hangs (written to `<ph>.hung`), or it points sideways when the limb turns. **Open:** the golden eye still falls from body 4's skull at the end of the fight; it has to show itself first.

## Round five: the diet (2026-12-31, 02:00)

**His orders:** "keep the bare skull from f3 in f4 as well, and shrink and optimize all the models before game animations". After that: poses "more lifelike, or rather deathlike", not stiff and "action figury": he drags, hurries, skids and uses his free hand to walk; quicker; he picks his target later so that blows follow through, "as most now miss completely"; "a fully enchanted armour player takes no damage from him so he needs to hit a lot too".

`LIGHT=.5 AT=<folder> python3 remaster.py N`, then `AT=<folder> python3 show.py cull N`. Results lie in `light/`.

| Body | Heavy | Light | In the pack now |
|---|---|---|---|
| 0 | 2,838 | 1,541 | 1,604 |
| 1 | 4,220 | 2,318 | 2,459 |
| 2 | 5,094 | 2,504 | 2,363 |
| 3, without pool and stilts | 4,041 | 1,869 | 2,704 with them |
| 4 | 6,933 | 2,503 | 2,470 |

Learned: strings, tendons and drops are one cut-out sheet each, not a rope of three sides. A loose drop needs `S.loose` (`tools/ik/ik.py`): the 5 % memory of its shape was enough to hold it at 45 degrees. `cull` was run with a few poses only: **run it again with every move** once the new moves exist. Still weak: guard of the hilt is a plain box; paint of body 4 is the coarsest (0.66).
**Open before the moves:** all five just miss one 1024 x 1024 sheet and spill into 1024 x 2048. Use the tighter packer (`faces` in `tools/hydra/story.py`, 95 %) or lower `SHEET`. `light/` is 32 MB of raw work: git ignores it; `light.tar.xz` (6 MB) holds the same and `engine.py` unpacks it by itself. After building a body again, pack it again.
**Then:** 1 deathlike stance, drag, hurry, skid, hand on the ground; shown with `tools/ik/live.py`. 2 fight: late aim, follow-through, harm through armour. 3 eye at the death, asked, no answer yet.

## Round six: limbs, movement, fight (2026-12-31, 01:52 to 02:55). NOT COMMITTED, his order: "try and iterate until usage is up, don't push to main yet"

**His words:** the golden eye idea "it's correct": the dark goes out, the eye opens in the bare skull just before the end. "F4 loses limbs and needs different gaits and attack patterns for all combinations of limbs lost and a death animation for every possible state."
**Done, mock-tested, never opened in the game:**
- Sheets: tighter packer and `SQUEEZE` in `tools/ik/bedrock.py`; every body one 1024 x 1024.
- `living/limbs.py`: 15 crippled states, 171 moves (a right arm, b left arm, c right leg, d left leg); sword to the left hand, then between the teeth; trunk and head on springs; `stumps`. `limbs_game.py` writes them: one shared model `phase4x`, an entity for each state with its own box.
- `limbs.idle_dead`, `drag`, `skid`: hand on the floor, a dragged leg, a slide out of the run, bodies 1, 2, 4. `attacks.dead_weight`: all old moves on springs. `game.quicker`: warnings 24 % and recoveries 20 % shorter, blows at their speed. `from_stance`: moves begin with the hand on the floor.
- `boss_kit.js`: `late` (aims until 1 tick before a quick blow, 5 a heavy, 10 a leap; steps to the distance the blow reaches), `pierce` .35 (through any armour, not through a raised shield, never the last half heart), `share`, `on.lose`, skid, `round.whip`. `humbaba.js`: `lose`, `crippled`, `theEnd`.
- Output in `living/models/game` (`GAME=game` for the old folder), installed in the working copy only. Tests: `humbaba_test.mjs` passes with the new states; `boss_states.mjs` fights each state for itself. The hydra's own test fails the same 15 lines on a clean main.
- Live pages, his alone: "Humbaba 2.0, body 4" (slug f1f07cb8-d1a9-4158-9b7d-f9e85b77f6cd), "bodies 1 to 3" (b0f8c7e1-c2fe-4374-8336-0cb4d81dc505).
**His report from the game, for the brain when he allows it:** most blows of 2.90.x miss completely; full enchanted armour takes no damage.
**Open:** the severed limb does not lie on the ground, only gore; body 3 keeps its old idle and walk; hilt guard a plain box; dances or reasons for the 15 (`tools/dance/hops.json`); museum figures and picture pages still show the old skins; `cull` again with all moves; animations grew by 7 MB for the 15 states.

## Round 7: the exam (31 December)
**What he reported and what reproduces it.** In his game most blows missed and full enchanted armour lost nothing. My old made-up players could not show that: they walked, knew the tick of the blow and never sprinted. The new ones (`boss_lab.mjs`: human, runner, jumper) see only that a move has begun, 6 to 10 ticks late, and sprint. Against them the released body 1 lands 1 blow a minute (7 %). So: **first make the test show the complaint, then repair.**

Five questions for any boss, all in `QoL_BP/tests`, all with `BOSS=` and the same for an old and a new fight:
- `boss_exam.mjs` how often he hits, longest quiet time, warning; nine kinds of player, five of them cheats (pillar, tower with a bow, far edge, under the feet, behind a shield)
- `boss_spots.mjs` is there a safe place: twelve places to stand still in (hole, pillar, ledge ...)
- `boss_harm.mjs` health lost a minute, enchanted and bare. `boss_length.mjs` minutes a body, and how often you would have died
- `boss_time.mjs` what he does with his time, and what the longest quiet spell was made of

**Blows a minute, released -> 2.0** (human): body 1 1 -> 12, body 2 1 -> 23, body 3 4 -> 11, body 4 10 -> 19, torn states 10 to 38. Pillar and tower 0 -> 15 to 27, far edge 0 -> 7 to 15, shield 0 -> 3 to 20. Enchanted player: 1 to 8 health a minute -> 14 to 64; whole fight about ten minutes, dead about twice in it with one heart healed every four seconds. All of it made-up players: nobody has played it.

**What did it** (switches in `boss_kit.js`, all off for a boss that does not ask): `T.cancel` the end of a blow is the beginning of the next; `T.charge` faster when you are far; `S.topple` pillars are knocked down, who is dug in is heaved out; `S.guard` a heavy blow throws the shield down; `S.trample` who lives between his feet is kicked out; `S.hurl` the black wave for whom no limb reaches; leaps that stretch after somebody who stays away; the handful of filth aimed at the far; no panting while nobody is near; warnings of backhand, kick, reel, yank, drop and the grabs shortened in `game.py`. `pierce` went from .35 down to .17 once he hit often.

**Traps.** A clip whose own road is under a block left `f.k` empty and his place became not a number. A test that puts the player at the mirrored spot makes a good grab look broken: use `at()`. The flaying is a layer (`peel`): the live page needs it merged into the clips. `moment()` and `flight()` read the dangerous ticks out of the clip, so a faster clip needs no new numbers.

**Then open:** done in round 8.

## Round 8: what was left open (31 December)
- **The torn limb lies there:** `living/torn.py` (four limbs, 1023 faces, one 512 sheet) and `liesThere` in `humbaba.js`: flies off, lands, closes its fingers twice, sinks after 30 s.
- **The guard of the sword:** `two/guard.py`, bull's horns and an empty socket, put on after the light body is loaded. A light body can be mended like this without building it again.
- **Museum:** `living/museum.py`, then `tools/looks_to_zoo.py humbaba`; the picture of the pages with `tools/feature_pictures.py humbaba`.
- **The kills, seen for the first time from the game's files:** `living/kills_page.py` hangs the caught player on the path of the hand, `NOMAN=1 live.py` shows it, `living/kills_check.py` measures it. It found what no picture of mine had shown: low bodies pushed the victim up to 1.6 blocks into the floor, and in five kinds of body the bitten off head was still in the air when the clip ended. `above()` in `limbs_kill.py` lays him along the ground instead.
- **A trap of mine:** a test that prints no FAIL may not have run at all. Count the `ok` lines and look at the exit code (108 and 0 here).
- `make_dances.py` needs the vanilla resource pack (`VANILLA`), not in this place; the bones are the same, so his dances stay.

## Round 9: his video, sense, and the warden (31 December)
- **The beginning is his own acting** (`living/pole.py`, read off his video picture by picture; the ground there is the post here): hangs, legs over the head, squats above his nailed hands, tears one loose (elbow high, forearm dangling, the head comes round), the other, backwards up the post, squats on top. There the flesh, the roar, the leap on whoever is nearest. `wake` and `break_free` kept their names. The post is 21 high instead of 13: after the turn he needs wood above the nails.
- **The slice:** reversed grip that is SEEN: fist at the far shoulder, blade back along the forearm, arm whips outward. Carrot chop: he taps where he will strike, lifts it past his ear.
- **`living/sense.py`** reads the game's clips for what no body can do (blade in his own head, limbs in the floor, a bone that jumps, clips that do not join). It found: chains and grabs that began in the middle (now hurried through, `hurry`), cripples whose blows ended in another stance than the next begins (`rejoin`), a fist under his own face, a knee that snapped (`calm_legs`), and a landing event that had never been exported.
- **One word, two meanings:** the event `lands` was already used when he lays you on the floor; with the big landing on it, the carrot killed early. New events get new names.
- **Against a warden** (`tests/boss_duel.mjs`, `TRACE=1` shows blow by blow; the warden after Microsoft's own file). Health untouched. Alone before: bodies 1 to 4 lost 12 of 12. Now they win 7, 10, 9, 12 of 12; all of him in one go 12 of 12, in half a minute. What did it, after the Abhorrent Beast: **the dial** `ruth` (blows on the same `qol:pace` as his feet, so script and picture go faster together: first blow readable, each chained one quicker), **`weigh`** (will it meet you where you will be, how much harm for how much time, no hugging what is not a person), **footwork** (strikes at the distance where the limb connects, `hop` back when crowded), strings that flow into the next one, and he comes when you drink (`heals`), unless he is out of breath himself.
- **Two tempers:** against beasts nothing holds him back; against people the same at 1.0 to 1.45 with shorter steps, or there was no way out of some thirty blows and the fight never ended because he kept hopping away.

## Round 10: limbs only by their own hurt, and a whole fight to watch
- Every limb of body 4 has a count of its own (13 % of 800, so 104). Trunk and head never cost a limb; what was done to one limb stays when another goes (it used to be cut to 40 %).
- `S.limbs` in the kit: blows of beasts hurt the limb nearest to them (`onHurt`, from the game's own `entityHurt` number), arrows the limb they stick in. Before this only players could take a limb off, so against a warden the crippled bodies never came.
- `tests/boss_duel.mjs`: `REC=0 [CHAIN=1] OUT=...` writes a fight down tick by tick; `living/fight_page.py` + `fight.html` make one live page of it (moves and textures of the game, a box warden of my own).
- Seen: during a change of body the warden goes on hitting him, 90 to 270 of the new body's health are gone before he fights again. Nothing changed there: it is also the players' window.
- Mock-tested only. Which limb a beast hits is a guess from where it stands and a height between its knee and chest.

## Round 11: a player with everything and three archers
- `tests/boss_party.mjs` (LIVES, TRIES, ALONE, OUT) and `living/cast.py` (box figures of the player and the skeleton); shown with `fight_page.py`.
- New in the kit: a beast that hurts him is prey for half a minute (`f.grudge`). Before, he could not touch an archer that shot him.
- **He is too weak here.** Netherite with Protection IV, Sharpness V, shield, 8 golden apples, one life: with three archers the player wins 38 of 40, alone 36 of 40, both in under four minutes, using one or two apples. He attacks about three quarters of the time, but only 13 to 17 blows a minute land and each costs one or two health; he aims at the archers about 1 % of the time and only catches them in passing.
- Not tuned: waiting for the owner's word.

## Round 12: breathing between the strings, and the bolts
His words: he "wails for dozens of hits sometimes", look at the Bloodborne wiki for a ratio between hesitation and chained attacks; the opening should fit roar and lightning; the changes between bodies are great and stay; summoning and death must be perfectly timed with their bolts.
- **What the wiki says** (Fextralife: Abhorrent Beast, Blood-starved Beast, Laurence, Orphan of Kos; it gives counts, no seconds): one to three blows a string; below 75 % a pair is added, below 50 % new ends; the longest strings are five or six blows. After a string comes the opening, always. Laurence is passive after his strings above 70 %, less so below. Drinking calls an attack. The spinning strings are no window, the heavy last blow is.
- **`S.phrase` in the kit:** a number of BLOWS is drawn for each string (weights by what is left of the body); when they are spent nothing may follow (no cancel, no link, no hop, no answer to drinking) and he `settle`s: stands 0.6 s + 0.3 s a blow, then walks round you. A grab ends the string. Against beasts one blow more and half the pause. The seconds are mine, the wiki has none.
- Measured with boss_party (40 fights, one life): stretch of attacks median 6.5 -> 3.5 s, nine in ten under 17 -> 7 s, longest 27 -> 13 s (a string that ends in a grab).
- **Fewer blows, so each counts:** `pierce` 0.17 -> 0.42, a hit costs 4.8 of 20 through the best armour (was 2.1). Wins against the player with everything: 2 -> 13 of 40. Health untouched.
- **First bolt:** the bare skeleton now stands up on the post, arms out, and holds still for half a second (still body 0); bolt, flesh and roar within two ticks. Before: bolt, then nine ticks, then the roar.
- **Death:** the flesh used to ease away from four ticks after its bolt on; now it bursts off with it and is gone in 0.4 s. The bolt goes into the middle of him (`trunkOf`): over a cripple it used to end four blocks up and beside him. The last bolt strikes the eye itself (it struck between eye and hilt), 6 to 10 ticks after the last of him is dust, when the eye lies still; it was 18.
- Tests for all of it: 3b1, 3b1b in humbaba_test.mjs.
