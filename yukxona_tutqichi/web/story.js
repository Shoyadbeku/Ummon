// "Yukxona tutqichi": why every car trunk hides a glowing handle. 40.6 s, 1218 frames. Comments give the first word of each shot.
export const FPS = 30, TOTAL = 1218;
export const SHOTS = [
  { id: 'open', a: 0, b: 55, set: 'fac' }, { id: 'dark', a: 56, b: 117, set: 'in' }, { id: 'glow', a: 118, b: 193, set: 'in' }, { id: 'demand', a: 194, b: 239, set: 'fac' },
  { id: 'bosses', a: 240, b: 271, set: 'fac' }, { id: 'drivers', a: 272, b: 309, set: 'lot' }, { id: 'amaze', a: 310, b: 338, set: 'in' }, { id: 'axir', a: 339, b: 374, set: 'fac' },
  { id: 'cargo', a: 375, b: 438, set: 'fac' }, { id: 'gag', a: 439, b: 484, set: 'in' }, { id: 'laugh', a: 485, b: 532, set: 'fac' }, { id: 'but', a: 533, b: 587, set: 'burst' },
  { id: 'kidnap', a: 588, b: 639, set: 'night' }, { id: 'kids', a: 640, b: 678, set: 'yard' }, { id: 'trap', a: 679, b: 711, set: 'in' }, { id: 'before', a: 712, b: 778, set: 'old' },
  { id: 'stuck', a: 779, b: 865, set: 'in' }, { id: 'heat', a: 866, b: 897, set: 'heat' }, { id: 'swelter', a: 898, b: 921, set: 'in' }, { id: 'rip', a: 922, b: 947, set: 'heat' }, { id: 'reach', a: 948, b: 1012, set: 'in' },
  { id: 'yank', a: 1013, b: 1062, set: 'in' }, { id: 'free', a: 1063, b: 1104, set: 'yard' }, { id: 'all', a: 1105, b: 1163, set: 'lot' }, { id: 'end', a: 1164, b: 1217, set: 'lot' } ];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const easeOut = (t) => 1 - Math.pow(1 - clamp(t), 3);
const back = (t, s = 1.7) => { t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1; };
const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
const ramp = (f, a, b) => clamp((f - a) / (b - a));
const rng = (s) => () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };
const lin = (f, K) => { if (f <= K[0][0]) return K[0][1]; for (let i = 1; i < K.length; i++) if (f <= K[i][0]) return lerp(K[i - 1][1], K[i][1], smooth((f - K[i - 1][0]) / (K[i][0] - K[i - 1][0]))); return K[K.length - 1][1]; };

// ---------- trunk lid (0 shut, 1 open), handle (0 absent, 1 fitted) and its glow, per shot ----------
export const lidAt = (f) => { switch (shotAt(f).id) {
  case 'open': case 'demand': case 'bosses': case 'laugh': case 'axir': case 'cargo': return 1;
  case 'dark': return lin(f, [[97, 1], [109, 0]]); case 'amaze': return 1; case 'gag': return lin(f, [[466, 0], [476, 1]]);
  case 'kidnap': return lin(f, [[622, 1], [632, 0]]); case 'kids': return lin(f, [[660, 1], [668, 0]]); case 'yank': return lin(f, [[1050, 0], [1062, 0.5]]); case 'free': return back(ramp(f, 1062, 1072));
  default: return 0; } };
export const handleAt = (f) => { const id = shotAt(f).id; return id === 'open' || id === 'dark' ? 0 : id === 'demand' ? back(ramp(f, 206, 214)) : id === 'glow' ? back(ramp(f, 140, 150)) : id === 'stuck' || id === 'swelter' ? 0 : 1; };
export const glowAt = (f) => { const id = shotAt(f).id; return id === 'glow' ? lin(f, [[142, 0], [150, 1]]) * (0.92 + 0.08 * Math.sin(f * 0.3)) : id === 'amaze' ? 0.75 : 0.92 + 0.08 * Math.sin(f * 0.3); };
const pullAt = (f) => shotAt(f).id === 'yank' ? lin(f, [[1026, 0], [1035, 0.55], [1044, 0.55], [1052, 0.1]]) : shotAt(f).id === 'gag' ? lin(f, [[456, 0], [463, 0.45], [474, 0.45], [480, 0.05]]) : 0;
export const worldAt = (f) => ({ pull: pullAt(f), fac: ['dark', 'amaze', 'gag'].includes(shotAt(f).id) });

const BASE = { az: 62, el: 52, sky: '#e6eaff', ground: '#a88a9a', hemi: 1.8, sun: '#fff0d2', sunI: 1.75, fog: '#eaf4ff', fogNear: 40, fogFar: 160,
  skyTop: '#3f8fe8', skyHor: '#cfeaff', sat: 1.22, vig: 0.42, shadowExt: 9, bloom: 0.5, ao: 0.5, rim: 0.12 };
