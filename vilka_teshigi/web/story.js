// "Vilkadagi ikki teshik": why plug blades have two holes. 34.11 s, 1024 frames. Word starts (frames) come from transcribe.py
export const FPS = 30, TOTAL = 1024;
export const SHOTS = [
  { id: 'hook', a: 0, b: 37, set: 'lab' }, { id: 'plugin', a: 38, b: 80, set: 'home' }, { id: 'prongs', a: 81, b: 139, set: 'lab' }, { id: 'drill', a: 140, b: 190, set: 'lab' }, { id: 'demand', a: 191, b: 219, set: 'lab' },
  { id: 'hole', a: 220, b: 253, set: 'home' }, { id: 'wow', a: 254, b: 286, set: 'home' }, { id: 'current', a: 287, b: 342, set: 'plate' }, { id: 'smooth', a: 343, b: 403, set: 'plate' }, { id: 'cost', a: 404, b: 480, set: 'coin' },
  { id: 'hang', a: 481, b: 562, set: 'fab' }, { id: 'guess', a: 563, b: 606, set: 'fab' }, { id: 'zoom', a: 607, b: 645, set: 'home' }, { id: 'holes', a: 646, b: 689, set: 'in' }, { id: 'clips', a: 690, b: 752, set: 'in' },
  { id: 'grip', a: 753, b: 797, set: 'in' }, { id: 'tug', a: 798, b: 833, set: 'home' }, { id: 'charger', a: 834, b: 874, set: 'home' }, { id: 'tv', a: 875, b: 937, set: 'home' }, { id: 'spark', a: 938, b: 973, set: 'home' }, { id: 'fire', a: 974, b: 1023, set: 'home' } ];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const easeOut = (t) => 1 - Math.pow(1 - clamp(t), 3);
const back = (t, s = 1.7) => { t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1; };
const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
const ramp = (f, a, b) => clamp((f - a) / (b - a));
const rng = (s) => () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };



// ---------- shared timing (also used by plug.js) ----------
export const drillAt = (f) => [smooth(ramp(f, 140, 147)) * (1 - smooth(ramp(f, 153, 160))), smooth(ramp(f, 157, 164)) * (1 - smooth(ramp(f, 170, 177)))];
export const coinOn = 402;
export const outAt = (f) => (f < 81 ? lerp(1.5, 0, Math.pow(ramp(f, 40, 70), 1.6)) : f >= 607 && f < 646 ? 3.2 : f >= 938 && f < 974 ? 0.24 * (1 - ramp(f, 953, 957)) : 0);
export const kidX = (f) => { const t = smooth(ramp(f, 888, 906)), b = f > 906 ? 0.22 * Math.sin((f - 906) * 0.5) * Math.exp(-(f - 906) * 0.07) : 0; return [0.2, lerp(0.12, 0.42, t), lerp(-1.55, -0.55, t) + b]; };
export const phAt = (f) => [0.02 + 0.07 * Math.sin(f * 0.3), 1.42 + 0.03 * Math.sin(f * 0.4), -1.0];
export const TUG = (f) => { const p = 0.09 * Math.sin(f * 0.55); return [[0.02 + p, 1.02, -0.72], [0.55 + p, 0.98, -0.5], [0.95 + p, 0.7, -0.35], [1.05 + p, 0.06, -0.1]]; };

