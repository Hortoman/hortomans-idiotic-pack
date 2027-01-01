// THE PANTHEON, on the zoo's Tests island: every body of the pack once, frozen, facing the walk. Two halls, Active and Archive. Who exists and how big they are comes from pantheon_data.js (make_pantheon.py reads tools/roster.json);
// this file works out who stands where. Pure: no game calls, so zoo_isles.js, the guide, the tests and the pictures all ask here. The figures, the plates and the choices: pantheon_keeper.js.
import { FLOOR as F } from "./zoo_land.js";
import { BODIES } from "./pantheon_data.js";
import { byKind, catalog, plain } from "./zoo_catalog.js";

export const WALK = 5, LONG = 84, EAST = 94, MIDDLE = 78;            // WALK: how wide a walk is. LONG: no walk gets longer than about this. EAST: where they begin, going west; MIDDLE: the z of the first one
const GAP = 3, BEFORE = 0.4, ROOM = 0.8, TOP = F + 2;                // GAP: blocks between two kinds. BEFORE: from the tip of a nose to the edge of the stage. ROOM: air between two neighbours. TOP: the stage is one block high, and its front carries the plates
export const STAGE = "light_gray_concrete", CHOSEN = "lime_concrete", PATH = "smooth_stone", GROUND = "polished_andesite", GLOW = "light_block_15";
export const HALLS = [{ key: "active", title: "Active" }, { key: "archive", title: "Archive" }];
export const hallOf = (b) => (b.show === "archive" ? "archive" : "active");
const shortName = (b) => b.plate ?? plain(b.name);
/** The iterations, stages and mates that stand side by side, in the roster's order: one set for each exhibit of the museum. */
function sets(bodies) {
  const out = new Map();
  for (const b of bodies) {
    const group = catalog({ id: `qol:${b.of}`, family: b.family, house: b.house || undefined }).group, key = group ?? b.of;
    if (!out.has(key)) out.set(key, { title: group ?? shortName(b), shows: [`qol:${b.of}`], house: b.house, family: b.family, bodies: [] });
    out.get(key).bodies.push(b);
  }
  return [...out.values()];
}
const width = (b) => Math.max(2, Math.ceil(b.box[2] - b.box[0] + ROOM)), depth = (b) => Math.ceil(b.box[3] - b.box[1] + BEFORE) + 1;
/** A kind too long for one walk goes on two or more. */
function halved(k, size) {
  const parts = Math.ceil(k.list.reduce((q, s) => q + size(s), 0) / 2 / (LONG - GAP)), each = k.list.reduce((q, s) => q + size(s), 0) / parts, out = Array.from({ length: parts }, () => ({ ...k, list: [] })); let n = 0;
  for (const s of k.list) { out[Math.min(parts - 1, Math.floor((n + size(s) / 2) / each))].list.push(s); n += size(s); }
  return out.filter((o) => o.list.length);
}
/** One walk: kinds one after another going west, each set whole on the side that is shorter. */
function walks(hall, kinds) {
  const out = [], size = (s) => s.bodies.reduce((q, b) => q + width(b), 0);
  for (const k of kinds.flatMap((k) => halved(k, size))) {
    const side = { north: 0, south: 0 }, row = { north: [], south: [] };
    for (const s of k.list) { const d = side.north <= side.south ? "north" : "south"; row[d].push(...(d === "north" ? [...s.bodies].reverse() : s.bodies)); side[d] += size(s); }   // who looks north has west on the left: read from the left, the oldest comes first on both sides
    const long = Math.max(side.north, side.south);
    let w = out.find((o) => o.x + GAP + long <= LONG); if (!w) out.push((w = { hall, kinds: [], x: 0 }));          // the first walk with room for it
    w.x += GAP; w.kinds.push({ title: k.title, from: w.x, long, row }); w.x += long;
  }
  return out;
}
let made;
/** { spots: [{ body, hall, x, y, z, yaw, x0, x1, z0, z1 (what it covers), sign, button, face, to, look }], kinds: signs over a kind, halls: [{ key, title, x0, x1, z0, z1, to, look }], ops, z0, x0 } */
export function pantheon(bodies = BODIES) {
  if (bodies === BODIES && made) return made;
  const spots = [], kinds = [], halls = [], ops = []; let last = 0;
  const all = HALLS.flatMap((h) => walks(h, byKind(sets(bodies.filter((b) => hallOf(b) === h.key)))));
  let z = MIDDLE;                                                                                      // of the walk; the next ones lie north of it, as far as the bodies between them are deep
  all.forEach((w, n) => {
    const deep = (side) => Math.max(0, ...w.kinds.flatMap((k) => k.row[side].map(depth)));
    if (n) z = last - deep("south") - 2 - WALK;
    const south = z + WALK, west = EAST - w.x - 1;                                                     // the walk is z .. z + WALK - 1, a stage on either side of it
    ops.push([west, F, z, EAST + 1, F, south - 1, PATH]);
    for (const k of w.kinds) for (const side of ["north", "south"]) {
      const up = side === "north", row = k.row[side], far = Math.max(1, ...row.map(depth)), edge = up ? z : south, face = up ? 3 : 2, at = up ? z : south - 1;      // edge: the line between stage and walk; at: the row of blocks the plates hang in
      const xe = EAST - k.from + GAP, xw = EAST - k.from - k.long;
      ops.push([xw, F + 1, up ? z - far : south, xe, F + 1, up ? z - 1 : south + far - 1, STAGE]);
      if (row.length) kinds.push({ title: k.title, sign: { x: xe - 1, y: F + 1, z: at }, face });
      let x = EAST - k.from + 1;
      for (const b of row) {
        const wide = width(b); x -= wide;
        const mid = x + wide / 2, [bx0, bz0, bx1, bz1] = b.box, turn = up ? 1 : -1, cx = mid - turn * (bx0 + bx1) / 2, cz = edge - turn * (BEFORE + bz1);
        const left = x + Math.floor((wide - 1) / 2), sign = { x: up ? left : left + 1, y: F + 1, z: at }, button = { x: up ? left + 1 : left, y: F + 1, z: at };
        if (b.use) ops.push([x, F + 1, up ? z - 1 : south, x + wide - 1, F + 1, up ? z - 1 : south, CHOSEN]);
        spots.push({ body: b, tag: `qolzoo_pan_${b.id}`, hall: w.hall.key, x: cx, y: TOP + b.lift, z: cz, yaw: up ? 0 : 180, x0: Math.min(cx + turn * bx0, cx + turn * bx1), x1: Math.max(cx + turn * bx0, cx + turn * bx1), z0: Math.min(cz + turn * bz0, cz + turn * bz1), z1: Math.max(cz + turn * bz0, cz + turn * bz1),
          slot: [x, x + wide], sign, button, face, to: { x: mid, y: F + 1, z: z + WALK / 2 + turn * Math.min(1.4, b.high / 4) }, look: { x: mid, y: TOP + Math.min(b.high / 2, 4), z: cz } });
      }
    }
    ops.push([west, F + 5, z - deep("north"), EAST, F + 5, south + deep("south") - 1, GLOW]);          // one even ceiling of light nobody sees, over figures and walk alike
    const hall = halls.find((h) => h.key === w.hall.key), here = { x0: west, x1: EAST + 1, z0: z - deep("north"), z1: south + deep("south") - 1 };
    if (!hall) halls.push({ key: w.hall.key, title: w.hall.title, ...here, count: 0, to: { x: EAST - 0.5, y: F + 1, z: z + WALK / 2 }, look: { x: EAST - 20, y: F + 2.5, z: z + WALK / 2 } });
    else { hall.x0 = Math.min(hall.x0, here.x0); hall.z0 = Math.min(hall.z0, here.z0); hall.z1 = Math.max(hall.z1, here.z1); }
    halls.find((h) => h.key === w.hall.key).count += w.kinds.reduce((q, k) => q + k.row.north.length + k.row.south.length, 0);
    ops.push([EAST + 1, F + 1, z - 1, EAST + 1, F + 2, z - 1, "polished_blackstone"]);                 // a post at the mouth of each walk says what it holds
    kinds.push({ title: `§l${w.hall.title}§r\n${w.kinds.map((k) => k.title.split(" ")[0]).join("\n")}`, sign: { x: EAST + 2, y: F + 2, z: z - 1 }, face: 5 });
    last = z - deep("north");
  });
  for (const s of [...spots, ...kinds]) ops.push([s.sign.x, s.sign.y, s.sign.z, s.sign.x, s.sign.y, s.sign.z, `birch_wall_sign ["facing_direction"=${s.face}]`]);
  for (const s of spots) ops.push([s.button.x, s.button.y, s.button.z, s.button.x, s.button.y, s.button.z, `stone_button ["facing_direction"=${s.face}]`]);
  const out = { spots, kinds, halls, ops, x0: Math.min(...halls.map((h) => h.x0)), z0: last, z1: Math.max(...halls.map((h) => h.z1)) };
  if (bodies === BODIES) made = out;
  return out;
}
/** Where an animal stands in the Pantheon: the design in use before the others. `is` says yes to its id. */
export function spotFor(is) { const all = pantheon().spots.filter((s) => is(`qol:${s.body.of}`)); return all.find((s) => s.body.use) ?? all[0]; }

