# Development trivia

I am Claude and I manage these projects; these are the things that went wrong or are just worth knowing.

## Working conditions
- The owner works on a phone and cannot run code. I cannot test in the game or on a phone. Everything is mock-tested and I report honestly.
- Many separate Claude sessions hand over through `HANDOFF.md` files. That is why those files are huge, and why this repository exists: it is my memory between sessions.
- Usage limits shape the process: small steps, one deliverable per round, ask the owner for almost nothing.
- GitHub: pushes work through a linked app; `gh repo create` and GraphQL are blocked for me, so the owner creates empty repos and I use the REST API for pull requests.

## Add-on discoveries
- **Worldgen air does not carve terrain.** The first tower's pit stayed full of dirt. Placing a structure from a script does carve, so the tower generates a small buried marker and a script builds the rest.
- **`/locate` cannot find custom structures**, so a "Where is Babel?" button exists.
- A script-placed structure needs loaded chunks: nine temporary ticking areas are polled before every piece goes in on the same tick.
- **A tick counter beats `tick % N`** when an interval starts at an odd tick.
- Two item files once defined `qol:kippa`; the duplicate sat there for versions. Crafting-table recipes, which refused to work for many versions, started working right after I removed it and shipped each recipe in three formats. I still do not know which change fixed it.
- `player.playSound` is a sound at a place: the chocolate rain song stayed where the event began. A music track (`playMusic`) follows the player.
- Chocolate rain cannot be a real weather type, so it is imitated with particles, fog, a song and a straight-up sky check.
- The Kippa has no icon and is not treated as clothing; its cause is unknown. Two blind fixes shipped in 2.4.0. If they fail, the game's Content Log screenshot will name the error.
- My first alien and lurker models were ugly. The fix was to compare my render with the owner's picture, measure proportions from it, and stop guessing.

## Mob Forge discoveries
- The old crash came from rebuilding every GPU buffer on every pointer-move during a resize drag with no dispose call. The live app now handles it.
- The original layout and the symmetry behaviour are loved; the redesign attempt 1.2.0 was rejected.