const BASE = { az: 62, el: 52, sky: '#dfe6ff', ground: '#a88a9a', hemi: 1.75, sun: '#fff0d2', sunI: 1.75, fog: '#eaf0ff', fogNear: 22, fogFar: 90, skyTop: '#3f80d4', skyHor: '#c3daf2', sat: 1.22, vig: 0.42, shadowExt: 7, bloom: 0.5, ao: 0.5, rim: 0.12 };
export const lightFor = (S, f) => ({ ...BASE, ...(S.id === 'hook' ? { sky: '#aab4ff', hemi: 1.3, sunI: 1.55, vig: 0.62, bloom: 0.9, gain: f % 7 < 2 ? '#f6fbff' : '#eef2ff' } : {}), ...(S.id === 'demand' ? { vig: 0.55 } : {}), ...(S.set === 'home' ? { ground: '#c08a7a' } : {}),
  ...(S.set === 'in' ? { sky: S.id === 'grip' || f > 712 ? '#f0e8ff' : '#a9a0f0', ground: '#8a6ae0', hemi: S.id === 'grip' ? 2.1 : S.id === 'clips' ? lerp(0.9, 2.1, smooth(ramp(f, 704, 716))) : 1.6, sunI: S.id === 'grip' ? 2.2 : S.id === 'clips' ? lerp(0.4, 2.2, smooth(ramp(f, 704, 716))) : 1.7, el: 30, az: 100, vig: 0.5, bloom: 0.6, fog: '#3a2090', fogNear: 11, fogFar: 40 } : {}),
  ...(S.set === 'plate' ? { sky: '#c8d0ff', ground: '#6a40c0', hemi: 1.6, sunI: 1.9, bloom: 0.9, fogNear: 80, fogFar: 300 } : {}), ...(S.set === 'coin' ? { ground: '#d9a050', hemi: 1.7, sunI: 1.9, fogNear: 80, fogFar: 300 } : {}), ...(S.set === 'fab' ? { ground: '#8a7a9a', shadowExt: 8 } : {}), ...(S.id === 'spark' && f < 955 ? { gain: f % 4 < 2 ? '#dfeaff' : '#fff6d8', vig: 0.6 } : {}), ...(S.id === 'fire' && f < 1000 ? { gain: '#ffe6cc' } : {}) });
