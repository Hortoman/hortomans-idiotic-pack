// Draws what sim.js wrote down, with the pack's own models, moves and sheets. The bones are turned on the graphics chip, so that two giants, their worms and a crowd fit on a phone.
import { turn, mm, mv, add, sub, faces, channel, at } from "./maths.js";
const R = Math.PI / 180, SC = 1 / 16;
const VS = `#version 300 es
in vec4 p; in vec3 n; in vec2 t; uniform highp sampler2D b; uniform mat4 m; uniform mat4 w; uniform float red; out vec2 u; out float l; out float h;
void main(){ int i=int(p.w)*3; vec4 x=texelFetch(b,ivec2(i,0),0),y=texelFetch(b,ivec2(i+1,0),0),z=texelFetch(b,ivec2(i+2,0),0); vec4 q=vec4(p.xyz,1.); vec3 r=vec3(dot(x,q),dot(y,q),dot(z,q)),k=vec3(dot(x.xyz,n),dot(y.xyz,n),dot(z.xyz,n)); k/=max(length(k),1e-4); vec4 g=w*vec4(-r.x,r.y,r.z,1.); gl_Position=m*g; u=t; l=.76+.24*k.y+.07*abs(k.x); h=red; }`;
const FS = `#version 300 es
precision highp float; uniform sampler2D x; in vec2 u; in float l; in float h; out vec4 o; void main(){ vec4 c=texture(x,u); if(c.a<.5) discard; o=vec4(mix(c.rgb*l,vec3(.85,.12,.08),h),1.); }`;
const PV = `#version 300 es
in vec3 p; in vec4 c; uniform mat4 m; out vec4 k; void main(){ gl_Position=m*vec4(p,1.); k=c; }`, PF = `#version 300 es
precision highp float; in vec4 k; out vec4 o; void main(){ o=k; }`;
const open = async (url) => { const r = await fetch(url); if (!r.ok) throw new Error(url + " " + r.status); return r.json(); };
const bytes = (z) => Uint8Array.from(atob(z), (c) => c.charCodeAt(0)), packs = {}; let WHERE = {};
const raw = async (f) => bytes((await (packs[WHERE[f]] ??= open(`packs/${WHERE[f]}.json`)))[f]), unpack = async (f) => JSON.parse(await new Response(new Blob([await raw(f)]).stream().pipeThrough(new DecompressionStream("gzip"))).text());
export const mul = (a, b) => { const o = new Float32Array(16); for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) for (let k = 0; k < 4; k++) o[i * 4 + j] += a[k * 4 + j] * b[i * 4 + k]; return o; };
const near = (a, b, w) => a + (((b - a + 540) % 360 + 360) % 360 - 180) * w, clipAt = (a, t) => a.loop ? t % a.len : Math.min(t, a.len);
export async function viewer(cv) {
  const gl = cv.getContext("webgl2", { antialias: true, alpha: false }); if (!gl) throw new Error("this device draws no 3D here (WebGL 2 is missing)"); const INDEX = await open("index.json"); WHERE = INDEX.where;
  const prog = (v, f) => { const p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]]) { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(o)); gl.attachShader(p, o); } gl.linkProgram(p); return p; };
  const S = prog(VS, FS), P = prog(PV, PF), U = Object.fromEntries(["b", "m", "w", "red", "x"].map((n) => [n, gl.getUniformLocation(S, n)])), Pm = gl.getUniformLocation(P, "m"), boneTex = gl.createTexture(), loose = gl.createBuffer(), looseV = gl.createVertexArray();
  gl.bindTexture(gl.TEXTURE_2D, boneTex); for (const [a, b] of [[gl.TEXTURE_MIN_FILTER, gl.NEAREST], [gl.TEXTURE_MAG_FILTER, gl.NEAREST]]) gl.texParameteri(gl.TEXTURE_2D, a, b);
  gl.bindVertexArray(looseV); gl.bindBuffer(gl.ARRAY_BUFFER, loose); for (const [n, k, o] of [["p", 3, 0], ["c", 4, 12]]) { const l = gl.getAttribLocation(P, n); gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, k, gl.FLOAT, false, 28, o); }
  const shapes = {}, sheets = {}, M = {}, coming = {};
  const sheet = (k) => sheets[k] ??= (async () => { const im = await createImageBitmap(new Blob([await raw(`t/${k}.webp`)], { type: "image/webp" }), { premultiplyAlpha: "none", colorSpaceConversion: "none" }), t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, im); for (const [a, b] of [[gl.TEXTURE_MIN_FILTER, gl.NEAREST], [gl.TEXTURE_MAG_FILTER, gl.NEAREST], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, a, b); return t; })();
  const shape = (k, hide = []) => shapes[k + hide] ??= (async () => {
    const G = await unpack(`m/${k}.json`), up = Object.fromEntries(G.bones.map((b) => [b.name, b.parent])), deep = (n) => n === undefined ? 0 : 1 + deep(up[n]), bones = [...G.bones].sort((a, b) => deep(a.name) - deep(b.name)), idx = Object.fromEntries(bones.map((b, i) => [b.name.toLowerCase(), i])), V = [], no = hide.map((h) => new RegExp("^" + h.replace(/\*/g, ".*") + "$"));
    bones.forEach((b, i) => { b.par = b.parent ? idx[b.parent.toLowerCase()] : -1; b.pivot ??= [0, 0, 0]; b.rest = b.rotation ?? [0, 0, 0]; if (!no.some((h) => h.test(b.name))) for (const c of b.cubes ?? []) for (const f of faces(c, b)) for (const k of [0, 1, 2, 0, 2, 3]) V.push(...f.q[k], i, ...f.n, f.t[k][0] / G.w, f.t[k][1] / G.h); delete b.cubes; });
    const vao = gl.createVertexArray(), buf = gl.createBuffer(); gl.bindVertexArray(vao); gl.bindBuffer(gl.ARRAY_BUFFER, buf); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(V), gl.STATIC_DRAW); for (const [n, q, o] of [["p", 4, 0], ["n", 3, 16], ["t", 2, 28]]) { const l = gl.getAttribLocation(S, n); gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, q, gl.FLOAT, false, 36, o); } gl.bindVertexArray(null);
    return { bones, idx, vao, n: V.length / 9 };
  })();
  /** fetch a body's files once; ready(k) says whether they are here */
  function load(k) {
    return coming[k] ??= (async () => { const d = INDEX[k]; if (!d) { M[k] = null; return; } const [an, tex, ...sh] = await Promise.all([unpack(`m/${d.a}.json`), Promise.all(d.t.map(sheet)), ...d.g.map((g, i) => shape(g, d.hides?.[i] ?? d.hide))]), of = (s) => { const out = {}; for (const [c, a] of Object.entries(an)) { const ch = []; for (const [bn, q] of Object.entries(a.bones ?? {})) { const i = s.idx[bn.toLowerCase()]; if (i !== undefined) ch[i] = ["rotation", "position", "scale"].map((w) => channel(q[w])); } out[c] = { len: a.animation_length || 1, loop: a.loop === true, ch }; } return out; };
      M[k] = { d, tex, parts: sh.map((s) => ({ s, clips: of(s) })), Q: new Float32Array(Math.max(...sh.map((s) => s.bones.length)) * 12) }; })();
  }
  const Z = [0, 0, 0], O = [1, 1, 1];
  function pose(B, part, a, t, b, s, w, over, out, ot = 0, lay = []) {
    const T = []; part.s.bones.forEach((bn, i) => {
      const c = a?.ch[i] ?? [], g = over?.ch[i]; let r = at(c[0], t, Z), x = at(c[1], t, Z), e = at(c[2], t, O);
      if (b && w < 1) { const d = b.ch[i] ?? [], l = (p, q) => p.map((v, k) => q[k] + (v - q[k]) * w); r = at(d[0], s, Z).map((v, k) => near(v, r[k], w)); x = l(x, at(d[1], s, Z)); e = l(e, at(d[2], s, O)); }
      if (g) { r = add(r, at(g[0], ot, Z)); x = add(x, at(g[1], ot, Z)); e = at(g[2], ot, O).map((v, k) => v * e[k]); }
      for (const [c_, t_, w_] of lay) { const g_ = c_?.ch[i]; if (g_) { r = add(r, at(g_[0], t_, Z).map((v) => v * w_)); x = add(x, at(g_[1], t_, Z).map((v) => v * w_)); } }
      const p = bn.pivot; let A = turn(...add(r, bn.rest)); A = A.map((v, k) => v * e[k % 3]); let V = sub(add(p, x), mv(A, p)); if (bn.par >= 0) { const q = T[bn.par]; V = add(mv(q[0], V), q[1]); A = mm(q[0], A); } T[i] = [A, V];
      out.set([A[0], A[1], A[2], V[0], A[3], A[4], A[5], V[1], A[6], A[7], A[8], V[2]], i * 12); });
  }
  const place = (x, y, z, w, s) => { const a = (180 - w) * R, c = Math.cos(a) * s, n = Math.sin(a) * s; return new Float32Array([c, 0, -n, 0, 0, s, 0, 0, n, 0, c, 0, x, y, z, 1]); };
  /** one body. past: { act, t, since } what it did before, for the blend */
  function creature(m, k, act, t, x, y, z, yaw, extra, past, red = 0, lean = 0, surge = 0, gaze = 0) {
    const B = M[k]; if (!B) return; const d = B.d; const jolt = d.jolt && extra >= 100 ? ["bash_r", "bash_l", "bump_r", "bump_l", "nip_r", "nip_l"][(Math.floor(extra / 100) - 1) >> 1] : "", since = d.jolt ? extra % 100 / 20 : 0; if (d.jolt) extra = 0; const kind = d.worm ? extra >> 2 : d.dress ? +!!extra : d.pick ? Math.min(extra, B.parts.length - 1) : 0, fat = d.worm ? extra & 3 : 0, part = B.parts[kind], a = part.clips[act] ?? part.clips.walk, b = past && past.act !== act ? part.clips[past.act] : undefined; pose(B, part, a, a ? clipAt(a, t / 20) : 0, b, b ? clipAt(b, past.t / 20) : 0, b ? Math.min(1, past.since / 4) : 1, jolt ? part.clips["j" + jolt] : fat ? part.clips["fat" + fat] : d.dress && extra ? part.clips.dress : undefined, B.Q, since, [...((lean || surge) && part.clips["lean" + act] ? [[part.clips["lean" + act], a ? clipAt(a, t / 20) : 0, lean / 10], [part.clips.surge, 0, surge / 10]] : []), ...(d.hides && extra && part.clips["open" + act] ? [[part.clips["open" + act], a ? clipAt(a, t / 20) : 0, 1]] : []), ...(gaze && d.gaze?.includes(+act) ? [[part.clips.gaze, 0, gaze / 20]] : [])]);
    const n = part.s.bones.length; gl.useProgram(S); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, boneTex); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA32F, n * 3, 1, 0, gl.RGBA, gl.FLOAT, B.Q.subarray(0, n * 12)); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, B.tex[d.worm ? kind * 2 + (fat > 0) : Math.min(Math.round(extra / (d.every ?? 1)), B.tex.length - 1)] ?? B.tex[0]);
    gl.uniform1i(U.b, 1); gl.uniform1i(U.x, 0); gl.uniformMatrix4fv(U.m, false, m); gl.uniformMatrix4fv(U.w, false, place(x, y, z, yaw, (d.small && extra ? d.small : d.s) * SC)); gl.uniform1f(U.red, red); gl.bindVertexArray(part.s.vao); gl.drawArrays(gl.TRIANGLES, 0, part.s.n); gl.bindVertexArray(null);
  }
  function shapesOf(m, data, mode = gl.TRIANGLES) { if (!data.length) return; gl.useProgram(P); gl.uniformMatrix4fv(Pm, false, m); gl.bindVertexArray(looseV); gl.bindBuffer(gl.ARRAY_BUFFER, loose); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(data), gl.DYNAMIC_DRAW); gl.drawArrays(mode, 0, data.length / 7); gl.bindVertexArray(null); }
  return { gl, load, INDEX, ready: (k) => M[k] !== undefined, creature, shapes: shapesOf };
}
/** a box in loose colours */
export function box(o, c, s, col, a = 1) { for (let i = 0; i < 3; i++) for (const d of [-1, 1]) { const b = (i + 1) % 3, e = (i + 2) % 3, q = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([u, w]) => { const v = [...c]; v[i] += d * s[i] / 2; v[b] += u * s[b] / 2; v[e] += w * s[e] / 2; return v; }), l = i === 1 ? (d > 0 ? 1 : .5) : i === 0 ? .74 : .87; for (const k of [0, 1, 2, 0, 2, 3]) o.push(...q[k], ...col.map((v) => v * l), a); } }
export function disc(o, x, y, z, r, col, a, inner = 0, n = 28) { for (let i = 0; i < n; i++) { const p = i / n * 6.2832, q = (i + 1) / n * 6.2832, P = (g, k) => [x + Math.cos(g) * k, y, z + Math.sin(g) * k]; for (const v of inner ? [P(p, inner), P(p, r), P(q, r), P(p, inner), P(q, r), P(q, inner)] : [[x, y, z], P(p, r), P(q, r)]) o.push(...v, ...col, a); } }
