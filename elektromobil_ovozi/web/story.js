// "Elektromobil ovozi": why the quietest cars must make a noise. 38.88 s, 1167 frames. Word starts are in words.json
export const FPS = 30, TOTAL = 1167;
export const SHOTS = [
  { id: 'hook', a: 0, b: 50, set: 'fac' }, { id: 'quiet', a: 51, b: 114, set: 'street' }, { id: 'bumper', a: 115, b: 148, set: 'fac' }, { id: 'karnay', a: 149, b: 203, set: 'fac' }, { id: 'order', a: 204, b: 236, set: 'fac' },
  { id: 'wow', a: 237, b: 308, set: 'show' }, { id: 'pride', a: 309, b: 378, set: 'show' }, { id: 'silent', a: 379, b: 440, set: 'bed' }, { id: 'fake', a: 441, b: 491, set: 'fac' }, { id: 'absurd', a: 492, b: 523, set: 'show' }, { id: 'mock', a: 524, b: 556, set: 'show' },
  { id: 'many', a: 557, b: 639, set: 'street' }, { id: 'danger', a: 640, b: 690, set: 'street' }, { id: 'peds', a: 691, b: 731, set: 'street' }, { id: 'blind', a: 732, b: 774, set: 'street' }, { id: 'behind', a: 775, b: 834, set: 'street' }, { id: 'ear', a: 835, b: 871, set: 'street' },
  { id: 'crash', a: 872, b: 945, set: 'street' }, { id: 'law', a: 946, b: 1000, set: 'court' }, { id: 'all', a: 1001, b: 1038, set: 'street' }, { id: 'slow', a: 1039, b: 1074, set: 'street' }, { id: 'space', a: 1075, b: 1120, set: 'space' }, { id: 'end', a: 1121, b: 1166, set: 'street' } ];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const easeOut = (t) => 1 - Math.pow(1 - clamp(t), 3);
const back = (t, s = 1.7) => { t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1; };
const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
const ramp = (f, a, b) => clamp((f - a) / (b - a));
const rng = (s) => () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };



const BASE = { az: 62, el: 52, sky: '#e4f0ff', ground: '#b09a88', hemi: 1.75, sun: '#fff0d2', sunI: 1.75, fog: '#eaf4ff', fogNear: 24, fogFar: 90, skyTop: '#3f8fe8', skyHor: '#cfeaff', sat: 1.2, vig: 0.42, shadowExt: 9, bloom: 0.45, ao: 0.5, rim: 0.12 };
export const lightFor = (S, f) => ({ ...BASE,
  ...(S.set === 'street' ? { fogNear: 45, fogFar: 190, fog: '#cfe4ff', shadowExt: 13, sunI: 1.9 } : {}),
  ...(S.id === 'danger' ? { sky: '#8a7ac8', ground: '#5a3a50', hemi: 1.05, sun: '#ff9a6a', sunI: 1.15, fog: '#c8607a', fogNear: 16, fogFar: 95, skyTop: '#3a2a6a', skyHor: '#ff8a5a', vig: 0.7, el: 30 } : {}),
  ...(S.set === 'bed' ? { sky: '#8fa8f0', ground: '#6a5a78', hemi: 1.45, sun: '#d6e2ff', sunI: 1.0, skyTop: '#142a5e', skyHor: '#3f6fb4', fog: '#3f6fb4', fogNear: 30, vig: 0.6, az: 70, el: 48 } : {}),
  ...(S.set === 'show' ? { sky: '#fff0ea', ground: '#b87a7a', hemi: 1.65, vig: 0.5 } : {}),
  ...(S.set === 'space' ? { sky: '#b4f4ff', ground: '#3a6a90', hemi: 1.5, sunI: 2.0, bloom: 0.8, fogNear: 100, fogFar: 300, el: 40 } : {}), ...(S.set === 'court' ? { sky: '#fff4e0', ground: '#a08060', vig: 0.5 } : {}) });
export const worldAt = (f) => ({});
export const shotState = (f) => { const S = shotAt(f), t = f - S.a, u = t / (S.b - S.a); switch (S.id) {
  case 'quiet': return { z: -9 + t * 0.105 }; case 'danger': return { z: lerp(-12.5, -3.4, u * u * 0.4 + u * 0.6) };
  case 'behind': return { z: lerp(-13, -3.1, Math.pow(u, 0.85)) }; case 'ear': return { z: lerp(-2.7, -2.25, u) };
  case 'silent': return { x: lerp(-4.6, 4.2, u) }; case 'slow': return { z: -1.6 + t * 0.016 }; case 'end': return { z: lerp(-9.5, -2.6, easeOut(ramp(f, 1121, 1150))) }; } return {}; };
