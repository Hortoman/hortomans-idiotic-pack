// QR codes for the diagnostics: ISO/IEC 18004, byte mode, error correction L, versions 3 to 10.
// Pure JS without imports. The matrix is drawn with the solid map tiles of glyph_E2.png, one glyph per module.

export const QR_WHITE = "\uE284";
export const QR_DARK = "\uE2CA"; // even near-black; the darker \uE2CB has speckles
export const QR_QUIET = 2; // the white box in server_form.json adds the rest of the 4 modules the standard asks for
export const QR_MAX_BYTES = 220;

const MIN_VERSION = 3, MAX_VERSION = 10;
// [error-correction codewords per block, data codewords of each block]
const BLOCKS_L = {
  3: [15, [55]],
  4: [20, [80]],
  5: [26, [108]],
  6: [18, [68, 68]],
  7: [20, [78, 78]],
  8: [24, [97, 97]],
  9: [30, [116, 116]],
  10: [18, [68, 68, 69, 69]],
};
const ALIGN = {
  3: [6, 22], 4: [6, 26], 5: [6, 30], 6: [6, 34],
  7: [6, 22, 38], 8: [6, 24, 42], 9: [6, 26, 46], 10: [6, 28, 50],
};
const MASKS = [
  (r, c) => (r + c) % 2 === 0,
  (r) => r % 2 === 0,
  (r, c) => c % 3 === 0,
  (r, c) => (r + c) % 3 === 0,
  (r, c) => (Math.floor(r / 2) + Math.floor(c / 3)) % 2 === 0,
  (r, c) => ((r * c) % 2) + ((r * c) % 3) === 0,
  (r, c) => (((r * c) % 2) + ((r * c) % 3)) % 2 === 0,
  (r, c) => (((r + c) % 2) + ((r * c) % 3)) % 2 === 0,
];

const EXP = new Uint8Array(512), LOG = new Uint8Array(256);
for (let i = 0, x = 1; i < 255; i++) {
  EXP[i] = EXP[i + 255] = x;
  LOG[x] = i;
  x <<= 1;
  if (x & 0x100) x ^= 0x11d;
}
const mul = (a, b) => (a && b ? EXP[LOG[a] + LOG[b]] : 0);

// The game's script engine has no TextEncoder.
export function utf8Bytes(text) {
  const out = [];
  for (const ch of String(text)) {
    let cp = ch.codePointAt(0);
    if (cp >= 0xd800 && cp <= 0xdfff) cp = 0xfffd;
    if (cp < 0x80) out.push(cp);
    else if (cp < 0x800) out.push(0xc0 | (cp >> 6), 0x80 | (cp & 63));
    else if (cp < 0x10000) out.push(0xe0 | (cp >> 12), 0x80 | ((cp >> 6) & 63), 0x80 | (cp & 63));
    else out.push(0xf0 | (cp >> 18), 0x80 | ((cp >> 12) & 63), 0x80 | ((cp >> 6) & 63), 0x80 | (cp & 63));
  }
  return out;
}

export function rsRemainder(data, degree) {
  let gen = [1];
  for (let i = 0; i < degree; i++) {
    const next = new Array(gen.length + 1).fill(0);
    for (let j = 0; j < gen.length; j++) {
      next[j] ^= gen[j];
      next[j + 1] ^= mul(gen[j], EXP[i]);
    }
    gen = next;
  }
  const rem = new Array(degree).fill(0);
  for (const byte of data) {
    const lead = byte ^ rem.shift();
    rem.push(0);
    for (let i = 0; i < degree; i++) rem[i] ^= mul(gen[i + 1], lead);
  }
  return rem;
}

const sum = (list) => list.reduce((a, b) => a + b, 0);
const countBits = (version) => (version < 10 ? 8 : 16);

export function qrCapacity(version) {
  return Math.floor((sum(BLOCKS_L[version][1]) * 8 - 4 - countBits(version)) / 8);
}