export const worldAt = (f) => ({ });
const CAMS = {
  hook: [ { f: 0, pos: [0.3, 1.25, 3.05], look: [0.02, 1.35, 0.6], fov: 56, roll: -8 }, { f: 9, pos: [0.25, 1.35, 3.6], look: [0.02, 1.4, 0.6], fov: 55, roll: -3 }, { f: 37, pos: [-0.1, 1.5, 4.2], look: [0.02, 1.42, 0.5], fov: 54, roll: 2 } ],
  plugin: [ { f: 38, pos: [101.1, 1.55, 2.0], look: [99.55, 1.3, -1.7], fov: 54, roll: 4 }, { f: 68, pos: [100.3, 1.45, 1.1], look: [99.55, 1.4, -2.2], fov: 52, roll: 0 }, { f: 80, pos: [100.0, 1.5, 1.2], look: [99.55, 1.5, -2.3], fov: 53, roll: -2 } ],
  prongs: [ { f: 81, pos: [-0.55, 1.85, 4.2], look: [0.02, 1.8, 0.0], fov: 47, roll: -3 }, { f: 139, pos: [0.45, 2.0, 3.4], look: [0.06, 1.88, 0.0], fov: 46, roll: 2 } ],
  drill: [ { f: 140, pos: [-0.35, 2.1, 2.75], look: [0.02, 1.85, 0.3], fov: 46, roll: 4 }, { f: 190, pos: [0.1, 2.35, 2.15], look: [0.0, 1.95, 0.3], fov: 42, roll: -3 } ],
  demand: [ { f: 191, pos: [0.3, 1.35, 5.6], look: [0, 1.4, 1.4], fov: 53, roll: 3 }, { f: 219, pos: [-0.1, 1.45, 5.0], look: [0, 1.45, 1.4], fov: 52, roll: -2 } ],
  hole: [ { f: 220, pos: [100.3, 1.52, 3.9], look: [100, 1.5, 1.3], fov: 44, roll: -5 }, { f: 253, pos: [99.95, 1.5, 3.3], look: [100, 1.5, 1.3], fov: 44, roll: 3 } ],
  wow: [ { f: 254, pos: [100.45, 1.3, 6.2], look: [100, 1.25, 1.5], fov: 53, roll: 4 }, { f: 286, pos: [99.8, 1.4, 5.7], look: [100, 1.28, 1.5], fov: 52, roll: -2 } ],
  current: [ { f: 287, pos: [301.1, 0.9, 5.4], look: [300, 1.5, -1], fov: 56, roll: -5 }, { f: 342, pos: [299.5, 1.35, 5.9], look: [300, 1.65, -1], fov: 56, roll: 3 } ],
  smooth: [ { f: 343, pos: [299.2, 0.85, 4.7], look: [300, 1.35, 0], fov: 54, roll: 4 }, { f: 380, pos: [300.1, 1.25, 4.9], look: [300, 1.45, 0], fov: 54, roll: 0 }, { f: 403, pos: [300.2, 1.35, 5.1], look: [300, 1.75, -0.5], fov: 54, roll: -2 } ],
  cost: [ { f: 404, pos: [400.3, 2.0, 5.7], look: [400, 2.0, 0], fov: 54, roll: -4 }, { f: 436, pos: [400.0, 1.9, 7.2], look: [400, 1.95, 0], fov: 52, roll: 0 }, { f: 480, pos: [399.8, 1.7, 6.5], look: [400, 1.8, 0], fov: 52, roll: 2 } ],
  hang: [ { f: 481, pos: [501.1, 2.0, 6.5], look: [500.1, 2.0, 0], fov: 55, roll: -4 }, { f: 525, pos: [500.2, 1.8, 5.6], look: [500, 2.05, 0], fov: 54, roll: 0 }, { f: 562, pos: [499.85, 2.0, 5.4], look: [500, 2.2, 0], fov: 53, roll: 2 } ],
  guess: [ { f: 563, pos: [499.4, 1.5, 7.5], look: [500, 1.75, 2], fov: 54, roll: 3 }, { f: 606, pos: [500.3, 1.6, 6.9], look: [500, 1.8, 2], fov: 54, roll: -2 } ],
  zoom: [ { f: 607, pos: [99.9, 1.5, 2.6], look: [99.3, 1.3, -2.4], fov: 54, roll: -3 }, { f: 626, pos: [99.42, 1.28, 0.1], look: [99.32, 1.22, -2.4], fov: 50, roll: 2 }, { f: 642, pos: [99.358, 1.21, -2.295], look: [99.358, 1.21, -2.42], fov: 36, roll: 0 }, { f: 645, pos: [99.358, 1.21, -2.3], look: [99.358, 1.21, -2.42], fov: 34, roll: 0 } ],
  holes: [ { f: 646, pos: [199.6, 1.7, 5.6], look: [200, 3.1, 0], fov: 50, roll: -4 }, { f: 689, pos: [200.1, 2.6, 4.6], look: [200, 3.15, 0], fov: 48, roll: 2 } ],
  clips: [ { f: 690, pos: [200.3, 2.2, 7.1], look: [199.9, 2.7, 0], fov: 54, roll: 4 }, { f: 752, pos: [199.7, 2.7, 6.3], look: [199.9, 2.8, 0], fov: 53, roll: -2 } ],
  grip: [ { f: 753, pos: [199.6, 2.9, 6.4], look: [199.95, 2.9, 0], fov: 52, roll: -3 }, { f: 776, pos: [199.85, 3.05, 5.2], look: [199.95, 3.0, 0], fov: 50, roll: 0 }, { f: 797, pos: [200.1, 3.05, 4.9], look: [199.95, 2.95, 0], fov: 50, roll: 3 } ],
  tug: [ { f: 798, pos: [100.6, 1.15, 4.3], look: [100.18, 1.15, -1], fov: 53, roll: -5 }, { f: 833, pos: [100.15, 1.3, 3.9], look: [100.18, 1.15, -1], fov: 53, roll: 3 } ],
  charger: [ { f: 834, pos: [100.5, 1.1, 2.2], look: [99.75, 1.2, -1.8], fov: 54, roll: 4 }, { f: 874, pos: [99.6, 1.3, 2.5], look: [99.72, 1.2, -1.8], fov: 54, roll: -3 } ],
  tv: [ { f: 875, pos: [100.4, 1.3, 4.1], look: [100.0, 1.1, -1.0], fov: 58, roll: -3 }, { f: 900, pos: [100.05, 1.25, 4.4], look: [100.0, 1.1, -1.0], fov: 58, roll: 0 }, { f: 937, pos: [99.9, 1.35, 4.1], look: [100.0, 1.1, -1.0], fov: 58, roll: 3 } ],
  spark: [ { f: 938, pos: [99.75, 1.35, 0.3], look: [99.27, 1.25, -2.4], fov: 52, roll: -6 }, { f: 973, pos: [99.45, 1.35, 0.5], look: [99.27, 1.3, -2.4], fov: 50, roll: 3 } ],
  fire: [ { f: 974, pos: [100.4, 1.15, 5.5], look: [100, 1.2, 0.5], fov: 54, roll: -4 }, { f: 1000, pos: [100.0, 1.35, 5.9], look: [100, 1.2, 0.5], fov: 54, roll: 0 }, { f: 1023, pos: [99.98, 1.4, 5.7], look: [100, 1.25, 0.5], fov: 53, roll: 1 } ] };
