// The scenes of the zoo's test hall: one row of data each. To add one, add a row; the menu, the marks, the report and the clearing up come by themselves (lab_stage.js).
// id: the key of its mark, and its name in the QR: short, never changed. name: two or three words. look: one line, what to look at. secs: how long it takes, with the two and a half seconds to read the line. icon: a picture of textures/ui/menu.
// play(c): everything it does, written as it happens. `yield 20` waits 20 ticks. It returns { ok, text, qr }: ok is what the script itself can judge (true, false, or null where only eyes can tell), text one line, qr the bare figures.
// c (lab_stage.js) is all a scene may use. Animals it spawns and blocks it lays in the pen go by themselves, and so does whatever it changes in the player or the world.
// A scene runs the code of the game through a narrow door (kingLab, logStage, graveStep), never a copy of it. What the hall cannot show honestly stands in OUTSIDE.
import { FLOOR, LAB } from "./zoo_land.js";
import { KING, KING_MOVE, KING_TAKES, kingLab } from "./claws.js";
import { logStage } from "./floor_log.js";
import { graveStep, LEAVES, RING, FERNS } from "./floor_grave.js";

const F = FLOOR + 1, EAST = -90, WEST = 90, NORTH = 180, SOUTH = 0;         // F: where feet stand on the floor of the pen
const GROUND = "minecraft:podzol", ROW = 107.5;                // ROW: a lane between two rows of lamps, so that a tall animal on a hill does not touch them
const hearts = (n) => `${Math.round(n * 5) / 10}`, inHearts = (n) => `${hearts(n)} heart${n === 2 ? "" : "s"}`;
const LEVELS = ["Easy", "Normal", "Hard"];
/** Waits until the player lost health, at most so many ticks. Returns how much. */
function* hit(c, ticks) { const from = c.lost; for (let t = 0; t < ticks && c.lost === from; t++) yield 1; return c.lost - from; }
/** The animal runs along the lane from x on; blocks a second between two lines, 0 if it never got there. */
function* pace(c, m, from, to, ticks) {
  let t0, x0; for (let t = 0; t < ticks; t++) { yield 1; const x = m.location.x; if (t0 === undefined) { if (x >= from) { t0 = c.now(); x0 = x; } } else if (x >= to) return ((x - x0) * 20) / (c.now() - t0); }
  return 0;
}

