// Plays the skeletons on a web page straight from the files of the game: bones, clips and skins, one shared WebGL canvas for all stages.
// Axes are those of Bedrock (front is -z, x runs the other way and is turned round when drawn). Files come from export.py.
const RAD = Math.PI / 180, K = 16 / .54, files = {}, json = u => files[u] ??= fetch(u).then(r => { if (!r.ok) throw Error(u); return r.json(); });
const mm = (a, b) => { const o = Array(9); for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) o[i * 3 + j] = a[i * 3] * b[j] + a[i * 3 + 1] * b[3 + j] + a[i * 3 + 2] * b[6 + j]; return o; };
const mv = (a, v) => [a[0] * v[0] + a[1] * v[1] + a[2] * v[2], a[3] * v[0] + a[4] * v[1] + a[5] * v[2], a[6] * v[0] + a[7] * v[1] + a[8] * v[2]];
const turn = (a, b, c) => { const x = -a * RAD, y = b * RAD, z = -c * RAD, cx = Math.cos(x), sx = Math.sin(x), cy = Math.cos(y), sy = Math.sin(y), cz = Math.cos(z), sz = Math.sin(z); return [cz * cy, cz * sy * sx - sz * cx, cz * sy * cx + sz * sx, sz * cy, sz * sy * sx + cz * cx, sz * sy * cx - cz * sx, -sy, cy * sx, cy * cx]; };
const at = (k, t, rest) => { if (!k) return rest; const n = k.length - 1; if (t <= k[0][0]) return k[0].slice(1); if (t >= k[n][0]) return k[n].slice(1); let a = 0, b = n; while (b - a > 1) { const m = a + b >> 1; k[m][0] <= t ? a = m : b = m; } const u = (t - k[a][0]) / (k[b][0] - k[a][0]); return [1, 2, 3].map(i => k[a][i] + (k[b][i] - k[a][i]) * u); };
const calm = matchMedia('(prefers-reduced-motion:reduce)');

const big = document.createElement('canvas'), gl = big.getContext('webgl', { alpha: true, antialias: true });
let P, Q;
if (gl) {
  const prog = (v, f) => { const p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]]) { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); gl.attachShader(p, o); } gl.linkProgram(p); return p; };
  P = prog(`attribute vec3 p,n;attribute vec2 t;attribute float b;uniform vec4 B[114];uniform mat4 m;uniform float shade;varying vec2 u;varying float l;
void main(){int i=int(b+.5)*3;vec4 q=vec4(p/64.,1.);vec3 w=vec3(dot(B[i],q),dot(B[i+1],q),dot(B[i+2],q)),k=vec3(dot(B[i].xyz,n),dot(B[i+1].xyz,n),dot(B[i+2].xyz,n));w.x=-w.x;k.x=-k.x;k/=length(k)+.0001;
if(shade>.5)w=vec3(w.x-max(w.y,0.)*.45,0.,w.z+max(w.y,0.)*.3);u=t/16384.;l=.62+.3*k.y+.28*max(0.,dot(k,normalize(vec3(.7,.35,-.65))));gl_Position=m*vec4(w,1.);}`,
  `precision highp float;uniform sampler2D x;uniform float shade,hot;varying vec2 u;varying float l;void main(){vec4 c=texture2D(x,u);if(c.a<.1)discard;if(shade>.5){gl_FragColor=vec4(0.,0.,0.,.34);return;}float g=(1.-c.a)*hot;gl_FragColor=vec4(c.rgb*mix(l,1.25,min(1.,g*1.4)),1.);}`);
  Q = prog(`attribute vec4 p;uniform mat4 m;uniform float k;varying float a;void main(){gl_Position=m*vec4(p.xyz,1.);a=p.w;gl_PointSize=max(1.5,k*(.5+a)/gl_Position.w);}`, `precision mediump float;varying float a;void main(){gl_FragColor=vec4(vec3(1.,.38+.4*a,.1+.2*a)*a,a);}`);
}
const bodies = {};
const body = id => bodies[id] ??= (async () => {
  const [d, im] = await Promise.all([json(`m/${id}.json`), fetch(`m/${id}.png`).then(r => r.blob()).then(b => createImageBitmap(b, { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }))]), raw = Uint8Array.from(atob(d.v), c => c.charCodeAt(0));
  const buf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, buf); gl.bufferData(gl.ARRAY_BUFFER, raw, gl.STATIC_DRAW);
  const tex = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, tex); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, im);
  for (const [a, b] of [[gl.TEXTURE_MIN_FILTER, gl.NEAREST], [gl.TEXTURE_MAG_FILTER, gl.NEAREST], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, a, b);
  return { buf, tex, n: d.count, bones: d.bones, ix: Object.fromEntries(d.bones.map((b, i) => [b[0], i])), hot: id.startsWith('marrow') };
})();
// a clip of Marrow's own if he has one, else the one he shares with the others
const clipOf = async (mob, kind, name) => (mob === 'marrow' && (await json(`c/marrow_${kind}.json`))[name]) || (await json(`c/evil_${kind}.json`))[name];

