// "Aylanma eshik": why skyscrapers have revolving doors. 43.25 s, 1298 frames. Word starts (frames) come from transcribe.py
export const FPS = 30, TOTAL = 1298;
export const SHOTS = [
  { id: 'open', a: 0, b: 55, set: 'street' }, { id: 'doors', a: 56, b: 111, set: 'street' }, { id: 'rip', a: 112, b: 159, set: 'street' }, { id: 'squeeze', a: 160, b: 208, set: 'street', rev: 1 }, { id: 'order', a: 209, b: 279, set: 'street', rev: 1 },
  { id: 'owners', a: 280, b: 322, set: 'lobby', flip: 1, rev: 1 }, { id: 'guests', a: 323, b: 370, set: 'street', rev: 1 }, { id: 'stuck', a: 371, b: 442, set: 'street', rev: 1 }, { id: 'easy', a: 443, b: 489, set: 'lobby' }, { id: 'easy2', a: 490, b: 539, set: 'street' },
  { id: 'laugh', a: 540, b: 577, set: 'lobby', flip: 1 }, { id: 'but', a: 578, b: 639, set: 'lobby', storm: 1 }, { id: 'air', a: 640, b: 711, set: 'cut' }, { id: 'pipe', a: 712, b: 765, set: 'cut' }, { id: 'wind', a: 766, b: 820, set: 'street', storm: 1 }, { id: 'storm', a: 821, b: 874, set: 'lobby', storm: 1 },
  { id: 'press', a: 875, b: 957, set: 'street', storm: 1 }, { id: 'push', a: 958, b: 1054, set: 'lobby', storm: 1 }, { id: 'rev', a: 1055, b: 1096, set: 'street', storm: 1, rev: 1 }, { id: 'top', a: 1097, b: 1137, set: 'top' }, { id: 'warm', a: 1138, b: 1191, set: 'lobby', storm: 1, rev: 1 }, { id: 'cost', a: 1192, b: 1249, set: 'boiler' }, { id: 'drop', a: 1250, b: 1297, set: 'boiler' } ];
const OX = { street: 0, lobby: 100, cut: 200, top: 300, boiler: 400 };
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const easeOut = (t) => 1 - Math.pow(1 - clamp(t), 3);
const back = (t, s = 1.7) => { t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1; };
const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
const ramp = (f, a, b) => clamp((f - a) / (b - a));
const rng = (s) => () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };
// ---------- world state ----------
export const growAt = (f) => (f < 56 ? 0.42 + 0.58 * back(ramp(f, 0, 17), 2.2) : 1);
export const leafOpen = (f) => { const S = shotAt(f); switch (S.id) { case 'doors': return 1; case 'easy': return back(ramp(f, 445, 462), 1.2); case 'easy2': return 1; case 'but': return back(ramp(f, 612, 624), 1.4); case 'wind': case 'storm': return 1 + 0.07 * Math.sin(f * 0.7); default: return 0; } };
const TT = { squeeze: 30, order: 46, owners: 60, guests: 60, stuck: 60, rev: 40, top: 44, warm: 60 }; // frames per half turn
export const revTheta = (f) => { const S = shotAt(f), T = TT[S.id] || 60; if (S.id === 'stuck') return Math.PI * 0.75 + 0.05 * Math.sin(f * 1.4) * (f > 385 ? 1 : 0.3); return Math.PI * 0.75 + Math.PI * (f - S.a) / T; };
/** path of the k-th person through the revolving door (local, +z outside): queue -> half turn -> walks inside */
const revPath = (f, k, S, dir = -1, gap = 0.8) => { const T = TT[S.id] || 60, u = (f - S.a) / T - k * 0.5; if (u < 0 && S.id === 'squeeze') { const q = Math.min(1, -u * 2.5); return { x: 1.02 * q, z: 0.74 + 0.5 * q + Math.max(0, -u - 0.4) * 1.3, u }; } if (u < 0) return { x: 0, z: 0.74 - u * 2 * gap + 0.35 * Math.min(1, -u * 4), u }; if (u <= 1) { const a = Math.PI / 2 + Math.PI * u; return { x: 0.74 * Math.cos(a), z: 0.74 * Math.sin(a), u }; } return { x: 0, z: -0.74 - (u - 1) * 2.4, u }; };

