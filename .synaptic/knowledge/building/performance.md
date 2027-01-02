---
description: "The budget of one animal (bones, material, sheets first), what a phone measured, and how to count real frames"
type: technique
status: active
updated: "2027-01-01"
tags: [building, performance, bedrock]
---

# Performance: the budget and how it is measured

## The budget of one animal

**The one place for these numbers;** the other notes link here. Bones, material and sheets first. Boxes and faces are the size of a file, not the speed of the game.

| In this order | Aim | Above this, ask why | How we know |
|---|---|---|---|
| **Bones**, moving or not | 70 | 90 | that a bone costs is *measured*: about .001 ms each, so 90 weigh as much as a whole plain body (.090 ms). The two limits are *our guess* |
| **Material** | `entity` wherever no texel is a hole | | *measured*: `entity_alphatest` was two thirds of the body, because it draws the backs too |
| **Sheets**, all coats and forms together | 2.5 MB | 5 MB | *counted*, width x height x 4. The limits are *our guess*, from Microsoft's [150 MB](https://learn.microsoft.com/en-us/minecraft/creator/documents/texturebudgets) for a whole add-on on weak devices. What a big sheet costs in time could not be read |
| **Boxes** | as many as the shape needs | 1,020 | *measured* from 510 to 1,020: nothing that shows. Beyond that nobody tried |
| **Faces** | as many as the shape needs | 2,550 | *measured* from 1,020 to 2,550: nothing that shows. Holes in the sheet neither, once the material has them |
| **Far body** | none for a new animal | | *measured*: a gain too small to see. The tool stays for herds |

One phone, one run, a made-up body; no real animal was weighed before and after. The old limits (350 and 430 boxes, 1,800 and 2,200 faces, 300 with holes) were a guess of ours, and the phone did not bear them out: do not cut a good shape for them. Fewer still helps the download, a scene with hundreds of animals, and whoever has to paint them.

**Weigh one animal:** `python3 tools/ik/live.py <folder> --weigh` (its model, clips and sheets in one folder): faces, bones, sheet, loops that jump. **Make it lighter,** when its moves are final: `tools/light/bones.py`, then `tools/light/plain.py`, both below; more ways: [lean bodies](lean-bodies.md).

