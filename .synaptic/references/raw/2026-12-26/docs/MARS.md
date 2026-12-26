# MARS: a small cube planet (research + design). Written by Claude, 2026-12-22.

The owner (2026-12-22 08:43): "i saw a mod that made the world round (cubed actually) like a real planet. I want you to fully research that so we can make mars a planet, six sides, not too big. That way its a limited space and not an infinite dimension."
Everything under "Game facts" comes from the sources at the bottom; everything under "Design" is MY plan and has NEVER run in the game.

## 1. The mod he saw, and how it really works
There are two cube-world mods for JAVA Minecraft (Fabric): **Cubism** (CoolpickB, "turns the world into a finite cube", gravity turns when you walk over an edge, client AND server mod, Minecraft 26.3) and **CubeWorld** (ckemere, "3D planet map").
* **Cubism needs a client mod that turns gravity and the camera. A Bedrock add-on cannot do that: there is no way to rotate gravity or the camera for a player.** So the "walk over the edge and stand on the next face" feel is impossible here; the cube topology is not.
* **CubeWorld** (the useful one) does NOT turn gravity. It lays the six faces of the cube out in ONE flat world, each face a square of normal terrain, and: (1) terrain height/biome is sampled at the 3D point on the cube surface, so heights agree at every edge; (2) when a player crosses an edge he is TELEPORTED to the matching spot of the neighbouring face with rotated position, view and velocity; (3) a margin of about 96 blocks beyond every edge shows a copy of the neighbour's terrain (sent as packets, never saved), so the seam is invisible; (4) the 8 corners, where three faces meet, can not be rendered consistently (the mod puts bedrock pillars there). "A sphere can't be tiled with square blocks, but a cube can, and a cube is topologically a sphere."
I copy that idea (it needs nothing a stock client does not have), with real blocks in the margin instead of packets.

## 2. Game facts (Bedrock, researched 2026-12-22)
* Current Bedrock is 26.50 or newer (26.50 changelog exists). `@minecraft/server` 2.10.0 is stable there. This pack still declares 1.17.0 (old stable modules keep loading).
* **Custom dimensions exist in add-ons, JSON route, no script and no experiment needed** (stable doc "format 1.26.50"): `BP/dimensions/<name>.json` with `minecraft:dimension` { description.identifier "ns:name", components: `minecraft:generation` {generator_type "void"} (the ONLY generator), optional `minecraft:dimension_height` {min_y, height_range: both multiples of 16, min_y >= -512, sum <= 512}, optional `minecraft:default_biome` {biome}, `minecraft:clouds` (26.60) }. Vanilla dimensions can not be changed.
* **A custom dimension is empty void.** No terrain, no spawn area, no portal, no safe landing: the pack must BUILD the land and move players in with a script teleport with the `dimension` option (after loading the chunks with a ticking area). Mojang's own sample: `await tickingAreaManager.createTickingArea(...)`, build, `player.teleport(spawn, { dimension })`.
* The **default biome** still controls sky colour, fog colour and mob spawning in a void dimension (bedrock.dev wiki). Client biome files can set `minecraft:sky_color` and `minecraft:fog_appearance` (format 1.21.130+). A custom biome with none of the vanilla spawn tags should not spawn vanilla mobs.
* Fog: RP `fogs/*.json` plus the `/fog @s push <id> <name>` command (what the chocolate rain already uses).
* `Entity.teleport` throws when the entity has passengers and the dimension differs.
* Disagreements between sources (so I do not trust either blindly): the folder is `dimensions` (plural: MS Learn + bedrock.dev wiki) vs `dimension` (minecraft.wiki); `/execute in <custom dim>` works (MS Learn) vs "no command support" (wiki). I use the plural folder and script teleports only.
* No gravity, camera or velocity control for players beyond effects, `applyKnockback`, teleport (with rotation, `keepVelocity`).