const BASE = { az: 112, el: 50, sky: '#dfe8ff', ground: '#a8a0c0', hemi: 1.6, sun: '#fff0d2', sunI: 1.75, fog: '#cfe4fb', fogNear: 45, fogFar: 180, skyTop: '#2f86e4', skyHor: '#cfeaff', sat: 1.24, vig: 0.4, shadowExt: 9, bloom: 0.45, ao: 0.45, rim: 0.12 };
export const lightFor = (S, f) => ({ ...BASE,
  ...(S.set === 'street' && S.storm ? { sky: '#a8bcf0', ground: '#6f7ab0', hemi: 1.35, sun: '#cfe0ff', sunI: 1.15, fog: '#8fa8dc', fogNear: 12, fogFar: 60, skyTop: '#4a62a8', skyHor: '#a4bce8', gain: '#e6efff', vig: 0.6 } : {}),
  ...(S.id === 'open' ? { shadowExt: 16, el: 42 } : {}), ...(S.id === 'press' ? { fogNear: 16 } : {}),
  ...(S.set === 'lobby' ? { sky: '#fff0dc', ground: '#b08078', hemi: 1.6, sunI: 1.6, fog: '#ffe9c8', fogNear: 30, fogFar: 120 } : {}), ...(S.flip ? { az: -64 } : {}),
  ...(S.id === 'but' ? (() => { const t = clamp((f - 612) / 14); return { hemi: 1.6 - 0.35 * t, sunI: 1.6 - 0.5 * t, sky: t > 0.5 ? '#b4c8ff' : '#fff0dc', gain: t > 0.5 ? '#e2edff' : '#ffffff', vig: 0.55 }; })() : {}),
  ...(S.id === 'storm' ? { sky: '#a9c0ff', ground: '#7480b8', hemi: 1.35, sunI: 1.0, sun: '#d8e6ff', gain: '#dceaff', vig: 0.65 } : {}), ...(S.id === 'push' ? { sky: '#cdd8ff', hemi: 1.45, sunI: 1.35 } : {}), ...(S.id === 'warm' ? { sky: '#ffe2b8', gain: '#fff2dc', bloom: 0.6 } : {}),
  ...(S.set === 'cut' ? { az: 100, el: 40, shadowExt: 14, fogNear: 60, fogFar: 200, fog: '#7f95dc', hemi: 1.5, sunI: 1.5 } : {}), ...(S.set === 'top' ? { az: 130, el: 55, shadowExt: 8 } : {}),
  ...(S.set === 'boiler' ? { sky: '#ffd8b8', ground: '#805070', hemi: 1.35, sun: '#ffdca0', sunI: 1.7, az: 70, shadowExt: 7, vig: 0.55, bloom: 0.6, fog: '#ffcf9a' } : {}) });
