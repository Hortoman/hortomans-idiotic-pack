---
description: "How to measure what the pack costs: which tool shows what, how to read it, and the way to count real frames"
type: technique
status: active
updated: "2026-12-30"
tags: [building, performance, bedrock]
---

# Measuring performance

**The board works on an Android phone** (2.71.0, 2026-12-30): names the right way round, ten seconds counted in every row. The files of `@minecraft/server` 2.5.0 have every script call used here.

| What costs | Who sees it | Where |
|---|---|---|
| Our script loops | scripts | `ruler.js`, `/qol:diag` > Performance |
| Animals' own minds (walking, looking for a target) | scripts, only when a tick takes over 50 ms | world speed and longest tick, results of the hall |
| Drawing: boxes, paint, animations | only the device of whoever looks | the board of the zoo's performance hall |

**Counting frames.** Scripts cannot read the frame rate. An entity can: the client runs its `pre_animation` lines for each frame it draws, so a variable that adds up `query.delta_time` and another that counts give frames and seconds. An entity property says when to count and when to hold; digits are bars shown by `part_visibility`. The sum stays on that device: it reaches us in a picture, never in a script, a QR or a chat line.
- Show the seconds counted beside the answer: about ten in a ten-second row proves that the row was in sight all the time.
- The counter must be near and in view. Whether the game updates far entities less often is not known.
- The board costs a little itself, the same in every row.
- `entity_alphatest` draws both sides of a face: a mirrored copy for the back would shine through the front.

**Reading it.** One row alone says nothing: compare with the empty hall of the same run. It is measured first and last, because a phone gets slower as it warms up; if the two differ much, let it cool and repeat. A phone that shows 60 at most hides small savings: look at WORST, or at the row with 40.

**What else works at the same time.** The land outside the island is made as people come near; the hall waits for the piece in hand and stops the rest during a test (`holdTerrain`). Ants do not hunt or nest inside the zoo, so they are no measure of the ants outside.

**First figures, one Android phone, 2.71.0, "more and more" with the Baryonyx:**

| | empty | 5 | 10 | 20 | 30 | 40 | empty again |
|---|---|---|---|---|---|---|---|
| FPS | 59 | 58 | 51 | 43 | 39 | 35 | 60 |
| worst frame, ms | 36 | 30 | 45 | 41 | 38 | 80 | 24 |

The world kept 20 of 20 and our scripts 5 to 6 ms a tick: **drawing gives way first, not thinking.** Five big animals in sight cost nothing that shows, ten cost about 8 frames. Ten Diprotodon, by hand: 56 FPS. One phone, one run: a guide, not a law. On 2026-12-30 the owner passed on that **Alfaro saw no slowing with 40 Baryonyx** (device, version and which body not known). It does not cancel the table: another device may simply have room to spare.

**One version, not three.** Different packages only answer which change saved how much. For that the hall has a row for each question.

**A new question** (another animal, another module) is a line in `stepsOf` of `zoo_lab.js` and a name in `LABELS`, there and in `make_zoo_lab.py`. A thing that is switched off for its row, like the map, is switched in memory and never saved.

**What costs: the button *What Costs* of the hall.** Eleven rows, one photo. Two compare a herd: 30 real Diprotodon against 5 and four `qol:far_herd` ([large scale](large-scale.md)), 33 heads; nearer than such groups are ever drawn outside, so they compare cost, not looks. Seven hold thirty copies of one made-up body (`make_cost_bodies.py`), and each changes one thing: 2.5 times the faces, twice the boxes, five times the bones, paint with holes, a sheet of 1024 in place of 128, back faces not drawn. The one that drops most below PLAIN BODY names what to save first. **A row at the top speed of the screen (60, or what the video settings allow) says nothing**: the device had room to spare. The big sheet asks what it costs to **draw** from one, not what all the sheets of the pack weigh in memory. Once answered, take the seven bodies out: the big sheet alone is 4 MB unpacked. Not run on a phone yet.

