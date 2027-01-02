// The sharp map's painter: a picture that was moved and mended point by point is the picture painted whole, and an idle one is not painted at all.
const { Brush, codeOf, HINT, GAP } = await import("./scripts/map_ink.js");
const D = await import("./scripts/map_ink_data.js");
const { readFileSync, existsSync } = await import("node:fs");
let fails = 0;
const ok = (c, what) => { console.log(`${c ? "ok  " : "FAIL"} ${what}`); if (!c) fails++; };

// ---- a world with hills, cliffs, woods, water, a wall and lone blocks, the same for the same seed
const rnd = (s) => () => ((s = Math.imul(s ^ s >>> 15, 2246822519) ^ Math.imul(s ^ s >>> 13, 3266489917)) >>> 0) / 2 ** 32;
const hash = (x, z, k) => { let h = Math.imul(x, 374761393) ^ Math.imul(z, 668265263) ^ Math.imul(k, 1274126177); h = Math.imul(h ^ h >>> 13, 1274126177); return (h ^ h >>> 16) >>> 0; };
function world(rough) {
  const at = new Map(), edits = new Map();
  const make = (x, z) => {
    let y = 64 + Math.round(rough * (Math.sin(x / 9) * 5 + Math.cos(z / 7) * 6 + Math.sin((x + z) / 4) * 2)), ink = D.INKS.indexOf("79bf5a"), hint = 0, depth = 0, wall = 0;
    if (hash(x >> 3, z >> 3, 1) % 5 === 0) { y += 5; ink = D.INKS.indexOf("305e1a"); hint = HINT.l; }
    else if (hash(x >> 4, z >> 4, 2) % 6 === 0) { y += 9; ink = D.INKS.indexOf("976d4d"); hint = HINT.p; wall = D.INKS.indexOf("707070") | HINT.b << 6; }
    else if (y < 58) { depth = 58 - y; y = 58; ink = D.INKS.indexOf("4040ff"); }
    else if (hash(x, z, 3) % 23 === 0) y += 1 + hash(x, z, 4) % 6;
    return { y, code: codeOf(ink, hint, depth), wall };
  };
  return { at(x, z) { const k = `${x},${z}`; let s = edits.get(k) ?? at.get(k); if (!s) at.set(k, s = make(x, z)); return s; }, edit(x, z, s) { edits.set(`${x},${z}`, s); } };
}
const same = (a, b) => a.grid.length === b.grid.length && a.grid.every((r, i) => r.length === b.grid[i].length && r.every((v, j) => v === b.grid[i][j])) && String(a.lifts) === String(b.lifts);
// The same picture from nothing, measured from the same heights
function whole(b, values, spec) { const f = new Brush(b.cols, b.rows, b.margins); f.paint(values, spec); f.K.fill(-1); f.PK?.fill(-1); f.level = b.level; f.origin = b.origin; f.grid = null; return f.paint(values, spec); }