const mixc = (a, b, t) => { const p = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16)), A = p(a), Bq = p(b); return '#' + A.map((v, i) => Math.round(lerp(v, Bq[i], t)).toString(16).padStart(2, '0')).join(''); };
export const lightFor = (S, f) => { const L = { ...BASE };
  if (S.set === 'in') { const o = lidAt(f), h = handleAt(f) * glowAt(f); Object.assign(L, { az: -90, el: 34, sunI: 1.5 * o, hemi: lerp(S.id === 'stuck' ? 0.9 : S.id === 'swelter' ? 1.3 : S.id === 'glow' || S.id === 'dark' ? 0.75 : 0.42, 1.7, o), sky: mixc(S.id === 'stuck' ? '#8f9cf0' : S.id === 'swelter' ? '#ff6a3a' : '#8a86e0', '#eef0ff', o), ground: '#6a5a90', vig: lerp(0.75, 0.42, o), shadowExt: 6, bloom: 0.8 }); }
  if (S.set === 'night') Object.assign(L, { sky: '#a9a4ff', ground: '#4a3a80', hemi: 1.25, sun: '#ffe2a0', sunI: 1.05, az: 130, skyTop: '#1a1450', skyHor: '#5a3fa0', fog: '#3a2f7a', fogNear: 30, fogFar: 90, vig: 0.62 });
  if (S.set === 'heat') Object.assign(L, S.id === 'rip' ? { sky: '#c0a8ff', ground: '#6a4a80', hemi: 1.2, sun: '#ffb0a0', sunI: 0.8, skyTop: '#4a3a9a', skyHor: '#ffa08a', fog: '#c08ab0', fogNear: 24, fogFar: 110, vig: 0.62 } : { sky: '#fff0d0', ground: '#d08a5a', sun: '#ffe0a0', sunI: 2.0, skyTop: '#ff8a2f', skyHor: '#ffe08a', fog: '#ffc87a', fogNear: 26, fogFar: 120, gain: '#fff0dc', el: 40 });
  if (S.set === 'old') Object.assign(L, { sky: '#ffeccc', ground: '#a07a50', skyTop: '#e8b070', skyHor: '#ffe9bc', fog: '#f4d8a4', gain: '#fff0d4', sat: 1.0, vig: 0.62 });
  if (S.set === 'burst') Object.assign(L, { sky: '#c8c0ff', hemi: 1.6, vig: 0.5, bloom: 0.8 });
  if (S.set === 'yard' || S.set === 'lot') Object.assign(L, { shadowExt: S.id === 'all' ? 16 : 10, fogNear: 60, fogFar: 260 });
  return L; };