const CAMS = {
  hook: [ { f: 0, pos: [0.1, 0.95, 8.0], look: [0, 1.4, 2], fov: 45, roll: -4 }, { f: 10, pos: [0.05, 1.0, 8.1], look: [0, 1.45, 2], fov: 47, roll: -3 }, { f: 50, pos: [-0.3, 1.15, 8.4], look: [0, 1.45, 1.8], fov: 47, roll: 3 } ],
  bumper: [ { f: 115, pos: [1.7, 1.3, 6.2], look: [0, 0.85, 1.6], fov: 42, roll: 4 }, { f: 148, pos: [0.4, 0.95, 5.0], look: [0, 0.66, 1.9], fov: 38, roll: -2 } ],
  karnay: [ { f: 149, pos: [-0.7, 0.9, 7.4], look: [0, 1.4, 2], fov: 46, roll: -3 }, { f: 176, pos: [-0.3, 0.9, 6.9], look: [0, 0.95, 2], fov: 43, roll: 0 }, { f: 203, pos: [0.25, 0.9, 6.7], look: [0, 0.95, 2], fov: 43, roll: 3 } ],
  order: [ { f: 204, pos: [0.4, 1.3, 8.8], look: [0, 1.35, 2.6], fov: 42, roll: 3 }, { f: 236, pos: [-0.2, 1.45, 8.2], look: [0, 1.35, 2.6], fov: 42, roll: -2 } ],
  wow: [ { f: 237, pos: [300.7, 1.4, 10.8], look: [300, 1.5, 1.5], fov: 47, roll: -3 }, { f: 280, pos: [300.1, 1.5, 10.2], look: [300, 1.45, 1.5], fov: 46, roll: 1 }, { f: 308, pos: [299.8, 1.5, 9.5], look: [300, 1.45, 1.5], fov: 45, roll: -1 } ],
  pride: [ { f: 309, pos: [301.6, 1.2, 8.6], look: [300, 1.5, -0.4], fov: 50, roll: 4 }, { f: 345, pos: [300.4, 1.5, 9.2], look: [300, 1.95, -0.4], fov: 50, roll: 0 }, { f: 378, pos: [299.2, 1.7, 8.8], look: [300, 1.95, -0.4], fov: 50, roll: -3 } ],
  silent: [ { f: 379, pos: [200.4, 1.7, 5.6], look: [200, 1.45, -1], fov: 50, roll: 2 }, { f: 440, pos: [199.75, 1.55, 4.7], look: [199.95, 1.45, -1], fov: 50, roll: -2 } ],
  fake: [ { f: 441, pos: [-0.6, 1.15, 7.2], look: [0.25, 1.15, 2.2], fov: 44, roll: -4 }, { f: 491, pos: [0.5, 1.2, 6.6], look: [0.3, 1.15, 2.2], fov: 44, roll: 3 } ],
  absurd: [ { f: 492, pos: [300.3, 1.65, 7.2], look: [300, 1.72, 3], fov: 42, roll: 4 }, { f: 523, pos: [299.9, 1.7, 6.6], look: [300, 1.74, 3], fov: 42, roll: -3 } ],
  mock: [ { f: 524, pos: [299.6, 1.2, 9.4], look: [300, 1.3, 3], fov: 42, roll: -4 }, { f: 556, pos: [300.1, 1.45, 8.8], look: [300, 1.3, 3], fov: 42, roll: 2 } ],
  many: [ { f: 557, pos: [100.6, 1.7, 7.6], look: [100, 1.3, -4], fov: 56, roll: -3 }, { f: 600, pos: [100, 4.6, 8.2], look: [100, 0.9, -5], fov: 54, roll: 0 }, { f: 639, pos: [99.4, 6.6, 7.4], look: [100, 0.3, -5.5], fov: 54, roll: 3 } ],
  danger: [ { f: 640, pos: [100.7, 0.9, 7.4], look: [100, 1.2, -6], fov: 48, roll: -5 }, { f: 690, pos: [100.15, 0.8, 7.0], look: [99.95, 1.25, -4], fov: 46, roll: 4 } ],
  peds: [ { f: 691, pos: [99.4, 1.15, 7.2], look: [100, 1.15, 1], fov: 46, roll: -3 }, { f: 731, pos: [100.4, 1.05, 6.6], look: [100, 1.1, 1], fov: 46, roll: 2 } ],
  blind: [ { f: 732, pos: [100.9, 1.0, 6.4], look: [100, 1.1, 1.4], fov: 40, roll: 4 }, { f: 774, pos: [99.9, 1.25, 5.9], look: [100.05, 1.15, 1.6], fov: 40, roll: -2 } ],
  behind: [ { f: 775, pos: [99.6, 1.2, 8.0], look: [100, 1.2, 0], fov: 46, roll: 3 }, { f: 834, pos: [100.3, 1.15, 7.2], look: [100, 1.15, 0], fov: 45, roll: -3 } ],
  ear: [ { f: 835, pos: [100.3, 1.35, 5.3], look: [100.0, 1.3, 1], fov: 40, roll: -3 }, { f: 871, pos: [99.95, 1.4, 4.7], look: [100, 1.32, 1], fov: 39, roll: 3 } ],
  crash: [ { f: 872, pos: [100.7, 1.3, 7.0], look: [99.9, 1.0, 0], fov: 52, roll: -5 }, { f: 890, pos: [100.5, 1.3, 7.8], look: [99.8, 1.4, 0], fov: 52, roll: 2 }, { f: 945, pos: [99.6, 1.7, 12.2], look: [99.85, 4.0, 0], fov: 56, roll: -3 } ],
  law: [ { f: 946, pos: [500.9, 1.7, 5.6], look: [500.1, 1.75, 0], fov: 46, roll: -4 }, { f: 1000, pos: [499.7, 1.95, 5.0], look: [500, 1.85, 0], fov: 46, roll: 2 } ],
  all: [ { f: 1001, pos: [100.4, 1.7, 9.6], look: [100, 0.8, -1.5], fov: 48, roll: -3 }, { f: 1038, pos: [99.8, 3.3, 9.8], look: [100, 0.6, -2.0], fov: 48, roll: 2 } ],
  slow: [ { f: 1039, pos: [99.2, 0.75, 6.2], look: [100.1, 0.75, 0.6], fov: 46, roll: 3 }, { f: 1074, pos: [99.7, 0.65, 6.6], look: [100, 0.8, 0.9], fov: 46, roll: -2 } ],
  space: [ { f: 1075, pos: [400.8, 0.7, 8.8], look: [400, 1.7, 0], fov: 52, roll: -8 }, { f: 1120, pos: [399.4, 1.3, 9.8], look: [400, 1.8, 0], fov: 52, roll: 7 } ],
  end: [ { f: 1121, pos: [100.7, 1.2, 8.4], look: [100, 1.2, 0], fov: 46, roll: 3 }, { f: 1166, pos: [99.9, 1.25, 7.4], look: [100, 1.25, 0], fov: 45, roll: -2 } ] };