## 3. Design (what I am building; each step small and tested headless)
**The planet.** Edge S = 256 blocks per face (16 chunks), six faces, 6 x 65,536 = ~393k surface columns. "Not too big": a face takes about a minute to cross on foot. Dimension `qol:mars` (void, y 0..255), default biome `qol:mars` (red sky and dust fog).
**Layout.** The six faces sit in a 3 x 2 grid in the dimension plane, each in its own square with a MARGIN of M = 64 blocks around it (spacing 448 = 28 chunks, so squares never touch). Face i: frame N (outward normal), U (= dimension +x), V = U x N (= dimension +z); U x V = -N for every face, so any face-to-face move is a pure rotation and a yaw turn is enough (no mirroring).
**Seamless terrain.** A point (u, v) of a face is the 3D point P = N*S/2 + (u - S/2)U + (v - S/2)V on the cube surface. Height = function of P (3D value-noise fbm + ridges), so both faces of an edge agree EXACTLY on the edge line. Craters are placed per face, at least radius+4 from any edge. Polar ice caps on the two faces whose normal is +/-Y.
**Margins.** A margin point d blocks beyond an edge is the neighbour face's point d blocks inside the same edge: P = (S/2)U + (S/2 - d)N + (v - S/2)V (for the +U edge; the other three by symmetry). The generator fills the margin with that neighbour terrain, so the seam is invisible. The four margin corner squares (no face there) become tall rock spurs (the cube's corner pillars); fog hides the void beyond M.
**Crossing an edge.** Every 4 ticks, a player in a margin more than 0.5 block beyond an edge is teleported to the same 3D point on the neighbour face (0.5 block inside it) with his yaw turned by the rotation between the two frames (computed from the 3D tangent). Velocity is NOT rotated (the API can not): after a crossing he keeps his old momentum for a moment. 1 block of hysteresis stops ping-pong.
**Building.** Lazily, like world generation: chunks near each player (radius 5) get filled, 150 commands per tick (about one chunk every 2 to 3 ticks), with `fill` commands (bedrock floor, stone slab, per-column subsurface and surface block, runs of equal columns merged), only chunks that are inside a face or margin; "done" flags persist in a world dynamic property. Chunks that are not loaded are retried.
**Travel.** `marsEnter(player)`: remember where he came from, build + hold (ticking area) the landing area at the centre of face 0, teleport. `marsLeave(player)`: back to the remembered spot. A **landing pad** (quartz + gold) at the landing spot: standing on it 3 s sends you home. Dying sends you to your bed/world spawn as usual. The War of the Worlds abduction now ends on Mars.
**Feel.** Jump Boost I on Mars (lower gravity, the cheap way), dust fog, red sky, no vanilla mobs (biome), no weather. Nothing else (no oxygen, no mars mobs yet: not asked).

## 4. Honest limits (these will be in the final report too)
* No gravity turning: it is flat ground with edge teleports, not a ball you can walk around visually.
* The corners are rock spurs, not real corners.
* Edge crossing: a short hitch; momentum is not rotated.
* The dimension needs a game that reads `dimensions/` JSON (26.50+). If it does not, you get a message saying so and nothing else happens (no fallback dimension was built).
* Everything is untested in the game: JSON loading, the biome, `getDimension` of a custom id under script API 1.17.0, `teleport` with `dimension`, the fill commands in a void dimension, ticking areas there.

## 5. Owner feedback on 2.9.0 (2026-12-23 04:31) and the plan (NOT BUILT; waiting for his answers)
**He saw:** "a typical flat world that claims to teleport me to different faces, no visible dropoff, no visible corners". So the dimension loads and the teleports fire. UNKNOWN: whether the red blocks were there (he writes that it "should have" red sand etc.); ask for a screenshot.
**He asks:** (1) it must read as a cube; (2) red sand, red sandstone, clay / concrete / terracotta, tasteful; (3) an iron-nether-fortress-like alien structure that surfaces on the canyon walls, with a mineshaft-like part carved into the canyon; (4) terrain based on the real Martian altitude map cut into six faces, with a supertall Olympus Mons and a superdeep canyon; (5) maybe 9 times bigger. ORDER: heightmap + cube projection first, THEN biomes and materials together.
**Step 1 done (preview only):** `images/mars_cube_net.png`, made by `tools/mars/cube_net.py` from MOLA MEGDR 4 px/degree (-8.1 .. +21.1 km). Front face centred on longitude 280 E (Valles Marineris + the three Tharsis volcanoes; Olympus Mons on the left face), poles on the top and bottom faces. Same face frames as marsgeo.js.
**Proposed:** face edge 768 (9x the area); about 10 blocks per km, canyon deepened further (about 200 blocks); dimension height can be up to 1024 (min_y >= -512, min_y + height_range <= 512, bedrock wiki), e.g. min_y -64, height 512. Edges: the margin land FALLS AWAY (about 45 degrees) instead of continuing flat, corners drop into void; teleport as you go over the lip. Gravity still cannot turn.