export const worldAt = () => ({});
// cameras in each set's own coordinates; the set offset is added in camAt
const CAMS = {
  open: [ { f: 0, pos: [0.35, 0.75, 14.75], look: [0.05, 2.25, 11], fov: 60, roll: -8 }, { f: 9, pos: [0.3, 0.7, 14.9], look: [0.05, 2.4, 11], fov: 60, roll: -5 }, { f: 30, pos: [0, 0.62, 16.6], look: [0, 3.5, 11], fov: 70, roll: 2 }, { f: 55, pos: [-0.5, 0.6, 17.2], look: [0, 3.55, 11], fov: 71, roll: 3 } ],
  doors: [ { f: 56, pos: [1.0, 1.1, 9.2], look: [0, 1.75, 0], fov: 52, roll: 4 }, { f: 111, pos: [-0.5, 1.3, 7.8], look: [0, 1.6, 0], fov: 50, roll: -2 } ],
  rip: [ { f: 112, pos: [-0.5, 0.9, 8.2], look: [0, 1.8, 0], fov: 52, roll: -3 }, { f: 126, pos: [-0.4, 0.8, 8.6], look: [0, 2.9, 0], fov: 56, roll: 2 }, { f: 142, pos: [0.2, 0.9, 8.4], look: [0, 1.9, 0], fov: 53, roll: 0 }, { f: 159, pos: [0.4, 1.1, 7.8], look: [0, 1.6, 0], fov: 52, roll: 2 } ],
  squeeze: [ { f: 160, pos: [0.35, 1.35, 7.0], look: [0, 1.3, 0], fov: 46, roll: -4 }, { f: 208, pos: [0.2, 1.45, 5.9], look: [0, 1.35, 0], fov: 46, roll: 2 } ],
  order: [ { f: 209, pos: [0.6, 1.15, 8.6], look: [0.1, 1.5, 2], fov: 46, roll: 3 }, { f: 243, pos: [0.2, 1.25, 8.3], look: [0.1, 1.45, 2], fov: 45, roll: 0 }, { f: 252, pos: [0.3, 1.3, 7.7], look: [0.2, 1.4, 2], fov: 44, roll: -4 }, { f: 279, pos: [0.2, 1.3, 7.5], look: [0.15, 1.4, 2], fov: 44, roll: -2 } ],
  owners: [ { f: 280, pos: [0.5, 1.2, 1.55], look: [0, 1.35, 8], fov: 48, roll: 4 }, { f: 322, pos: [-0.3, 1.35, 1.9], look: [0, 1.3, 8], fov: 47, roll: -3 } ],
  guests: [ { f: 323, pos: [-0.7, 1.0, 9.6], look: [0, 1.45, 2], fov: 50, roll: -4 }, { f: 370, pos: [0.4, 1.25, 9.0], look: [0, 1.4, 2], fov: 49, roll: 2 } ],
  stuck: [ { f: 371, pos: [0.6, 1.2, 6.9], look: [0.05, 1.15, 0.6], fov: 48, roll: 3 }, { f: 420, pos: [0.0, 1.25, 6.4], look: [0.0, 1.2, 0.6], fov: 47, roll: -2 }, { f: 428, pos: [0, 1.4, 4.0], look: [0.0, 1.42, 0.6], fov: 43, roll: -5 }, { f: 442, pos: [0, 1.4, 3.8], look: [0.0, 1.42, 0.6], fov: 43, roll: -3 } ],
  easy: [ { f: 443, pos: [-0.5, 1.2, 8.0], look: [0, 1.45, 0], fov: 48, roll: -3 }, { f: 489, pos: [0.4, 1.4, 7.0], look: [0, 1.4, 0], fov: 48, roll: 2 } ],
  easy2: [ { f: 490, pos: [1.8, 3.4, 11.4], look: [0, 1.1, 1.6], fov: 46, roll: 4 }, { f: 539, pos: [0.6, 2.4, 10.8], look: [0, 1.25, 1.6], fov: 45, roll: -1 } ],
  laugh: [ { f: 540, pos: [-0.4, 1.25, 1.8], look: [0, 1.4, 7.5], fov: 50, roll: -4 }, { f: 577, pos: [0.2, 1.35, 1.75], look: [0, 1.35, 7.5], fov: 48, roll: 3 } ],
  but: [ { f: 578, pos: [1.4, 1.3, 7.2], look: [0, 1.4, 0], fov: 46, roll: 2 }, { f: 611, pos: [0.4, 1.3, 5.6], look: [0, 1.35, 0], fov: 46, roll: 0 }, { f: 622, pos: [0.2, 1.2, 6.6], look: [0, 1.4, 0], fov: 52, roll: -5 }, { f: 639, pos: [0, 1.2, 6.9], look: [0, 1.45, 0], fov: 53, roll: 3 } ],
  air: [ { f: 640, pos: [-1.6, 1.6, 9.0], look: [-0.7, 1.6, 0], fov: 50, roll: -4 }, { f: 676, pos: [0.8, 5.6, 15.5], look: [0, 5.6, 0], fov: 50, roll: 0 }, { f: 711, pos: [0.6, 6.8, 17.0], look: [0, 6.5, 0], fov: 50, roll: 2 } ],
  pipe: [ { f: 712, pos: [0.9, 1.4, 7.0], look: [0, 2.2, 0], fov: 52, roll: -4 }, { f: 746, pos: [-0.6, 11.4, 7.4], look: [0, 12.3, 0], fov: 54, roll: 3 }, { f: 765, pos: [-0.8, 12.4, 9.6], look: [0, 13.4, 0], fov: 56, roll: -2 } ],
  wind: [ { f: 766, pos: [0.7, 1.0, 10.2], look: [0, 1.6, 0], fov: 52, roll: 5 }, { f: 820, pos: [-0.4, 1.2, 8.9], look: [0, 1.5, 0], fov: 52, roll: -4 } ],
  storm: [ { f: 821, pos: [0.8, 1.1, 8.8], look: [-0.4, 1.5, 1], fov: 52, roll: -6 }, { f: 874, pos: [-0.2, 1.35, 8.0], look: [-0.5, 1.45, 1], fov: 52, roll: 5 } ],
  press: [ { f: 875, pos: [-1.8, 1.1, 10.6], look: [-0.7, 1.75, 0.5], fov: 50, roll: -3 }, { f: 930, pos: [-0.3, 1.4, 8.6], look: [-0.1, 1.55, 0.5], fov: 50, roll: 2 }, { f: 957, pos: [0.2, 1.5, 7.8], look: [-0.05, 1.5, 0.5], fov: 50, roll: 0 } ],
  push: [ { f: 958, pos: [3.4, 1.2, 7.6], look: [-0.3, 1.25, 0.9], fov: 46, roll: 3 }, { f: 1016, pos: [2.4, 1.35, 7.6], look: [-0.35, 1.25, 1], fov: 46, roll: -2 }, { f: 1054, pos: [1.9, 1.2, 8.0], look: [-0.6, 1.15, 1], fov: 46, roll: 2 } ],
  rev: [ { f: 1055, pos: [-1.5, 0.8, 7.6], look: [0, 1.7, 0], fov: 50, roll: -5 }, { f: 1096, pos: [0.3, 1.4, 6.4], look: [0, 1.5, 0], fov: 48, roll: 1 } ],
  top: [ { f: 1097, pos: [1.0, 5.6, 4.9], look: [0, 0.2, 0], fov: 46, roll: 7 }, { f: 1137, pos: [-0.4, 6.4, 4.4], look: [0, 0.1, -0.1], fov: 46, roll: -5 } ],
  warm: [ { f: 1138, pos: [-0.5, 1.3, 8.8], look: [0, 1.4, 0], fov: 48, roll: -2 }, { f: 1191, pos: [0.3, 1.35, 7.9], look: [0, 1.4, 0], fov: 47, roll: 2 } ],
  cost: [ { f: 1192, pos: [0.9, 1.0, 6.2], look: [0.05, 2.0, -0.4], fov: 54, roll: 4 }, { f: 1249, pos: [-0.3, 1.2, 7.0], look: [0.05, 2.15, -0.4], fov: 54, roll: -2 } ],
  drop: [ { f: 1250, pos: [0.3, 1.4, 7.4], look: [0.1, 2.1, -0.2], fov: 54, roll: 4 }, { f: 1268, pos: [0.4, 1.3, 7.0], look: [0.15, 1.45, 0], fov: 48, roll: 0 }, { f: 1297, pos: [0.15, 1.35, 6.5], look: [0.08, 1.4, 0], fov: 48, roll: -2 } ] };