const FOCUS = { hook: [0, 1, 2], quiet: [101, 1, 0], bumper: [0, 0.6, 2], karnay: [0, 0.8, 2.2], order: [0, 1, 3.2], wow: [300, 1, 2.6], pride: [300, 1, 0.5], silent: [200, 1, 0.7], fake: [0, 1, 2.4], absurd: [300, 1.6, 3], mock: [300, 1.3, 3.2], many: [100, 0, -3], danger: [100, 1, 0], peds: [100, 1, 1.5], blind: [100, 1, 1.8], behind: [100, 1, 1.5], ear: [100, 1.3, 1.6], crash: [100, 1, 0], law: [500, 1.5, 0.4], all: [100, 0.6, 1.5], slow: [100, 0.5, 1], space: [400, 1.5, 1], end: [100, 1, 1.5] };
const KICKS = [{ f: 0, a: 0.05 }, { f: 13, a: 0.03 }, { f: 26, a: 0.03 }, { f: 39, a: 0.03 }, { f: 178, a: 0.04 }, { f: 343, a: 0.02 }, { f: 510, a: 0.02 }, { f: 661, a: 0.04 }, { f: 885, a: 0.07 }, { f: 891, a: 0.05 }, { f: 906, a: 0.05 }, { f: 914, a: 0.05 }, { f: 922, a: 0.05 }, { f: 930, a: 0.05 }, { f: 957, a: 0.05 }, { f: 970, a: 0.05 }, { f: 983, a: 0.05 }];
const keyed = (K, f) => {
  if (f <= K[0].f) return { ...K[0] };
  if (f >= K[K.length - 1].f) return { ...K[K.length - 1] };
  for (let i = 0; i < K.length - 1; i++) if (f >= K[i].f && f <= K[i + 1].f) {
    const t = smooth((f - K[i].f) / (K[i + 1].f - K[i].f)), a = K[i], b = K[i + 1];
    return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll || 0, b.roll || 0, t) };
  }
};


