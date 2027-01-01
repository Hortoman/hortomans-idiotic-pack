// What everything that builds the zoo shares: how high its floor lies, and how stairs and slabs are written. Pure, and it imports nothing, so that any part may.
export const FLOOR = 64;
const HIGH = { "+x": 0, "-x": 1, "+z": 2, "-z": 3 };           // a stair's tall side (weirdo_direction)
export const stair = (block, towards, upside) => `${block}_stairs ["weirdo_direction"=${HIGH[towards]},"upside_down_bit"=${upside}]`;
export const slab = (block, top) => `${block}_slab ["minecraft:vertical_half"="${top ? "top" : "bottom"}"]`;