const CAMS = {
  open: [ { f: 0, pos: [0.9, 1.0, 4.9], look: [0, 1.85, 0.6], fov: 52, roll: -9 }, { f: 16, pos: [0.4, 1.2, 5.6], look: [0, 1.75, 0.6], fov: 52, roll: -2 }, { f: 55, pos: [-0.5, 1.55, 6.4], look: [0, 1.65, 0.4], fov: 52, roll: 2 } ],
  dark: [ { f: 56, pos: [100.3, 1.25, 2.9], look: [100, 1.35, -2], fov: 56, roll: 4 }, { f: 117, pos: [100, 1.2, 1.9], look: [100, 1.3, -2], fov: 58, roll: -2 } ],
  glow: [ { f: 118, pos: [99.8, 1.15, 2.7], look: [100.02, 1.05, -1.2], fov: 50, roll: -2 }, { f: 158, pos: [100, 1.15, 2.35], look: [100.1, 1.08, -1.2], fov: 48, roll: 1 }, { f: 193, pos: [100.2, 1.2, 1.95], look: [100.16, 1.1, -1.3], fov: 45, roll: 3 } ],
  demand: [ { f: 194, pos: [0.7, 1.5, 7.7], look: [0, 1.55, 0.8], fov: 48, roll: 3 }, { f: 239, pos: [0.2, 1.65, 7.0], look: [0, 1.65, 0.8], fov: 48, roll: -2 } ],
  bosses: [ { f: 240, pos: [-0.6, 1.25, 8.5], look: [0, 1.3, 3], fov: 48, roll: -4 }, { f: 271, pos: [0.2, 1.4, 8.0], look: [0, 1.35, 3], fov: 48, roll: 1 } ],
  drivers: [ { f: 272, pos: [500.8, 1.2, 8.0], look: [500, 1.3, 2], fov: 48, roll: 4 }, { f: 309, pos: [499.8, 1.4, 7.5], look: [500, 1.35, 2], fov: 48, roll: -1 } ],
  amaze: [ { f: 310, pos: [100.2, 1.1, 2.7], look: [100, 1.35, -2], fov: 56, roll: -4 }, { f: 338, pos: [100, 1.3, 1.7], look: [100, 1.45, -2], fov: 54, roll: 2 } ],
  axir: [ { f: 339, pos: [-0.3, 1.45, 5.9], look: [0.1, 1.45, 2.6], fov: 48, roll: -3 }, { f: 374, pos: [0.3, 1.5, 5.4], look: [0.1, 1.5, 2.6], fov: 48, roll: 2 } ],
  cargo: [ { f: 375, pos: [0.8, 2.4, 7.2], look: [0.02, 1.35, 0.7], fov: 46, roll: 3 }, { f: 438, pos: [-0.4, 2.35, 6.5], look: [0.02, 1.35, 0.7], fov: 45, roll: -2 } ],
  gag: [ { f: 439, pos: [99.8, 1.1, 3.5], look: [100.02, 1.08, -1.2], fov: 52, roll: -3 }, { f: 484, pos: [100.2, 1.2, 3.1], look: [100.02, 1.12, -1.2], fov: 52, roll: 2 } ],
  laugh: [ { f: 485, pos: [0.4, 1.3, 8.1], look: [0, 1.3, 2.8], fov: 48, roll: 3 }, { f: 532, pos: [-0.2, 1.45, 7.5], look: [0, 1.35, 2.8], fov: 48, roll: -3 } ],
  but: [ { f: 533, pos: [600.7, 1.3, 6.2], look: [600, 1.7, 0], fov: 50, roll: -5 }, { f: 587, pos: [599.8, 1.6, 5.8], look: [600, 1.75, 0], fov: 49, roll: 3 } ],
  kidnap: [ { f: 588, pos: [300.8, 1.5, 7.4], look: [299.95, 1.45, 0.6], fov: 50, roll: 4 }, { f: 639, pos: [299.8, 1.45, 6.8], look: [299.95, 1.4, 0.6], fov: 50, roll: -2 } ],
  kids: [ { f: 640, pos: [199.5, 1.4, 7.4], look: [200.1, 1.3, 0.5], fov: 50, roll: -3 }, { f: 678, pos: [200.3, 1.5, 6.9], look: [200.1, 1.25, 0.5], fov: 50, roll: 2 } ],
  trap: [ { f: 679, pos: [100.3, 1.15, 2.5], look: [100.05, 0.95, -1.2], fov: 48, roll: 3 }, { f: 711, pos: [100, 1.1, 2.0], look: [100.12, 0.98, -1.2], fov: 48, roll: -1 } ],
  before: [ { f: 712, pos: [699.7, 1.7, 10.2], look: [700.1, 1.5, 0], fov: 46, roll: -3 }, { f: 778, pos: [700.5, 1.45, 8.0], look: [700.75, 1.3, 0], fov: 46, roll: 2 } ],
  stuck: [ { f: 779, pos: [99.6, 1.2, 3.0], look: [100, 1.05, -1.2], fov: 50, roll: -3 }, { f: 838, pos: [100.2, 1.15, 2.5], look: [100, 1.05, -1.2], fov: 50, roll: 2 }, { f: 865, pos: [100, 1.2, 1.75], look: [100, 1.15, -1.0], fov: 48, roll: 0 } ],
  heat: [ { f: 866, pos: [400.8, 1.1, 7.6], look: [400, 1.8, 0], fov: 54, roll: 4 }, { f: 897, pos: [399.9, 1.3, 8.0], look: [400, 2.1, 0], fov: 54, roll: -2 } ],
  rip: [ { f: 922, pos: [400.3, 1.2, 7.6], look: [400, 1.2, 1], fov: 47, roll: 0 }, { f: 947, pos: [400.1, 1.35, 8.1], look: [400, 1.3, 1], fov: 47, roll: 0 } ],
  swelter: [ { f: 898, pos: [99.7, 1.2, 2.7], look: [100, 1.1, -1.2], fov: 50, roll: -4 }, { f: 921, pos: [100.1, 1.2, 2.2], look: [100, 1.12, -1.2], fov: 50, roll: 4 } ],
  reach: [ { f: 948, pos: [99.7, 1.1, 2.8], look: [100.05, 1.0, -1.2], fov: 48, roll: -3 }, { f: 1012, pos: [100.25, 1.15, 1.9], look: [100.2, 1.05, -1.2], fov: 48, roll: 2 } ],
  yank: [ { f: 1013, pos: [100.5, 1.15, 1.9], look: [100.3, 1.05, -1.3], fov: 48, roll: 4 }, { f: 1036, pos: [100.4, 1.05, 1.6], look: [100.28, 1.0, -1.3], fov: 48, roll: -3 }, { f: 1062, pos: [100.1, 1.1, 2.5], look: [100.1, 1.12, -1.3], fov: 50, roll: 1 } ],
  free: [ { f: 1063, pos: [200.5, 1.0, 6.2], look: [200, 1.65, 0.5], fov: 52, roll: -5 }, { f: 1104, pos: [199.8, 1.4, 7.8], look: [200, 1.55, 0.5], fov: 50, roll: 2 } ],
  all: [ { f: 1105, pos: [500.8, 1.6, 6.6], look: [500, 1.4, 0], fov: 54, roll: 3 }, { f: 1163, pos: [500, 5.6, 9.4], look: [500, 0.6, -5], fov: 56, roll: -1 } ],
  end: [ { f: 1164, pos: [500.6, 1.2, 8.2], look: [500, 1.5, 2], fov: 48, roll: 3 }, { f: 1194, pos: [500, 1.45, 7.5], look: [500, 1.5, 2], fov: 47, roll: -1 }, { f: 1217, pos: [499.9, 1.5, 6.9], look: [500, 1.55, 2], fov: 45, roll: 1 } ],
};
const FOCUS = { fac: [0, 1.3, 1.6], in: [100, 1.1, -0.9], yard: [200, 1.2, 1.2], night: [300, 1.2, 1.2], heat: [400, 1.2, 1.2], lot: [500, 1.2, 2.2], burst: [600, 1.7, 0.6], old: [700.8, 1.2, 1.8] };
const KICKS = [{ f: 0, a: 0.04 }, { f: 109, a: 0.04 }, { f: 212, a: 0.03 }, { f: 382, a: 0.02 }, { f: 412, a: 0.03 }, { f: 474, a: 0.02 }, { f: 538, a: 0.03 }, { f: 632, a: 0.05 }, { f: 668, a: 0.04 }, { f: 800, a: 0.03 }, { f: 812, a: 0.03 }, { f: 824, a: 0.03 }, { f: 836, a: 0.03 }, { f: 1034, a: 0.03 }, { f: 1066, a: 0.04 }, { f: 1194, a: 0.02 }];
const keyed = (K, f) => {
  if (f <= K[0].f) return { ...K[0] };
  if (f >= K[K.length - 1].f) return { ...K[K.length - 1] };
  for (let i = 0; i < K.length - 1; i++) if (f >= K[i].f && f <= K[i + 1].f) {
    const t = smooth((f - K[i].f) / (K[i + 1].f - K[i].f)), a = K[i], b = K[i + 1];
    return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll || 0, b.roll || 0, t) };
  }
};
export const camAt = (f) => { const S = shotAt(f), c = keyed(CAMS[S.id], f), F = FOCUS[S.set];
  c.pos = [c.pos[0] + 0.012 * Math.sin(f * 0.13), c.pos[1] + 0.010 * Math.sin(f * 0.17 + 1), c.pos[2]]; c.roll = c.roll || 0;
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 8 && k.f >= S.a) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 8); c.look = [c.look[0], c.look[1] + s * 2, c.look[2]]; c.roll += s * 22; } }
  c.flash = Math.max(0, ...SHOTS.slice(1).map((s) => (f >= s.a && f < s.a + 2 ? 0.025 * (1 - (f - s.a) / 2) : 0)), S.id === 'free' ? 0.03 * (1 - ramp(f, 1063, 1068)) : 0);
  c.F = F; c.shadowAt = S.id === 'all' ? [F[0], 0, -5] : [F[0], 0, F[2]]; return c; };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f); return { focus: dist(C.pos, C.F), cinf: ['burst', 'in'].includes(S.set) || S.id === 'all' ? 0 : 7, near: 0.1 }; };