**Who pays for a skin** (official pages, 2027-01-01; not measured): by the old rule everybody, as soon as the world opens, bosses never met included. Since 26.30 phones may load skins on demand ("Texture streaming" in the video settings); whether that covers the animals of a pack nobody says. Advice of the makers: under 100 MB of skins open to be safe, trouble seen above 200; under 800 picture files. Packing a PNG better saves download, never memory. Short sounds lie unpacked in memory; `"stream": true` reads them from the file. **`subpacks`** in the resource pack (`memory_tier` today, `memory_performance_tier` later) give weak phones other files of the same name: memory, not download ([page](https://learn.microsoft.com/en-us/minecraft/creator/documents/buildingsubpacks)); no sounds in them (reported silent). Several forms of one being: [one sheet, a body a form](lean-bodies.md#several-forms-of-one-being-one-sheet-a-body-a-form).

**Lighter files, counted on our own animals and sounds** (2027-01-01; no phone, and nobody has listened). What of it the release does by itself: [packed tighter](#packed-tighter-on-its-way-out-2027-01-01); palettes and sound are not touched, they change what one sees or hears.
- *Clips:* turns with one decimal, places and sizes with two: 32 % off the zip; also dropping keys that a straight line gives back within a quarter of a degree: 39 %, no joint off by more than half a degree. Strays add up along a limb: look at feet and fingertips. Smooth curves (`catmullrom`) are **not** smaller: each key carries its own words. The server's packer (`PackOptimizerConfigPath`) makes a plain zip, `.brpak`: no download saved, game 1.26.40 or later.
- *Skins:* PNG with a palette, which the game uses itself. With 256 colours or fewer the same paint at half the file (42 of 89 sheets); above, a third of the file but rare colours may go: by eye, skin by skin, and last of all. JPG loses the holes, WebP is in no list. Memory never changes.
- *Sound:* music stereo, `"stream": true`, Vorbis quality 1: 23 % less (quality 0: 37 %); voices mono, quality 0: 34 % less. From the first recordings. `load_on_low_memory` is dropped since 1.16.
- *Seconds to open:* a script notes `Date.now()` when it is read and again at the first `playerSpawn`; keep the last ones in a world property and show them on a form. Memory is on screen only in the beta or Preview; a script cannot read it.

## How it is measured

**The board works on an Android phone** (2.71.0, 2026-12-30): names the right way round, ten seconds counted in every row. The files of `@minecraft/server` 2.5.0 have every script call used here.

| What costs | Who sees it | Where |
|---|---|---|
| Our script loops | scripts | `ruler.js`, `/qol:diag` > Performance |
| Animals' own minds (walking, looking for a target) | scripts, only when a tick takes over 50 ms | world speed and longest tick, results of the hall |
| Drawing: boxes, paint, animations | only the device of whoever looks | the board of the test hall, on the zoo's [Tests island](../game/zoo-isles.md) |

**Counting frames.** Scripts cannot read the frame rate. An entity can: the client runs its `pre_animation` lines for each frame it draws, so a variable that adds up `query.delta_time` and another that counts give frames and seconds. An entity property says when to count and when to hold; digits are bars shown by `part_visibility`. The sum stays on that device: it reaches us in a picture, never in a script, a QR or a chat line.
- The device does not hear of a state that lasts a tick or two. So nothing may wait for one: the count starts anew at any change, and a column is written while it is measured.
- The counter must be near and in view. Whether the game updates far entities less often is not known.
- The board costs a little itself, the same in every row.
- `entity_alphatest` draws both sides of a face: a mirrored copy for the back would shine through the front.

**Milliseconds, not frames.** The board writes the time of a frame in tenths: 16.7 is 60 a second, less is better. Two costs add up in time, not in frames, and a whole frame a second hides a third of a body. A phone stops at 60 (Android players report it stays there even with "unlimited"), so whatever is faster than that looks the same: a thing is only weighed when it stands in a hall that is already past the ceiling, beside others if need be. An empty hall therefore shows neither cost nor heat.
**Reading from afar.** A camera of about 86 degrees (fitted on a player's picture): ten blocks away, one dot of our small letters is one dot of a picture sent by chat, and the names are lost. So at the end the board comes down before his eyes, five blocks away, and brings its own black ground. Chat lines lie over the left half for ten seconds: say nothing there when a picture is wanted.

**What else works at the same time.** The land outside the island is made as people come near; the hall waits for the piece in hand and stops the rest during a test (`holdTerrain`). Ants do not hunt or nest inside the zoo, so they are no measure of the ants outside.

**First figures, one Android phone, 2.71.0, "more and more" with the Baryonyx:**

| | empty | 5 | 10 | 20 | 30 | 40 | empty again |
|---|---|---|---|---|---|---|---|
| FPS | 59 | 58 | 51 | 43 | 39 | 35 | 60 |
| worst frame, ms | 36 | 30 | 45 | 41 | 38 | 80 | 24 |

The world kept 20 of 20 and our scripts 5 to 6 ms a tick: **drawing gives way first, not thinking.** Five big animals in sight cost nothing that shows, ten cost about 8 frames. Ten Diprotodon, by hand: 56 FPS. In time: 15.5 ms and a third of a millisecond for each Baryonyx, with the map on. One phone, one run: a guide, not a law. On 2026-12-30 the owner passed on that **Alfaro saw no slowing with 40 Baryonyx** (device, version and which body not known). It does not cancel the table: another device may simply have room to spare.

**First picture of the Automatic Test, a Pixel, 2.91.102 (2026-12-31).** One phone, one run, graphics "Deferred". Ceiling 17.0 ms, noise 3 %, a plain body .090 ms.
| Row | What it cost | So |
|---|---|---|
| MORE BONES | 96 more, all moving: +.117 ms a body (± .029) | about a thousandth of a millisecond a bone |
| BONES STILL | 96 more, none moving: +.086 (± .029) | **it is the bone, not the move.** Folded in 34 animals: 607, counting one body each (980 over their 51 bodies) |
| SOLID SKIN | -.060, two thirds of the body (± .026) | plain material for the 31 animals without a hole |
| MAP ON | no difference (-.5 of a whole frame, ± 1.7) | leave the map's pace alone |
| MORE FACES, MORE BOXES, HOLES, FAR BODY | under the noise | stop cutting faces to save drawing; no more far bodies: [the budget](#the-budget-of-one-animal) |
| BARE THINGS, GROUPS, FIGURES | under the noise; things a little dearer and groups a little cheaper, not proven | wait for the next picture |

BIG SHEET and ARRIVAL could not be read: the line of text lay over them. The board now hangs higher, and `lab_test` holds the measures of that picture. *Not measured:* what the two changes give on real animals, and how they look on a phone. The test body has 510 boxes and one coat; an animal with less skin in sight gains less.

**Two tools that came out of it.** Both change nothing one sees, and prove it.
- `python3 tools/light/plain.py <animal>`: may it wear the plain material? No texel with a hole in any coat, and, drawn in every move, never the inside of a box in sight. If yes, add it to `QoL_BP/solid.py`; `solid_test` then keeps it true. Pelican and shrew have no hole but lack a few faces that show. Ten on the list lack faces that no move of today shows (ant queen, termites, beetles, rhinos): ask again after a new move or a new pose, `solid_test` only watches for holes. A camera *inside* a box sees nothing of it with this material: look from a mount and from the grip of a scorpion.
- `python3 tools/light/bones.py`: bones no clip, dance, still, script or render controller names. `--cut <animal>` gives their boxes to the parent and stops if a corner moves. **Run it when an animal's moves are final:** a later move cannot use a bone that went. The body as it was stays in `tools/dance/whole`; the dance maker reads the limbs from there (20 of 20 dances came out the same), and a bone can be taken back from it.

**One version, not three.** Different packages only answer which change saved how much. For that the hall has a row for each question.

**A new question** is a line in `stepsOf` of `zoo_lab.js` and a name in `LABELS`, there and in `make_zoo_lab.py`; what the answer means goes in `reading` of `tools/phone_ruler.py`. A thing that is switched off for its row, like the map, is switched in memory and never saved.

**The Automatic Test: one button, about 9 minutes, one picture.** Fourteen rows of four columns: *old, new, new, old*. The change is weighed twice in opposite order, so a phone that slows down evenly weighs the same on both sides. For the made-up body (`make_cost_bodies.py`) the crowd is 40, 40, 80, 80, and nobody comes or goes: those who stand there change their build. The map is off, because it marks every animal. A row during which he looked away or the game stood still is done once more. Pixels may offer no screen timeout over 10 minutes, and no source says that the game keeps the screen on: he should be there when the sound plays.

| Row | Old | New | If new is slower | If it is the same | If it is faster |
|---|---|---|---|---|---|
| MORE FACES | 1,020 faces | 2,550 | `lean.py` first: Therizinosaurus, solifuge, arachnids | stop cutting faces; detail is free | |
| MORE BOXES | 510 boxes | 1,020, same faces | plainer bodies from afar, groups | boxes are free | |
| MORE BONES | 25 bones, 24 move | 121, 120 move | see the next row | moves and bones are free: stop thinning them | |
| BONES STILL | the same | 121, 24 move | it is the bone: fold bones | with MORE BONES slower, it is the *move*: fewer clips and formulas, thin the keys | |
| HOLES | sheet without holes | half of it holes | hair of fewer plates | plates for hair are fine | |
| SOLID SKIN | `entity_alphatest` | `entity`: no holes, backs not drawn | | leave the material alone | solid material for every body without holes: no look changes |
| HEAVY CLIPS | one clip, 24 channels, 120 keys | three at once, 72 and 2,952, the same move; our heaviest, a Baryonyx walking, has 80 and 2,211 | from afar one thin clip, and fewer channels in new moves | clips only weigh in the file: let new moves come | |
| 0 10 20 40 | so many plain bodies | | first figure: the ceiling. If the last is still there, the light rows say nothing | | |
| FAR BODY | full Diprotodon | its plain body | | not worth making for others | `far.py` for the other herd animals |
| BARE THINGS | 40 bodies | and 80 small boxes | being there costs: fewer things, whatever they look like | many small things are fine | |
| GROUPS | 40 bodies, 35 Diprotodon | 40 and 5 groups of seven | | groups only help the server | groups for three more animals ([large scale](large-scale.md)) |
| BUSHES | 40 bodies | and 200 blocks of two crossed plates | (of the whole hall) plants by hand, not by the hundred; plates before boxes | decor of blocks is free: plant | |
| MAP ON | 20 and 40 Baryonyx | with the map | the minimap is next | leave the map alone | |
| ARRIVAL | ten at once | one a second | | arrivals need no care | (longest frame) let them come one by one |

Let the tool read it: type the board into a file, one line a row, `MORE FACES: 28.1 40.2 64.0 45.1`, and `python3 tools/phone_ruler.py --read photo.txt`. It takes the noise from the plain readings of the photo itself, asks for three times that, says *cannot tell* when a pair stood at the ceiling or drowned in noise, and puts a whole Baryonyx together from the parts to see whether it comes out as measured. By eye: the two blue figures against the two yellow ones beside them. Under a tenth of a body nothing is worth doing.
`tests/lab_photo_test.mjs` plays the whole test with made-up phones (`RUNS=12 SEED=12 SHOW=mixed` for more of them and to see the boards). The rows of today: 1,509 verdicts over 156 pictures of 13 phones, none false. An arrival is only blamed for a frame over 80 ms: shorter ones come by themselves, and gave a false answer in 3 of 100 pictures. What it cannot say: anything about another phone, about animals close by that fill the screen, memory, or warming up over an hour.
**What others say, to be checked by it:** the community wiki has seen "no performance impact regarding bone count", boxes matter only by the thousand, "below 30" loaded entities is optimal ([page](https://wiki.bedrock.dev/meta/addon-performance.html)); Microsoft's modelling guide, second hand, says fewer bones and boxes help. Nobody gives a figure.
**Real animals hide what they are.** Beyond 14 blocks a Diprotodon is drawn with its plain body (338 faces, not 871), so in the hall it always is. Compare herds with the same number of heads.

**Which rows went out** (after 2.91.102): BIG SHEET and FIGURES, for HEAVY CLIPS and BUSHES. FIGURES drowned in the noise and BIG SHEET was hidden, so what a big sheet costs is still open. MORE BOXES, HOLES and MAP ON can make room for the next questions: a row takes 38 seconds.

**Five samples of colour hang over the board in the picture**, and only then (`make_tint_samples.py`, `showSamples`), so no row pays for them. Question P48: may an alpha have its own colours without a sheet of its own? Left half: painted as it should come out. Right half: one grey sheet, tinted by the game in zones. *A way works where both halves look alike.*
| | Way | Colours | Zones |
|---|---|---|---|
| 1 | `color` in the render controller, one controller a zone | any | made of bones |
| 2 | the same field, material `entity_alphatest_change_color` | any | one, painted: alpha 255 takes the tint, 4 keeps its paint, 0 is a hole |
| 3 | `minecraft:color` on the entity, that material | 16 dyes | the same |
| 4 | `minecraft:color` and `minecraft:color2`, material `entity_alphatest_multicolor_tint` | 16 x 16 dyes | two, painted red and green; no colour of the sheet stays |
| 5 | `overlay_color`, one controller a zone | any, laid over at half strength, so the paint flattens | made of bones |

Why five: the reference has the field `color`, but [others](https://github.com/GeyserExtensionists/GeyserModelEngine/pull/77) report that the game ignores it on animals of a pack (MCPE-183985; its page could not be opened) and tint with `overlay_color`. How the masked material mixes is [written down](https://github.com/MicrosoftDocs/minecraft-creator/blob/main/creator/Documents/material-files.md), and the 0, 2 to 4 and 255 are counted on the game's own sheets (sheep, tame wolf, leather horse armour). The official server takes the entity, but it reads neither skins nor tints: the drawing files are only checked for names and shape, and what a device draws nobody has seen. If only 3 works, an alpha can have one of 16 colours in one painted zone; if 1 or 2 works, any.

**What our scripts take, measured on the official server** (2026-12-31, a player made by the game's test tools, on a Mac under translation, so the order counts, not the figure; a phone showed 5 to 6 ms in the hall):
| Where | ms a tick | What it is |
|---|---|---|
| open land, standing | 1.4 (1.3 to 2.2) | spread thin, nothing over .3 |
| open land, walking | 2.4 to 3.7 | nearly all the map drawing new land |
| 46 animals in a herd | 1.6 | |
| the chicken jockeys' event | 2.4 to 2.8 | |
| zoo | 3.3, now 2.35 | its plan was worked out anew twice a second: 1.3 ms, now .17; every tenth tick went from 15 to 5 ms |

What is left in the zoo is the map looking again at what stands round the player, the price of being fresh; it was left alone.
**Two traps of the game's own profiler** (`script profiler start`, `stop`): it overcharges calls that take next to nothing (`system.currentTick` looks like 3 µs and is under .3), and it books the sleep between two ticks on whatever ran last. It tells *who calls what*; how long a loop takes only the pack's own clock tells, over 200 ticks. And the first loop after the sleep pays a tenth of a millisecond for waking up, whichever it is.

**Weight, counted on the package of 2.111.0:** 109.1 MB to download (2.110.0: 126.6), 340 unpacked, of which the structures are 160 and 1.3 in the zip. Skins 53.3, sounds 21.0, clips 18.0, menu pictures 5.9, bodies 3.9, scripts 3.6. **Pictures in memory: 348 MB:** Humbaba 112, Nyarlathotep 74, Ares 27, the two films of the idle hands 28 (`qol_idle_smoke`, `qol_idle_drink`; nobody has looked at making them smaller). 645 pictures of the package compared with the repository: none differs. Short numbers in the clips (`tools/light/short.py`, and `quad.py` writes so by itself) take 51 KB of text from each animal of the first family, but the zip squeezes noughts by itself: to the download it is nothing. What it does give on the way out: [packed tighter](#packed-tighter-on-its-way-out-2027-01-01). Memory only comes down with fewer or smaller sheets.

**Mojang's own ruler, without VS Code.** `python3 tools/phone_ruler.py --start` on a computer in the same network prints the line to type in the game's chat, starts the Automatic Test and writes each row's figures by itself, no picture at all: the hall says aloud what it measures (`[lab] ...`) when nobody but a computer asked for it (`scriptevent qol:lab auto`). It speaks the protocol of [Mojang's debugger](https://github.com/Mojang/minecraft-debugger). The device needs Settings > Creator > Enable Client Diagnostics; then come its frames, its render time and its memory. Tried with the official server (145 figures, no frames: a server draws nothing). The way a phone goes (the game calls the computer: `/script debugger connect <its address> 19144`) was tried with the official server too, a whole test long. **Never tried from a phone**, and no page says whether one can.

**Ways to spend less.** Counted on the files; the first picture above says which of them a phone notices.
- *A plain body from afar* (`tools/light/far.py`). On the phone the gain was too small to see, so none for new animals; those that have one keep it. The render controller chooses the geometry with `query.distance_from_camera`: same bones, moves and sheet, only the boxes that show. Diprotodon 330 to 180 boxes from 14 blocks, ants 95 to 60 from 8 and 12. No picture is added. Run the tool again after a new body, new moves, `looks_to_zoo.py` or `make_ants.py`. On a new animal, look at it from three sides: a chain of boxes (sting, feeler, leg) must keep every link, and left and right lose the same boxes.
- *Material `entity`* for a body with no hole in its paint: back faces are not drawn. Plates cut by a hole (hair, claws) need `entity_alphatest`, so the seven megafauna cannot have it whole. *An idea, not tried:* a render controller can give each bone its own material, so trunk and legs could be plain and only the hair keep its holes; whether two materials cost more than they save is a row for the test. Five more would qualify with a few texels filled in (the three aliens, kangaroo, seagull: 7 to 20).
- *`minecraft:conditional_bandwidth_optimization`*: moves are sent less often when nobody is near.
- *`scan_interval`* on every search for a target: 20 for the ants. The megafauna search for nothing, so there it saves nothing.
- *Moves without spare keys* (`tools/light/tidy.py`, after `looks_to_zoo.py`). The Therizinosaurus had a key every twentieth of a second: 584 to 206 KB, no joint off by more than .014 blocks. It also closes the moves that jumped when they repeat, and lets the kings blink while they walk. The engine of the seven already thins its own.
- *Fewer animals, not lazier ones*: standing costs the server what walking costs ([large scale](large-scale.md)).
- **New moves cost file size, and nobody has weighed it on a phone:** stops, rest and lying down took the clips of three animals from about 190 to about 380 KB each. The Therizinosaurus went the other way, to a third. Whether a phone notices either is an open question for the hall.
- *Faces nobody can see* (`tools/light/unseen.py` counts them): 24 of 871 on the Diprotodon. Not worth cutting.
- *Faces whose loss hardly shows, empty sheets, bones nobody moves* (`tools/light/lean.py`): 27 to 51 % of the faces for under 1 % of outline. How, what it must never touch (painted skin), and what did not work: [more detail for less](lean-bodies.md).
- *Paint laid closer on the sheets* (`tools/light/repack.py`): 45 animals, 53.1 to 36.4 MB unpacked, in the pack itself. `tools/light/same_paint.py <commit>` reads every face of every body in every coat and says that it shows the same. Those that would not shrink (four of the megafauna's bodies, Palorchestes, the small ants and termites) stay as they are, and so do the boss of Babel, the paintings and the test bodies. Old generators write the big sheet again: run it after them. To look at in the game: thin lines of a wrong colour along edges, since pieces now stand closer (the looks touched already on 46 to 82 % of their edges; the box animals keep their gap of one texel).

**Making land: the order and the pace (2.83.0, T43).** `rush.js`.
- *The order* (`rank`): the piece under the feet, then by the distance of its nearest edge, and what lies where he looks counts as up to 45 % nearer. `tools/rush_sim.py`: he waits, then walks off somewhere near where he was looking. How far he gets before the ground ends, mean and worst tenth, blocks: rows 0 and 0; square blocks with a Hilbert curve (what the server tool Chunky recommends, for its disk) 121 and 12; square rings 191 and 72; nearest edge 200 and 92; **ours 258 and 116**. More than 60 % leaves too little behind him. A simulation, not the game.
- *The pace.* The game stops a script after 3000 ms in one tick, not for being slow on average. While everybody in the world stands still and has agreed, a tick may work 220 ms (`BUDGET`), otherwise Mars does 200 commands a tick and the zoo what `system.runJob` allows. A step, a turn, a blow, digging or using something ends it at the next tick.
- *The reach* while still: Mars ten chunks each way in place of five, the four lands 256 blocks in place of 96. Only loaded chunks can be filled, so two extra ticking areas hold what lies beyond, and in the zoo the next tile loads while this one is laid. All let go when he moves.
- *Not touched:* animals and dioramas, 26 blocks in and 40 out. A new land maker uses `rank`, `rushNeed`, and `rushRun` or `rushJob`; nothing that spawns may.
- How much faster on a phone: not measured. On Mars the gentle pace is already heavy, so the gain there may be small on a slow device; in the zoo it should be large.

**Still things, official server on a Mac, 200 of each:** a custom block costs nothing that shows; a still figure 12 to 14 µs a tick, a thinking Diprotodon 23. Dropping components (push, breath, name, fire, knockback) shows nothing. What a phone pays to draw blocks is not known: no row of the test has them.

Related: [lean bodies](lean-bodies.md) · [large scale](large-scale.md) · [module map](module-map.md) · [testing](testing.md) · [Bedrock traps](bedrock-traps.md)

## Audit of the whole download (2026-12-31, 2.103.1)
His question: excess bulk, irrelevant things, conflicts, redundance.
- **Twice in the download:** 42 files, 14.7 MB, nearly all the zoo's copies of Humbaba. `shared()` in `tools/release.py` leaves copies out by itself and points the entity files at the first one; the repository keeps both, so no maker needs to know. 670 skins and models compared before and after: none differs.
- **No clashes:** no identifier twice, no missing skin, no entity without a body, no name twice in the language file.
- **Looks unused, is not:** dances (`animation.qol_dance.${clip}`), `humbaba_victim`, `menu/` signs, `hell_`/`tomb_` structures, `qol.gun.song*`: their names are put together in the scripts.
- **Left, his to decide:** (1) 76 of the 120 recipe files are the second and third try of the same recipe (`_b`, `_c`, `make_recipes.py`), kept because nobody knows which form his game takes. (2) The large skins with 256 colours each: some 25 MB less, but purples and greens of Humbaba go dull; my advice is no. (3) 63 MB of old films under `tools/`, not in the download. (4) ten merged branches.
- The poop worm (`worm.js`) and Nyarlathotep's worms (`nyar_worms.js`) are two scripts for one body, on purpose: one hunts for itself, the others obey the boss. They leave each other alone.
- **Asked again 2027-01-01, by program, over every picture, sound, body, clip and controller:** nothing of ours is out of reach. 66 signs, 264 clips and 189 sounds are named nowhere whole, and each is put together in a script. So what is old goes only by choice, never by a search.

## Packed tighter on its way out (2027-01-01)
`tools/light/squeeze.py`, called by `tools/release.py` on its copies; the repository keeps the originals. Without scripts and structures the download goes from 110.3 to 96.0 MB. **Memory does not move:** a skin takes width x height x 4 however well it is packed, so only fewer or smaller sheets help there.

| Kind | Before | After | How |
|---|---|---|---|
| skins | 57.5 | 47.9 | oxipng, without loss: read back and compared, the colour under see-through texels too. Pillow finds nearly nothing in the same files |
| clips | 19.5 | 15.7 | turns with one decimal, places with two, while no corner of any bone strays .02 blocks |
| menu pictures | 6.7 | 6.0 | as the skins |
| bodies | 4.2 | 4.2 | no blanks or noughts; no digit goes |

- **Why not one decimal for all:** a turn of .05 degrees at the hip is nothing at the knee and a lot at the end of a long limb. The tool puts every clip on every body that plays it, at its largest size, at every key and half way between. Bones with a long reach get a digit more. The bosses need it most.
- *Never rounded:* times, sizes, formulas, and what is held in the hand or worn on the head.
- *Keys that a straight line gives back:* only .02 MB more at the same limit, left out.
- *Each clip alone:* two that play together may add up. Nobody has looked at it in the game.
- Look at the figures: `uv run --python 3.12 --with pillow --with numpy --with pyoxipng==9.1.1 python tools/light/squeeze.py`; with `--prove`, a second program measures the clips again.
- **`weight_test`** fails when a kind of file, or all together, grows by more than 3 MB, or the pictures in memory by more than 10. On purpose: `SAY=1`, commit `tools/check/weight.json`, and say it in the changelog.

**One sheet for all coats** (`tools/light/one_sheet.py`, before the packing, also only on the copies). Coats of one animal share much paint: claws, teeth, eyes, holes. Each different piece goes once on a common sheet, and every coat gets a body that only reads elsewhere. Seven animals, 26.5 to 21.1 MB of memory and 1.4 MB of download; 62,922 faces read again, none shows another texel. Two coats win little (Canon 6 %), five win up to 41 %.
- Not taken: the animals with several bodies (Diprotodon, echidna: their controller already picks a body), the old box animals (a tenth of a MB each), and the bosses and skeletons, which need the owner's word.
- **Nobody has seen it in the game.** To look at: thin lines of a wrong colour along edges from afar, since pieces stand side by side.
- `looks_test` and `sheets_test` read the repository, not the package: what proves the package is the tool itself, which stops the release at the first face that differs.

## The Pantheon

Counted on the plan, 2027-01-01, before the three bodies of Ares came in (106 since 2.111.0), not measured on a device. 103 still bodies, 4,478 bones in all. They exist only within 22 blocks (gone beyond 28), 8 a second, by one loop; none while somebody is only in the test hall, so they are in no measure of it. Worst place along the walks: 22 figures, 1,671 bones, before the great forms of Humbaba; the museum's worst is 231 bones *in motion*. Standing on the ground between two walks it can be 2,203. By the phone's .001 ms a bone that is about 2 ms, moving or not. If a phone stutters there: lower `IN` and `OUT` in `pantheon_keeper.js` first.

## The zoo in islands

Counted on the plans, 2027-01-01, before and after by the same script; seconds on the clock of the mock (land takes 1.5 s to load), not on a device. Bones are those of the figures held in the worst place, and of them the ones a clip moves.

| Island | Fills | Figures | Bones in motion, worst place | Bones held, worst place | First step | All of it |
|---|---|---|---|---|---|---|
| **Before:** the zoo in one piece | 176,226 | 217 | 288, 13 figures | 1,887, 68 figures | 135 s | 2,349 s |
| Museum | 15,650 | 71 | 231, 8 figures | 1,554, 34 figures | 11.5 s | 211 s |
| Nature | 143,559 | none (32 living animals in the safari) | 0 | 0 | 46 s | 1,940 s |
| Games | 6,174 | none | 0 | 0 | 11 s | 98 s |
| Tests | 388 | 103 | 0 | 1,671, 22 figures | 2.5 s | 26 s |

Go to the Zoo leads to the museum: the first step there takes a twelfth of the time, and Nature is built only for who goes there. An island with nobody on it holds nothing. The museum's figures are 35 files in place of 73.

**The lamps** (2027-01-02, [why a list apart](../game/zoo-isles.md#the-light)): 403 rows in the museum, 71 in Games, 139 in Nature, 16 in Tests; some 3,600, 3,100 and 2,600 blocks, nearly all of them unseen light. Once they stand nothing runs but one look every ten ticks, only with somebody on the island, whether a piece still waits. What more light costs a phone is not measured; none of it moves or flickers.
