// "Gidrant siri": why fire hydrants have five-sided nuts. 41.73 s, 1252 frames. Word starts (frames) come from transcribe.py
export const FPS = 30, TOTAL = 1252;
export const SHOTS = [
  { id: 'hook', a: 0, b: 46 }, { id: 'row', a: 47, b: 97 }, { id: 'hex', a: 98, b: 159 }, { id: 'penta', a: 160, b: 213, set: 'forge' }, { id: 'smith', a: 214, b: 244, set: 'forge' }, { id: 'install', a: 245, b: 264 },
  { id: 'puzzled', a: 265, b: 340, set: 'fac' }, { id: 'pegs', a: 341, b: 399, set: 'fac' }, { id: 'fit', a: 400, b: 457, set: 'fac' }, { id: 'slip', a: 458, b: 502, set: 'fac' }, { id: 'cost', a: 503, b: 565, set: 'fac' }, { id: 'laugh', a: 566, b: 607, set: 'fac' },
  { id: 'plan', a: 608, b: 665 }, { id: 'thief', a: 666, b: 738 }, { id: 'hot', a: 739, b: 793 }, { id: 'gang', a: 794, b: 856 }, { id: 'flood', a: 857, b: 929 },
  { id: 'fire', a: 930, b: 964 }, { id: 'pipe', a: 965, b: 1002, set: 'pipe' }, { id: 'drip', a: 1003, b: 1029 }, { id: 'try', a: 1030, b: 1089 }, { id: 'fling', a: 1090, b: 1135 }, { id: 'key', a: 1136, b: 1202 }, { id: 'open', a: 1203, b: 1226 }, { id: 'end', a: 1227, b: 1251 } ];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const easeOut = (t) => 1 - Math.pow(1 - clamp(t), 3);
const back = (t, s = 1.7) => { t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1; };
const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
const ramp = (f, a, b) => clamp((f - a) / (b - a));

export const HY = [0, 0.13, 2.7], stop = 22; // main hydrant; frame when the engineer shuts the geyser
const BASE = { az: 62, el: 52, sky: '#dfe6ff', ground: '#a88a8a', hemi: 1.75, sun: '#fff0d2', sunI: 1.85, fog: '#cfe8ff', fogNear: 50, fogFar: 220, skyTop: '#2f8cf0', skyHor: '#c8ecff', sat: 1.22, vig: 0.42, shadowExt: 9, bloom: 0.4, ao: 0.45, rim: 0.12 };
const NIGHT = { sky: '#8f9cff', ground: '#3a3478', hemi: 1.2, sun: '#c2ccff', sunI: 1.15, fog: '#2a2f78', fogNear: 14, fogFar: 90, skyTop: '#141a52', skyHor: '#4a4aa8', vig: 0.6, bloom: 0.7 };
export const lightFor = (S, f) => ({ ...BASE, ...(S.id === 'plan' || S.id === 'thief' ? NIGHT : {}), ...(['hex', 'install', 'open'].includes(S.id) ? { shadowExt: 4 } : {}), ...(S.id === 'row' ? { shadowExt: 14, el: 48 } : {}),
  ...(S.id === 'hot' ? { sky: '#fff0d0', sun: '#ffe0a0', sunI: 2.2, skyTop: '#ff9a3a', skyHor: '#ffe9a8', fog: '#ffe2a8', gain: '#fff2d8', shadowExt: 12 } : {}), ...(['fire', 'drip'].includes(S.id) ? { skyTop: '#5a3a78', skyHor: '#ff9a6a', fog: '#e88a6a', sun: '#ffc088', sky: '#e8c8e0', shadowExt: 12 } : {}), ...(S.id === 'end' ? { shadowExt: 12 } : {}),
  ...(S.set === 'forge' ? { sky: '#d8b8ff', hemi: 1.35, sun: '#ffd0a0', sunI: 1.7, az: 100, el: 50, shadowExt: 4, vig: 0.6, bloom: 0.8 } : {}), ...(S.set === 'fac' ? { az: 75, el: 55, shadowExt: 7 } : {}), ...(S.set === 'pipe' ? { az: 80, el: 40, shadowExt: 6 } : {}) });