export function qrVersionFor(byteLength) {
  for (let v = MIN_VERSION; v <= MAX_VERSION; v++) if (byteLength <= qrCapacity(v)) return v;
  throw new RangeError(`QR payload too long: ${byteLength} bytes`);
}

function codewordsFor(bytes, version) {
  const [ecLen, sizes] = BLOCKS_L[version];
  const total = sum(sizes);
  const bits = [];
  const put = (value, n) => { for (let i = n - 1; i >= 0; i--) bits.push((value >> i) & 1); };
  put(4, 4);
  put(bytes.length, countBits(version));
  for (const b of bytes) put(b, 8);
  put(0, Math.min(4, total * 8 - bits.length));
  while (bits.length % 8) bits.push(0);
  const data = [];
  for (let i = 0; i < bits.length; i += 8) data.push(parseInt(bits.slice(i, i + 8).join(""), 2));
  for (let pad = 0xec; data.length < total; pad ^= 0xec ^ 0x11) data.push(pad);

  const blocks = [];
  let at = 0;
  for (const size of sizes) { blocks.push(data.slice(at, at + size)); at += size; }
  const ecs = blocks.map((b) => rsRemainder(b, ecLen));
  const out = [];
  for (let i = 0; i < Math.max(...sizes); i++) for (const b of blocks) if (i < b.length) out.push(b[i]);
  for (let i = 0; i < ecLen; i++) for (const e of ecs) out.push(e[i]);
  return out;
}

function bch(value, poly, degree) {
  const top = 31 - Math.clz32(poly);
  let rem = value << degree;
  for (let i = 31 - Math.clz32(rem); rem && i >= top; i = 31 - Math.clz32(rem)) rem ^= poly << (i - top);
  return (value << degree) | rem;
}

function drawFormat(m, mask) {
  const n = m.length;
  const bits = bch((1 << 3) | mask, 0x537, 10) ^ 0x5412; // level L is 01
  const bit = (i) => (bits >> i) & 1;
  for (let i = 0; i <= 5; i++) m[i][8] = bit(i);
  m[7][8] = bit(6);
  m[8][8] = bit(7);
  m[8][7] = bit(8);
  for (let i = 9; i < 15; i++) m[8][14 - i] = bit(i);
  for (let i = 0; i < 8; i++) m[8][n - 1 - i] = bit(i);
  for (let i = 8; i < 15; i++) m[n - 15 + i][8] = bit(i);
  m[n - 8][8] = 1;
}

function drawFunctionPatterns(version) {
  const n = 17 + 4 * version;
  const m = Array.from({ length: n }, () => new Array(n).fill(0));
  const used = Array.from({ length: n }, () => new Array(n).fill(false));
  const set = (r, c, v) => { m[r][c] = v ? 1 : 0; used[r][c] = true; };

  for (let i = 0; i < n; i++) { set(6, i, i % 2 === 0); set(i, 6, i % 2 === 0); }
  for (const [cr, cc] of [[3, 3], [3, n - 4], [n - 4, 3]]) {
    for (let dr = -4; dr <= 4; dr++) for (let dc = -4; dc <= 4; dc++) {
      const r = cr + dr, c = cc + dc;
      if (r < 0 || c < 0 || r >= n || c >= n) continue;
      const ring = Math.max(Math.abs(dr), Math.abs(dc));
      set(r, c, ring !== 2 && ring !== 4);
    }
  }
  const at = ALIGN[version], last = at[at.length - 1];
  for (const cr of at) for (const cc of at) {
    if ((cr === 6 && cc === 6) || (cr === 6 && cc === last) || (cr === last && cc === 6)) continue;
    for (let dr = -2; dr <= 2; dr++) for (let dc = -2; dc <= 2; dc++) {
      set(cr + dr, cc + dc, Math.max(Math.abs(dr), Math.abs(dc)) !== 1);
    }
  }
  for (let i = 0; i < 9; i++) { used[8][i] = true; used[i][8] = true; }
  for (let i = 0; i < 8; i++) { used[8][n - 1 - i] = true; used[n - 1 - i][8] = true; }
  if (version >= 7) {
    const bits = bch(version, 0x1f25, 12);
    for (let i = 0; i < 18; i++) {
      const v = (bits >> i) & 1, a = n - 11 + (i % 3), b = Math.floor(i / 3);
      set(b, a, v);
      set(a, b, v);
    }
  }
  return { m, used };
}

