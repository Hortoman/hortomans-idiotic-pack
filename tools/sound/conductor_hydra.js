// The conductor of the pale hydra: what plays in every tick. Pure, no game calls, like conductor.js (same orders: bed, scene, over, cut). The mock fight, the listening page and, once he says so, the pack use this same file.

/** What there is of it right now, said in one line. fights: the fights that belong to one hydra (one body, or the two halves, or the last scene), as hydra.js keeps them */
export function seen(fights) {
  const f = fights.find((g) => g.ph === "5") ?? fights.find((g) => g.ph === "R") ?? fights[0]; if (!f) return undefined;
  const M = f.mouth; return { ph: f.ph === "R" || f.ph === "L" ? "twins" : f.ph, act: f.act, t: f.t, stage: f.stage, stakes: f.stakes?.reduce((n, s) => n + (s.hp > 0), 0), hangs: !!f.dazed, anger: f.both?.anger ?? 0, held: fights.some((g) => !!g.held), crash: f.act === "crash", cry: M?.kind, cried: M?.at };
}
/** fall and the 16 seconds on its back are ONE sound, "climb"; so are a meal and the melting that always follows it ("clash", "chase"). If a scene comes that is not expected, the old sound is cut and the new one begins */
export function seam({ when, sounds }) {
  let bed, scene, over = 0, since = 0, key, was, owed, last = -999, heard, alive = false;
  const SCENE = { "1:wake": "wake", "1:crack": "crack", "2:split": "neck", "3:split": "ribs", "4:split": "parting", "5:clash": "clash", "5:chase_r": "chase", "5:chase_l": "chase", "5:idle": "feast", "5:death": "death", "5:death_r": "death_long", "5:death_l": "death_long" };
  const nameOf = (f) => f.stage === "over" ? undefined : /^[234]$/.test(f.ph) && f.act === "fall" ? "climb" : /^[234]$/.test(f.ph) && f.act === "rise" ? "rise" : f.stage === "scene" ? SCENE[`${f.ph}:${f.act}`] : undefined;
  return {
    get bed() { return bed; }, get scene() { return scene; },
    /** f: seen(...), or undefined when nothing of it is left; dead: this cave's hydra is no more */
    step(now, f, dead, inside = true) {
      const out = [], to = (n) => { if (n === bed) return; bed = n; since = now; owed = undefined; out.push({ bed: n ?? null }); }, cut = () => { if (scene && now < over) out.push({ cut: scene }); scene = undefined; };
      if (!inside) { cut(); to(undefined); key = was = undefined; return out; }
      const k = f && `${f.ph}:${f.act}:${f.stage === "scene"}`, fresh = k !== key, old = was; key = k; was = f; const roared = f && f.cried !== undefined && f.cried !== heard && /^(roar|scream)$/.test(f.cry); if (f) heard = f.cried;          // a roar inside a scene belongs to the scene
      if (f && fresh && f.t <= 3) {
        const n = nameOf(f); if (n && !(scene && now < over && when.meal[scene] && /^death/.test(n))) { cut(); to(undefined); scene = n; over = now - f.t + sounds[n].ticks; out.push({ scene: n }); }
      }
      if (f?.stage === "lie" && old?.stage === "lie" && f.stakes < old.stakes) out.push({ over: "stake" });          // one is out
      if (scene && now < over && f && (f.stage === "scene" || f.stage === "lie")) return out;
      if (scene && now < over && !f && (when.meal[scene] || /^death/.test(scene))) return out;          // it is gone, and its last notes are not
      cut();
      if (!f) { to(dead ? when.after : undefined); return out; }
      if (f.stage === "scene" && bed) return out;          // the halves run into each other: the music runs with them
      const want = f.stage === "sleep" ? when.sleep : f.ph === "5" ? undefined : when.bed[f.ph === "twins" ? f.anger >= when.quarrel ? "quarrel" : "twins" : f.ph === "3" && f.hangs ? "3x" : f.ph], bar = when.bar[bed];
      if (want !== bed && bar && when.bar[want] === bar && (now - since) % bar) { /* the same field, the same step: it waits for the end of the bar */ } else to(want);
      if (f.stage !== "fight") return out;
      if (old && f.crash && !old.crash) { out.push({ over: "wall" }); last = now; owed = undefined; return out; }
      if (old && f.held && !old.held && now - last > 50) { out.push({ over: "caught" }); last = now; owed = undefined; return out; }
      const c = when.cry[bed]; if (roared && c && now - last > 110) owed = c;
      const b = when.bar[bed]; if (owed && b && Math.floor((now - since) * 8 / b) !== Math.floor((now - since - 1) * 8 / b)) { out.push({ over: `${owed}_cry` }); owed = undefined; last = now; }
      return out;
    },
  };
}
