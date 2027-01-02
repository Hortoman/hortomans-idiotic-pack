# 2.113.0
**The map is something you can use now, with one thumb.** Nobody has seen it in the game yet.

## The big things
- **Move the Full Map**. Stand still and drag a finger over it. The cross is where you look, your own sign is where you stand. The target button, or one step, brings you back. *Try:* open the Full Map and drag.
- **Two buttons at the minimap**, on a phone. The magnifier changes the zoom, the other hides the map. Hidden, a map button stays in the corner to bring it back. *Try:* tap them under the compass.
- **A map that remembers**. Land you have been near stays on the map until the world is closed. Before, it forgot it after half a minute and the wide zooms were mostly black.
- **Far, a fifth zoom**. 648 blocks wide on the Full Map. The five are Close, Near, Middle, Wide and Far; the zoom you had stays as it was.

## Smaller things
- **One life bar**. No mob, boss or mount shows its life in two places. The plate at the top stands a little lower, below a boss's own bar.
- **Woods look like woods** on the wide zooms, slopes no longer look steeper the farther out you are, and pins are white crosses you can find.
- **The Full Map says how wide it is**, in blocks.

## Good to know
- The two buttons use hotbar slots 7 and 6, only while those are empty. With something in both, the minimap looks as before. An empty slot 6 or 7 cannot be chosen as an empty hand meanwhile. Settings > Controls & HUD turns the buttons off.
- With a mouse the map moves the same way: stand still and look round.
- While you drag, your character turns on the spot; closing the map turns you back. Settings has a switch for that too.
- Black on the map means you have not been there. Nothing is guessed.
- In the Nether nothing is remembered: only the land round you is drawn.

## Technical details
**Tested, and how**
- Mock tests. The map also on the official server: a turn of the view moves it, closing gives the view back, and 289 of 289 remembered points were the real land. Not in the game.

**If you work on the pack, you may run into this**
- New: `map_zoom.js`, `map_memory.js`, `map_pan.js`, `make_map_buttons.py`. The HUD file is made by `hud_gen.py`.