## 6. 2.10.0: what is built now (replaces sections 3 and 4 where they differ)
Owner (04:39): geological sense, faces with sheer drop-offs, tall Olympus, a huge dimension. (04:43): an orange sky instead of fog.
* **Size** 2048 x 2048 per face, six separate slabs (spaced 2560, origin 10240), dimension height 0..511. **Heights** y = 128 + 12 per km of real MOLA elevation; Valles Marineris deepened in `make_mars_data.py`. Result: canyon about 160 deep at the landing, Olympus about 250 above its plain.
* **Edges** sheer. The outer 2 columns go 160 blocks down, painted with the neighbour face's surface. Jump off: 6 blocks down you are put on the neighbour face walking inwards, with slow falling.
* **Geology** polar ice; basalt volcanoes (blackstone summit on Olympus); layered strata on cliffs and in the canyon; dark basalt regions; pale dust in deep basins; clay plains in the north; red sand and sandstone elsewhere.
* **Building** each chunk as merged boxes (`fill`), nearest first, radius 5 chunks; you hover until the ground under you exists.
* **Sky** client biome `sky_color` orange; haze only at the edge of view. A real skybox picture is not possible for one dimension.
* Next, together: materials by area, the iron alien fortress + mines on the canyon walls.

## 7. 2.11.0: ONE FLAT CONTINUOUS MARS (replaces the cube of sections 3, 4 and 6)
Owner (09:31): the drop-off did not imitate the neighbouring terrain and was janky; make it flat and continuous with the fewest teleports. Gravity and camera cannot turn in Bedrock, so a cube neighbour could only ever be a painted wall.
* **Map** equirectangular, 8192 x 4096 blocks (22.75 per degree), dimension origin 40960 / 40960. **One wrap line** east-west (in longitude 100 E). North and south end in a 40-block ice wall. The projection stretches east-west near the poles.
* **Wrap** 384 blocks of identical ground beyond both ends; 24 blocks past the line you are moved exactly one map width. A ticking area builds the far side while you are within 200 blocks. Blocks you change near the line do not copy to the other side.
* **Heights** y = 96 + 10 per km (was 128 + 12), crust 5: deepest ground about y 6, Olympus about y 310. Canyon about 130 deep at the landing.
* **Complex** docs/MARS_COMPLEX.md.

## Sources
* MOLA topography copy used: https://github.com/jaanga/mars
* Cubism (Fabric): https://github.com/CoolpickB/Cubism
* CubeWorld: https://github.com/ckemere/cube-world
* Custom dimensions tutorial (MS Learn): https://learn.microsoft.com/en-us/minecraft/creator/documents/scripting/custom-dimension-api-tutorial?view=minecraft-bedrock-stable
* Bedrock wiki, dimensions: https://wiki.bedrock.dev/world-generation/dimensions
* 1.26.50 update notes: https://learn.microsoft.com/en-us/minecraft/creator/documents/update1.26.50?view=minecraft-bedrock-stable
* Minecraft Wiki, dimension definition: https://minecraft.wiki/w/Dimension_definition
* Client biomes: https://wiki.bedrock.dev/world-generation/client-biomes
* Fog in resource packs: https://learn.microsoft.com/en-us/minecraft/creator/documents/foginresourcepacks
* Custom biome tutorial: https://learn.microsoft.com/en-us/minecraft/creator/documents/biomes/custombiometutorial