**Mojang's own ruler, not tried yet.** The Minecraft debugger for VS Code shows a client's frames, its *render time* apart from its thinking, memory, and the cost of each entity and system, once "Enable Client Diagnostics" is on in the creator settings. `/script debugger connect <computer> 19144` from the client. Written for Windows; the page says "across machines and across clients" and nothing about phones. [Page](https://learn.microsoft.com/en-us/minecraft/creator/documents/scripting/vscode-debugger).

**Ways to spend less.** Counted on the files; what each gives on a phone is not measured yet.
- *A plain body from afar* (`tools/light/far.py`). The render controller chooses the geometry with `query.distance_from_camera`: same bones, moves and sheet, only the boxes that show. Diprotodon 330 to 180 boxes from 14 blocks, ants 95 to 60 from 8 and 12. No picture is added. Run the tool again after a new body, new moves, `looks_to_zoo.py` or `make_ants.py`. On a new animal, look at it from three sides: a chain of boxes (sting, feeler, leg) must keep every link, and left and right lose the same boxes.
- *Material `entity`* for a body with no hole in its paint: back faces are not drawn. Plates cut by a hole (hair, claws) need `entity_alphatest`, so the seven megafauna cannot have it.
- *`minecraft:conditional_bandwidth_optimization`*: moves are sent less often when nobody is near.
- *`scan_interval`* on every search for a target: 20 for the ants. The megafauna search for nothing, so there it saves nothing.
- *Moves without spare keys* (`tools/light/tidy.py`, after `looks_to_zoo.py`). The Therizinosaurus had a key every twentieth of a second: 584 to 206 KB, no joint off by more than .014 blocks. It also closes the moves that jumped when they repeat, and lets the kings blink while they walk. The engine of the seven already thins its own.
- *Fewer animals, not lazier ones*: standing costs the server what walking costs ([large scale](large-scale.md)).
- **New moves cost file size, and nobody has weighed it on a phone:** stops, rest and lying down took the clips of three animals from about 190 to about 380 KB each. The Therizinosaurus went the other way, to a third. Whether a phone notices either is an open question for the hall.
- *Faces nobody can see* (`tools/light/unseen.py` counts them): 24 of 871 on the Diprotodon. Not worth cutting.
- *Faces whose loss hardly shows, empty sheets, bones nobody moves* (`tools/light/lean.py`): 27 to 51 % of the faces for under 1 % of outline. How, what it must never touch (painted skin), and what did not work: [more detail for less](lean-bodies.md).
- *Paint laid closer on the sheets* (`tools/light/repack.py`): 45 animals, 53.1 to 36.4 MB unpacked, in the pack itself. `tools/light/same_paint.py <commit>` reads every face of every body in every coat and says that it shows the same. Those that would not shrink (four of the megafauna's bodies, Palorchestes, the small ants and termites) stay as they are, and so do the boss of Babel, the paintings and the test bodies. Old generators write the big sheet again: run it after them. To look at in the game: thin lines of a wrong colour along edges, since pieces now stand closer (the looks touched already on 46 to 82 % of their edges; the box animals keep their gap of one texel).

What an animal may cost before it is drawn: [bodies](mob-bodies.md).

**Making land: the order and the pace (2.83.0, T43).** `rush.js`.
- *The order* (`rank`): the piece under the feet, then by the distance of its nearest edge, and what lies where he looks counts as up to 45 % nearer. `tools/rush_sim.py`: he waits, then walks off somewhere near where he was looking. How far he gets before the ground ends, mean and worst tenth, blocks: rows 0 and 0; square blocks with a Hilbert curve (what the server tool Chunky recommends, for its disk) 121 and 12; square rings 191 and 72; nearest edge 200 and 92; **ours 258 and 116**. More than 60 % leaves too little behind him. A simulation, not the game.
- *The pace.* The game stops a script after 3000 ms in one tick, not for being slow on average. While everybody in the world stands still and has agreed, a tick may work 220 ms (`BUDGET`), otherwise Mars does 200 commands a tick and the zoo what `system.runJob` allows. A step, a turn, a blow, digging or using something ends it at the next tick.
- *The reach* while still: Mars ten chunks each way in place of five, the four lands 256 blocks in place of 96. Only loaded chunks can be filled, so two extra ticking areas hold what lies beyond, and in the zoo the next tile loads while this one is laid. All let go when he moves.
- *Not touched:* animals and dioramas, 26 blocks in and 40 out. A new land maker uses `rank`, `rushNeed`, and `rushRun` or `rushJob`; nothing that spawns may.
- How much faster on a phone: not measured. On Mars the gentle pace is already heavy, so the gain there may be small on a slow device; in the zoo it should be large.

Related: [module map](module-map.md) · [testing](testing.md) · [Bedrock traps](bedrock-traps.md)
