// ---- the end: a lid over it all, a lever, a bird
let home; const nest = () => { const h = { mid: { x: 0, y: 0, z: 14 }, armed: false, open: false, bird: { lid: 44, lever: { x: -15, y: 1, z: 2 }, isOpen: () => h.open, arm: () => { h.armed = true; }, gone: () => {} } }; return h; };
const walls = () => sys.dim.ents.filter((e) => e.typeId === "qol:ares_5").map((e) => { const a = e.as5 ??= { other: true, ph: "5", e, loc: e.location, yaw: e.rot, t: 0 }, act = e.props["qol:act"] ? "cut" : "idle"; if (a.act !== act) { a.act = act; a.t = 0; } else a.t++; return a; });
const others = () => [...walls(), ...birds_()], birds_ = () => X.birds.flatMap((b) => { const a = b.as4 ??= { other: true, ph: "4" }; Object.assign(a, { e: b.e, loc: b.loc, yaw: b.yaw, act: b.act, t: b.t, looks: b.look }); if (!b.husk) return [a]; const h = b.as3 ??= { other: true, ph: "3", act: "husk", e: b.husk, yaw: b.husk.rot, loc: b.husk.location, t: 0 }; return [a, h]; });
function scenery() {
  const b = X.birds[0]; if (b) { const h = me.getHeadLocation(), v = [b.loc.x - h.x, b.loc.y + 1 - h.y, b.loc.z - h.z], n = Math.hypot(...v); if (sys.tick - swung > 20) { me.look = v.map((q) => q / n); if (me.speed < 0.02) me.face = Math.atan2(v[0], v[2]); } } X.tick();
  const l = home?.bird.lever; if (home?.armed && !home.open && Math.hypot(l.x - me.location.x, l.z - me.location.z) < 2.2) { home.open = true; sys.said = "The lever gives way. Above you the lid draws apart."; sys.saidAt = sys.tick; play("anvil", l); }
  for (const i of [...(sys.dim.items ?? [])]) if (Math.hypot(i.l.x - me.location.x, i.l.z - me.location.z) < 1.6) { sys.dim.items.splice(sys.dim.items.indexOf(i), 1); sys.said = "You pick up: " + (i.id === "qol:phoenix_down" ? "Phoenix Down" : "Tantalum Upgrade"); sys.saidAt = sys.tick; }
}
function props() {
  if (!home) return; const g = (q) => [q.x * U, q.y * U, q.z * U], l = home.bird.lever, on = home.armed ? 0.5 + 0.5 * Math.sin(clock * 5) : 0; box([0, -8, 0], [16, 16, 16], 0, [0.23, 0.2, 0.19], g(l)); box([0, 8, 0], [4, 18, 4], 0, [0.45 + 0.5 * on, 0.3 + 0.35 * on, 0.16], g(l), home.open ? 0.7 : -0.7);
  if (!home.open && X.birds.length) for (const s of [-1, 1]) box([0, 8, 0], [136, 14, 272], 0, [0.25, 0.15, 0.11], [s * 69, home.bird.lid * U, 14 * U]);
  for (const s of X.sparks) { const k = 5 + 2 * Math.sin(clock * 14), c = s.item === "qol:phoenix_down" ? [1, 0.78, 0.3] : [0.45, 0.65, 1]; box([0, 0, 0], [k, k, k], clock * 4, c, g(s)); box([0, 0, 0], [k * 0.5, k * 3, k * 0.5], clock * 2, c, g(s)); } for (const i of sys.dim.items ?? []) { const c = i.id === "qol:phoenix_down" ? [0.95, 0.6, 0.2] : [0.4, 0.55, 0.85]; box([0, 7 + 2 * Math.sin(clock * 3), 0], [7, 9, 2], clock * 1.6, c, g(i.l)); }
}