const FOCUS = { open: [0, 1.4, 11.6], doors: [0, 1.2, 1.5], rip: [0, 1.2, 0.8], squeeze: [0, 1.2, 1], order: [0.2, 1.2, 3], owners: [0, 1.2, 7], guests: [0, 1.2, 3], stuck: [0, 1.2, 0.9], easy: [0, 1.2, 2], easy2: [0, 1, 1.5], laugh: [0, 1.2, 6.8], but: [0, 1.2, 1.2], air: [0, 5, 0], pipe: [0, 9, 0.5], wind: [0, 1.2, 2], storm: [-0.5, 1.2, 3], press: [0, 1.4, 1.2], push: [0, 1.2, 1.2], rev: [0, 1.4, 1], top: [0, 0.4, 0], warm: [0, 1.2, 2.4], cost: [0, 1.2, 0.6], drop: [0.2, 1.2, 0.8] };
const KICKS = [{ f: 15, a: 0.035 }, { f: 142, a: 0.05 }, { f: 245, a: 0.02 }, { f: 425, a: 0.04 }, { f: 614, a: 0.045 }, { f: 746, a: 0.04 }, { f: 823, a: 0.035 }, { f: 912, a: 0.03 }, { f: 1019, a: 0.02 }, { f: 1043, a: 0.035 }, { f: 1262, a: 0.05 }];
const keyed = (K, f) => {
  if (f <= K[0].f) return { ...K[0] };
  if (f >= K[K.length - 1].f) return { ...K[K.length - 1] };
  for (let i = 0; i < K.length - 1; i++) if (f >= K[i].f && f <= K[i + 1].f) {
    const t = smooth((f - K[i].f) / (K[i + 1].f - K[i].f)), a = K[i], b = K[i + 1];
    return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll || 0, b.roll || 0, t) };
  }
};
export const camAt = (f) => { const S = shotAt(f), X = OX[S.set], c = keyed(CAMS[S.id], f);
  c.pos = [c.pos[0] + X + 0.012 * Math.sin(f * 0.13), c.pos[1] + 0.010 * Math.sin(f * 0.17 + 1), c.pos[2]]; c.look = [c.look[0] + X, c.look[1], c.look[2]]; c.roll = c.roll || 0;
  if (S.id === 'storm' || S.id === 'wind') { c.look[1] += 0.03 * Math.sin(f * 1.3); c.roll += 0.7 * Math.sin(f * 0.9); }
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 8) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 8); c.look = [c.look[0], c.look[1] + s * 2, c.look[2]]; c.roll += s * 22; } }
  c.flash = Math.max(0, ...SHOTS.slice(1).map((s) => (f >= s.a && f < s.a + 2 ? 0.07 * (1 - (f - s.a) / 2) : 0)));
  const F = FOCUS[S.id]; c.F = [F[0] + X, F[1], F[2]]; c.shadowAt = [c.F[0], 0, F[2]]; return c; };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f); return { focus: dist(C.pos, C.F), cinf: ['cut', 'top'].includes(S.set) || ['open', 'wind', 'press'].includes(S.id) ? 0 : 7, near: 0.1 }; };
