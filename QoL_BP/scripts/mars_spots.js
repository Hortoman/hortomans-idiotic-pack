// FOR CLAUDE: where a town of Mars would stand (2.80.0; before in mars_towns.js). Pure maths, imports nothing: marsgeo.js needs it too, to leave the ground of the towns as the real map has it.
export const NX = 24;
export const NZ = 12;
const CHANCE = 0.55, W = 8192, HZ = 4096;
export const spotHash = (i, j, n) => { let h = Math.imul(i * 374761393 ^ j * 668265263 ^ n * 1274126177, 1274126177); h ^= h >>> 13; h = Math.imul(h, 2147483647) ^ (h >>> 16); return ((h >>> 0) % 10000) / 10000; };
/** [mx, mz] of cell (i, j), or null. */
export function townSpot(i, j) {
  if (j < 0 || j >= NZ || spotHash(i, j, 1) >= CHANCE) return null;
  const cw = W / NX, ch = HZ / NZ; return [Math.round((i * cw + cw / 2 + (spotHash(i, j, 2) - 0.5) * 160) / 16) * 16, Math.round((j * ch + ch / 2 + (spotHash(i, j, 3) - 0.5) * 160) / 16) * 16];
}
/** The factory of Ares on the south wall of Argyre (../mars_factory.py): its corner and size on the map. */
export const FACTORY = { mx: 4928, mz: 3248, w: 128, h: 208 };
/** Distance to the factory's ground, 0 inside. */
export const toFactory = (mx, mz) => Math.max(0, FACTORY.mx - mx, mx - FACTORY.mx - FACTORY.w, FACTORY.mz - mz, mz - FACTORY.mz - FACTORY.h);
const spots = []; for (let i = 0; i < NX; i++) for (let j = 0; j < NZ; j++) spots.push(townSpot(i, j));
/** Distance to the nearest town's middle, at most 999. */
export function toTown(mx, mz) {
  const ci = Math.floor(mx / (W / NX)), cj = Math.floor(mz / (HZ / NZ)); let d = 999;
  for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) { if (cj + b < 0 || cj + b >= NZ) continue; const s = spots[(((ci + a) % NX) + NX) % NX * NZ + cj + b]; if (!s) continue; const dx = Math.abs(s[0] - mx); d = Math.min(d, Math.max(Math.min(dx, W - dx), Math.abs(s[1] - mz))); }
  return d;
}