export const camAt = (f) => { const S = shotAt(f); let c;
  if (S.id === 'quiet') { const z = shotState(f).z, u = ramp(f, 51, 114); c = { pos: [101 + lerp(1.0, -0.7, u), lerp(1.35, 1.75, u), z + lerp(6.0, 5.2, u)], look: [101 - 0.02, 1.02, z + 1], fov: 46, roll: lerp(4, -3, u) }; }
  else c = keyed(CAMS[S.id], f);
  c.pos = [c.pos[0] + 0.012 * Math.sin(f * 0.13), c.pos[1] + 0.010 * Math.sin(f * 0.17 + 1), c.pos[2]]; c.roll = c.roll || 0;
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 8 && shotAt(k.f) === S) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 8); c.look = [c.look[0], c.look[1] + s * 2, c.look[2]]; c.roll += s * 22; } }
  c.flash = Math.max(0, ...SHOTS.slice(1).map((s) => (f >= s.a && f < s.a + 2 ? 0.07 * (1 - (f - s.a) / 2) : 0)));
  const F = S.id === 'quiet' ? [101, 1, shotState(f).z + 1.2] : FOCUS[S.id]; c.F = F; c.shadowAt = [F[0], 0, F[2]]; return c; };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f); return { focus: dist(C.pos, C.F), cinf: ['many', 'crash', 'space', 'silent', 'pride', 'all', 'danger'].includes(S.id) ? 0 : 7, near: 0.12 }; };
const CAST = {
  eng: { outfit: 'lab', shirt: '#ff8a1f', tie: '#14bfae', hairStyle: 'muffhat', hatCol: '#ffcf2e', hair: '#5a3420', glasses: 'round', goatee: '#5a3420' },
  wA: { outfit: 'overalls', top: '#fff4dc', pants: '#ff7a1f', hat: 'cap', hatCol: '#14bfae' }, wB: { outfit: 'overalls', top: '#d9f4ee', pants: '#ff7a1f', hairStyle: 'spiky', hair: '#1f1a20' },
  dizA: { outfit: 'tee', top: '#2b2933', pants: '#e2362c', hairStyle: 'beret', hatCol: '#e2362c', hair: '#2a1f24', moustache: '#2a1f24' }, dizB: { outfit: 'hoodie', top: '#ffcf2e', print: '#ff4f7a', hairStyle: 'bun', hair: '#20a0d8', glasses: 'round' },
  buyA: { outfit: 'suit', top: '#3f6fd8', tie: '#ffcf2e', hairStyle: 'bald', hair: '#b06a3a', moustache: '#b06a3a' }, buyB: { outfit: 'suit', top: '#d8407a', shirt: '#fff0f6', hairStyle: 'long', hair: '#ffb84a' },
  blind: { outfit: 'trench', top: '#5a8a6a', hairStyle: 'fedora', hat: 'fedora', hatCol: '#6a4a8a', band: '#ffcf2e', glasses: 'dark', beard: '#e9e4da' },
  kidA: { kid: true, outfit: 'tee', top: '#ff5a4a', pants: '#2f6fe0', hairStyle: 'spiky', hair: '#e0762a' }, kidB: { kid: true, outfit: 'school', top: '#9ae0ff', pants: '#d8407a', hairStyle: 'pigtails', hair: '#4a2a1a' },
  walk: { outfit: 'hoodie', top: '#7ad04a', hairStyle: 'curly', hair: '#5a2f1c' }, judge: { outfit: 'suit', top: '#2a2433', shirt: '#ffffff', tie: '#e2362c', hairStyle: 'curly', hair: '#f4f1ea' }, mom: { outfit: 'tee', top: '#8fd8ff', pants: '#ff8fc0', hairStyle: 'bun', hair: '#7a3d20' },
  alien: { outfit: 'tee', top: '#9a6cf0', pants: '#ffcf2e', hairStyle: 'none' } };