const FOCUS = { hook: [0, 1.5, 1.2], plugin: [99.3, 1.2, -2], prongs: [0, 1.7, 0.4], drill: [0, 1.9, 0.3], demand: [0, 1.4, 1.5], hole: [100, 1.5, 1.4], wow: [100, 1.2, 1.9], current: [300, 1, 1], smooth: [300, 1.2, 1], cost: [400, 1.8, 0.6], hang: [500, 2, 0.2], guess: [500, 1.4, 2], zoom: [99.3, 1.2, -2.4], holes: [200, 3, 0], clips: [200, 2.8, 0], grip: [200, 3, 0], tug: [100, 1, -0.8], charger: [99.5, 1.2, -1.6], tv: [100.2, 1, -1], spark: [99.3, 1.2, -2.2], fire: [100, 1, 0.8] };
const KICKS = [{ f: 2, a: 0.03 }, { f: 71, a: 0.05 }, { f: 147, a: 0.03 }, { f: 164, a: 0.03 }, { f: 209, a: 0.05 }, { f: 257, a: 0.02 }, { f: 541, a: 0.02 }, { f: 712, a: 0.02 }, { f: 771, a: 0.06 }, { f: 805, a: 0.02 }, { f: 838, a: 0.03 }, { f: 906, a: 0.03 }, { f: 956, a: 0.06 }, { f: 1000, a: 0.03 }];
const keyed = (K, f) => {
  if (f <= K[0].f) return { ...K[0] };
  if (f >= K[K.length - 1].f) return { ...K[K.length - 1] };
  for (let i = 0; i < K.length - 1; i++) if (f >= K[i].f && f <= K[i + 1].f) {
    const t = smooth((f - K[i].f) / (K[i + 1].f - K[i].f)), a = K[i], b = K[i + 1];
    return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll || 0, b.roll || 0, t) };
  }
};


export const camAt = (f) => { const S = shotAt(f), c = keyed(CAMS[S.id], f);
  c.pos = [c.pos[0] + (S.id === 'zoom' ? 0 : 0.012 * Math.sin(f * 0.13)), c.pos[1] + (S.id === 'zoom' ? 0 : 0.010 * Math.sin(f * 0.17 + 1)), c.pos[2]]; c.roll = c.roll || 0;
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 8 && f <= S.b && k.f >= S.a) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 8); c.look = [c.look[0], c.look[1] + s * 2, c.look[2]]; c.roll += s * 22; } }
  c.flash = Math.max(0, ...SHOTS.slice(1).map((s) => (f >= s.a && f < s.a + 2 ? 0.07 * (1 - (f - s.a) / 2) : 0)));
  const F = FOCUS[S.id]; c.F = F; c.shadowAt = [F[0], 0, F[2]]; return c; };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f); return { focus: dist(C.pos, C.F), cinf: ['plate', 'coin'].includes(S.set) || S.id === 'zoom' ? 0 : S.set === 'in' ? 6 : 9, near: 0.12 }; };
const CAST = {
  eng: { outfit: 'lab', shirt: '#ffb92e', hairStyle: 'spiky', hair: '#e8ecf4', glasses: 'goggles', goatee: '#c9ced8' },
  asis: { outfit: 'vest', top: '#3f5bd0', hat: 'hardhat', hatCol: '#ffcf2e' }, yord: { outfit: 'overalls', top: '#ffd9ec', pants: '#8a4fe0', hairStyle: 'ponytail', hair: '#c0482a' },
  buvi: { outfit: 'tee', top: '#3fc2b4', pants: '#2a7f78', hairStyle: 'scarf', hair: '#e2362c', glasses: 'round' }, bobo: { outfit: 'trench', top: '#7a5ac0', shirt: '#fff4dc', hat: 'doppi', moustache: '#e8ecf4', goatee: '#e8ecf4' },
  ona: { outfit: 'hoodie', top: '#ffb92e', hairStyle: 'ponytail', hair: '#3a2230' }, bola: { kid: true, outfit: 'hoodie', top: '#3f8bf0', hat: 'beanie', hatCol: '#ff6a2b' }, qiz: { kid: true, outfit: 'school', top: '#ff8fc0', pants: '#8a4fe0', hairStyle: 'pigtails', hair: '#7a3d20' },
  yigit: { outfit: 'tee', top: '#e2362c', pants: '#2b3566', hairStyle: 'spiky', hair: '#2a1f24' }, hisob: { outfit: 'suit', top: '#3a7a5a', tie: '#ffcf2e', shirt: '#fff', hat: 'fedora', hatCol: '#5a3a2a', band: '#ffcf2e', moustache: '#3a2418' },
  polvon: { outfit: 'tee', top: '#ff7a1f', pants: '#3b3f52', hairStyle: 'bald', hair: '#f8f6f2', moustache: '#2a1f24' }, ish1: { outfit: 'vest', top: '#4a8fd0', hat: 'hardhat', hatCol: '#ffffff' }, ish2: { outfit: 'overalls', top: '#ffe9b8', pants: '#2f8f6a', hat: 'hardhat', hatCol: '#ff6a2b' } };