export const SCENES = [
  { id: "blow", name: "The Heavy Blow", icon: "hp", secs: 16, look: "Stand still. It strikes you on Easy, Normal and Hard. Is the blow fair, and does the damage come when the claws do?",
    *play(c) {
      const m = c.animal(KING, 107, 110, EAST), took = [], now = c.level();
      for (const level of c.difficulty("Easy") ? LEVELS : [now]) {
        c.difficulty(level); c.me(115, 110, WEST); c.place(m, 107, 110, EAST); c.full(); yield 15;
        c.say(`${level}...`); kingLab(m, c.player, "angry"); const lost = yield* hit(c, 120);
        took.push([level, lost]); c.say(lost ? `${level}: ${inHearts(lost)}` : `${level}: it missed you`); yield 25; kingLab(m, c.player, "calm");
      }
      const good = took.every(([l, n]) => Math.abs(n - (KING_TAKES.blow[l] ?? KING_TAKES.blow.Easy)) < 0.6);
      return { ok: c.armour() && !good ? null : good, qr: took.map(([, n]) => n).join("/"), text: `${took.map(([l, n]) => `${l} ${hearts(n)}`).join(", ")} hearts; meant: ${took.map(([l]) => hearts(KING_TAKES.blow[l] ?? KING_TAKES.blow.Easy)).join(", ")}${c.armour() ? " without armour, and you wear some" : ""}` };
    } },
  { id: "shove", name: "Shove and Slap", icon: "cheats", secs: 11, look: "First it only pushes you away. Then you stand before it again, and it slaps you. Can you tell one from the other?",
    *play(c) {
      c.difficulty("Normal"); const m = c.animal(KING, 101, 110, EAST); c.me(107, 110, WEST); c.full(); yield 20;
      c.say("The shove..."); kingLab(m, c.player, "angry", false); const shove = yield* hit(c, 100), x = c.player.location.x; yield 30;
      const far = c.player.location.x - x; c.say(`Shove: ${inHearts(shove)}, ${far.toFixed(0)} blocks away`); yield 45;
      const a = m.location; c.me(a.x + 3, a.z, WEST); c.place(m, a.x, a.z, EAST); c.full(); yield 20;
      c.say("The slap..."); kingLab(m, c.player, "slap"); const slap = yield* hit(c, 30); c.say(`Slap: ${inHearts(slap)}`); yield 20;
      const good = shove > 0 && shove <= 2.5 && slap > 0 && slap <= 1.5 && far >= 4 && far <= 12;
      return { ok: good, qr: `${shove}/${far.toFixed(1)}/${slap}`, text: `shove ${inHearts(shove)} and ${far.toFixed(1)} blocks, slap ${hearts(slap)}; meant: 1, about 8, 0.5` };
    } },
  { id: "race", name: "Flat and Uphill", icon: "quick", secs: 15, look: "It runs at you on flat ground, then up a hill. Do its feet fit the ground, and is it clearly slower uphill?",
    *play(c) {
      c.difficulty("Normal"); const m = c.animal(KING, 101, ROW, EAST), run = function* (from, to, ticks) { kingLab(m, c.player, "angry", false); const v = yield* pace(c, m, from, to, ticks); while (v && c.player.location.x - m.location.x > 4) yield 1; kingLab(m, c.player, "calm"); return v; };
      c.me(119, ROW, WEST); c.full(); yield 20; c.say("Flat..."); const flat = yield* run(106, 114, 120); c.say(`Flat: ${flat.toFixed(1)} blocks a second`); yield 20;
      for (let h = 1; h <= 4; h++) c.block(101 + h * 2, F + h - 1, 103, 121, F + h - 1, 112, GROUND);
      c.place(m, 101, ROW, EAST); c.me(119, ROW, WEST, F + 4); yield 20; c.say("Uphill..."); const hill = yield* run(107, 112, 160); c.say(`Uphill: ${hill.toFixed(1)} blocks a second`); yield 15;
      return { ok: flat > 5.6 && flat < 7 && hill > 0.5 && hill < 2.2, qr: `${flat.toFixed(1)}/${hill.toFixed(1)}`, text: `${flat.toFixed(1)} blocks a second flat, ${hill.toFixed(1)} uphill; you sprint 5.6 and climb 2.2` };
    } },
  { id: "moves", name: "Moves and Coats", icon: "mobs", secs: 16, look: "Six moves in a row, in its three coats. Does any body part jump, sink or pass through another?",
    *play(c) {
      const row = [["Calm", KING_MOVE.calm], ["Runs", KING_MOVE.run], ["Warns", KING_MOVE.warn], ["Blow", KING_MOVE.blow], ["Slap", KING_MOVE.slap], ["Turns away", KING_MOVE.snub]].map(([name, move], i) => ({ move, m: c.animal(KING, 100.6 + i * 3.8, 115, NORTH, `${name}, coat ${(i % 3) + 1}`) }));
      c.me(110.5, 103, SOUTH);
      const show = (on) => { for (const [i, { m, move }] of row.entries()) { m.triggerEvent("qol:hold"); m.setProperty("qol:look_coat", i % 3); m.setProperty("qol:look_move", on ? move : 0); } };      // hold: they stay where they stand
      for (let n = 0; n < 3; n++) { show(false); yield 6; show(true); yield 84; }
      const here = row.filter(({ m }) => m.isValid).length;
      return { ok: here === row.length ? null : false, qr: `${here}`, text: here === row.length ? "all six came; how they move only you can judge" : `only ${here} of 6 came` };
    } },
  { id: "log", name: "A Log Grows Old", icon: "ecosystem", secs: 19, look: "A fallen log lives through its five ages before you. Is each one different, and does the last look like a place where trees begin?",
    *play(c) {
      c.block(104, F, 106, 117, F, 117, GROUND); c.block(104, F + 3, 106, 117, F + 3, 117, "air");      // the second: two lines of light would stand in the wood
      c.me(110.5, 104.5, SOUTH); yield 20;
      const log = [0, 0, 0, 110, F + 1, 111, 1], there = [];
      for (const [i, name] of ["Sound wood", "Termites live in it", "Soft, and caving in", "Black earth", "Young trees"].entries()) { there.push(logStage(c.dim, log, i + 1)); c.say(`${i + 1} of 5: ${name}`); yield 60; }
      return { ok: there.every((n) => n > 0.99), qr: there.map((n) => Math.round(n * 100)).join("/"), text: `how much of each age was laid: ${there.map((n) => `${Math.round(n * 100)}%`).join(", ")}` };
    } },
  { id: "grave", name: "A Small Grave", icon: "religion", secs: 18, look: "A small body sinks, leaves cover it, and ferns stand in a ring. Three days in ten seconds. Is it clear what happened here?",
    *play(c) {
      c.block(107, F, 104, 114, F, 112, GROUND); c.me(110.5, 104.5, SOUTH); yield 20;
      const g = [1, 0, 110, F + 1, 108, 0], saw = []; c.say("It lies there"); saw.push(graveStep(c.dim, g, 1)); yield 30;
      for (let s = 2; s <= FERNS; s++) { saw[s - 1] = graveStep(c.dim, g, s); if (s === 2) c.say("It sinks"); if (s === RING) c.say("A ring of soil"); if (s === FERNS) c.say("Ferns"); yield s < LEAVES ? 14 : 30; }
      const body = saw[0].body, { soil } = saw[RING - 1], { ferns } = saw[FERNS - 1];
      return { ok: body && soil >= 7 && ferns >= 3, qr: `${body ? 1 : 0}/${soil}/${ferns}`, text: `the body ${body ? "lay there" : "never lay there"}, ${soil} of 8 pieces of soil, ${ferns} ferns of 4` };
    } },
];
/** What he would look for in the list and not find, and why: to be seen where it lives. */
export const OUTSIDE = [
  ["The quiet fire", "it burns 17 blocks in a minute and never within 8 blocks of anything built"],
  ["Arack Attack", "its waves come over 20 to 30 blocks of open country, by night"],
  ["The anthill's rooms", "a nest goes down to the bottom of the world"],
];
