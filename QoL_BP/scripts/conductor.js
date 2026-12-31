// GENERATED copy of tools/sound/conductor.js (tools/sound/pack.py). Do not edit here.
// The conductors: they decide in every tick (a twentieth of a second) what plays. Pure, no game calls: the tests, the listening page and (when he says so) the pack use this same file.
// Orders: { bed: name } start this loop, the old one stops · { bed: null } the loop stops · { scene: name } play once · { over: name } play once on top of the loop · { cut: name } stop that one now
// The game can neither start a sound in its middle nor lay two exactly on each other. So a change happens at the end of a bar, and what covers the seam is a sound of its own that is exactly as long as it has to be.

export const LEVELS = ["calm", "few", "many", "horde"], FROM = [0, 1, 4, 8];          // so much danger near him (weights below) and the music goes up
export const WEIGHT = { "minecraft:vindicator": 1.5, "minecraft:evoker": 2, "minecraft:wither_skeleton": 1.5, "minecraft:blaze": 1.5, "minecraft:piglin_brute": 2, "minecraft:cave_spider": 0.75 };          // all others 1
const HOLD = 80, QUIET = 50;          // four seconds before it calms down a step, two and a half with nobody left before it says "clear"
/** Babel. zones: [[last floor, name], ...]; bar: ticks in a bar of each zone */
export function tower({ when: { bar, zones }, sounds }) {
  let bed, since = 0, zone, level = 0, below, busy = 0, after, lastUp = -999;
  const zoneOf = (n) => zones.find(([to]) => n <= to)?.[1] ?? zones.at(-1)[1], levelOf = (d) => FROM.findLastIndex((v) => d >= v);
  return {
    get level() { return level; }, get bed() { return bed; },
    /** danger: the weights of all enemies near him, added; floor: 1 to 35 */
    step(now, danger, floor, inside = true) {
      const out = [], play = (n) => { bed = n; since = now; out.push({ bed: n ?? null }); }, sting = (z, n) => { const s = `${z}_${n}`; out.push({ bed: null }, { scene: s }); bed = undefined; busy = now + sounds[s].ticks; };
      if (!inside) { if (bed || busy > now) { out.push({ bed: null }); if (after) out.push({ cut: after }); } bed = after = undefined; busy = 0; level = 0; zone = undefined; return out; }
      const z = zoneOf(floor), want = levelOf(danger); zone ??= z;
      if (busy > now) { if (want > level) level = want; return out; }          // a sting is playing; whoever comes meanwhile counts for what follows it
      after = undefined; if (!bed) { zone = z; below = undefined; play(`${zone}_${LEVELS[level]}`); return out; }
      if (level === 0 && want > 0) { zone = z; level = want; sting(zone, "open"); after = `${zone}_open`; return out; }          // seen: at once
      if (want < level) below ??= now; else below = undefined;
      if (level > 0 && danger <= 0 && now - below >= QUIET) { level = 0; sting(zone, "clear"); after = `${zone}_clear`; return out; }
      if ((now - since) % bar[zone]) return out;          // everything else waits for the end of the bar
      if (want > level) { const big = now - lastUp > 200; level = want; zone = z; lastUp = now; if (big) { sting(zone, "up"); after = `${zone}_up`; } else play(`${zone}_${LEVELS[level]}`); return out; }
      if (want > 0 && want < level && now - below >= HOLD) { level--; below = now; zone = z; play(`${zone}_${LEVELS[level]}`); return out; }          // one step at a time
      if (z !== zone) { zone = z; play(`${zone}_${LEVELS[level]}`); } return out;
    },
  };
}
/** The summit. given: how many gifts (0 to 4), f: { ph, act, t, stage } or undefined, dead: this tower's Humbaba is no more; cry: what he cried in this very tick (boss_voice.js: f.mouth.kind), if anything
 *  Moments that always follow each other are ONE sound: "awake" runs from the last gift over the eye and the climb to the leap, "second" from the tearing of the skin to the roar of the old one. PART says when each of their parts has to come; comes it another time, the sound is wrong and the next one takes over
 *  A roar or a heavy blow is answered by a riff on top of the loop, in its time: on the next eighth of the bar */
export function rite({ when, sounds }) {
  let bed, scene, over = 0, had, ph, key, began = 0, since = 0, owed, last = -999;
  const SCENE = { "0:wake": "rise", "1:burst": "second", "2:fall_apart": "puppet", "3:fall_apart": "risen", "dying:idle": "death" }, PART = { awake: { "0:wake": when.awake, "1:break_free": when.awake + 286 }, rise: { "1:break_free": 286 }, second: { "2:opened": when.second } };
  return {
    get bed() { return bed; }, get scene() { return scene; },
    step(now, { given = 0, f, dead, cry }, inside = true) {
      const out = [], to = (n) => { if (n !== bed) { bed = n; since = now; owed = undefined; out.push({ bed: n ?? null }); } }, cut = () => { if (scene && now < over) out.push({ cut: scene }); scene = undefined; }, play = (n, late = 0) => { cut(); to(undefined); scene = n; began = now - late; over = now - late + sounds[n].ticks; out.push({ scene: n }); };
      if (!inside) { cut(); to(undefined); had = ph = key = undefined; return out; }
      const was = ph, k = f && `${f.ph}:${f.act}`, fresh = k !== key; ph = f?.ph; key = k; had ??= given;
      if (given > had) { had = given; play(given === 4 ? "awake" : `gift${given}`); return out; } had = given;
      if (f && f.stage !== "fight" && fresh && f.t <= 3) { const due = now < over ? PART[scene]?.[k] : undefined; if (due !== undefined && Math.abs(now - f.t - began - due) <= 4) return out; const n = SCENE[k] ?? (/^4./.test(f.ph) && f.act === "death" ? "death_cut" : undefined); if (n) { play(n, f.t); return out; } }
      if (f && was && f.ph !== was && /^4./.test(f.ph) && was[0] === "4") { out.push({ over: "limb" }); }          // over the music; the first time the music itself turns into the other one below
      if (f?.stage === "hung" && was && was !== "0") cut();          // he has won, or nobody is left: he hangs again
      if (scene && now < over && f?.stage !== "fight") return out; if (scene && now < over) { if (over - now > 8) cut(); else return out; } scene = undefined;
      to(f && f.stage !== "hung" && f.stage !== "over" ? when.bed[/^4./.test(f.ph) ? "4x" : f.ph] ?? bed : dead ? when.after : when.grove[Math.min(3, given)]);
      const bar = when.bar[bed]; if (!bar) return out; if (/^(roar|guts|look)$/.test(cry) && now - last > 60) owed = "cry"; else if (!owed && /^(heavy|grab|fuck|worm)$/.test(cry) && now - last > (/fuck|worm/.test(cry) ? 60 : 150)) owed = "hit";
      if (owed && Math.floor((now - since) * 8 / bar) !== Math.floor((now - since - 1) * 8 / bar)) { out.push({ over: `${bed}_${owed}` }); owed = undefined; last = now; } return out;
    },
  };
}