const blinkAt = (f, seed) => ((f + seed * 13) % (38 + (seed * 17) % 31) < 4 ? 1 : 0);
const CS = 1.25;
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
  const S = shotAt(f), out = [], X = { lab: 0, home: 100, in: 200, plate: 300, coin: 400, fab: 500 }[S.set];
  const A = (who, opts, pos, extra = {}) => { const o = { blink: blinkAt(f, who.length * 7 + who.charCodeAt(0)), ...opts }, cy = extra.cy ?? 975;
    out.push({ key: who + JSON.stringify(o) + cy + (extra.pk || ''), draw: (p) => { const g = p.g; g.save(); g.translate(300, cy); g.scale(extra.cs || CS, extra.cs || CS); T.rick(g, CAST[who], o); if (extra.post) extra.post(g); g.restore(); }, ground: 0, ...extra, x: X + pos[0], y: pos[1], z: pos[2] }); };
  // mascots: bolts of current and the little flame
  const M = (kind, expr, pos, s, o = {}, extra = {}) => { const k = Math.floor(f / 1); out.push({ key: kind + expr + k + JSON.stringify(o), draw: (p) => { const g = p.g; g.save(); g.translate(300, 970); g.scale(1.3, 1.3); T[kind](g, expr, k, o); g.restore(); }, ground: 0, ...extra, x: X + pos[0], y: pos[1], z: pos[2], s }); };
  const bob = (k = 0) => Math.abs(Math.sin(f * 0.4 + k)), osc = (w, k = 0) => r1(0.5 + 0.5 * Math.sin(f * w + k));
  switch (S.id) {
    case 'hook': A('eng', { expr: f < 16 ? 'laugh' : 'proud', L: { a: 'wave', b: 'up', t: osc(0.5) }, R: { a: 'wave', b: 'up', t: osc(0.5, 2) }, headTilt: tilt(f, 7, 0.4) }, [0.0, 0.46, 0.2], { g0: 0 }); break;
    case 'plugin': A('yigit', { expr: f < 68 ? 'think' : 'beam', ...(f < 68 ? { L: 'chin', R: 'hip' } : flap(f)), headTilt: tilt(f, 6, 0.25), look: f < 70 ? -0.8 : 0 }, [0.02, f < 70 ? 0 : 0.08 * bob(), -1.75]); break;
    case 'prongs': A('eng', { expr: f < 108 ? 'think' : 'grin', L: 'hip', R: 'point', look: 0.7, headTilt: tilt(f, 5, 0.18) }, [-0.62, 0.62, -0.9]); break;
    case 'drill': A('eng', { expr: f < 146 ? 'sly' : 'laugh', L: 'hold', R: 'hold', headTilt: tilt(f, 6, 0.5) }, [-0.15, 0.55, -1.1]); break;
    case 'demand': { const t = f >= 209; A('eng', { expr: t ? 'angry' : 'stern', L: t ? 'hip' : { a: 'point', b: 'wave', t: osc(0.6) }, R: 'wave', propR: 'plug', talk: talk(f, 193, 215), headTilt: tilt(f, 6, 0.4) }, [0, t && f < 213 ? 0.06 : 0, 1.75]);
      A('asis', { expr: 'shock', ...(t ? { L: 'up', R: 'up' } : { L: 'hang', R: 'chin' }), headTilt: tilt(f, 5, 0.3) }, [-0.8, t ? 0.07 * bob() : 0, 0.95]); A('yord', { expr: t ? 'panic' : 'nervous', ...(t ? { L: 'up', R: 'up' } : { L: 'chin', R: 'hang' }), headTilt: tilt(f, 5, 0.3, 2) }, [0.8, t ? 0.07 * bob(1) : 0, 0.95]); break; }
    case 'hole': { const k = f < 237; A(k ? 'bobo' : 'buvi', { expr: k ? 'think' : 'shock', L: 'hang', R: 'hang', look: tilt(f, 1, 0.3), headTilt: tilt(f, 9, 0.2) }, [lerp(k ? -0.5 : 0.5, 0, smooth(ramp(f, k ? 220 : 237, k ? 227 : 243))), -0.02, 1.1], { s: 1.0 }); break; }
    case 'wow': { A('bobo', { expr: 'shock', L: 'hip', R: f < 270 ? 'chin' : 'up', headTilt: tilt(f, 6, 0.3) }, [-0.33, 0.06, 0.9]); A('buvi', { expr: f < 268 ? 'nervous' : 'shock', L: f < 268 ? 'chin' : 'up', R: 'up', headTilt: tilt(f, 6, 0.28, 2) }, [0.36, 0.06, 0.9]); A('bola', { expr: 'shock', L: 'up', R: 'up', headTilt: tilt(f, 7, 0.4) }, [-0.72, 0.08 * bob(), 2.2]); A('qiz', { expr: 'hungry', L: 'mouth', R: 'wave', headTilt: tilt(f, 7, 0.4, 1) }, [0.74, 0.08 * bob(2), 2.2]); break; }
    case 'current': for (let i = 0; i < 7; i++) { const t = ((f - 287) / 46 + i / 7) % 1, z = lerp(-6.2, 4.2, t), x = [-0.85, 0.1, 0.9][i % 3] + 0.12 * Math.sin(f * 0.15 + i); M('spark', ['laugh', 'beam', 'hungry'][i % 3], [x, 0.12 * bob(i), z], 0.62, { run: 1, up: i % 2 ? 1 : 0, col: ['#ffe22e', '#8ff0ff', '#ffb92e'][i % 3] }, { roll: 0.08 * Math.sin(f * 0.5 + i) }); } break;
    case 'smooth': { const t = smooth(ramp(f, 343, 376)), on = f >= 385; A('eng', { expr: f < 372 ? 'beam' : on ? 'proud' : 'grin', ...(f < 372 ? { L: 'wave', R: 'wave' } : { L: 'hip', R: 'thumb' }), headTilt: tilt(f, 5, 0.3) }, [lerp(-0.9, 0.0, t) + (on ? -0.55 * smooth(ramp(f, 380, 392)) : 0), 0, lerp(-5, 1.3, t)], { roll: f < 372 ? 0.16 * Math.sin(f * 0.25) : 0 });
      M('spark', on ? 'laugh' : 'smile', [lerp(1.2, 0.6, t), on ? 0.16 * bob() : 0, lerp(-6, 1.6, t)], 0.62, { up: on ? 1 : 0, run: on ? 0 : 1 }); break; }
    case 'cost': { A('hisob', { expr: f < 424 ? 'shock' : f < 452 ? 'panic' : 'pain', ...(f < 424 ? { L: 'chin', R: 'holdUp', propR: 'calc' } : f < 452 ? flap(f) : { L: 'hang', R: 'mouth' }), look: f < 424 ? 0.6 : 0, headTilt: tilt(f, 8, 0.45) }, [0, 0, 2.3]); break; }
    case 'hang': { A('ish1', { expr: 'smile', L: 'hip', R: f < 540 ? 'up' : 'thumb', look: 0.3, headTilt: tilt(f, 5, 0.25) }, [-0.85, 0, 1.2]); A('ish2', { expr: f < 541 ? 'think' : 'beam', L: 'up', R: 'hip', headTilt: tilt(f, 5, 0.25, 2) }, [0.9, 0, 1.2]); break; }
    case 'guess': { A('bobo', { expr: f < 580 ? 'think' : 'smugsmile', L: 'hip', R: 'chin', headTilt: tilt(f, 5, 0.2) }, [-0.72, 0, 2.2]); A('ona', { expr: 'think', L: 'chin', R: 'hip', headTilt: tilt(f, 5, 0.2, 2) }, [0.72, 0, 2.2]); A('bola', { expr: f < 580 ? 'think' : 'beam', L: 'hang', R: 'chin', headTilt: tilt(f, 6, 0.22, 1) }, [0.0, 0, 2.9]); break; }
    case 'tug': { const h = TUG(f), p = 0.1 * Math.sin(f * 0.55), lean = -13 - 5 * Math.sin(f * 0.55); A('polvon', { expr: 'pain', L: 'hold', R: 'hold', headTilt: tilt(f, 6, 0.55), mo: { root: [0, 0], lean: -lean, legs: null } }, [0.12 + p, 0, -0.85]); A('yigit', { expr: f < 816 ? 'pain' : 'panic', L: 'hold', R: 'hold', headTilt: tilt(f, 6, 0.55, 1), mo: { root: [0, 0], lean: -lean, legs: null } }, [0.82 + p, 0, -0.62]); break; }
    case 'charger': A('ona', { expr: f < 846 ? 'hungry' : 'beam', L: 'holdUp', R: f < 850 ? 'hang' : 'thumb', look: -0.7, headTilt: tilt(f, 5, 0.3) }, [0.5, 0, -1.15]); break;
    case 'tv': { const k = kidX(f), r = f < 906; A('bobo', { expr: f < 906 ? 'laugh' : 'shock', L: 'hip', R: f < 906 ? 'hold' : 'up', headTilt: tilt(f, 6, 0.3) }, [-1.0, 0, -0.5]);
      A('bola', { expr: r ? 'laugh' : f < 926 ? 'shock' : 'beam', ...(r ? run(f, 0) : flap(f)), headTilt: tilt(f, 7, 0.5) }, [0.2, r ? 0.05 * bob() : 0, k[2] + 0.1], { roll: f > 905 && f < 926 ? 0.16 * Math.sin((f - 905) * 0.4) : 0 }); break; }
    case 'spark': { if (f < 958) { M('spark', 'laugh', [-1.3, 0.75 + 0.1 * bob(), -2.05], 0.34, { up: 1 }, { blob: false }); M('spark', 'sly', [-0.22, 0.95 + 0.1 * bob(2), -2.0], 0.3, { up: 1, col: '#8ff0ff' }, { blob: false }); } break; }
    case 'fire': { const s = f < 984 ? lerp(0.95, 1.05, osc(0.4)) : lerp(1.0, 0.0, smooth(ramp(f, 984, 1001))); if (s > 0.06) M('flame', f < 986 ? 'angry' : 'panic', [0, 0.05, 2.0], r1(s * 100) / 100, {}, { shadow: false }); const j = f >= 1000, h = (k) => (j ? 0.16 * bob(k) : 0);
      A('eng', { expr: j ? 'proud' : 'sly', L: j ? 'up' : 'hip', R: j ? 'thumb' : 'hip', headTilt: tilt(f, 5, 0.3) }, [0, 0.1, 0.6]); A('buvi', { expr: j ? 'laugh' : 'nervous', ...(j ? flap(f) : { L: 'chin', R: 'hang' }), headTilt: tilt(f, 5, 0.3) }, [-1.02, 0.1 + h(0), 0.2]); A('ona', { expr: j ? 'laugh' : 'nervous', ...(j ? flap(f, 1) : { L: 'hang', R: 'chin' }), headTilt: tilt(f, 5, 0.3, 1) }, [1.04, 0.1 + h(1), 0.2]); if (j) { A('bola', { expr: 'laugh', ...flap(f), headTilt: tilt(f, 6, 0.4) }, [-0.52, h(2) * 0.6, 0.95]); A('qiz', { expr: 'laugh', ...flap(f, 1), headTilt: tilt(f, 6, 0.4, 2) }, [0.54, h(3) * 0.6, 0.95]); } break; }
  }
  return out; };