export const worldAt = (f) => ({});
const CAMS = {
  hook: [ { f: 0, pos: [0.5, 0.8, 8.4], look: [0, 1.95, 2.6], fov: 54, roll: -7 }, { f: 22, pos: [0.15, 0.95, 7.6], look: [0, 1.75, 2.6], fov: 54, roll: 2 }, { f: 46, pos: [0.0, 1.2, 7.2], look: [0.03, 1.3, 2.6], fov: 48, roll: -1 } ],
  row: [ { f: 47, pos: [-8.6, 1.15, 4.9], look: [-3.5, 0.75, 2.55], fov: 54, roll: 5 }, { f: 97, pos: [6.0, 1.3, 4.7], look: [11.2, 0.85, 2.5], fov: 54, roll: -3 } ],
  hex: [ { f: 98, pos: [0.42, 1.52, 3.62], look: [0, 0.96, 2.7], fov: 40, roll: 5 }, { f: 118, pos: [0.2, 1.75, 3.2], look: [0, 0.97, 2.7], fov: 34, roll: 1 }, { f: 143, pos: [-0.12, 1.78, 3.2], look: [0, 0.97, 2.7], fov: 34, roll: -2 }, { f: 159, pos: [-0.2, 1.68, 3.5], look: [0, 1.12, 2.7], fov: 42, roll: -5 } ],
  penta: [ { f: 160, pos: [100.4, 2.0, 2.4], look: [100, 1.25, -0.2], fov: 52, roll: 5 }, { f: 213, pos: [99.85, 2.35, 1.75], look: [100, 1.18, -0.25], fov: 52, roll: -2 } ],
  smith: [ { f: 214, pos: [100.5, 1.4, 3.5], look: [99.86, 1.25, -0.2], fov: 52, roll: -4 }, { f: 244, pos: [100.0, 1.35, 3.2], look: [99.86, 1.25, -0.2], fov: 52, roll: 2 } ],
  install: [ { f: 245, pos: [0.4, 1.35, 5.6], look: [0, 1.3, 2.4], fov: 46, roll: 5 }, { f: 264, pos: [0.0, 1.5, 4.9], look: [-0.2, 1.15, 2.4], fov: 45, roll: -1 } ],
  puzzled: [ { f: 265, pos: [200.7, 1.25, 4.3], look: [200, 1.25, -0.6], fov: 50, roll: 4 }, { f: 300, pos: [200.1, 1.45, 3.6], look: [200, 1.3, -0.6], fov: 50, roll: 0 }, { f: 340, pos: [199.5, 1.5, 3.4], look: [200, 1.3, -0.6], fov: 50, roll: -3 } ],
  pegs: [ { f: 341, pos: [204.9, 1.5, 0.7], look: [205.3, 2.2, -2.9], fov: 56, roll: -5 }, { f: 399, pos: [205.5, 1.55, 2.0], look: [205.4, 1.8, -2.9], fov: 54, roll: 2 } ],
  fit: [ { f: 400, pos: [210.3, 2.05, 1.95], look: [210.5, 1.14, -0.1], fov: 52, roll: -4 }, { f: 457, pos: [210.6, 1.95, 1.65], look: [210.5, 1.14, -0.1], fov: 52, roll: 2 } ],
  slip: [ { f: 458, pos: [210.9, 1.6, 1.75], look: [210.55, 1.18, -0.1], fov: 50, roll: 5 }, { f: 502, pos: [210.4, 1.75, 1.6], look: [210.55, 1.14, -0.1], fov: 48, roll: -3 } ],
  cost: [ { f: 503, pos: [214.6, 1.3, 4.0], look: [214.9, 1.25, 0], fov: 46, roll: -3 }, { f: 532, pos: [215, 1.4, 4.7], look: [215, 1.25, 0], fov: 50, roll: 1 }, { f: 565, pos: [215.2, 1.3, 4.5], look: [215.05, 1.25, 0], fov: 50, roll: 4 } ],
  laugh: [ { f: 566, pos: [200.4, 1.0, 5.4], look: [200, 1.35, 1.4], fov: 50, roll: 5 }, { f: 607, pos: [199.9, 1.2, 4.6], look: [200, 1.45, 1.4], fov: 50, roll: -4 } ],
  plan: [ { f: 608, pos: [0.7, 1.2, 7.0], look: [0.1, 1.35, 2.4], fov: 46, roll: 4 }, { f: 665, pos: [0.1, 1.35, 5.6], look: [-0.2, 1.3, 2.4], fov: 46, roll: -1 } ],
  thief: [ { f: 666, pos: [-0.5, 1.4, 7.0], look: [0.1, 1.2, 2.6], fov: 48, roll: -4 }, { f: 700, pos: [0.2, 1.5, 6.3], look: [0.05, 1.15, 2.6], fov: 48, roll: 2 }, { f: 738, pos: [0.3, 1.3, 6.8], look: [0.1, 1.15, 2.6], fov: 50, roll: -2 } ],
  hot: [ { f: 739, pos: [0.3, 1.5, 12.6], look: [0.2, 12.2, -3], fov: 58, roll: 6 }, { f: 754, pos: [0.2, 1.5, 12.0], look: [0.2, 11.0, -3], fov: 57, roll: 2 }, { f: 773, pos: [0.1, 1.4, 9.6], look: [0, 1.6, 4], fov: 52, roll: -2 }, { f: 793, pos: [-0.2, 1.35, 9.2], look: [0, 1.4, 4], fov: 50, roll: 1 } ],
  gang: [ { f: 794, pos: [-0.7, 0.9, 7.6], look: [0, 1.25, 2.6], fov: 50, roll: -5 }, { f: 830, pos: [0.3, 1.45, 6.7], look: [0, 1.25, 2.6], fov: 48, roll: 2 }, { f: 856, pos: [0.1, 1.5, 6.3], look: [0, 1.25, 2.6], fov: 50, roll: -2 } ],
  flood: [ { f: 857, pos: [0.3, 0.9, 8.4], look: [0, 1.75, 2.6], fov: 54, roll: 6 }, { f: 890, pos: [0, 1.3, 9.0], look: [0, 1.75, 2.6], fov: 54, roll: 0 }, { f: 929, pos: [-0.3, 1.6, 9.8], look: [0, 1.6, 2.6], fov: 52, roll: -4 } ],
  fire: [ { f: 930, pos: [0.8, 1.0, 13.4], look: [0, 5.2, 0], fov: 56, roll: -5 }, { f: 964, pos: [-0.2, 1.3, 14.4], look: [-0.2, 4.0, 0], fov: 56, roll: 3 } ],
  pipe: [ { f: 965, pos: [300.35, 1.75, 5.4], look: [300.1, 1.85, 0], fov: 50, roll: 3 }, { f: 1002, pos: [299.95, 1.75, 4.8], look: [300.02, 1.85, 0], fov: 50, roll: -3 } ],
  drip: [ { f: 1003, pos: [0.4, 1.2, 9.2], look: [0, 1.35, 5.8], fov: 50, roll: -4 }, { f: 1029, pos: [0.1, 1.2, 8.7], look: [0, 1.3, 5.8], fov: 48, roll: 3 } ],
  try: [ { f: 1030, pos: [0.6, 1.0, 7.4], look: [0, 1.3, 2.6], fov: 52, roll: 5 }, { f: 1060, pos: [0.0, 1.5, 6.5], look: [0, 1.25, 2.6], fov: 52, roll: 0 }, { f: 1089, pos: [-0.4, 1.4, 6.3], look: [0, 1.25, 2.6], fov: 52, roll: -4 } ],
  fling: [ { f: 1090, pos: [0.2, 1.5, 7.4], look: [0, 1.3, 2.6], fov: 52, roll: -3 }, { f: 1118, pos: [0, 1.4, 7.8], look: [0, 1.5, 2.6], fov: 54, roll: 3 }, { f: 1135, pos: [-0.1, 1.2, 8.2], look: [0, 1.9, 2.6], fov: 58, roll: -4 } ],
  key: [ { f: 1136, pos: [0.9, 0.8, 12.6], look: [0, 1.5, 7], fov: 50, roll: 5 }, { f: 1170, pos: [0.1, 1.05, 11.2], look: [0, 1.55, 7], fov: 50, roll: 0 }, { f: 1202, pos: [0.1, 1.4, 10.8], look: [0.1, 1.75, 7], fov: 48, roll: -2 } ],
  open: [ { f: 1203, pos: [0.35, 1.62, 3.55], look: [0.06, 0.98, 2.7], fov: 42, roll: 4 }, { f: 1226, pos: [-0.12, 1.72, 3.4], look: [0.04, 0.96, 2.7], fov: 42, roll: -3 } ],
  end: [ { f: 1227, pos: [0.5, 1.15, 13.6], look: [0, 3.3, 2], fov: 58, roll: 4 }, { f: 1251, pos: [0, 1.4, 12.4], look: [0, 2.6, 2], fov: 56, roll: -1 } ] };
