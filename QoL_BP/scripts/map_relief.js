// North is up. Project the height field toward the north, paint far to near,
// joining each exposed south edge to the next top. The anchor plane is the
// center sample, not player Y (jumping must not move the whole landscape).
import { tileFor, WATER_TILES, SONAR, FACES } from "./map_atlas.js";

const clamp = (n, limit) => Math.max(-limit, Math.min(limit, n));

function facade(mat) {
  if (mat.startsWith("roof")) return "timber";
  if (mat.startsWith("leaves")) return "canopy";
  if (mat.includes("terracotta") || mat === "red_sand") return "brick";
  if (mat === "sand" || mat === "snow" || mat === "ice") return "pale";
  if (/^(grass|moss|podzol|dirt|path|farmland|mud|mycelium)$/.test(mat)) return "earth";
  return "rock";
}

export function paintRelief(samples, zoom, raised) {
  const rows = samples.length, cols = samples[0].length;
  const hr = rows >> 1, hc = cols >> 1;
  const origin = samples[hr][hc]?.y;
  const limit = zoom === 1 ? 4 : 2;
  const lifts = samples.map((row, r) => row.map((s, c) => {
    if (!raised || !s || origin == null) return 0;
    // Taper at the frame and player so neither the border nor the player can be occluded.
    const cap = Math.min(limit, r, rows - 1 - r, Math.max(0, Math.max(Math.abs(r - hr), Math.abs(c - hc)) - 1));
    const step = zoom === 1 ? 2 : 3;
    return clamp(Math.round((s.y - origin) / step), cap);
  }));
  const grid = Array.from({ length: rows }, () => Array.from({ length: cols }, () => [null, SONAR.unknown]));
  for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
    const s = samples[r][c];
    if (!s) continue;
    const north = samples[Math.max(0, r - 1)][c] ?? s;
    const west = samples[r][Math.max(0, c - 1)] ?? s;
    const dn = s.y - north.y, dw = s.y - west.y;
    let shade = dn <= -2 || dw <= -2 || dn + dw <= -2 ? 3 :
      dn >= 2 || dw >= 2 || dn + dw >= 2 ? 0 : dn + dw < 0 ? 2 : 1;
    // Cast along the light vector, not along entire rows/columns.
    for (let k = 1; k <= 3 && k <= c && k <= r; k++) {
      const caster = samples[r - k][c - k];
      if (caster && caster.y - s.y >= k * zoom * 2) {
        shade = Math.max(shade, k === 1 ? 3 : 2);
        break;
      }
    }
    const row = r - lifts[r][c];
    const top = s.water ? WATER_TILES[clamp((s.depth || 1) - 1, 7)] : tileFor(s.mat, shade);
    grid[row][c] = [null, top];
    if (r + 1 >= rows) continue;
    const end = r + 1 - lifts[r + 1][c];
    if (end <= row + 1) continue;
    // Wood decks use plain courses; reserve window details for roofs.
    const face = s.mat.startsWith("wood") ? [tileFor(s.mat, 2), tileFor(s.mat, 3)] : FACES[facade(s.mat)];
    for (let y = row + 1; y < end; y++) {
      grid[y][c] = [null, s.water || s.mat === "lava" ? top : face[y === end - 1 ? 1 : 0]];
    }
  }
  return { grid, lifts };
}