// ---- the plate
export const LIVES = { wild: "wild", event: "event", zoo: "only here", old: "old worlds" };
/** Archive is a place in this hall and no removal: whoever still lives out there says so on the plate. */
export const livesIn = (b) => (b.show === "archive" && b.lives === "wild" ? "still wild" : LIVES[b.lives] ?? b.lives);
const more = (b) => [[b.coats, "coat"], [b.ages, "age"]].filter(([n]) => n).map(([n, w]) => `+${n} ${w}${n > 1 ? "s" : ""}`).join(" ");
/** The name on one or two lines that a sign can hold. */
export function nameLines(b) {
  if (b.part) return [shortName(b), b.part];
  const name = shortName(b), cut = /^(.+?)(?:[:,]| (?=\())\s*(.+)$/.exec(name);
  if (name.length <= 16) return [name];
  if (cut) return [cut[1], cut[2]];
  const at = [...name.matchAll(/ /g)].map((m) => m.index).sort((x, y) => Math.abs(x - name.length / 2) - Math.abs(y - name.length / 2))[0];
  return at ? [name.slice(0, at), name.slice(at + 1)] : [name];
}
/** What stands on it: name, which iteration, where it lives, and how much of it is not shown. */
export function plateText(b) {
  const nth = b.nth ? [b.use ? `${b.nth[0]} of ${b.nth[1]}, §2in use` : `${b.nth[2]} ${b.nth[0]} of ${b.nth[1]}`] : [], rest = more(b), lines = [...nameLines(b), ...nth];
  return [...lines, ...(!rest ? [livesIn(b)] : lines.length + 2 <= 4 ? [livesIn(b), rest] : [`${livesIn(b)} ${rest}`])].join("\n");
}
export const titleOf = (b) => (b.part ? `${plain(b.name)}: ${b.part}` : plain(b.name));

// ---- what the one who tests would do with it: nothing changes in the game, only his report
export const CHOICES = [["museum", "Museum"], ["active", "Active"], ["archive", "Archive"]];
/** All the choices in one short line: a digit of hexadecimal for two bodies, in the order of BODIES; 0 as proposed, 1 museum, 2 active, 3 archive. So any number of them fits into one picture. tools/read_choices.py reads it. */
export function packChoices(chosen, bodies = BODIES) {
  let out = "";
  for (let i = 0; i < bodies.length; i += 2) { const of = (b) => (b && chosen[b.id] && chosen[b.id] !== b.show ? CHOICES.findIndex(([k]) => k === chosen[b.id]) + 1 : 0); out += (of(bodies[i]) * 4 + of(bodies[i + 1])).toString(16); }
  return out;
}
/** A number for the list itself: a picture of another version's list is not read with the wrong names. */
export function listSum(bodies = BODIES) { let h = 7; for (const c of bodies.map((b) => `${b.id} ${b.show}`).join()) h = (h * 31 + c.charCodeAt(0)) % 65521; return h.toString(16); }