const FOCUS = { hook: HY, row: [0, 0, 2.6], hex: [0, 1, 2.7], penta: [100, 1, 0], smith: [100, 1, 0], install: HY, puzzled: [200, 1, -0.6], pegs: [205.4, 1.5, -2.2], fit: [210.5, 1, 0], slip: [210.5, 1, 0], cost: [215, 1, 0], laugh: [200, 1, 1.6], plan: HY, thief: HY, hot: [0, 1, 5], gang: HY, flood: HY, fire: [0, 1, 5], pipe: [300, 1, 0], drip: [0, 1, 6], try: HY, fling: HY, key: [0, 1, 7], open: [0, 1, 2.7], end: [0, 1, 8] };
const KICKS = [{ f: 22, a: 0.05 }, { f: 143, a: 0.015 }, { f: 218, a: 0.03 }, { f: 228, a: 0.03 }, { f: 238, a: 0.035 }, { f: 251, a: 0.05 }, { f: 414, a: 0.015 }, { f: 470, a: 0.015 }, { f: 480, a: 0.015 }, { f: 490, a: 0.015 }, { f: 548, a: 0.03 }, { f: 716, a: 0.03 }, { f: 858, a: 0.05 }, { f: 930, a: 0.03 }, { f: 992, a: 0.025 }, { f: 1062, a: 0.015 }, { f: 1083, a: 0.02 }, { f: 1118, a: 0.03 }, { f: 1210, a: 0.02 }];
const keyed = (K, f) => {
  if (f <= K[0].f) return { ...K[0] };
  if (f >= K[K.length - 1].f) return { ...K[K.length - 1] };
  for (let i = 0; i < K.length - 1; i++) if (f >= K[i].f && f <= K[i + 1].f) {
    const t = smooth((f - K[i].f) / (K[i + 1].f - K[i].f)), a = K[i], b = K[i + 1];
    return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll || 0, b.roll || 0, t) };
  }
};