const CAST = {
  eng: { outfit: 'coverall', top: '#ff7a1f', hairStyle: 'inventor', hair: '#efeaf8', moustache: '#d8d2e6' },
  b1: { outfit: 'suit', top: '#5a3fb8', tie: '#ffcf30', hairStyle: 'bald', hair: '#6a4a3a', moustache: '#4a2f22' },
  b2: { outfit: 'suit', top: '#e0305a', shirt: '#fff0f4', hairStyle: 'bob', hair: '#ffcf3f', glasses: 'round' },
  b3: { outfit: 'suit', top: '#1f8a7a', tie: '#ff5f4a', hairStyle: 'slick', hair: '#2a2440', goatee: '#2a2440' },
  d1: { outfit: 'jacket', top: '#9a5226', pants: '#33509a', hat: 'flatcap', hatCol: '#c98a3c', moustache: '#6a4a2a' },
  d2: { outfit: 'coverall', top: '#f4f1ff', hat: 'racer', hatCol: '#ff3f3a' },
  d3: { outfit: 'jacket', top: '#ff6fb0', shirt: '#fff6b8', pants: '#4a3fa8', hairStyle: 'pigtails', hair: '#b8451f' },
  thief: { outfit: 'stripes', hat: 'bandit' }, vic: { outfit: 'suit', top: '#3f8bf0', tie: '#ff8a1f', hairStyle: 'quiff', hair: '#8a4a24' },
  kid: { kid: true, outfit: 'tee', top: '#ffd23f', pants: '#2f6fe0', hairStyle: 'spiky', hair: '#ff6a2a' }, kid2: { kid: true, outfit: 'school', top: '#ff7ab8', pants: '#6a3fb8', hairStyle: 'pigtails', hair: '#3a2440' },
  mum: { outfit: 'dress', top: '#1fb8a8', hairStyle: 'bun', hair: '#5a2f1a' }, dad: { outfit: 'hawaii', top: '#ff8a3f', pants: '#2f58b0', hairStyle: 'hair', hair: '#3a2a22' },
  old: { outfit: 'trench', top: '#c08a4a', tie: '#7a2a2a', hairStyle: 'slick', hair: '#4a2f1c', moustache: '#3a2418' }, gent: { outfit: 'suit', top: '#4a4458', tie: '#c0392b', hat: 'tophat', beard: '#e0d6c8' }, widow: { outfit: 'dress', top: '#3a3558', hairStyle: 'bun', hair: '#2a1d1a' },
};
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
const KSEAT = 975 - 175 * 0.6 * CS - 18;
const grab = (tx, ty, x0) => { const hx = (tx - x0) / 1.35 * 600 / CS, hy = (1000 - (ty + 0.056) / 2.25 * 1000 - KSEAT) / CS, a = [54, -118], e = [(a[0] + hx) / 2 + 14, (a[1] + hy) / 2 + 34]; return { mo: [[r1(e[0] - a[0]), r1(e[1] - a[1])], [r1(hx - e[0]), r1(hy - e[1])]] }; }; // hand of the seated kid on the handle
const dusk = (f, a = '#8480cc', g = '#a8dc9a') => { const o = lidAt(f), h = handleAt(f) * glowAt(f); return mixc(mixc(a, g, Math.min(1, h)), '#ffffff', o); }; // card tint inside the trunk
export const actorsAt = (f, T) => {
  const S = shotAt(f), out = [], X = { fac: 0, in: 100, yard: 200, night: 300, heat: 400, lot: 500, burst: 600, old: 700 }[S.set];
  const A = (who, opts, pos, extra = {}) => { const o = { blink: blinkAt(f, who.length * 7 + who.charCodeAt(1)), ...opts }, cy = extra.cy ?? 975;
    out.push({ key: who + JSON.stringify(o) + cy + (extra.clipY ? pos[1] : '') + (globalThis.SPIN || 0) + (globalThis.BLOOK || 0), draw: (p) => { const g = p.g; g.save(); if (extra.clipY) { g.beginPath(); g.rect(0, 0, 600, 1000 * (1 - ((extra.clipY - pos[1]) / (extra.s || 1) + 0.056) / 2.25)); g.clip(); } g.translate(300, cy); g.scale(CS, CS); T.rick(g, CAST[who], o); g.restore(); }, x: X + pos[0], y: pos[1], z: pos[2], ground: extra.g0 ?? 0, ...extra }); };
  const bud = (kind, o, pos, extra = {}) => out.push({ key: kind + JSON.stringify(o), draw: (p) => { const g = p.g; g.save(); g.translate(300, 975); T.buddy(g, kind, o); g.restore(); }, x: X + pos[0], y: pos[1], z: pos[2], ground: 0, ...extra });
  const bob = (k = 0) => Math.abs(Math.sin(f * 0.4 + k)), osc = (w, k = 0) => r1(0.5 + 0.5 * Math.sin(f * w + k)); globalThis.SPIN = 0; globalThis.BLOOK = 0;
  switch (S.id) {
    case 'open': { const t = clamp((f + 7) / 26), y = 0.65 + 1.0 * 4 * t * (1 - t) * 0.8; // the inventor bursts out of the trunk
      A('eng', { expr: f < 30 ? 'laugh' : 'proud', L: { a: 'up', b: 'wave', t: osc(0.5) }, R: 'up', propR: 'tut', headTilt: tilt(f, 6, 0.3), squash: f > 19 && f < 25 ? -0.07 : 0, talk: 0 }, [0, y, 0.95], { g0: 0.66, roll: r1(8 * Math.sin(f * 0.25) * (1 - t)) * 0.0175 }); break; }
    case 'dark': A('eng', { expr: f < 88 ? 'sly' : 'smugsmile', L: 'hip', R: f < 94 ? { a: 'point', b: 'wave', t: osc(0.35) } : 'up', look: tilt(f, 1, 0.15), headTilt: tilt(f, 5, 0.2) }, [0, -0.42, -3.3], { blob: false, s: 1.25 }); break;
    case 'glow': A('eng', { pose: 'sit', expr: f < 143 ? 'think' : f < 158 ? 'shock' : 'proud', L: f < 158 ? 'chin' : { a: 'hold', b: 'wave', t: osc(0.3) }, R: f < 143 ? 'hang' : 'point', look: f < 143 ? tilt(f, 1, 0.25) : 0.9, headTilt: tilt(f, 5, 0.2) }, [-0.34, 0, -0.75], { cy: SEAT, tint: dusk(f), s: 0.92 }); break;
    case 'demand': { const st = f > 208 && f < 230 && Math.floor(f / 5) % 2; A('eng', { expr: f < 212 ? 'stern' : 'proud', L: 'hip', R: f < 206 ? { a: 'wave', b: 'up', t: osc(0.6) } : 'up', propR: f < 206 ? null : 'drill', talk: talk(f, 196, 206) || talk(f, 218, 232), headTilt: tilt(f, 6, 0.4), squash: st ? 0.02 : 0 }, [-0.92, 0, 2.3]);
      A('b1', { expr: 'nervous', L: 'chin', R: 'hang', look: -0.8, headTilt: tilt(f, 4, 0.25) }, [0.98, 0, 2.2]); break; }
    case 'bosses': [['b2', -0.86, 3.0, 'shock'], ['b1', 0.02, 3.35, 'think'], ['b3', 0.88, 3.0, 'sly']].forEach(([w, x, z, e], k) => { const t = back(ramp(f, 236 + k * 6, 248 + k * 6)); A(w, { expr: e, L: k === 1 ? 'hip' : k ? 'hip' : 'wave', R: k === 1 ? 'chin' : k ? 'chin' : 'hang', look: tilt(f, 1, 0.2, k), headTilt: tilt(f, 6, 0.3, k) }, [x * (1 + (1 - t) * 2), 0.04 * bob(k), z]); }); break;
    case 'drivers': [['d1', -0.88, 2.4, 'shock'], ['d3', 0.0, 2.1, 'hungry'], ['d2', 0.9, 2.4, 'shock']].forEach(([w, x, z, e], k) => { const t = back(ramp(f, 268 + k * 5, 280 + k * 5)); A(w, { expr: e, ...(k === 1 ? { L: 'mouth', R: 'point' } : k ? { L: 'wave', R: 'hip' } : { L: 'hip', R: 'wave' }), look: tilt(f, 0.8, 0.2, k), headTilt: tilt(f, 6, 0.32, k), squash: r1((1 - t) * 3) / 10 }, [x, 0, z]); }); break;
    case 'amaze': [['b1', -1.12, -2.6], ['d3', -0.42, -2.2], ['b2', 0.42, -2.25], ['d1', 1.12, -2.6]].forEach(([w, x, z], k) => { const t = back(ramp(f, 308 + k * 3, 318 + k * 3)); A(w, { expr: f < 326 ? 'shock' : k % 2 ? 'hungry' : 'nervous', L: k % 2 ? 'up' : 'chin', R: k % 2 ? 'chin' : 'up', headTilt: tilt(f, 7, 0.3, k), look: -Math.sign(x) * 0.6 }, [x, lerp(-1.0, 0.12 - (k % 3 ? 0.18 : 0), t), z], { blob: false }); }); break;
    case 'axir': A('b1', { expr: 'smirk', L: 'hip', R: { a: 'wave', b: 'holdUp', t: osc(0.45) }, talk: talk(f, 340, 374), headTilt: tilt(f, 7, 0.3) }, [-0.42, 0, 2.7]); A('d1', { expr: 'smugsmile', L: 'cross', R: 'cross', headTilt: tilt(f, 5, 0.3, 2) }, [0.62, 0, 2.4]); break;
    case 'cargo': { const p = f < 380 ? 'point' : { a: 'point', b: 'wave', t: osc(0.4) }; A('b1', { expr: 'smirk', R: p, L: 'hip', look: 0.9, talk: talk(f, 376, 438), headTilt: tilt(f, 6, 0.3) }, [-1.12, 0.15, 1.85], { g0: 0.15 }); A('b3', { expr: f < 412 ? 'smile' : 'laugh', L: 'point', R: 'hip', look: -0.9, headTilt: tilt(f, 6, 0.3, 1) }, [1.14, 0.15, 1.75], { g0: 0.15 }); break; }
    case 'gag': { const p = pullAt(f), hx = 0.62, open = f > 468; bud('tyre', { expr: open ? 'laugh' : f < 456 ? 'think' : 'hungry', tilt: tilt(f, 6, 0.3), look: open ? 0 : -0.8, arms: open ? [[-1, -210, -330], [1, 210, -330]] : [[-1, -170, -90], [1, 150, -60]] }, [-0.66, 0.04 * bob(1), -0.95], { tint: dusk(f), s: 0.86 });
      bud('bag', { expr: open ? 'beam' : f < 456 ? 'sly' : 'pain', tilt: open ? tilt(f, 6, 0.5) : 0, look: 0.8, arms: open ? [[-1, -220, -340], [1, 220, -340]] : [[-1, -170, -100], [1, 212, -495 + p * 175]] }, [0.1, open ? 0.12 * bob() : 0, -0.75], { tint: dusk(f), s: 0.98 }); break; }
    case 'laugh': { const l = f > 508; [['b2', -1.0, 2.2], ['b3', -0.52, 1.9], ['d1', 0.52, 1.9], ['b1', 1.0, 2.2]].forEach(([w, x, z], k) => A(w, { expr: l ? 'laugh' : k % 2 ? 'smirk' : 'think', ...(l ? (k % 2 ? { L: 'hold', R: 'point' } : { L: 'point', R: 'hold' }) : mo('Shrugging', (f - 485) * 1.6 + k * 3)), headTilt: l ? tilt(f, 9, 0.7, k) : tilt(f, 6, 0.3, k), talk: l ? 0 : talk(f + k * 2, 486, 506) }, [x, (z < 2 ? 0.15 : 0) + (l ? 0.07 * bob(k) : 0), z], { g0: z < 2 ? 0.15 : 0 }));
      A('eng', { expr: l ? 'sad' : 'nervous', L: 'hang', R: l ? 'hang' : 'holdUp', propR: 'tut', headTilt: l ? 9 : tilt(f, 4, 0.2) }, [0, 0, 3.5]); break; }
    case 'but': { const t = smooth(ramp(f, 536, 552)); A('eng', { expr: f < 556 ? 'stern' : 'proud', L: 'hip', R: 'up', headTilt: tilt(f, 5, 0.25), talk: talk(f, 534, 584) }, [lerp(-1.6, -0.66, t), 0, 1.5], { s: 0.86 }); break; }
    case 'kidnap': { const sh = f > 630; if (f < 632) A('vic', { expr: f < 612 ? 'panic' : 'pain', ...flap(f), headTilt: tilt(f, 9, 0.6) }, [0.1, lerp(0.5, 0.05, smooth(ramp(f, 616, 629))), 0.95], { g0: 0.55, tint: '#d8d0ff', s: 0.9, clipY: 0.52 });
      globalThis.BLOOK = r1(Math.sin(f * 0.35)); A('thief', { expr: sh ? 'smirk' : 'stern', ...(sh ? { L: 'mouth', R: 'hip' } : f < 618 ? { L: 'hip', R: { a: 'point', b: 'up', t: osc(0.5) } } : { L: 'up', R: 'up' }), headTilt: tilt(f, 7, 0.35) }, [lerp(-1.75, -0.86, smooth(ramp(f, 584, 602))), 0.04 * bob(), 2.0], { tint: '#e2dcff' }); break; }
    case 'kids': { A('kid2', { expr: 'beam', L: 'mouth', R: 'mouth', headTilt: tilt(f, 6, 0.35), talk: talk(f, 640, 676) }, [0.98, 0.06, 2.5], { g0: 0.06 });
      if (f < 668) { const t = ramp(f, 638, 652), j = 4 * t * (1 - t); const d = smooth(ramp(f, 655, 665)); A('kid', { expr: f < 655 ? 'laugh' : 'wink', ...(t < 1 ? flap(f) : { L: 'mouth', R: 'hang' }), headTilt: tilt(f, 6, 0.4) }, [lerp(-1.35, -0.05, t), lerp(0, 0.55, t) + 0.75 * j - 0.55 * d, lerp(2.6, 0.95, t)], { g0: t < 0.6 ? 0.06 : 0.56, clipY: t >= 1 ? 0.55 : 0 }); } break; }
    case 'trap': A('kid', { pose: 'sit', expr: f < 692 ? 'nervous' : 'shock', L: 'hold', R: f < 692 ? 'hold' : 'point', look: f < 692 ? tilt(f, 1, 0.5) : 0.9, headTilt: tilt(f, 5, 0.3) }, [-0.32, 0, -0.75], { cy: KSEAT, tint: dusk(f) }); break;
    case 'before': { const t = ramp(f, 712, 790); A('gent', { expr: 'smugsmile', ...mo('Walking', f * 1.3), L: 'hip', headTilt: tilt(f, 4, 0.3) }, [lerp(1.9, -2.4, t), 0.2, -2.5]);
      const k = back(ramp(f, 735, 745)); if (f > 735) A('old', { pose: 'sit', expr: f < 758 ? 'shock' : 'panic', ...flap(f), headTilt: tilt(f, 8, 0.6), look: tilt(f, 0.8, 0.4) }, [1.0, 1.15 - 0.76 * k, 1.75], { cy: SEAT, s: 0.96 * k, blob: false, shadow: false, tint: '#d4ccff' }); break; }
    case 'stuck': { const pd = [800, 812, 824, 836].some((k) => f >= k - 2 && f < k + 4), sad = f > 842; A('old', { pose: 'sit', expr: sad ? 'sad' : f < 797 ? 'think' : pd ? 'pain' : 'panic', ...(sad ? { L: 'hold', R: 'hold' } : f < 797 ? { L: { a: 'point', b: 'up', t: osc(0.3) }, R: { a: 'up', b: 'point', t: osc(0.3) } } : pd ? { L: 'up', R: 'up' } : { L: 'wave', R: 'wave' }), look: sad ? 0 : f < 797 ? tilt(f, 1, 0.4) : 0, headTilt: sad ? tilt(f, 7, 0.12) : tilt(f, 6, 0.5) }, [0, pd ? 0.05 : 0, -0.8], { cy: SEAT, tint: '#8f94d8' }); break; }
    case 'heat': break;
    case 'swelter': A('old', { pose: 'sit', expr: 'dizzy', L: { a: 'hold', b: 'wave', t: osc(0.25) }, R: { a: 'chin', b: 'mouth', t: osc(0.3) }, headTilt: tilt(f, 11, 0.22) }, [0, 0, -0.8], { cy: SEAT, tint: '#ffb89a' }); globalThis.SPIN = -f * 0.3; out[out.length - 1].key += f; break;
    case 'rip': A('widow', { expr: 'sad', L: 'chin', R: 'holdUp', propR: 'flower', headTilt: r1(7 + 2 * Math.sin(f * 0.12)) }, [-1.08, 0.05, 2.5], { g0: 0.05, tint: '#d0c0ee' }); A('gent', { expr: 'sad', L: 'hold', R: 'hold', headTilt: r1(-6 + 2 * Math.sin(f * 0.1)) }, [1.08, 0.05, 2.5], { g0: 0.05, tint: '#d0c0ee' }); break;
    case 'reach': { const u = f > 984; A('kid', { pose: 'sit', expr: f < 968 ? 'nervous' : u ? 'grin' : 'shock', L: 'hold', R: u ? 'point' : f < 968 ? 'hold' : { a: 'hang', b: 'point', t: r1(smooth(ramp(f, 968, 984))) }, look: f < 968 ? tilt(f, 1, 0.4) : 0.9, headTilt: tilt(f, 5, 0.3) }, [-0.12, 0, -0.75], { cy: KSEAT, tint: dusk(f) }); break; }
    case 'yank': { const p = pullAt(f), hand = f < 1053, b = clamp(p / 0.55); A('kid', { pose: 'sit', expr: f < 1026 ? 'stern' : f < 1042 ? 'pain' : 'laugh', L: f < 1044 ? 'hold' : 'up', R: hand ? grab(0.66, 1.2 - 0.075 - p * 0.42, 0.0) : 'up', look: 0.8, headTilt: r1(-6 * b + 3 * Math.sin(f * 0.3)) }, [0, 0, -1.1], { cy: KSEAT, tint: dusk(f) }); break; }
    case 'free': { const t = ramp(f, 1062, 1084), j = 4 * t * (1 - t); A('mum', { expr: 'laugh', ...flap(f), headTilt: tilt(f, 6, 0.4) }, [-1.02, 0.06 + 0.06 * bob(), 2.1], { g0: 0.06 }); A('dad', { expr: 'laugh', ...flap(f, 1), headTilt: tilt(f, 6, 0.4, 1) }, [1.04, 0.06 + 0.06 * bob(1), 2.1], { g0: 0.06 });
      A('kid', { expr: 'laugh', L: 'up', R: 'up', headTilt: tilt(f, 7, 0.4), squash: f > 1083 && f < 1088 ? 0.08 : 0 }, [0, lerp(0.5, 0.06, t) + 1.0 * j + (t >= 1 ? 0.1 * bob() : 0), lerp(0.95, 2.6, t)], { g0: t < 0.4 ? 0.5 : 0.06 }); break; }
    case 'all': break;
    case 'end': { const w = f > 1192; [['b1', -0.98, 2.1], ['b2', 0.98, 2.1], ['d1', -0.62, 1.6], ['d3', 0.64, 1.6]].forEach(([q, x, z], k) => A(q, { expr: k % 2 ? 'proud' : 'beam', ...mo('Standing_Clap', f * 1.5 + k * 11, { legs: false }), headTilt: tilt(f, 5, 0.4, k) }, [x, 0.05 * bob(k), z]));
      A('eng', { expr: w ? 'wink' : 'proud', L: w ? 'thumb' : 'hip', R: 'up', propR: 'tut', headTilt: tilt(f, 6, 0.25) }, [0, w ? 0.05 * bob() : 0, 3.0]); break; }
  }
  return out; };