const CAST = {
  memor: { outfit: 'artist', top: '#6a3fc0', scarf: '#ffc83a', hat: 'beret', hatCol: '#ef4636', hair: '#3a2418', goatee: '#3a2418', moustache: '#3a2418' },
  bank: { outfit: 'fur', top: '#3f4f9a', furCol: '#f3e6d0', hat: 'tophat', moustache: '#f0ece2' },
  xonim: { outfit: 'fur', top: '#d63f7a', furCol: '#ffe9f2', hairStyle: 'bouffant', hair: '#f0b93a', pearl: 1 },
  egasi: { outfit: 'fur', top: '#2f8f7a', furCol: '#ffe0a8', hairStyle: 'bald', hair: '#b8b0a8', glasses: 'round' },
  port: { outfit: 'bell', hat: 'bellhop', hair: '#7a3d20' },
  ali: { outfit: 'parka', top: '#ff7a2e', hat: 'bobble', hatCol: '#2f7fe0' }, zara: { outfit: 'puffer', top: '#ff5f9a', hat: 'muffs', hatCol: '#ffd23f', hair: '#5a2f1a', scarf: '#5fd0c0' },
  olim: { outfit: 'parka', top: '#2fa86a', hat: 'ushanka', hatCol: '#8a5a34', scarf: '#ff5a4d' }, malika: { outfit: 'puffer', top: '#8a5ae0', hat: 'bobble', hatCol: '#ff5f8a', scarf: '#ffe07a' },
  vali: { outfit: 'puffer', top: '#2f9be8', hat: 'ushanka', hatCol: '#5a6270' }, gul: { outfit: 'parka', top: '#ffc21e', hat: 'muffs', hatCol: '#ef4636', hair: '#1f1a20', scarf: '#8a5ae0' },
  usta1: { outfit: 'vest', top: '#3a5a9a', hat: 'hardhat', hatCol: '#ffc81e' }, usta2: { outfit: 'vest', top: '#7a4a2e', hat: 'hardhat', hatCol: '#ff8a3d', moustache: '#2b1d18' },
  isiq1: { outfit: 'tee', top: '#ff8a5a', pants: '#3f6fd8', hairStyle: 'curly', hair: '#5a2f1a' }, isiq2: { outfit: 'dress', top: '#3fae8a', hairStyle: 'long', hair: '#a8482a' },
};
const blinkAt = (f, seed) => ((f + seed * 13) % (38 + (seed * 17) % 31) < 4 ? 1 : 0);
const CS = 1.25;
const talk = (f, a, b) => (f >= a && f <= b && Math.floor(f / 3) % 2 ? 1 : 0);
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
const wk = (f, k = 0, o = {}) => mo('Walking', f * 1.35 + k * 9, o);
export const actorsAt = (f, T) => {
  const S = shotAt(f), out = [], X = OX[S.set];
  const A = (who, opts, pos, extra = {}) => { const o = { blink: opts.expr === 'dizzy' ? 0 : blinkAt(f, who.length * 7), ...opts }, cy = extra.cy ?? 975, sx = extra.sx || 1;
    out.push({ key: who + JSON.stringify(o) + cy + sx + (extra.pk || ''), draw: (p) => { const g = p.g; g.save(); g.translate(300, cy); g.scale((extra.cs || CS) * sx, extra.cs || CS); T.rick(g, CAST[who], o); if (extra.post) extra.post(g); g.restore(); }, x: X + pos[0], y: pos[1], z: pos[2], ground: extra.g0 ?? 0, ...extra }); };
  const bob = (k = 0) => Math.abs(Math.sin(f * 0.4 + k)), osc = (w, k = 0) => r1(0.5 + 0.5 * Math.sin(f * w + k));
  const fist = (k, w = 0.6) => ({ a: 'holdUp', b: 'up', t: osc(w, k) });
  switch (S.id) {
    case 'open': { const j = f > 14 ? Math.max(0, 0.35 * Math.sin((f - 15) * 0.2)) * (f < 31 ? 1 : 0) : 0;
      A('memor', { expr: f < 34 ? 'laugh' : 'proud', L: { a: 'wave', b: 'up', t: osc(0.45) }, R: { a: 'wave', b: 'up', t: osc(0.45, 2) }, propR: 'plan', headTilt: tilt(f, 6, 0.3) }, [0, 0.02, 12.35]);
      [['ali', -1.55, 9.6], ['zara', 1.5, 9.8], ['olim', -2.3, 8.2], ['malika', 2.3, 8.0]].forEach(([w, x, z], k) => A(w, { expr: 'shock', L: 'up', R: k % 2 ? 'wave' : 'up', headTilt: tilt(f, 7, 0.35, k) }, [x, j * (1 + 0.2 * k), z])); break; }
    case 'doors': { A('port', { expr: 'smile', L: { a: 'point', b: 'wave', t: osc(0.25) }, R: 'hip', headTilt: tilt(f, 5, 0.2) }, [-2.0, 0, 1.6]);
      ['ali', 'zara', 'olim', 'malika', 'vali', 'gul'].forEach((w, k) => { const inn = k % 2 === 0, z = inn ? lerp(2.9 + k * 0.75, -2.6 + k * 0.75, ramp(f, 56, 111)) : lerp(-3.4 - k * 0.7, 3.4 - k * 0.7, ramp(f, 56, 111)); if (z < -4.6) return; A(w, { expr: ['smile', 'grin', 'bliss'][k % 3], ...wk(f, k), ...(k === 1 ? { R: 'wave' } : {}), headTilt: tilt(f, 4, 0.3, k) }, [inn ? -0.72 + 0.1 * (k % 3) : 0.75 - 0.1 * (k % 3), 0.03 * bob(k), z]); }); break; }
    case 'rip': { const hop = (k) => (f >= 142 && f < 152 ? 0.35 * Math.sin((f - 142) / 10 * Math.PI) * (1 + 0.2 * k) : 0); A('memor', { expr: f < 142 ? 'sly' : 'laugh', L: 'hip', R: f < 142 ? { a: 'up', b: 'wave', t: osc(0.5) } : 'thumb', headTilt: tilt(f, 6, 0.3) }, [1.5, 0, 2.6]); A('port', { expr: f < 128 ? 'shock' : 'panic', L: 'up', R: 'up', headTilt: tilt(f, 8, 0.5) }, [-1.7, hop(1), 2.0]); A('ali', { expr: 'shock', L: 'wave', R: 'hang' }, [-1.05, hop(2), 3.4]); break; }
    case 'squeeze': ['ali', 'zara', 'vali', 'malika', 'olim', 'gul'].forEach((w, k) => { const p = revPath(f, k - 1.6, S); if (p.z < -4) return; const q = p.u >= -0.05 && p.u <= 1; A(w, { expr: q ? (k % 2 ? 'pain' : 'panic') : p.u < 0 ? 'nervous' : 'dizzy', ...(q ? { L: 'hold', R: 'hold' } : wk(f, k)), headTilt: tilt(f, q ? 9 : 4, 0.5, k) }, [p.x, 0.02 * bob(k), p.z], { sx: q ? 0.78 : 1 }); }); break;
    case 'order': { const hit = f >= 245; A('memor', { expr: hit ? 'laugh' : 'stern', L: 'hip', propL: null, R: hit ? 'point' : { a: 'holdUp', b: 'up', t: osc(0.35) }, propR: hit ? null : 'plan', talk: talk(f, 211, 266), headTilt: tilt(f, 6, 0.26) }, [-0.55, 0, 3.3]); A('usta1', { expr: hit ? 'proud' : 'nervous', L: hit ? 'chin' : 'hold', R: hit ? 'up' : 'hang', propR: hit ? 'wrench' : null, headTilt: tilt(f, 4, 0.3) }, [0.8, hit && f < 255 ? 0.2 * Math.sin((f - 245) / 10 * Math.PI) : 0, 2.75]); A('usta2', { expr: hit ? 'grin' : 'shock', L: hit ? 'up' : 'hang', R: 'hip', headTilt: tilt(f, 4, 0.3, 2) }, [1.35, hit && f < 257 ? 0.2 * Math.sin((f - 247) / 10 * Math.PI) * (f > 247 ? 1 : 0) : 0, 1.9]);
      const p = revPath(f, 0.6, S); if (p.z > -4) A('gul', { expr: 'pain', L: 'hold', R: 'hold', headTilt: tilt(f, 6, 0.4) }, [p.x, 0, p.z], { sx: 0.8 }); break; }
    case 'owners': [['bank', -0.95, 7.0], ['xonim', 0.0, 6.6], ['egasi', 0.95, 7.1]].forEach(([w, x, z], k) => A(w, { expr: ['angry', 'angry', 'stern'][k], L: k === 1 ? 'hip' : fist(k), R: k === 1 ? fist(1, 0.7) : k ? 'hip' : 'point', talk: talk(f + k * 4, 280, 322), headTilt: tilt(f, 7, 0.45, k * 2) }, [-x, 0.04 * bob(k), z])); break;
    case 'guests': [['olim', -0.95, 3.6], ['zara', 0.0, 4.1], ['vali', 0.95, 3.5], ['malika', -1.6, 2.4], ['ali', 1.65, 2.5]].forEach(([w, x, z], k) => A(w, { expr: ['angry', 'angry', 'stern', 'angry', 'pain'][k], L: k % 2 ? 'hip' : fist(k, 0.7), R: k % 2 ? fist(k, 0.65) : 'point', talk: talk(f + k * 5, 323, 368), headTilt: tilt(f, 7, 0.4, k * 1.7) }, [x, 0.06 * bob(k * 1.3), z])); break;
    case 'stuck': { const T2 = f >= 425, sq = T2 ? 0.7 : 0.9; A('ali', { expr: T2 ? 'dizzy' : f < 395 ? 'nervous' : 'pain', L: 'hold', R: 'hold', headTilt: r1((T2 ? -14 : 0) + 6 * Math.sin(f * 0.55)) }, [0.0, 0.0, 0.72], { sx: sq + 0.04 * Math.sin(f * 0.9), post: (g) => { T.drawProp(g, 'valise', -112, -330 + 8 * Math.sin(f * 0.8), 1.5); T.drawProp(g, 'valise', 118, -300 + 8 * Math.sin(f * 0.8 + 2), 1.4); T.drawProp(g, 'shopb', 6, -190, 1.25); }, pk: 'b' + r1(8 * Math.sin(f * 0.8)) });
      A('malika', { expr: 'angry', L: 'up', R: 'wave', talk: talk(f, 385, 440), headTilt: tilt(f, 6, 0.4) }, [-0.98, 0, 1.6]); A('vali', { expr: 'panic', ...(f > 395 ? { L: 'up', R: 'up' } : { L: 'hang', R: 'hip' }), propR: null, headTilt: tilt(f, 6, 0.5, 2) }, [0.98, 0.05 * bob(), 1.55]); break; }
    case 'easy': ['gul', 'ali', 'zara', 'olim', 'malika', 'vali'].forEach((w, k) => { const t = ramp(f, 446, 489), inn = k % 3 !== 2, z = inn ? lerp(-1.6 - k * 0.9, 3.8 - k * 0.9, t) : lerp(3.0, -3.4, t) + k * 0.1; A(w, { expr: ['laugh', 'grin', 'bliss'][k % 3], ...wk(f, k), ...(k === 0 ? { L: 'up', R: 'wave' } : k === 1 ? { R: 'hang', propR: 'valise' } : {}), headTilt: tilt(f, 5, 0.3, k) }, [[-0.5, 0.5, 1.0, -0.65, 0.55, -1.0][k], 0.04 * bob(k), z]); }); break;
    case 'easy2': ['malika', 'vali', 'ali', 'gul', 'olim', 'zara'].forEach((w, k) => { const t = ramp(f, 490, 539), inn = k % 2 === 0, z = inn ? lerp(2.6 + k * 0.75, -2.2 + k * 0.8, t) : lerp(-2.4 - k * 0.5, 4.2 - k * 0.5, t); A(w, { expr: ['laugh', 'beam', 'grin'][k % 3], ...wk(f, k), ...(k % 3 === 0 ? { L: 'up', R: 'up' } : k === 1 ? { propL: 'shopb', L: 'hang' } : {}), headTilt: tilt(f, 6, 0.4, k) }, [(inn ? -0.75 : 0.75) + 0.12 * Math.sin(k * 2), 0.12 * bob(k), z]); }); A('port', { expr: 'proud', L: 'hip', R: { a: 'wave', b: 'up', t: osc(0.4) } }, [2.05, 0, 1.6]); break;
    case 'laugh': { [['bank', -1.0, 7.3], ['xonim', 1.02, 7.2], ['egasi', -1.75, 8.6], ['olim', 1.8, 8.6]].forEach(([w, x, z], k) => A(w, { expr: 'laugh', ...(k % 2 ? { R: 'point', L: 'hold' } : { L: 'point', R: 'hold' }), headTilt: r1(9 * Math.sin(f * 0.6 + k * 1.4)) }, [-x, 0.09 * bob(k * 1.1), z])); A('memor', { expr: f < 560 ? 'bored' : 'sly', L: 'cross', R: 'cross', headTilt: tilt(f, 3, 0.15) }, [0, 0, 6.6]); break; }
    case 'but': { const t = smooth(ramp(f, 578, 608)), bl = f >= 616, tb = easeOut(ramp(f, 616, 632)); A('egasi', { expr: bl ? 'panic' : 'smile', ...(t < 1 ? wk(f) : {}), ...(bl ? { L: 'up', R: 'up' } : t >= 1 ? { L: 'point', R: 'point' } : {}), headTilt: tilt(f, bl ? 10 : 4, bl ? 0.7 : 0.3) }, [bl ? -0.3 * tb : 0, bl ? 0.5 * Math.sin(tb * Math.PI) : 0, lerp(3.6, 0.55, t) + (bl ? 1.3 * tb : 0)], { roll: bl ? 0.35 * tb : 0, g0: 0 }); break; }
    case 'air': case 'pipe': { const P2 = [['isiq1', -1.75, 1, 0], ['isiq2', 1.75, 2, 1], ['port', -1.75, 4, 2], ['egasi', 1.75, 5, 3], ['usta1', -1.7, 6, 4], ['isiq2', 1.7, 7, 5]]; P2.forEach(([w, x, i, k]) => A(w, { expr: k % 2 ? 'shock' : 'panic', L: 'up', R: 'wave', headTilt: tilt(f, 9, 0.4, k) }, [x + (x > 0 ? -0.15 : 0.15) * Math.abs(Math.sin(f * 0.2 + k)), i * 1.5 + 0.07, 0.35], { s: 0.6, g0: i * 1.5 + 0.07 }));
      const u = smooth(ramp(f, 706, 750)); if (S.id === 'pipe') { const y = f < 744 ? lerp(1.2, 12.3, ramp(f, 712, 744)) : 12.3 + 2.0 * easeOut(ramp(f, 744, 760)); A('bank', { expr: 'panic', L: 'up', R: 'up', headTilt: tilt(f, 10, 0.6), squash: 0 }, [0.1 * Math.sin(f * 0.3), y, 0.72], { s: 0.8, blob: false, roll: 0.35 * Math.sin(f * 0.25), shadow: false }); } break; }
    case 'wind': { const e = (f - 766); A('zara', { expr: 'panic', L: 'up', R: 'wave', headTilt: tilt(f, 9, 0.6) }, [-0.95, 0.05 * bob(), 3.4 - e * 0.025], { roll: 0.2 }); A('olim', { expr: 'pain', L: 'hold', R: 'hold', headTilt: tilt(f, 5, 1.4) }, [0.95 + 0.012 * Math.sin(f * 2.4), 0, 2.9 - e * 0.012], { tint: '#a9d2ff' }); A('vali', { expr: 'panic', L: 'up', R: 'up', headTilt: tilt(f, 9, 0.7) }, [-0.55 + 0.2 * Math.sin(f * 0.2), 0.9 + 0.25 * Math.sin(f * 0.3), lerp(6.0, -1.8, ramp(f, 776, 818))], { roll: -0.9 + 0.3 * Math.sin(f * 0.3), g0: 0 }); break; }
    case 'storm': { A('port', { expr: 'panic', L: 'point', R: 'point', headTilt: tilt(f, 8, 0.8) }, [-1.2, 1.55 + 0.1 * Math.sin(f * 0.6), 4.3], { roll: -1.35 + 0.1 * Math.sin(f * 0.7), g0: 0 }); A('isiq2', { expr: 'pain', L: 'hold', R: 'hold', headTilt: tilt(f, 5, 1.7) }, [0.85 + 0.012 * Math.sin(f * 2.6), 0, 2.4], { tint: '#a9d2ff' }); const t = ramp(f, 832, 868); if (t > 0 && t < 1) A('egasi', { expr: 'shock', L: 'up', R: 'up', headTilt: tilt(f, 10, 0.7) }, [lerp(0.6, -4.4, t) + 1.1 * Math.sin(t * 5), 1.35 + 0.75 * Math.sin(t * Math.PI) - 1.1 * Math.cos(t * 5), lerp(0.4, 3.0, t)], { roll: t * 5, g0: 0 }); break; }
    case 'press': [['egasi', 0.42, -0.5], ['port', 1.15, -0.6]].forEach(([w, x, z], k) => A(w, { expr: k ? 'panic' : 'pain', L: 'wave', R: 'wave', headTilt: tilt(f, 7, 0.6, k) }, [x + 0.02 * Math.sin(f * 1.9), 0, z])); break;
    case 'push': { const fall_ = f >= 1040, h = 0.5 + 0.5 * Math.sin(f * 0.35), z0 = 0.62 + 0.10 * h; [['usta2', 0], ['bank', 1], ['port', 2], ['egasi', 3]].forEach(([w, k]) => { const t = easeOut(ramp(f, 1040 + k * 2, 1052 + k * 2)); A(w, { expr: fall_ ? 'dizzy' : ['pain', 'chomp', 'pain', 'panic'][k], L: 'up', R: fall_ ? 'up' : 'point', walk: fall_ ? null : r1((f * 0.05 + k * 0.3) % 1), headTilt: r1(8 + 5 * Math.sin(f * 0.6 + k)) }, [0.15 - k * 0.42 + 0.02 * Math.sin(f * 2 + k), 0, z0 + k * 0.62 + 0.4 * t], { roll: fall_ ? lerp(-0.3, 1.0, t) : -0.26 - 0.06 * h }); }); break; }
    case 'rev': { const p = revPath(f, 0.4, S); A('zara', { expr: p.u > 1 ? 'bliss' : 'smile', ...wk(f), headTilt: tilt(f, 4, 0.3) }, [p.x, 0, p.z]); const p2 = revPath(f, 1.4, S); A('olim', { expr: p2.u > 0 ? 'smile' : 'nervous', ...wk(f, 2), headTilt: tilt(f, 5, 0.4) }, [p2.x, 0, p2.z]); break; }
    case 'top': ['ali', 'gul', 'vali'].forEach((w, k) => { const p = revPath(f, k - 0.7, S); A(w, { expr: p.u > 0.5 ? 'bliss' : 'smile', ...wk(f, k), headTilt: tilt(f, 5, 0.3, k) }, [p.x * 0.95, 0.04, p.z * 0.95], { s: 0.78, g0: 0.04 }); }); break;
    case 'warm': { globalThis.STEAM = f * 0.3; A('isiq1', { expr: 'bliss', L: 'hip', R: 'holdUp', propR: 'tea', headTilt: tilt(f, 5, 0.16) }, [-0.92, 0, 2.7]); out[out.length - 1].key += f; A('isiq2', { expr: f < 1165 ? 'smile' : 'laugh', L: 'holdUp', propL: 'tea', R: { a: 'hang', b: 'wave', t: osc(0.2) }, headTilt: tilt(f, 5, 0.18, 1) }, [0.95, 0, 2.6]); out[out.length - 1].key += f; const p = revPath(f, -0.9, S); A('malika', { expr: 'bliss', ...wk(f), headTilt: tilt(f, 4, 0.3) }, [-p.x, 0, -p.z]); break; }
    case 'cost': A('bank', { expr: f < 1220 ? 'panic' : 'dizzy', L: 'up', R: 'wave', headTilt: tilt(f, 8, 0.5) }, [-0.1, 0, 1.75]); A('egasi', { expr: 'sad', L: 'chin', R: 'hang', headTilt: tilt(f, 5, 0.2) }, [0.8, 0, 1.5]); break;
    case 'drop': { const j = f >= 1264; A('memor', { expr: f < 1262 ? 'sly' : 'wink', L: 'hip', R: f < 1258 ? 'point' : 'thumb', headTilt: tilt(f, 5, 0.25) }, [-0.68, 0, 1.8]); A('bank', { expr: j ? 'laugh' : 'shock', L: 'up', R: 'up', headTilt: tilt(f, 7, 0.4) }, [0.12, j ? 0.24 * bob() : 0, 1.5]); break; }
  }
  return out; };
