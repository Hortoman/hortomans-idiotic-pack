# A new body for an old mob

![The mantis: today above, the proposal below, its other two colours](pictures/mantis.webp)

The joints of a mob, its moves, size, health and behaviour stay. Only its boxes and its paint are drawn again, so **nothing else has to be touched or tested again but how it looks.** The mantis is the worked example: 140 boxes before, 338 after. It is a **proposal**: it is not in the pack, and he chose today's head himself, so show him the picture first.

```
python3 remodel.py list                      every mob, plainest first
python3 remodel.py start komodo              writes mobs/komodo.py from today's model, colours and all
python3 remodel.py look komodo               pictures/komodo.webp and what is wrong with it
python3 remodel.py apply komodo              into the pack, then a release
python3 remodel.py undo komodo               today's body comes back
python3 remodel.py start wasp --from mantis  a creature that does not exist, on the nearest body: picture only
```

Needs `numpy` and `pillow` (`uv run --with pillow --with numpy python remodel.py ...` where there is `uv`). A look takes some two seconds.

## How to draw it

1. **Say what the animal is** in three lines at the top of its file: the one part everybody knows it by, two smaller ones, all real. That part gets the most boxes.
2. `start` gives one line of boxes for each joint. Replace them joint by joint, from the big shapes to the small. Draw one side: the twin on the other side is copied.
3. **Shapes** (`paint.py`): `drum` body, `ball` eye or knee, `limb` anything that tapers, `box` the rest, `pair` both sides of a middle joint. Hung on a joint with `m.on`; turned, with `m.turn`; bending, such as claws, horns and tails, with `m.curve`.
4. **Paint:** `shell`, `scales`, `fur`, `feathers`, `horn`, `wing`, `eye`. Each shades itself. Four or five colours for each look, one of them used only on the part to be noticed.
5. **All looks share the boxes** when they share the model in the pack. A part only one look has (the leaf flaps of the brown mantis) is there in all and painted as a hole in the others: `only`.

**Eyes with depth, fangs, claws, a trunk without steps** are ready made: [pieces](pieces/README.md).

## What to look for in the picture

- The small one in the corner: can you still tell what it is? If not, the shape is wrong, not the paint.
- Third column: the attack. Does something go through the body?
- Stripes everywhere? Too many edges: fewer boxes, longer ones.
- Read what `look` prints: a joint left empty, floating boxes, feet off the ground, another size than before.
- `look` complains above 1,020 boxes, the most a phone has been tried with. What costs is bones, material and sheets, boxes hardly ([the budget](../../.synaptic/knowledge/building/performance.md#the-budget-of-one-animal)): keep a good shape and count the bones.

## Good to know

- `mobs/mantis.py` also draws the male (`ALSO`): same joints, another size.
- `old/` keeps today's files of each applied mob. `applied.txt` says which ones are in.
- An old generator writes the old body again. After running one: `remodel.py apply`.
- Heads worn as an item, spawn eggs and pictures in the Tome keep the old look: a separate step.
- **Never seen in the game yet.** What was checked: every mob in `list` goes into the pack and out again with its joints unchanged, and looks the same read back from the pack's files. The mock tests pass too, but they do not look at models.
