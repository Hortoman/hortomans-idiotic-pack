// No move of any animal has keys after its own end: the game never gets there, cuts the step short and the animal jumps each time it repeats.
import { readFileSync, readdirSync } from "node:fs";
const dir = `${process.env.QOL_RP}/animations`, bad = []; let clips = 0;
for (const f of readdirSync(dir).filter((n) => n.endsWith(".json"))) for (const [name, c] of Object.entries(JSON.parse(readFileSync(`${dir}/${f}`, "utf8")).animations)) {
  clips++; if (!c.animation_length) continue;
  const late = Object.entries(c.bones ?? {}).filter(([, chs]) => Object.values(chs).some((ch) => ch && typeof ch === "object" && !Array.isArray(ch) && Object.keys(ch).some((t) => Number(t) > c.animation_length + 0.001)));
  if (late.length) bad.push(`${name} (${late.length} bones)`);
}
console.log((bad.length ? "FAIL " : "ok   ") + `${clips} moves, none with keys after its end${bad.length ? ": " + bad.join(", ") : ""}`);
