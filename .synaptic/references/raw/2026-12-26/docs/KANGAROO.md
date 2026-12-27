# THE KANGAROO (owner 2026-12-24 21:23). DISCUSSION ONLY, nothing built.
His words: tameable kangaroo that sits, waits, follows; crouch-interact puts the player in its pouch: a 3x3x3 room with indestructible netherrack-coloured walls, a pocket dimension, one per pouch, made the first time he enters. A walking shulker and home (beds, chests, furnaces). If it dies, the room is erased and everything inside (and in chests) drops from it. One wall block has a small opening: leaving puts you riding the kangaroo, head popping out of its belly; dismounting leaves it.


**Owner's go (2026-12-24 21:31): BUILD IT, next after 2.19.0.** Carrot for taming (for now). Each kangaroo has exactly ONE room, shared by any number of players; chorus fruit or anything else must never move a player from room to room; on death it drops everything stored inside and the room is cleared. No riding unless only the head can show (it cannot: invisibility hides the whole player), so no ride view.
## Feasibility
* Tame / sit / follow: built in (same as the alien pets). Easy.
* Crouch + tap to enter: script event. Easy.
* "One dimension per pouch": NOT possible. Custom dimensions are registered only when the world starts (Microsoft's tutorial). Instead: ONE pouch dimension with a separate room per kangaroo, far apart, built on first entry. Same effect for the player, and only as many rooms as used.
* Walls: two custom blocks, unbreakable and blast-proof (creative can still break them). Exit block = wall with an opening, tap it. Easy.
* Death: the script loads the room, drops every block and every container's items at the kangaroo, clears it. Doable. Losses: block states (facing, bed colour), a placed shulker box's contents. You inside at the time: thrown out where it died.
* Exiting: the kangaroo must be kept loaded (or its place saved and loaded) while you are inside.
* Head out of the belly: the weakest part. A rideable seat low inside a big kangaroo hides most of you; legs or arms may poke through. Cannot be judged without the game.
* 3x3x3 is 9 floor tiles: one bed takes 2.
## Open questions for him
Kangaroo size; where they spawn and what tames it; one kangaroo per player or many; do mobs/pets come in with you.

## Built (2.20.0, mock-tested only)
**Owner picked look A (2026-12-25). Its dimension is nicknamed 'langarooms' by him.**

`scripts/pouch.js`, `make_kangaroo.py`, `dimensions/pouch.json`, two wall blocks, spawn in savanna / desert / mesa. Crouch + tap to enter, tap the opening to leave. Looks A (in the pack), B grey with joey, C boxer: `design/*.mobspec.json`, preview `images/kangaroo_options.gif`. To switch: `make_kangaroo.py` spec("grey"/"boxer").
Limits: block facing / colours lost on death; flower pot plants lost; drops despawn after 5 minutes like any drop; beds in a custom dimension unproven.