const HAND = ['armL', 'foreL', 'handL', 'claw0', 'claw1', 'claw2', 'claw3', 'tip0', 'tip1', 'tip2', 'tip3'];
// the same rules as the render controller of the game: arms 0 weapon, 1 nothing, 2 one rib, 3 two ribs
function hidden(a, s, t) {
  const arms = typeof s.arms === 'function' ? s.arms(t) : s.arms || 0, h = new Set();
  if (arms && !(s.fly && t >= s.fly)) h.add('weapon'); if (arms >= 2) h.add('ribR'); if (arms >= 3) h.add('ribL');
  if (arms < 2 && !s.ribs) h.add('dagR'); if (arms < 3 && s.ribs !== 2) h.add('dagL');
  if (arms && a.kind === 'spare_arm' && !(s.fly && t >= s.fly)) HAND.forEach(b => h.add(b));
  if (a.kind === 'legs' && s.c !== 'boo') { h.add('eyeL'); h.add('eyeR'); } return h;
}
function pose(a, s, t, mix, keep) {
  const B = a.b.bones, M = [], out = new Float32Array(114 * 4), R0 = turn(0, -(a.yaw || 0), 0), T0 = [-(a.x || 0) * K, (a.y || 0) * K, (a.z || 0) * K], gone = hidden(a, s, t), C = s.clip, tt = C.l ? t % C.n : Math.min(t, C.n), last = [];
  if (a.y) { const c = Math.sin(t * 5) * .6; T0[1] += c; }
  for (let i = 0; i < B.length; i++) {
    const [name, par, p, rest] = B[i], ch = C.b[name] || []; let r = at(ch[0], tt, [0, 0, 0]), x = at(ch[1], tt, [0, 0, 0]), z = at(ch[2], tt, [1, 1, 1]);
    if (mix < 1 && a.was?.[i]) { const w = a.was[i], f = (o, n) => n.map((v, k) => o[k] + (v - o[k]) * mix); r = f(w[0].map((v, k) => v + 360 * Math.round((r[k] - v) / 360)), r); x = f(w[1], x); z = f(w[2], z); }
    last[i] = [r, x, z]; if (gone.has(name)) z = [0, 0, 0];
    let A = turn(r[0] + rest[0], r[1] + rest[1], r[2] + rest[2]); A = A.map((v, k) => v * z[k % 3]); const q = mv(A, p); let T = [p[0] + x[0] - q[0], p[1] + x[1] - q[1], p[2] + x[2] - q[2]];
    const [PA, PT] = par < 0 ? [R0, T0] : M[par], w = mv(PA, T); T = [w[0] + PT[0], w[1] + PT[1], w[2] + PT[2]]; A = mm(PA, A);
    if (name === 'weapon' && s.fly && t >= s.fly) {                       // out of his hand: where it was, plus where it goes
      const f = s.frozen ||= pose(a, { ...s, fly: 0, arms: 0 }, s.fly, 1).M[i], d = t - s.fly, c = mv(f[0], p).map((v, k) => v + f[1][k]), e = [c[0] + s.to[0] * d * K, Math.max(3, c[1] + s.to[1] * d * K - 9.8 * d * d * K / 2), c[2] + s.to[2] * d * K], down = e[1] <= 3, dd = down ? s.land ??= d : d;
      if (down) { e[0] = c[0] + s.to[0] * dd * K; e[2] = c[2] + s.to[2] * dd * K; } A = mm(turn(-s.spin * dd, 0, 0), f[0]); const g = mv(A, p); T = e.map((v, k) => v - g[k]); if (d > 1.1) A = A.map(() => 0);
    }
    M[i] = [A, T]; for (let k = 0; k < 3; k++) { out[i * 12 + k * 4] = A[k * 3]; out[i * 12 + k * 4 + 1] = A[k * 3 + 1]; out[i * 12 + k * 4 + 2] = A[k * 3 + 2]; out[i * 12 + k * 4 + 3] = T[k]; }
  }
  if (keep) a.last = last; return { M, out };
}
const spot = (a, M, n) => { const i = a.b.ix[n], q = mv(M[i][0], a.b.bones[i][2]); return [-(q[0] + M[i][1][0]), q[1] + M[i][1][1], q[2] + M[i][1][2]]; };

