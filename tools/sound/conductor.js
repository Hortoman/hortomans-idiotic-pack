// The conductor: decides in every tick which music plays. Pure, no game calls: the test, the listening page and (when he says so) the pack use this same file.
//   const c = conductor(score);  for (const o of c.step(tick, bodies, inside)) ...
//   score    score.json, made by make.py          bodies   [{ ph, act, t, stage }], what kit.fights holds          inside   is the player near enough to hear it
//   orders:  { bed: name, fade }  start this loop       { bed: null }  the loop stops       { scene: name }  play once       { cut: name }  stop that one now
// The game can neither start a sound in its middle nor lay two sounds exactly on each other. So nothing here needs either: a scene is ONE sound as long as the clip and begins with it, and the loop after it begins where the scene ends.
export function conductor({ when, sounds, place }) {
  let bed, scene, over = 0, key;
  const fresh = 3;          // a clip seen this many ticks late still gets its music; later the blows would no longer fall together
  return {
    get bed() { return bed; }, get scene() { return scene; },
    step(now, bodies, inside = true) {
      const out = [], to = (n, fade) => { if (n === bed) return; bed = n; out.push({ bed: n ?? null, fade }); }, cut = () => { if (scene && now < over) out.push({ cut: scene }); scene = undefined; };
      if (!inside) { cut(); key = undefined; to(undefined); return out; }
      const lead = bodies.find((b) => when.scene[`${b.ph}:${b.act}`]), k = lead && `${lead.ph}:${lead.act}`, name = lead && when.scene[k];
      if (k && (k !== key || lead.t < (this.t ?? 0))) {
        if (lead.t <= fresh) { cut(); to(undefined); scene = name; over = now - lead.t + sounds[name].ticks; out.push({ scene: name }); } else if (scene) cut();
      } else if (!k && scene) { cut(); }          // the clip ended before its music (all stakes out): silence at once, the next thing has the word. If it ended in time its echo rings on
      key = k; this.t = lead?.t; if (scene && now < over) return out; if (scene) scene = undefined;
      const b = bodies.find((q) => when.bed[q.stage] ?? when.bed[q.ph]); if (k && bodies.length) return out; to(b ? when.bed[b.stage] ?? when.bed[b.ph] : place ?? undefined, 0.05); return out;
    },
  };
}