const blinkAt = (f, seed) => ((f + seed * 13) % (38 + (seed * 17) % 31) < 4 ? 1 : 0);
const CS = 1.25, SEAT = 975 - 255 * 0.6 * CS - 18;
const talk = (f, a, b) => (f >= a && f <= b && Math.floor(f / 3) % 2 ? 1 : 0);
// ---------- Mixamo motions (Linzhan/Mixamo-Animations-Characters, motions only) driving our 2D cards ----------
const MOC = await (await fetch('mocap.json')).json();
const MJ = MOC.Talking.joints, mj = (n) => MJ.indexOf(n);
const r1 = (v) => Math.round(v * 10) / 10;
const mo = (clip, t, o = {}) => {
  const c = MOC[clip], n = c.frames.length - 1; let x = Math.max(0, t) * (o.speed || 1);
  x = o.once ? Math.min(x, n) : x % n;
  const i = Math.min(n - 1, Math.floor(x)), u = x - i, A = c.frames[i], B = c.frames[i + 1];
  const P = (j) => { const k = mj(j); return [0, 1, 2].map((d) => A[k][d] + (B[k][d] - A[k][d]) * u); };
  const F0 = c.frames[0], len = (a, b) => Math.hypot(F0[mj(a)][0] - F0[mj(b)][0], F0[mj(a)][1] - F0[mj(b)][1], F0[mj(a)][2] - F0[mj(b)][2]);
  const amp = o.amp ?? 1.35;
  const v2 = (a, b, k) => [r1((b[0] - a[0]) * k * amp), r1(-(b[1] - a[1]) * k)];
  const chest = P('Spine2'), out = {};
  for (const [side, pre] of [['L', 'Right'], ['R', 'Left']]) {
    if (o.arms === false || o['no' + side]) continue;
    const kA = 72 / len(pre + 'Arm', pre + 'ForeArm'), sh = P(pre + 'Arm'), el = P(pre + 'ForeArm'), hd = P(pre + 'Hand');
    out[side] = { mo: [v2(sh, el, kA), v2(el, hd, kA)], front: hd[2] - chest[2] > 8 };
  }
  const hips = P('Hips'), kL = 128 / len('LeftUpLeg', 'LeftLeg');
  const legs = o.legs === false ? null : ['Right', 'Left'].map((pre) => { const h = P(pre + 'UpLeg'), k = P(pre + 'Leg'), f = P(pre + 'Foot'); return [v2(h, k, kL), v2(k, f, kL)]; });
  const rest = o.rest ?? 97, rx = Math.max(-30, Math.min(30, (hips[0] - F0[0][0]) * 2.6));
  const nk = P('Neck'), hd = P('Head'), lean = Math.atan2(chest[0] - hips[0], chest[1] - hips[1]) * 57.3;
  out.mo = { root: [r1(rx), r1(o.legs === false ? 0 : -(hips[1] - rest) * 3.0)], lean: r1(lean * 0.5), legs };
  out.headTilt = r1((Math.atan2(hd[0] - nk[0], hd[1] - nk[1]) * 57.3) * 0.8);
  return out;
};

const run = (f, dir, k = 0) => { const w = mo('Walking', f * 2.3 + k * 9, { amp: 1.7 }); w.mo.lean = 11 * dir; return w; };
const tilt = (f, a, w, k = 0) => r1(a * Math.sin(f * w + k)), flap = (f, k = 0) => ((Math.floor(f / 3) + k) % 2 ? { L: 'up', R: 'wave' } : { L: 'wave', R: 'up' });