export const camAt = (f) => { const S = shotAt(f), c = keyed(CAMS[S.id], f);
  c.pos = [c.pos[0] + 0.008 * Math.sin(f * 0.13), c.pos[1] + 0.007 * Math.sin(f * 0.17 + 1), c.pos[2]]; c.roll = c.roll || 0; const near = ['hex', 'open'].includes(S.id) ? 0.4 : 1;
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 8 && f >= S.a) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 8); c.look = [c.look[0], c.look[1] + s * 2 * near, c.look[2]]; c.roll += s * 22; } }
  c.flash = Math.max(0, ...SHOTS.slice(1).map((s) => (f >= s.a && f < s.a + 2 ? 0.07 * (1 - (f - s.a) / 2) : 0)));
  c.F = S.id === 'row' ? [c.pos[0] + 3, 0, 2.6] : FOCUS[S.id]; c.shadowAt = S.id === 'row' ? [c.pos[0] + 6, 0, 2.6] : [c.F[0], 0, c.F[2]]; return c; };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f); return { focus: dist(C.pos, C.F), cinf: ['hex', 'open'].includes(S.id) ? 12 : ['fit', 'slip', 'penta', 'smith'].includes(S.id) ? 7 : ['hot', 'fire', 'end', 'row', 'pipe', 'pegs'].includes(S.id) ? 0 : 6, near: 0.12 }; };
const CAST = {
  muh: { outfit: 'engineer', top: '#18a8c8', hat: 'hardhat', hatCol: '#ffd23a', hair: '#7a4a2a', moustache: '#8a4a22' },
  ustaA: { outfit: 'leather', top: '#5fae4a', hat: 'flatcap', hatCol: '#7a5ac0', moustache: '#4a3a3a' }, ustaB: { outfit: 'leather', top: '#f07a3a', hat: 'bandana', hatCol: '#e8402e', hairStyle: 'hair' }, ustaC: { outfit: 'leather', top: '#4a78d8', hat: 'beanie', hatCol: '#2fae9a', beard: '#c9702e' }, ustaD: { outfit: 'leather', top: '#d85a9a', hairStyle: 'bun', hair: '#2b211c', glasses: 'goggles' },
  zorA: { outfit: 'hoodie', top: '#6a3fc0', hairStyle: 'mohawk', hair: '#6fe03a' }, zorB: { outfit: 'stripes', top: '#e8402e', hat: 'beanie', hatCol: '#e8402e' }, zorC: { outfit: 'tee', top: '#2b2f45', pants: '#c04a2e', hairStyle: 'spiky', hair: '#ff8a1e' },
  begona: { outfit: 'hoodie', top: '#3a3560', hairStyle: 'hood' }, begonaB: { outfit: 'hoodie', top: '#7a2f4a', hairStyle: 'hood' },
  otA: { outfit: 'fire', hat: 'fire', moustache: '#3a2a24' }, otB: { outfit: 'fire', hat: 'fire', hatCol: '#ffc21e', hairStyle: 'hair' }, otC: { outfit: 'fire', hat: 'fire', hatCol: '#ee2b26', goatee: '#8a4a22' },
  xola: { outfit: 'dress', top: '#ff7a9a', hairStyle: 'bun', hair: '#8a8a98' }, amaki: { outfit: 'tee', top: '#fff0c0', pants: '#3f8f6f', hat: 'straw', moustache: '#8a8a92' }, bola: { outfit: 'stripes', top: '#3aa8f2', pants: '#e8902e', hairStyle: 'curly', hair: '#5a3420' } };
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