for (const tilted of [false, true]) for (const [name, rough, zoom, round] of [["gentle land", 0.4, 1, false], ["hills in a round window", 1, 1, true], ["steep land", 5, 1, false], ["two blocks a point", 1, 2, true], ...(tilted ? [] : [["four blocks a point", 2, 4, false]])]) {
  const cols = 31, rows = 25, W = world(rough), r = rnd(7 + rough * 10 | 0), hole = new Set();
  const margins = round ? Array.from({ length: rows }, (_, i) => Math.max(0, 15 - Math.floor(Math.sqrt(12.4 ** 2 - (i - 12) ** 2) * 15 / 12.4))) : null;
  const b = new Brush(cols, rows, margins); let x = 0, z = 0, bad = 0, painted = 0, feet = 64;
  for (let t = 0; t < 120; t++) {
    const what = r();
    if (what < 0.55) { x += Math.floor(r() * 3) - 1; z += Math.floor(r() * 3) - 1; }
    else if (what < 0.65) { x += Math.floor(r() * 14) - 7; z += Math.floor(r() * 14) - 7; }
    else if (what < 0.68) x += 200;
    else if (what < 0.85) { const ex = (x + Math.floor(r() * cols) - 15), ez = z + Math.floor(r() * rows) - 12; W.edit(ex, ez, { y: 50 + Math.floor(r() * 40), code: codeOf(Math.floor(r() * 64), Math.floor(r() * 6)), wall: 0 }); }
    else if (what < 0.95) { for (let k = 0; k < 30; k++) hole.add(`${x + Math.floor(r() * cols) - 15},${z + Math.floor(r() * rows) - 12}`); } else hole.clear();
    feet = r() < 0.5 ? undefined : W.at(x, z).y + 1;
    const values = []; for (let i = 0; i < rows; i++) for (let c = 0; c < cols; c++) { const wx = x + c - 15, wz = z + i - 12; values.push(hole.has(`${wx},${wz}`) || margins && (c < margins[i] || c >= cols - margins[i]) ? null : W.at(wx, wz)); }
    const spec = { zoom, tilted, feet, x0: (x - 15) * zoom, z0: (z - 12) * zoom }, got = b.paint(values, spec); painted += b.painted / (cols * rows);
    if (!same(got, whole(b, values, spec))) { bad++; if (bad === 1) { const w = whole(b, values, spec); let n = 0; got.grid.forEach((q, i) => q.forEach((v, j) => { if (v !== w.grid[i][j] && n++ < 4) console.log("  ", t, "row", i, "col", j, v, w.grid[i][j]); })); } }
  }
  ok(!bad, `${tilted ? "diorama" : "from above"}, ${name}: 120 moves, edits and holes, each the same as painted whole (${Math.round(painted / 1.2)} % of the points worked out)`);
}

// ---- at rest
{
  const W = world(1), b = new Brush(31, 31), values = []; for (let i = 0; i < 31; i++) for (let c = 0; c < 31; c++) values.push(W.at(c, i));
  const a = b.paint(values, { zoom: 1, tilted: true }); a.text[3] = "kept";
  const c = b.paint(values, { zoom: 1, tilted: true });
  ok(b.painted === 0 && c.grid.every((r, i) => r === a.grid[i]) && c.text[3] === "kept", "nothing new: no point is worked out and every row keeps its text");
  const v = values.slice(); v[15 * 31 + 3] = { y: 90, code: 5, wall: 0 }; const before = c.grid.map((r) => [...r]), e = b.paint(v, { zoom: 1, tilted: false });
  ok(before.every((r, i) => r.every((n, j) => n === c.grid[i][j])), "a picture already handed out is never written into"); ok(e.grid !== c.grid, "a change gives a new picture");
}
// ---- every letter it can ask for is drawn
{
  const end = 0xE400 + D.LETTERS, rp = process.env.QOL_RP ?? `${process.env.PACK_ROOT ?? ".."}/QoL_RP`; let lo = 1e9, hi = 0;
  for (const rough of [0.5, 2, 6]) for (const tilted of [false, true]) { const W = world(rough), b = new Brush(89, 55); for (let t = 0; t < 4; t++) { const v = []; for (let i = 0; i < 55; i++) for (let c = 0; c < 89; c++) { const s = W.at(c + t * 300, i); v.push({ ...s, code: s.code & ~63 | (c * 7 + i) % 64 }); } for (const r of b.paint(v, { zoom: 1, tilted, x0: t * 300 }).grid) for (const n of r) { if (n < lo) lo = n; if (n > hi) hi = n; } } }
  ok(lo >= 0xE400 && hi < end, `letters ${lo.toString(16)} to ${hi.toString(16)} lie on the pages that are drawn`);
  let pages = 0; for (let p = 0; p < D.PAGES; p++) if (existsSync(`${rp}/font/glyph_${(0xE4 + p).toString(16).toUpperCase()}.png`)) pages++;
  ok(pages === D.PAGES && 0xE400 + D.PAGES * 256 <= 0xF900, `${pages} font pages, none past the last free one`);
}
console.log(fails ? `${fails} FAILED` : "ALL OK"); process.exit(fails ? 1 : 0);