export const actorsAt = (f, T) => {
  const S = shotAt(f), out = [], t0 = f - S.a, ox = { fac: 0, street: 100, bed: 200, show: 300, space: 400, court: 500 }[S.set];
  const A = (who, opts, pos, extra = {}) => { const o = { blink: blinkAt(f, who.length * 7 + who.charCodeAt(1)), ...opts }, cy = extra.cy ?? 975;
    out.push({ key: who + JSON.stringify(o) + cy + (extra.pk || ''), draw: (p) => { const g = p.g; g.save(); g.translate(300, cy); g.scale(extra.cs || CS, extra.cs || CS); T.rick(g, CAST[who], o); if (extra.post) extra.post(g); g.restore(); }, x: ox + pos[0], y: pos[1], z: pos[2], ground: extra.g0 ?? 0, ...extra }); };
  const bob = (k = 0) => Math.abs(Math.sin(f * 0.4 + k)), osc = (w, k = 0) => r1(0.5 + 0.5 * Math.sin(f * w + k)), w2 = (sp, k = 0) => mo('Walking', f * sp + k * 9, { arms: false });
  switch (S.id) {
    case 'hook': { const k = Math.exp(-(f % 13) / 4); A('eng', { expr: f < 26 ? 'laugh' : 'proud', L: { a: 'up', b: 'wave', t: osc(0.5) }, R: { a: 'up', b: 'wave', t: osc(0.5, 2) }, headTilt: tilt(f, 8, 0.48) }, [0, 0.86 + 0.13 * k, 1.05], { g0: 0.95, blob: false });
      A('wA', { expr: 'pain', L: 'up', R: 'up', headTilt: r1(-9 - 6 * k) }, [-0.92 - 0.06 * k, 0.05 * k, 2.35], { roll: 0.16 + 0.1 * k }); A('wB', { expr: 'panic', L: 'up', R: 'up', headTilt: r1(9 + 6 * k) }, [0.92 + 0.06 * k, 0.05 * k, 2.35], { roll: -0.16 - 0.1 * k }); break; }
    case 'quiet': break;
    case 'bumper': A('eng', { expr: 'sly', L: 'hip', R: 'point', headTilt: tilt(f, 5, 0.2), look: -0.7 }, [-1.25, 0, 1.7]); break;
    case 'karnay': A('eng', { expr: f < 178 ? 'grin' : 'laugh', L: f < 178 ? 'hip' : 'up', R: f < 178 ? { a: 'wave', b: 'up', t: osc(0.35) } : 'up', headTilt: tilt(f, 6, 0.3) }, [-1.16, f > 178 ? 0.1 * bob() : 0, 1.2]); A('wA', { expr: f < 180 ? 'think' : 'pain', L: f < 180 ? 'point' : 'up', R: f < 180 ? 'hip' : 'up', headTilt: tilt(f, 6, 0.3, 1) }, [1.16, 0, 1.2]); break;
    case 'order': A('eng', { expr: 'stern', L: 'hip', R: { a: 'point', b: 'wave', t: osc(0.45) }, talk: talk(f, 206, 232), headTilt: tilt(f, 7, 0.4) }, [-0.62, 0, 3.4]); A('wB', { expr: 'nervous', L: 'hang', R: f < 216 ? 'hang' : 'up', headTilt: tilt(f, 4, 0.4) }, [0.62, f > 214 && f < 222 ? 0.12 * Math.sin((f - 214) / 8 * Math.PI) : 0, 2.6]); A('wA', { expr: 'shock', L: 'hang', R: f < 219 ? 'hang' : 'up', headTilt: tilt(f, 4, 0.4, 1) }, [1.22, f > 217 && f < 225 ? 0.12 * Math.sin((f - 217) / 8 * Math.PI) : 0, 1.7]); break;
    case 'wow': { const j = (d) => { const q = f - 282 - d; return q > 0 && q < 12 ? 0.22 * Math.sin(q / 12 * Math.PI) : 0; }, h = f >= 282; A('dizA', { expr: h ? 'shock' : 'think', ...(h ? { L: 'up', R: 'wave' } : { L: 'hip', R: 'chin' }), look: 0.6, headTilt: tilt(f, 6, 0.24) }, [-0.86, j(0), 4.2]); A('dizB', { expr: h ? 'panic' : f < 256 ? 'think' : 'shock', ...(h ? { L: 'mouth', R: 'up' } : { L: 'chin', R: 'hang' }), propR: h ? null : 'swatch', look: 0.4, headTilt: tilt(f, 6, 0.27, 2) }, [-1.35, j(3), 2.7]);
      const e = smooth(ramp(f, 250, 268)); A('buyA', { expr: h ? 'shock' : 'smile', ...(e < 1 ? w2(1.6) : {}), L: h ? 'wave' : 'hang', R: h ? 'up' : 'hang', look: -0.6, headTilt: tilt(f, 6, 0.25, 1) }, [lerp(3.2, 0.88, e), j(5), 4.1]); A('buyB', { expr: h ? 'panic' : 'smile', ...(e < 1 ? w2(1.6, 2) : {}), L: h ? 'up' : 'hang', R: h ? 'mouth' : 'hang', look: -0.6, headTilt: tilt(f, 6, 0.22, 3) }, [lerp(3.9, 1.4, e), j(7), 2.7]); break; }
    case 'pride': [['buyB', -1.45, 3.0], ['kidA', -0.62, 3.9], ['kidB', 0.75, 3.9], ['buyA', 1.5, 3.0]].forEach(([w, x, z], k) => A(w, { expr: f < 343 ? 'beam' : 'laugh', ...(f < 343 ? { L: 'hold', R: 'hold' } : flap(f, k)), headTilt: tilt(f, 6, 0.3, k) }, [x, f > 343 ? 0.16 * bob(k) : 0, z])); break;
    case 'silent': A('mom', { expr: f < 415 ? 'smugsmile' : 'bliss', L: 'hip', R: 'mouth', look: -0.8, headTilt: tilt(f, 5, 0.14) }, [1.05, 0, 0.0]); break;
    case 'fake': A('eng', { expr: 'chomp', L: { a: 'up', b: 'wave', t: osc(0.5) }, R: 'mouth', propR: null, talk: talk(f, 441, 491), headTilt: tilt(f, 9, 0.5), over: ['mic', 40, 76, 1.05] }, [1.02, 0.05 * bob(), 2.2], {}); break;
    case 'absurd': A('buyA', { expr: f < 510 ? 'think' : 'dizzy', L: f < 510 ? 'hip' : 'up', R: f < 510 ? 'chin' : 'up', headTilt: tilt(f, 7, 0.3) }, [0, 0, 3.0]); globalThis.SPIN = -f * 0.35; if (f >= 510) out[out.length - 1].key += f; break;
    case 'mock': A('eng', { expr: 'sad', L: 'hang', R: 'hang', headTilt: r1(8 + 3 * Math.sin(f * 0.15)) }, [0, 0, 3.7], { s: 0.96 }); [['dizA', -1.05, 2.9, 'R'], ['buyB', 1.05, 2.9, 'L'], ['dizB', -0.62, 1.7, 'R'], ['buyA', 0.68, 1.7, 'L']].forEach(([w, x, z, s], k) => A(w, { expr: 'laugh', [s]: 'point', [s === 'L' ? 'R' : 'L']: k % 2 ? 'hold' : { a: 'hold', b: 'up', t: osc(0.5, k) }, headTilt: tilt(f, 10, 0.55, k) }, [x, 0.09 * bob(k) + (k > 1 ? 0.35 : 0), z], { g0: 0 })); break;
    case 'many': break;
    case 'danger': break;
    case 'peds': { const z = 0.3 + t0 * 0.018; A('walk', { expr: 'smile', ...w2(1.2), L: 'hang', R: 'wave', headTilt: tilt(f, 5, 0.25) }, [-1.15, 0, z - 0.7]); A('buyB', { expr: 'beam', ...w2(1.2, 2), L: 'hang', R: 'hold', headTilt: tilt(f, 5, 0.22, 2) }, [1.2, 0, z - 0.9]);
      const j = Math.max(0, Math.sin((f - 706) * 0.42)); A('kidA', { expr: f < 706 ? 'smile' : 'laugh', ...w2(1.5, 1), L: 'hang', R: 'up', propR: 'balloon', headTilt: tilt(f, 7, 0.3) }, [-0.5, f > 706 ? 0.22 * j : 0, z + 1.0]); A('kidB', { expr: f < 706 ? 'smile' : 'beam', ...w2(1.5, 3), L: 'up', R: 'hold', propR: 'icecream', headTilt: tilt(f, 7, 0.3, 2) }, [0.5, f > 706 ? 0.22 * Math.max(0, Math.sin((f - 710) * 0.42)) : 0, z + 1.15]); break; }
    case 'blind': { const z = 1.0 + t0 * 0.014; A('blind', { expr: 'smile', ...w2(0.9), L: 'hang', R: { a: 'holdUp', b: 'staff', t: osc(0.3) }, propR: 'cane', headTilt: tilt(f, 5, 0.18) }, [0, 0, z]); break; }
    case 'behind': { const z = 0.6 + t0 * 0.02; A('blind', { expr: 'smile', ...w2(0.9), L: 'hang', R: { a: 'holdUp', b: 'staff', t: osc(0.3) }, propR: 'cane', headTilt: tilt(f, 5, 0.18) }, [-0.75, 0, z]); A('kidB', { expr: 'bliss', ...w2(1.3, 3), L: 'hang', R: 'mouth', propR: 'icecream', headTilt: tilt(f, 6, 0.25, 2) }, [0.72, 0, z + 0.3]); break; }
    case 'ear': A('kidA', { expr: f < 854 ? 'bliss' : 'smile', ...w2(0.8, 1), L: 'hang', R: 'up', propR: 'balloon', look: f < 854 ? 0 : tilt(f, 1, 0.25), headTilt: tilt(f, 8, 0.24) }, [0, 0, 1.7], { s: 1.05 }); break;
    case 'crash': if (f < 938 || true) { const r = smooth(ramp(f, 880, 900)); A('buyA', { expr: 'panic', ...flap(f), headTilt: tilt(f, 8, 0.5) }, [lerp(0.9, 1.75, r), 0.08 * bob(), lerp(2.2, 2.6, r)]); } break;
    case 'law': A('judge', { expr: f < 957 ? 'stern' : f < 990 ? 'angry' : 'stern', L: 'hip', R: 'point', talk: talk(f, 959, 996), headTilt: tilt(f, 6, 0.3) }, [0, 0.55, -0.35], { blob: false }); break;
    case 'all': break;
    case 'slow': break;
    case 'space': A('alien', { expr: f < 1096 ? 'shock' : 'hungry', L: { a: 'up', b: 'wave', t: osc(0.5) }, R: { a: 'wave', b: 'up', t: osc(0.5) }, headTilt: tilt(f, 9, 0.3) }, [1.35 , -1.5 + 0.12 * Math.sin(f * 0.2), 2.2], { roll: 0.2 + 0.1 * Math.sin(f * 0.13), blob: false, pk: 'ant', post: (g) => { for (const s of [-1, 1]) { g.lineWidth = 9; g.strokeStyle = '#2e211d'; g.beginPath(); g.moveTo(s * 34, -625); g.quadraticCurveTo(s * 40, -680, s * 66, -700); g.stroke(); g.fillStyle = '#7dffcf'; g.beginPath(); g.arc(s * 68, -704, 15, 0, 7); g.fill(); g.lineWidth = 6; g.stroke(); } } }); break;
    case 'end': { const h = f > 1132; const o = smooth(ramp(f, 1126, 1142)); A('blind', { expr: h ? 'proud' : 'smile', L: 'hang', R: { a: 'staff', b: 'holdUp', t: 0.3 }, propR: 'cane', ...(f > 1140 ? { L: 'thumb' } : {}), headTilt: tilt(f, 6, 0.3) }, [lerp(-0.3, -1.12, o), 0, 1.5]); A('kidB', { expr: h ? 'laugh' : 'shock', L: h ? 'point' : 'hang', R: f > 1140 ? 'up' : 'wave', headTilt: tilt(f, 6, 0.35, 2) }, [lerp(0.35, 1.1, o), h ? 0.14 * bob() : 0, 1.7]);
      if (f > 1138) { const q = back(ramp(f, 1138, 1148)); A('eng', { expr: f < 1152 ? 'laugh' : 'wink', L: 'up', R: 'thumb', headTilt: tilt(f, 7, 0.3) }, [0, lerp(-0.6, 0.86, q), shotState(f).z + 1.0], { blob: false }); } break; }
  }
  return out; };