const ratchet = (f, a, p) => { const t = (f - a) / p, k = Math.floor(t), u = t - k; return k + smooth(u * 1.6); };
export const wrenchAt = (f) => [0.25 - 0.5 * ratchet(Math.max(804, f), 804, 11) % 6.283]; // gang turning the hex nut
export const slipAt = (f) => { // stranger's hex wrench on the five-sided nut: [dx, dy, ry, rz]
  if (f < 686) return [0.42, 0.18, -0.2, 0.25]; if (f < 716) { const c = (f - 690) / 10, u = c - Math.floor(c); return [0.02 * Math.sin(f * 2), 0.12 + 0.05 * Math.sin(u * 3.14), -0.1 - 0.55 * smooth(u * 1.5) + (u > 0.7 ? 0.5 * (u - 0.7) / 0.3 : 0), 0.03 * Math.sin(f * 1.7)]; }
  const t = f - 716; return [0.3 + 0.045 * t, 0.15 + 0.17 * t - 0.0085 * t * t < -0.8 ? -0.8 : 0.15 + 0.17 * t - 0.0085 * t * t, t * 0.4, Math.min(t, 26) * 0.5]; };
export const actorsAt = (f, T) => {
  const S = shotAt(f), out = [];
  const A = (who, opts, pos, extra = {}) => { const o = { blink: blinkAt(f, who.length * 7 + who.charCodeAt(who.length - 1)), ...opts }, cy = extra.cy ?? 975;
    out.push({ key: who + JSON.stringify(o) + cy + (extra.pk || ''), draw: (p) => { const g = p.g; g.save(); g.translate(300, cy); g.scale(CS, CS); T.rick(g, CAST[who], o); g.restore(); }, x: pos[0], y: pos[1], z: pos[2], ground: extra.g0 ?? pos[1], ...extra }); };
  const bob = (k = 0) => Math.abs(Math.sin(f * 0.4 + k)), osc = (w, k = 0) => r1(0.5 + 0.5 * Math.sin(f * w + k)), sw = (a, b, w, k = 0) => ({ a, b, t: osc(w, k) }), Y = 0.13;
  switch (S.id) {
    case 'hook': { const t = ramp(f, 0, 18), on = f < stop, u = ramp(f, stop, 37); // citizen riding the geyser, engineer charging in
      A('muh', on ? { expr: f < 12 ? 'angry' : 'pain', ...run(f, -1), L: 'hang', R: 'up', propR: 'bigspanner', headTilt: tilt(f, 4, 0.5) } : { expr: f < 32 ? 'pain' : 'proud', L: f < 32 ? 'hold' : 'hip', R: f < 32 ? 'hold' : 'thumb', headTilt: tilt(f, 4, 0.4) }, [lerp(-1.3, -0.68, smooth(t)), Y + (on ? 0.12 * Math.sin(Math.PI * ramp(f, 8, 20)) : 0), 3.9 - 0.7 * smooth(t)], { order: 4 });
      const fall = u * u; A('amaki', on ? { expr: 'panic', ...flap(f), headTilt: tilt(f, 12, 0.7) } : f < 37 ? { expr: 'panic', L: 'up', R: 'up' } : { expr: 'dizzy', L: 'hang', R: 'hang', headTilt: tilt(f, 8, 0.4), squash: r1(3 * Math.exp(-(f - 37) / 3)) / 10 }, [lerp(0.12 * Math.sin(f * 0.5), 0.74, u), on ? 2.4 + 0.16 * Math.sin(f * 0.9) : lerp(2.4, Y, fall), 3.15], { roll: on ? 0.35 * Math.sin(f * 0.45) + 0.2 : (1 - u) * 0.5, g0: Y }); break; }
    case 'row': { const x = camAt(f).pos[0] + 4.6; A('muh', { expr: 'proud', ...run(f, 0), L: 'hang', R: 'point', headTilt: tilt(f, 5, 0.4) }, [x, 0.13 + 0.05 * bob(), 3.36]); break; }
    case 'penta': A('muh', { expr: f < 185 ? 'sly' : f < 204 ? 'proud' : 'wink', L: 'hip', R: f < 185 ? 'chin' : { a: 'wave', b: 'holdUp', t: osc(0.3) }, look: tilt(f, 0.6, 0.15), headTilt: tilt(f, 5, 0.2) }, [100.02, 0.12, -0.95]); break;
    case 'smith': { const hit = [218, 228, 238], n = hit.find((h) => f <= h) ?? 248, u = clamp((n - f) / 7), t = f > 240 ? 1 : u; A('muh', { expr: t < 0.35 ? 'pain' : 'stern', L: 'hip', R: 'point', headTilt: r1(6 - 10 * t) }, [99.15, 0.1 - 0.04 * (1 - t), -0.12]); break; }
    case 'install': A('muh', { expr: f < 251 ? 'grin' : 'proud', L: f < 251 ? 'up' : 'hip', R: f < 251 ? 'up' : 'thumb', headTilt: tilt(f, 5, 0.3) }, [-0.5, Y + (f >= 251 ? 0.14 * Math.sin(Math.PI * ramp(f, 251, 259)) : 0), 1.75], { g0: Y }); break;
    case 'puzzled': { A('ustaA', { expr: f < 300 ? 'shock' : 'think', L: 'hip', R: f < 300 ? 'wave' : 'chin', look: tilt(f, 1, 0.1), headTilt: tilt(f, 8, 0.12) }, [199.2, 0, -0.8]); A('ustaC', { expr: f < 312 ? 'think' : 'shock', ...mo('Shrugging', (f - 285) * 0.9, { legs: false }), headTilt: tilt(f, 9, 0.14, 1) }, [200.02, 0, -0.95]); A('ustaD', { expr: 'nervous', L: 'chin', R: 'hip', look: tilt(f, 1, 0.13, 2), headTilt: tilt(f, 8, 0.15, 2) }, [200.82, 0, -0.8]); break; }
    case 'pegs': A('ustaA', { expr: f < 372 ? 'grin' : 'stern', L: f < 372 ? 'hip' : 'hip', R: { a: 'point', b: 'up', t: osc(0.14) }, talk: talk(f, 344, 396), look: 0.5, headTilt: tilt(f, 6, 0.2) }, [204.85, 0, -1.6]); break;
    case 'fit': A('ustaB', { expr: f < 414 ? 'smile' : f < 437 ? 'beam' : 'proud', L: 'hip', R: f < 437 ? 'hold' : 'thumb', headTilt: tilt(f, 6, 0.2) }, [210.35, 0, -1.15]); break;
    case 'slip': A('ustaB', { expr: Math.floor((f - 460) / 10) % 2 ? 'pain' : 'shock', L: 'up', R: 'wave', headTilt: tilt(f, 9, 0.6) }, [210.35 + 0.03 * Math.sin(f * 1.3), 0, -0.85]); break;
    case 'cost': A('ustaC', { expr: f < 530 ? 'think' : f < 546 ? 'shock' : 'panic', ...(f < 530 ? { L: 'hip', R: 'chin' } : flap(f)), headTilt: tilt(f, f < 530 ? 5 : 10, f < 530 ? 0.15 : 0.6) }, [215, 0.36, -0.95]); break;
    case 'laugh': [['ustaA', -0.72, 1.4], ['ustaB', 0.72, 1.4], ['ustaD', 0.0, 2.0]].forEach(([w, x, z], k) => A(w, { expr: 'laugh', ...mo('Laughing', (f - 566) * 1.6 + k * 40, { legs: false }), ...(k === 0 ? { R: 'point' } : k === 1 ? { L: 'hold', R: 'hold' } : { L: 'hold', R: 'up' }), headTilt: tilt(f, 9, 0.7, k) }, [200 + x, 0.09 * bob(k * 1.3), z], { g0: 0 })); break;
    case 'plan': A('muh', { expr: f < 632 ? 'sly' : f < 652 ? 'smirk' : 'wink', L: f < 632 ? 'cross' : 'hip', R: f < 632 ? 'cross' : f < 650 ? 'chin' : 'point', look: tilt(f, 0.8, 0.12), headTilt: tilt(f, 5, 0.13) }, [-0.52, Y, 2.5]); break;
    case 'thief': { const t = smooth(ramp(f, 650, 680)), fl = ramp(f, 716, 730); // sneaks in, strains, is thrown on his back
      A('begona', fl > 0 ? { expr: f < 724 ? 'panic' : 'dizzy', ...(f < 730 ? { L: 'up', R: 'up' } : { L: 'hang', R: 'hang' }), headTilt: tilt(f, 8, 0.5) } : { expr: f < 688 ? 'sly' : 'pain', ...(t < 1 ? mo('Walking', f * 1.2, { arms: false }) : {}), L: 'hold', R: 'hold', look: f < 688 ? tilt(f, 1, 0.5) : -0.6, headTilt: tilt(f, f < 688 ? 4 : 9, 0.6) }, [lerp(2.0, 0.58, t) + 0.1 * fl, Y + 0.55 * Math.sin(Math.PI * fl), 2.95], { roll: f < 688 ? 0 : f < 716 ? 0.12 * Math.sin(f * 0.62) : -0.22 * Math.sin(Math.PI * fl) - (f > 730 ? 0.08 * Math.sin(f * 0.4) : 0), g0: Y });
      A('begonaB', { expr: f < 716 ? 'nervous' : 'shock', L: f < 716 ? 'hold' : 'up', R: f < 716 ? 'point' : 'up', look: 0.8, headTilt: tilt(f, 6, 0.4) }, [lerp(-1.8, -0.62, smooth(ramp(f, 654, 680))), Y, 2.45]); break; }
    case 'hot': { const o = (w, e, x, z, k, ex) => A(w, { expr: e, ...ex, headTilt: tilt(f, 9, 0.16, k) }, [x, 0, z]); o('amaki', 'dizzy', -0.78, 4.2, 0, { L: 'hang', R: { a: 'holdUp', b: 'wave', t: osc(0.8) }, propR: 'fan', squash: 0.04 }); o('xola', 'pain', 0.82, 4.0, 1.5, { L: { a: 'wave', b: 'holdUp', t: osc(0.9) }, propL: 'fan', R: 'hip' }); o('bola', f < 776 ? 'nervous' : 'sad', 0.02, 4.9, 3, { L: 'hang', R: 'holdUp', propR: 'icecream', look: 0.8 }); out[0].key += Math.floor(f / 2); break; }
    case 'gang': { const t = smooth(ramp(f, 794, 806)), y = f > 846 ? 0.08 * bob() : 0; A('zorA', { expr: f < 806 ? 'sly' : f < 844 ? (Math.floor(f / 11) % 2 ? 'chomp' : 'pain') : 'grin', ...(t < 1 ? mo('Walking', f * 1.6, { arms: false }) : {}), L: 'hold', R: 'hold', headTilt: tilt(f, 8, 0.57) }, [lerp(1.7, 0.66, t), Y + y, 2.35], { roll: 0.08 * Math.sin(f * 0.57), g0: Y });
      A('zorB', { expr: f < 840 ? 'sly' : 'laugh', L: 'hip', R: sw('point', 'wave', 0.3), look: tilt(f, 1, 0.2), headTilt: tilt(f, 7, 0.3) }, [lerp(-1.8, -0.6, t), Y + y, 2.6], { g0: Y }); A('zorC', { expr: 'laugh', L: 'up', R: 'up', headTilt: tilt(f, 7, 0.4, 2) }, [0.0, Y + 0.1 * bob(1), 1.6], { g0: Y }); break; }
    case 'flood': [['zorA', 0.92, 3.7], ['zorB', -1.12, 3.3], ['zorC', -0.5, 4.5]].forEach(([w, x, z], k) => A(w, { expr: k === 1 ? 'beam' : 'laugh', ...mo(['Cheering', 'Victory', 'Excited'][k], (f - 857) * 1.7 + k * 22), ...flap(f, k), headTilt: tilt(f, 9, 0.45, k) }, [x * (1 + 0.12 * Math.sin(f * 0.1)), (z < 3.42 ? Y : 0) + 0.26 * bob(k), z], { g0: 0, blob: false })); break;
    case 'fire': { A('xola', { expr: 'panic', ...flap(f), headTilt: tilt(f, 8, 0.6) }, [0.02, 2.62, 0.42], { blob: false, s: 0.95 }); [['otB', 0.75, 9.6], ['otC', -0.1, 9.2]].forEach(([w, x, z], k) => { const t = ramp(f, 936 + k * 4, 960 + k * 3); A(w, { expr: k ? 'panic' : 'angry', ...(t < 1 ? run(f, 1, k) : {}), ...flap(f, k), headTilt: tilt(f, 6, 0.5, k) }, [lerp(-3.4, x + 0.15, smooth(t)), 0.04 * bob(k), z]); }); break; }
    case 'drip': A('otA', { expr: f < 1012 ? 'panic' : 'shock', L: 'hold', R: 'hip', propL: 'nozzle', look: -0.6, headTilt: f < 1012 ? tilt(f, 6, 0.6) : -9 }, [0.42, 0, 6.35]); A('otC', { expr: 'panic', ...flap(f), headTilt: tilt(f, 9, 0.6) }, [-0.75, 0, 5.4]); break;
    case 'try': { const h = (k) => { const u = ((f - 1034 + k * 7) % 21 + 21) % 21; return r1(u < 14 ? smooth(u / 14) : 1 - smooth((u - 14) / 5)); }; const bad = f > 1068; A('zorB', { expr: bad ? 'pain' : 'chomp', L: 'hip', R: { a: 'point', b: 'up', t: h(0) }, propR: 'hammer', headTilt: tilt(f, 7, 0.4) }, [-0.86, Y, 2.55]); A('zorC', { expr: bad ? 'panic' : 'angry', R: 'hip', L: { a: 'point', b: 'wave', t: h(1) }, propL: 'pliers', headTilt: tilt(f, 7, 0.45, 1) }, [0.88, Y, 2.5]); A('zorA', { expr: bad ? 'pain' : 'stern', L: { a: 'hold', b: 'up', t: h(2) }, R: { a: 'hold', b: 'up', t: h(2) }, propR: 'spanner', headTilt: tilt(f, 6, 0.5, 2) }, [0.02, Y, 1.7]); break; }
    case 'fling': { const gone = f >= 1118, a = 0.018 * Math.max(0, f - 1096) ** 2, a1 = 0.018 * 22 * 22, t = ramp(f, 1118, 1135); const px = gone ? lerp(0.85 * Math.sin(a1), -0.35, t) + 0.9 * Math.sin(-1.2 - 5 * t) : 0.85 * Math.sin(a), pz = gone ? lerp(2.7 - 0.85 * Math.cos(a1), 3.4, t) : 2.7 - 0.85 * Math.cos(a);
      A('zorA', { expr: f < 1096 ? 'pain' : 'panic', L: gone ? 'up' : 'hold', R: gone ? 'up' : 'hold', ...(f > 1100 ? mo('Walking', f * 4, { arms: false }) : {}), headTilt: tilt(f, 10, 0.8) }, [px, Y + (gone ? 1.0 + 2.0 * t - 0.9 * Math.cos(-1.2 - 5 * t) : 0.5 * ramp(f, 1098, 1110)), pz], { roll: gone ? -1.2 - 5 * t : -0.5 * ramp(f, 1098, 1112), g0: Y, order: pz > 2.75 ? 3 : 2 });
      [['zorB', -1.12], ['zorC', 1.18]].forEach(([w, x], k) => A(w, { expr: f < 1100 ? 'nervous' : 'shock', L: 'up', R: 'up', look: tilt(f, 1, 0.5), headTilt: tilt(f, 8, 0.5, k) }, [x, Y, 1.0])); break; }
    case 'key': { const up = smooth(ramp(f, 1157, 1170)); A('otB', { expr: 'proud', L: 'hip', R: 'hip', headTilt: tilt(f, 4, 0.2) }, [-0.98, 0, 6.5]); A('otC', { expr: 'grin', L: 'hip', R: 'hip', headTilt: tilt(f, 4, 0.22, 1) }, [1.0, 0, 6.5]); A('otA', { expr: up < 1 ? 'stern' : 'proud', L: 'hip', R: { a: 'hang', b: 'wave', t: r1(up) }, headTilt: tilt(f, 4, 0.18) }, [0, 0.06 * Math.sin(Math.PI * ramp(f, 1160, 1172)), 7.1], { g0: 0 }); break; }
    case 'end': { A('otA', { expr: 'pain', L: 'hold', R: 'hip', propL: 'nozzleUp', headTilt: tilt(f, 5, 0.6) }, [1.08, 0, 8.3]); A('otB', { expr: 'laugh', L: 'up', R: 'up', headTilt: tilt(f, 6, 0.5) }, [-1.15, 0.12 * bob(), 7.6], { g0: 0 }); A('muh', { expr: f < 1239 ? 'proud' : 'wink', L: 'hip', R: 'thumb', headTilt: tilt(f, 5, 0.25) }, [-0.12, 0.08 * Math.sin(Math.PI * ramp(f, 1229, 1239)), 9.2], { g0: 0 }); break; }
  }
  return out; };