const stages = new Set(), seen = new IntersectionObserver(es => es.forEach(e => { e.target.stage.near = e.isIntersecting; if (e.isIntersecting) e.target.stage.wake?.(); }), { rootMargin: '200px' });
export class Stage {
  // actors: { mob, kind, x, y, z, yaw, steps: [{ c, d, arms, fly, to, spin, ribs }] } ; a step plays its clip for d seconds (or once)
  constructor(cv, o = {}) { Object.assign(this, { cv, ctx: cv.getContext('2d'), yaw: 24, pitch: 7, t: 0, on: !calm.matches, near: false, turnBy: 0, zoom: 1, ...o }); cv.stage = this; stages.add(this); seen.observe(cv); let from = null; cv.addEventListener('pointerdown', e => { from = [e.clientX, this.yaw]; cv.setPointerCapture(e.pointerId); }); cv.addEventListener('pointermove', e => { if (from) { this.yaw = from[1] - (e.clientX - from[0]) * .6; this.dirty = true; } }); for (const n of ['pointerup', 'pointercancel']) cv.addEventListener(n, () => from = null); cv.addEventListener('keydown', e => { const d = { ArrowLeft: 12, ArrowRight: -12 }[e.key]; if (d) { this.yaw += d; this.dirty = true; e.preventDefault(); } }); }
  async show(actors, o = {}) {
    if (!gl) return; const my = this.job = {};
    const go = async () => {
      const L = await Promise.all(actors.map(async a => ({ ...a, b: await body(`${a.mob}_${a.kind}`), steps: await Promise.all(a.steps.map(async s => { const clip = s.clip || await clipOf(a.mob, a.kind, s.c); return { ...s, clip, d: s.d || clip.n }; })) })));
      if (this.job !== my) return; if (this.cast?.length === L.length) L.forEach((a, i) => { if (this.cast[i].b === a.b) a.was = this.cast[i].last; });
      for (const a of L) a.len = a.steps.reduce((n, s) => n + s.d, 0); this.cast = L; this.t = 0; this.since = 0; this.dirty = true; if (o.yaw !== undefined) this.yaw = o.yaw; if (o.play) this.on = true; this.fit(); this.cv.closest('.stage')?.classList.add('up');
    };
    if (this.near) return go(); this.wake = () => { this.wake = null; go(); };
  }
  when(a, t) { t %= a.len; let i = 0; while (i < a.steps.length - 1 && t >= a.steps[i].d) t -= a.steps[i++].d; return [a.steps[i], t, i]; }
  fit() { let lo = [1e9, 0, 1e9], hi = [-1e9, 0, -1e9]; for (const a of this.cast) for (const s of a.steps) for (let k = 0; k <= 6; k++) { const { M } = pose(a, { ...s, fly: 0 }, s.d * k / 6, 1); a.b.bones.forEach((b, i) => { if (!M[i][0].some(v => v)) return; const q = spot(a, M, b[0]), m = b[0] === 'head' ? 11 : b[0] === 'weapon' ? 12 : 4; for (const j of [0, 1, 2]) { lo[j] = Math.min(lo[j], q[j] - m); hi[j] = Math.max(hi[j], q[j] + m); } }); } this.aim = { c: lo.map((v, k) => (v + hi[k]) / 2), h: (hi[1] - Math.max(-4, lo[1])) / 2, r: Math.hypot(hi[0] - lo[0], (hi[2] - lo[2]) * .7) / 2 }; this.aim.c[1] = (hi[1] + Math.max(-4, lo[1])) / 2; this.cam ||= structuredClone(this.aim); }
  draw(dt) {
    const c = this.cv, W = Math.round(c.clientWidth * Math.min(2, devicePixelRatio || 1)), H = Math.round(c.clientHeight * Math.min(2, devicePixelRatio || 1)); if (!W || !H) return; if (c.width !== W || c.height !== H) { c.width = W; c.height = H; } if (big.width < W) big.width = W; if (big.height < H) big.height = H;
    const e = Math.min(1, dt * 6), A = this.aim, V = this.cam; for (let k = 0; k < 3; k++) V.c[k] += (A.c[k] - V.c[k]) * e; V.h += (A.h - V.h) * e; V.r += (A.r - V.r) * e;
    const f = Math.tan(15 * RAD), asp = W / H, d = Math.max(V.h / f, V.r / (f * asp)) * 1.04 / this.zoom + V.r * .35, y = this.yaw * RAD, p = this.pitch * RAD, z = [Math.sin(y) * Math.cos(p), Math.sin(p), -Math.cos(y) * Math.cos(p)], eye = V.c.map((v, k) => v + z[k] * d), X = [z[2], 0, -z[0]].map(v => v / Math.hypot(z[2], z[0])), Y = [z[1] * X[2], z[2] * X[0] - z[0] * X[2], -z[1] * X[0]], dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], n = 4, r = d + 2000, q = (r + n) / (n - r), w = 2 * r * n / (n - r);
    const R = [X.map(v => v / (f * asp)), Y.map(v => v / f), z.map(v => v * q), z.map(v => -v)], S = [-dot(X, eye) / (f * asp), -dot(Y, eye) / f, -dot(z, eye) * q + w, dot(z, eye)], m = new Float32Array(16); for (let i = 0; i < 3; i++) for (let j = 0; j < 4; j++) m[i * 4 + j] = R[j][i]; for (let j = 0; j < 4; j++) m[12 + j] = S[j];
    gl.viewport(0, 0, W, H); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); gl.useProgram(P); gl.uniformMatrix4fv(gl.getUniformLocation(P, 'm'), false, m); const loc = ['p', 'n', 't', 'b'].map(v => gl.getAttribLocation(P, v)), U = v => gl.getUniformLocation(P, v), dots = [];
    const ready = this.cast.map((a, ai) => { const [s, t, i] = this.when(a, this.t); if (a.at !== i) { if (a.at !== undefined) a.was = a.last; a.at = i; a.since = 0; if (s.fly) s.land = undefined; } a.since = (a.since ?? 0) + dt; const o = pose(a, s, t, a.was ? Math.min(1, a.since / .16) : 1, true); if (a.b.hot) for (let j = 0; j < 26; j++) { const h = Math.sin(j * 91.7 + ai) * 43758.5, u = h - Math.floor(h), g = (this.t * (.25 + u * .3) + u * 7) % 1, k = o.M[(j * 7) % a.b.bones.length], v = a.b.bones[(j * 7) % a.b.bones.length][2], l = mv(k[0], v); if (k[0].some(v => v)) dots.push(-(l[0] + k[1][0]) + Math.sin(g * 9 + j) * 4, l[1] + k[1][1] + g * 34, l[2] + k[1][2] + Math.cos(g * 7 + j) * 4, (1 - g) * .8); } if (s.c === 'blow') for (const t0 of [.9, 1.15, 1.4]) { const g = t - t0; if (g > 0 && g < .6) { const v = spot(a, o.M, 'jaw'); for (let j = 0; j < 7; j++) dots.push(v[0], v[1], v[2] - 34 - (g - j * .012) * 11 * K, 1.9 - j * .25); } } return { a, o }; });
    for (const shade of [1, 0]) { shade ? gl.disable(gl.DEPTH_TEST) : gl.enable(gl.DEPTH_TEST); gl.disable(gl.BLEND); gl.uniform1f(U('shade'), shade); for (const { a, o } of ready) { gl.bindBuffer(gl.ARRAY_BUFFER, a.b.buf); loc.forEach((l, i) => { if (l >= 0) { gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, [3, 3, 2, 1][i], gl.SHORT, false, 18, [0, 6, 12, 16][i]); } }); gl.bindTexture(gl.TEXTURE_2D, a.b.tex); gl.uniform1f(U('hot'), a.b.hot ? 1 : 0); gl.uniform4fv(U('B'), o.out); gl.drawArrays(gl.TRIANGLES, 0, a.b.n); } }
    if (dots.length) { loc.forEach(l => l > 0 && gl.disableVertexAttribArray(l)); gl.useProgram(Q); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); gl.depthMask(false); gl.uniformMatrix4fv(gl.getUniformLocation(Q, 'm'), false, m); gl.uniform1f(gl.getUniformLocation(Q, 'k'), H * 2.6); gl.bindBuffer(gl.ARRAY_BUFFER, Stage.pts ||= gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(dots), gl.DYNAMIC_DRAW); const l = gl.getAttribLocation(Q, 'p'); gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, 4, gl.FLOAT, false, 0, 0); gl.drawArrays(gl.POINTS, 0, dots.length / 4); gl.depthMask(true); gl.disable(gl.BLEND); }
    this.ctx.clearRect(0, 0, W, H); this.ctx.drawImage(big, 0, big.height - H, W, H, 0, 0, W, H); this.dirty = false;
  }
}
let then = 0; const tick = now => { const dt = Math.min(.05, (now - then) / 1000); then = now; for (const s of stages) { if (!s.near || !s.cast) continue; if (s.on) s.t += dt; s.since += dt; if (s.on || s.dirty || s.since < 1) s.draw(dt); } requestAnimationFrame(tick); }; requestAnimationFrame(tick);
addEventListener('resize', () => stages.forEach(s => s.dirty = true));
export const able = !!gl;