const q2 = (x) => Math.round(x * 100) / 100;
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
export const fxAt = (f, T) => { const S = shotAt(f), out = [];
  const puff = (a, x, z, s = 1, n = 16, y = 0) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('puff' + t, (p) => { p.g.translate(150, 560); p.g.scale(1.4, 1.4); T.fxPuff(p, t); }, [x, y, z], s)); };
  const burst = (a, x, y, z, s, n = 10) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('b' + t, (p) => { p.g.translate(50, 450); T.fxBurst(p, t, '#ffe45c', 12, 60, 240); }, [x, y, z], s)); };
  const bubble = (a, b, x, y, z, s, prop, k = 2.6) => { if (f < a || f > b) return; const t = q2(back(ramp(f, a, a + 9))), w = q2(0.04 * Math.sin(f * 0.2)); out.push(FX('bub' + prop + t + w, (p) => { const g = p.g; g.translate(300, 500); g.scale(t, t); g.lineWidth = 9; g.strokeStyle = '#2b1f1c'; g.fillStyle = '#ffffff'; const c = [[-130, 10, 95], [-60, -90, 105], [70, -95, 110], [140, 0, 95], [60, 85, 105], [-60, 90, 100]]; for (const pass of [0, 1]) for (const [cx, cy, r] of c) { g.beginPath(); g.arc(cx, cy, pass ? r - 5 : r, 0, 7); g.fill(); if (!pass) g.stroke(); } g.beginPath(); g.ellipse(0, 0, 150, 110, 0, 0, 7); g.fill(); for (const [cx, cy, r] of [[-40, 235, 27], [-15, 295, 17]]) { g.beginPath(); g.arc(cx, cy, r, 0, 7); g.fill(); g.stroke(); } g.rotate(w); T.drawProp(g, prop, 0, 25, k); }, [x, y, z], s)); };
  if (S.id === 'karnay') { burst(178, 0, -0.41, 2.5, 1.3); for (const x of [-0.6, 0.6]) puff(178, x, 2.5, 0.8); }
  if (S.id === 'pride') { burst(343, 300, 1.4, -1.2, 2.3, 12); }
  if (S.id === 'many') for (let i = 0; i < 12; i++) puff(567 + Math.round(i * 5.2), 100 - 2.35 + (i % 3) * 2.35 - 0.3, 0.9 - Math.floor(i / 3) * 4.7, 0.9, 13);
  if (S.id === 'danger') for (const x of [99.3, 98.6]) puff(661, x, 2.6, 0.8);
  if (S.id === 'crash') { burst(885, 99.4, -0.5, 2.2, 1.9, 12); [[891, 1], [906, 2], [914, 3], [922, 4], [930, 5]].forEach(([a, l]) => { burst(a, 99.8 + 0.4 * Math.sin(l * 2), l * 1.18 - 0.65, 2.3, 1.4, 9); puff(a, 99.0, 2.2, 0.9, 14, l * 1.18); puff(a, 100.4, 2.2, 0.9, 14, l * 1.18); }); }
  if (S.id === 'law') for (const a of [957, 970, 983]) burst(a, 500.42, 0.82, 1.15, 0.8, 9);
  if (S.id === 'all') for (let i = 0; i < 4; i++) burst(1006 + i * 5, 100 + (i % 2 ? 1.15 : -1.15), -0.07, (i < 2 ? 0.6 : -4) + 2.5, 0.8, 9);
  if (S.id === 'end') burst(1140, 100, 0.7, -2.2, 1.7, 11);
  return out; };