function placeData(m, used, words) {
  const n = m.length;
  let i = 0, up = true;
  for (let right = n - 1; right >= 1; right -= 2) {
    if (right === 6) right = 5; // the vertical timing column carries no data
    for (let k = 0; k < n; k++) {
      const r = up ? n - 1 - k : k;
      for (const c of [right, right - 1]) {
        if (used[r][c]) continue;
        m[r][c] = i < words.length * 8 ? (words[i >> 3] >> (7 - (i & 7))) & 1 : 0;
        i++;
      }
    }
    up = !up;
  }
}

const FINDER_LIKE = [0b10111010000, 0b00001011101];

export function qrPenalty(m) {
  const n = m.length;
  let score = 0, dark = 0;
  const line = (get) => {
    let run = 1, window = get(0);
    for (let i = 1; i < n; i++) {
      const v = get(i);
      if (v === get(i - 1)) run++;
      else { if (run >= 5) score += run - 2; run = 1; }
      window = ((window << 1) | v) & 0x7ff;
      if (i >= 10 && FINDER_LIKE.includes(window)) score += 40;
    }
    if (run >= 5) score += run - 2;
  };
  for (let a = 0; a < n; a++) {
    line((i) => m[a][i]);
    line((i) => m[i][a]);
  }
  for (let r = 0; r < n; r++) for (let c = 0; c < n; c++) {
    dark += m[r][c];
    if (r && c && m[r][c] === m[r - 1][c] && m[r][c] === m[r][c - 1] && m[r][c] === m[r - 1][c - 1]) score += 3;
  }
  return score + Math.floor(Math.abs(dark * 20 - n * n * 10) / (n * n)) * 10;
}

// { version, mask, size, modules }: modules[row][col] is 1 for dark, without quiet zone.
export function encodeQr(text) {
  const bytes = utf8Bytes(text);
  const version = qrVersionFor(bytes.length);
  const { m, used } = drawFunctionPatterns(version);
  placeData(m, used, codewordsFor(bytes, version));
  let best = null;
  for (let mask = 0; mask < 8; mask++) {
    const flip = MASKS[mask];
    const modules = m.map((row, r) => row.map((v, c) => (used[r][c] ? v : v ^ (flip(r, c) ? 1 : 0))));
    drawFormat(modules, mask);
    const penalty = qrPenalty(modules);
    if (!best || penalty < best.penalty) best = { version, mask, penalty, size: modules.length, modules };
  }
  return best;
}

export function qrText(text) {
  const { modules, size } = encodeQr(text);
  const side = QR_WHITE.repeat(QR_QUIET);
  const blank = new Array(QR_QUIET).fill(QR_WHITE.repeat(size + QR_QUIET * 2));
  const rows = modules.map((row) => side + row.map((v) => (v ? QR_DARK : QR_WHITE)).join("") + side);
  return [...blank, ...rows, ...blank].join("\n");
}

const qrSafe = (value) => String(value ?? "").replace(/\u00a7./g, "").replace(/[^\x21-\x7e]+/g, "_");

// Fields: [key, value, max length]. A field that no longer fits is cut or dropped, so the short facts go first and free text last.
export function qrPayload(head, fields) {
  let out = head;
  for (const [key, value, max = 24] of fields) {
    const room = QR_MAX_BYTES - out.length - key.length - 2;
    const text = qrSafe(value).slice(0, Math.min(max, room));
    if (room > 0 && text) out += ` ${key}=${text}`;
  }
  return out;
}
