# Zoo dimension

**Goal:** a museum world to test everything, instead of a testing world. · **Row:** T25

## Specs (his words, 2026-12-28, tidied)

- S1: a custom dimension, for now reached only from the Cheats menu.
- S2: every mod feature ready to test.
- S3: every mod item, and every item needed to lure and tame the animals.
- S4: every animal in a small enclosure with glass walls, all visible from a network of hallways, like a museum.
- S5: it updates to show all content whenever content is added.

## Tasks

- [ ] T25.1 Check what the game allows for a custom dimension from scripts (there is a `DimensionRegistry` since about 26.x) against the pack's script version
- [ ] T25.2 Plan the museum; exhibits come from the pack's own lists, and a test fails when something is missing (S5)
- [ ] T25.3 Build: dimension, halls, enclosures, supply room, the way in and out
- [ ] T25.4 Features that need more than a room (events, Babel, Mars, nests): a button or a wing for each
- [ ] T25.5 He tests it

## Log

- 2026-12-28, first look: custom dimensions exist in Bedrock. Only an empty (void) world, no portals or commands: a script moves you in and out, builds the museum and keeps it loaded. Sources: [Bedrock Wiki](https://wiki.bedrock.dev/world-generation/dimensions), [DimensionRegistry](https://jaylydev.github.io/scriptapi-docs/latest/classes/_minecraft_server.DimensionRegistry.html). Still open for T25.1: which `@minecraft/server` version is needed (the pack uses 2.5.0) and whether it needs a beta switch.