const q2 = (x) => Math.round(x * 100) / 100;
export const fxAt = (f, T) => { const S = shotAt(f), X = OX[S.set], out = [];
  const FX = (key, draw, pos, s, extra = {}) => out.push({ key, draw, x: X + pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
  const puff = (a, x, z, s = 1, n = 16, y = 0) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); FX('puff' + t, (p) => { p.g.translate(150, 560); p.g.scale(1.4, 1.4); T.fxPuff(p, t); }, [x, y, z], s); };
  const burst = (a, x, y, z, s, n = 10) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); FX('b' + t, (p) => { p.g.translate(50, 450); T.fxBurst(p, t, '#ffe45c', 12, 60, 240); }, [x, y, z], s); };
  if (S.id === 'open') for (let i = 0; i < 8; i++) puff(i % 3, (i - 3.5) * 1.35, 0.8 + (i % 2) * 0.5, 2.2, 24); 
  if (S.id === 'rip') { for (let i = 0; i < 4; i++) puff(116 + i, (i - 1.5) * 0.9, 0.5, 1.1); for (let i = 0; i < 6; i++) puff(142, (i - 2.5) * 0.75, 0.9 + 0.5 * Math.abs(i - 2.5) * 0.3, 1.4, 17); }
  if (S.id === 'stuck') { puff(425, -0.75, 1.1, 0.9); puff(425, 0.75, 1.1, 0.9); }
  if (S.id === 'pipe') for (let i = 0; i < 4; i++) puff(745 + i * 4, (i - 1.5) * 0.5, 0.4, 1.6, 16, 13.0 + 0.3 * i);
  if (S.id === 'push') { for (const a of [975, 992, 1008, 1024]) puff(a, -0.9, 1.9, 0.6); puff(1046, -0.6, 2.2, 1.5, 18); }
  if (S.id === 'drop') for (let i = 0; i < 4; i++) puff(1262, 0.55 + i * 0.35, 0.6, 1.1, 16);
  if (S.id === 'press') { const q = q2((f % 63) * 0.1), e = smooth(ramp(f, 868, 884)); FX('gp' + f, (p) => T.airGiant(p, 'push', f * 0.35, Math.sin(f * 0.5)), [lerp(-3.4, -1.0, e) + 0.03 * Math.sin(f * 0.5), -0.5, 1.35], 1.65, { order: 2 }); }
  if (S.id === 'push') FX('gq' + f, (p) => T.airGiant(p, 'push', f * 0.35, Math.sin(f * 0.5)), [-0.5, -0.45, -1.3], 1.5, { order: 2 });
  if (S.id === 'warm') FX('gs' + Math.floor(f / 2), (p) => T.airGiant(p, 'sad', f * 0.15), [0.1, -0.2, -2.0], 1.35, { order: 2 });
  if (S.id === 'rev') FX('gr' + Math.floor(f / 2), (p) => T.airGiant(p, 'sad', f * 0.2), [0.98, -0.25, 1.75], 0.75, { order: 2 });
  return out; };