const q2 = (x) => Math.round(x * 100) / 100;
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
export const fxAt = (f, T) => { const S = shotAt(f), out = [];
  const puff = (a, x, z, s = 1, n = 16, y = 0) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('puff' + t, (p) => { p.g.translate(150, 560); p.g.scale(1.4, 1.4); T.fxPuff(p, t); }, [x, y, z], s)); };
  const burst = (a, x, y, z, s, n = 10) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('b' + t, (p) => { p.g.translate(50, 450); T.fxBurst(p, t, '#ffe45c', 12, 60, 240); }, [x, y, z], s)); };
  if (S.id === 'open') { puff(-2, -0.75, 1.5, 1.1, 18, 0.9); puff(0, 0.75, 1.5, 1.0, 18, 0.9); burst(-4, 0, 0.9, 0.9, 1.5, 11); }
  if (S.id === 'glow') burst(146, 100.62, 0.35, -1.2, 0.8, 10);
  if (S.id === 'demand') burst(210, 0, 1.45, 1.0, 0.9, 10);
  if (S.id === 'cargo') { puff(382, -0.45, 1.5, 0.6, 14, 0.75); puff(412, 0.45, 1.5, 0.6, 14, 0.75); }
  if (S.id === 'but') burst(538, 600, 1.0, -0.2, 2.0, 11);
  if (S.id === 'kidnap') { puff(632, 299.5, 2.1, 0.8, 16, 0.6); puff(632, 300.6, 2.1, 0.8, 16, 0.8); }
  if (S.id === 'kids') { puff(638, 198.7, 2.6, 0.6, 14, 0); puff(668, 199.6, 2.1, 0.7, 14, 0.7); }
  if (S.id === 'stuck') [800, 812, 824, 836].forEach((k) => burst(k, 100, 0.95, -1.3, 0.8, 7));
  if (S.id === 'yank') burst(1035, 100.6, 0.1, -1.1, 0.7, 9);
  if (S.id === 'free') { burst(1064, 200, 0.7, 0.8, 1.6, 10); puff(1084, 200, 2.8, 0.8, 16, 0); }
  if (S.id === 'end') burst(1172, 500.4, 1.35, 2.9, 0.8, 9);
  return out; };