const q2 = (x) => Math.round(x * 100) / 100;
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
export const fxAt = (f, T) => { const S = shotAt(f), out = [];
  const puff = (a, x, z, s = 1, n = 16, y = 0) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('puff' + t, (p) => { p.g.translate(150, 560); p.g.scale(1.4, 1.4); T.fxPuff(p, t); }, [x, y, z], s)); };
  const burst = (a, x, y, z, s, n = 10) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('b' + t, (p) => { p.g.translate(50, 450); T.fxBurst(p, t, '#ffe45c', 12, 60, 240); }, [x, y, z], s)); };
  const stars = (a, b, x, y, z, s) => { if (f < a || f > b) return; const t = q2((f * 0.03) % 1); out.push(FX('st' + t, (p) => { p.g.translate(90, 500); T.fxStars(p, t); }, [x, y, z], s)); };
  if (S.id === 'hook') { for (let i = 0; i < 4; i++) puff(i * 5, lerp(-1.25, -0.66, i / 4) - 0.1, 3.1, 0.6); puff(37, 0.78, 2.8, 0.9); stars(38, 46, 0.78, 1.15, 2.9, 0.42); }
  if (S.id === 'install') puff(251, 0, 2.95, 1.0); if (S.id === 'smith') for (const h of [218, 228, 238]) puff(h, 100, 0.2, 0.7, 12, 0.6);
  if (S.id === 'thief') { puff(729, 0.72, 3.0, 0.9); stars(730, 738, 0.72, 1.15, 3.1, 0.42); }
  if (S.id === 'fling') puff(1118, 0, 3.0, 1.0);
  if (S.id === 'fire') for (let i = 0; i < 5; i++) puff(936 + i * 5, -3 + i * 0.8, 9.4, 0.8);
  return out; };