const q2 = (x) => Math.round(x * 100) / 100;
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
export const fxAt = (f, T) => { const S = shotAt(f), out = [];
  const puff = (a, x, y, z, s = 1, n = 16) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('puff' + t, (p) => { p.g.translate(150, 560); p.g.scale(1.4, 1.4); T.fxPuff(p, t); }, [x, y, z], s)); };
  const burst = (a, x, y, z, s, n = 10, c = '#ffe45c') => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('b' + c + t, (p) => { p.g.translate(50, 450); T.fxBurst(p, t, c, 12, 60, 240); }, [x, y - 0.62 * s, z], s)); };
  const bubble = (a, b, x, y, z, s, prop, k = 2.6) => { if (f < a || f > b) return; const t = q2(back(ramp(f, a, a + 9))), w = q2(0.05 * Math.sin(f * 0.2)); out.push(FX('bub' + prop + t + w, (p) => { const g = p.g; g.translate(300, 500); g.scale(t, t); g.lineWidth = 9; g.strokeStyle = '#2b1f1c'; g.fillStyle = '#ffffff'; const c = [[-130, 10, 95], [-60, -90, 105], [70, -95, 110], [140, 0, 95], [60, 85, 105], [-60, 90, 100]]; for (const pass of [0, 1]) for (const [cx, cy, r] of c) { g.beginPath(); g.arc(cx, cy, pass ? r - 5 : r, 0, 7); g.fill(); if (!pass) g.stroke(); } g.beginPath(); g.ellipse(0, 0, 150, 110, 0, 0, 7); g.fill(); for (const [cx, cy, r] of [[-20, 235, 27], [-5, 295, 17]]) { g.beginPath(); g.arc(cx, cy, r, 0, 7); g.fill(); g.stroke(); } g.rotate(w); T.drawProp(g, prop, 0, 25, k); }, [x, y, z], s)); };
  const t2 = Math.floor(f / 2), zap = (i, x, y, z, len, ang, col) => { const sd = t2 * 5 + i * 17, s = len / 1.2; out.push(FX('zap' + sd + ang + col, (p) => T.lightning(p.g, sd, ang, col), [x, y - 1.07 * s, z], s)); };
  if (S.id === 'hook') { zap(1, -0.1, 1.27, 1.95, 0.62, -0.08, '#ffe500'); if (t2 % 3) zap(2, -0.12, 1.08, 1.9, 0.5, 0.15, '#35d6ff'); if (t2 % 4 < 3) zap(3, t2 % 2 ? -0.6 : 0.56, 1.52, 1.7, 0.62, t2 % 2 ? 0.9 : -0.95, '#35d6ff'); if (t2 % 5 < 2) zap(4, 0.42, 1.18, 1.85, 0.45, 0.5, '#ffe500'); }
  if (S.set === 'plate') [-1.25, 1.25].forEach((x, i) => { if ((t2 + i * 2) % 5 < 3) zap(i, 300 + x, 0.35, 1.2 - ((f * 0.2 + i * 3) % 5), 0.9, i ? -1.1 : 1.1, '#35d6ff'); });
  if (S.id === 'spark' && f < 956) { zap(1, 98.98, 1.5, -1.95, 0.5, 0.7, '#ffe500'); if (t2 % 3) zap(2, 99.5, 1.58, -1.95, 0.5, -0.8, '#35d6ff'); if (t2 % 2) zap(3, 99.26, 1.68, -1.95, 0.45, 1.5, '#ffe500'); }
  if (S.id === 'plugin') { burst(70, 99.25, 1.25, -1.75, 0.9); puff(71, 99.25, 0.6, -1.7, 0.7); }
  if (S.id === 'drill') { burst(147, 0.35, 1.9, 1.0, 0.5, 8); burst(164, -0.2, 1.9, 0.9, 0.5, 8); }
  if (S.id === 'demand') burst(209, 0.55, 2.1, 1.9, 0.6, 9);
  if (S.id === 'hang') burst(541, 500.0, 2.75, 0.6, 0.7, 10);
  if (S.id === 'guess') bubble(568, 606, 500.0, 1.12, 2.0, 1.25, 'plughook', 1.3);
  if (S.id === 'grip') { burst(771, 199.65, 3.0, 1.2, 1.3, 9); burst(773, 200.6, 3.0, 0.6, 1.1, 9, '#8ff0ff'); }
  if (S.id === 'tug') for (let i = 0; i < 4; i++) puff(800 + i * 8, 100.1 + (i % 2) * 0.7, 0, -0.4, 0.5);
  if (S.id === 'tv') burst(906, 100.2, 0.5, -0.3, 0.5, 9);
  if (S.id === 'spark') { burst(956, 99.25, 1.25, -1.7, 1.1, 10); puff(957, 98.95, 0.75, -1.9, 0.8); puff(957, 99.7, 0.85, -1.9, 0.8); }
  if (S.id === 'fire') { puff(998, 100, 0.1, 2.0, 1.0, 18); }
  return out; };
