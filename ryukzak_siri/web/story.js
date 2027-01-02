// "Ryukzak siri": what the diamond leather tab on a backpack is for. 35.58 s, 1068 frames. Word starts (frames) come from transcribe.py
export const FPS = 30, TOTAL = 1068;
export const SHOTS = [
  { id: 'unveil', a: 0, b: 33, set: 'shop' }, { id: 'gleam', a: 34, b: 77, set: 'shop' }, { id: 'front', a: 78, b: 101, set: 'shop' }, { id: 'punch', a: 102, b: 131, set: 'bench' }, { id: 'cut', a: 132, b: 165, set: 'bench' },
  { id: 'tiny', a: 166, b: 193, set: 'shop' }, { id: 'sew', a: 194, b: 220, set: 'macro' }, { id: 'hall', a: 221, b: 249, set: 'hall' }, { id: 'years', a: 250, b: 297, set: 'store' }, { id: 'art', a: 298, b: 356, set: 'museum' },
  { id: 'pig', a: 357, b: 408, set: 'farm' }, { id: 'laugh', a: 409, b: 449, set: 'farm' }, { id: 'crowd', a: 450, b: 493, set: 'stage' }, { id: 'plug', a: 494, b: 562, set: 'home' }, { id: 'back', a: 563, b: 628, set: 'mount' },
  { id: 'cliff', a: 629, b: 661, set: 'cliff' }, { id: 'camp', a: 662, b: 687, set: 'camp' }, { id: 'thread', a: 688, b: 763, set: 'macro' }, { id: 'full', a: 764, b: 806, set: 'mount' }, { id: 'lamp', a: 807, b: 824, set: 'camp' },
  { id: 'rope', a: 825, b: 843, set: 'mount' }, { id: 'wet', a: 844, b: 870, set: 'rain' }, { id: 'tie', a: 871, b: 893, set: 'rain' }, { id: 'walk', a: 894, b: 933, set: 'rain' }, { id: 'inside', a: 934, b: 1023, set: 'inside' },
  { id: 'hands', a: 1024, b: 1046, set: 'mount' }, { id: 'end', a: 1047, b: 1067, set: 'mount' } ];
export const OFF = { shop: 0, bench: 100, macro: 200, hall: 300, store: 400, museum: 500, farm: 600, stage: 700, home: 800, mount: 1000, cliff: 1200, camp: 1400, rain: 1600, inside: 1800 };
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
export const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
export const easeOut = (t) => 1 - Math.pow(1 - clamp(t), 3);
export const back = (t, s = 1.7) => { t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1; };
export const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
export const ramp = (f, a, b) => clamp((f - a) / (b - a));

// ---------- light ----------
const BASE = { az: 112, el: 54, sky: '#dfe6ff', ground: '#a88a8a', hemi: 1.75, sun: '#fff0d2', sunI: 1.75, fog: '#eaf4ff', fogNear: 30, fogFar: 120, skyTop: '#3f80d4', skyHor: '#c3daf2', sat: 1.22, vig: 0.42, shadowExt: 6, bloom: 0.5, ao: 0.5, rim: 0.12 };
const DAY = { fogNear: 40, fogFar: 260, fog: '#cfe6ff', skyTop: '#2f86ea', skyHor: '#d4ecff', sunI: 1.95, shadowExt: 9 };
const LIT = { shop: { sun: '#ffe9c4' }, bench: { az: 130, el: 50, shadowExt: 3, hemi: 1.6 }, macro: { az: 125, el: 48, shadowExt: 4, ao: 0.35, fogNear: 60, fogFar: 200 }, hall: { shadowExt: 7, az: 100, el: 62 }, store: { az: 105 }, museum: { sun: '#ffe3b0', vig: 0.55, el: 58 },
  farm: { ...DAY, az: 120 }, stage: { sky: '#b9a8ff', ground: '#3a2a80', hemi: 1.25, sunI: 2.0, el: 62, az: 95, vig: 0.6 }, home: { sun: '#ffe2b8', az: 110 }, mount: { ...DAY, az: 128, el: 42, sun: '#fff2cf', bloom: 0.6 }, cliff: { ...DAY, az: 118, el: 46 },
  camp: { fogNear: 20, fogFar: 120, fog: '#1d2a6a', skyTop: '#0b1046', skyHor: '#3b3fa0', sky: '#7f92ff', ground: '#4a3a70', hemi: 1.05, sun: '#ffc27a', sunI: 1.5, az: 70, el: 28, vig: 0.6, bloom: 0.9, shadowExt: 8 },
  rain: { fogNear: 9, fogFar: 46, fog: '#8fb0c8', skyTop: '#55708f', skyHor: '#9dbcd2', sky: '#cfe2f5', ground: '#6a7a80', hemi: 1.75, sun: '#e8f2ff', sunI: 1.1, az: 110, el: 60, vig: 0.55, sat: 1.15 }, inside: { az: 105, el: 50, sun: '#ffe6b0', vig: 0.55, fogNear: 60, fogFar: 200, bloom: 0.7 } };
export const lightFor = (S, f) => ({ ...BASE, ...LIT[S.set], ...(S.id === 'back' && f < 590 ? { bloom: 0.6 } : {}) });

// ---------- camera (local to each set) ----------
const CAMS = {
  unveil: [ { f: 0, pos: [-0.25, 1.0, 2.75], look: [0, 1.75, 0], fov: 56, roll: -7 }, { f: 12, pos: [-0.1, 1.15, 3.2], look: [0, 1.62, 0], fov: 54, roll: -2 }, { f: 33, pos: [0.25, 1.3, 3.75], look: [0, 1.6, 0], fov: 52, roll: 2 } ],
  gleam: [ { f: 34, pos: [-0.1, 0.95, 4.3], look: [0.34, 1.25, 0], fov: 50, roll: 4 }, { f: 77, pos: [0.6, 1.35, 4.3], look: [0.34, 1.25, 0], fov: 49, roll: -2 } ],
  front: [ { f: 78, pos: [0.3, 1.4, 3.8], look: [0.3, 1.35, 0], fov: 48, roll: -2 }, { f: 90, pos: [0.3, 1.37, 3.45], look: [0.32, 1.36, 0.3], fov: 46, roll: 1 }, { f: 101, pos: [0.26, 1.36, 3.15], look: [0.3, 1.36, 0.3], fov: 45, roll: 3 } ],
  punch: [ { f: 102, pos: [0.5, 2.5, 2.3], look: [0, 0.1, -0.05], fov: 46, roll: 5 }, { f: 131, pos: [-0.25, 2.9, 2.2], look: [0, 0.05, -0.05], fov: 45, roll: -3 } ],
  cut: [ { f: 132, pos: [-0.3, 2.9, 2.2], look: [0, 0.05, -0.05], fov: 45, roll: -3 }, { f: 148, pos: [0, 2.9, 2.6], look: [0, 0.15, -0.35], fov: 46, roll: 1 }, { f: 165, pos: [0.2, 2.7, 2.7], look: [0, 0.2, -0.4], fov: 45, roll: 3 } ],
  tiny: [ { f: 166, pos: [0.2, 1.45, 4.2], look: [0, 1.42, 1.5], fov: 48, roll: 3 }, { f: 193, pos: [-0.05, 1.5, 3.75], look: [0.02, 1.44, 1.5], fov: 46, roll: -2 } ],
  sew: [ { f: 194, pos: [-0.5, 0.35, 3.9], look: [0, 0, 0], fov: 44, roll: -5 }, { f: 220, pos: [0.3, -0.15, 4.5], look: [0, 0.02, 0], fov: 44, roll: 3 } ],
  hall: [ { f: 221, pos: [0.35, 1.1, 5.6], look: [0, 1.25, 0], fov: 50, roll: 4 }, { f: 249, pos: [-0.15, 1.3, 4.4], look: [0, 1.25, -1.5], fov: 50, roll: -1 } ],
  years: [ { f: 250, pos: [0.5, 1.2, 5.5], look: [0, 1.4, 0], fov: 50, roll: 3 }, { f: 297, pos: [-0.2, 1.4, 5.1], look: [0, 1.5, 0], fov: 50, roll: -2 } ],
  art: [ { f: 298, pos: [-0.5, 1.3, 5.7], look: [0, 1.6, 0], fov: 50, roll: -3 }, { f: 326, pos: [0, 1.5, 5.3], look: [0, 1.6, 0], fov: 50, roll: 0 }, { f: 356, pos: [0.15, 1.55, 5.2], look: [0, 1.6, 0], fov: 50, roll: 2 } ],
  pig: [ { f: 357, pos: [-0.25, 1.25, 4.6], look: [0.05, 1.15, 0], fov: 46, roll: -3 }, { f: 384, pos: [0.05, 1.25, 4.5], look: [0.06, 1.15, 0], fov: 46, roll: 0 }, { f: 396, pos: [0.05, 1.15, 4.6], look: [0.06, 1.1, 0], fov: 44, roll: 2 }, { f: 408, pos: [0.08, 1.15, 4.4], look: [0.06, 1.1, 0], fov: 44, roll: 3 } ],
  laugh: [ { f: 409, pos: [0.4, 1.0, 4.0], look: [0, 1.3, 0], fov: 50, roll: 4 }, { f: 449, pos: [-0.2, 1.3, 4.7], look: [0, 1.35, 0], fov: 49, roll: -2 } ],
  crowd: [ { f: 450, pos: [0.4, 0.8, 5.8], look: [0, 1.9, 0], fov: 52, roll: 4 }, { f: 493, pos: [-0.3, 1.2, 5.8], look: [0, 1.85, 0], fov: 50, roll: -3 } ],
  plug: [ { f: 494, pos: [-0.3, 1.15, 4.4], look: [0.1, 1.2, 0], fov: 48, roll: -2 }, { f: 524, pos: [-0.02, 1.3, 3.75], look: [0.1, 1.25, 0.2], fov: 46, roll: 2 }, { f: 532, pos: [0, 1.25, 4.3], look: [0.05, 1.3, 0.2], fov: 50, roll: -3 }, { f: 562, pos: [0.15, 1.35, 4.3], look: [0.2, 1.3, 0.2], fov: 48, roll: 1 } ],
  back: [ { f: 563, pos: [0, 1.08, 0.95], look: [0, 1.065, 0], fov: 40, roll: -6 }, { f: 582, pos: [0, 1.1, 1.15], look: [0, 1.065, 0], fov: 42, roll: 0 }, { f: 606, pos: [0.5, 2.0, 5.9], look: [0, 1.75, -1], fov: 52, roll: 2 }, { f: 628, pos: [0.3, 2.2, 6.6], look: [0, 1.95, -1], fov: 52, roll: 0 } ],
  cliff: [ { f: 629, pos: [0.9, 0.5, 4.4], look: [0.2, 2.0, 0], fov: 54, roll: -8 }, { f: 661, pos: [0.3, 1.6, 5.0], look: [0.2, 2.5, 0], fov: 54, roll: -2 } ],
  camp: [ { f: 662, pos: [0.4, 1.15, 3.9], look: [0.05, 1.3, 0], fov: 50, roll: 3 }, { f: 687, pos: [0.05, 1.4, 3.3], look: [0.05, 1.42, 0], fov: 49, roll: -1 } ],
  thread: [ { f: 688, pos: [0.7, 0.15, 3.6], look: [0, 0, 0], fov: 46, roll: 5 }, { f: 724, pos: [0.2, -0.35, 2.9], look: [0, 0, 0.1], fov: 46, roll: 0 }, { f: 748, pos: [-0.5, 0.05, 3.3], look: [0, 0, 0.1], fov: 46, roll: -3 }, { f: 763, pos: [0, 0, 4.1], look: [0, -0.05, 0], fov: 46, roll: 2 } ],
  full: [ { f: 764, pos: [-0.4, 1.1, 4.9], look: [0, 1.45, 0], fov: 50, roll: -3 }, { f: 790, pos: [0.1, 1.2, 4.5], look: [0, 1.5, 0], fov: 50, roll: 1 }, { f: 806, pos: [0.2, 1.2, 5.3], look: [0, 1.7, 0], fov: 52, roll: 3 } ],
  rel: [ { f: 0, pos: [0.35, 1.28, 2.55], look: [0.02, 1.16, 0], fov: 46, roll: 3 }, { f: 22, pos: [0.1, 1.2, 2.15], look: [0, 1.12, 0], fov: 46, roll: -2 } ],
  wet: [ { f: 844, pos: [0.5, 1.1, 4.0], look: [0.16, 1.15, 0], fov: 50, roll: 3 }, { f: 870, pos: [0.14, 1.25, 3.4], look: [0.16, 1.2, 0], fov: 50, roll: -2 } ],
  walk: [ { f: 894, pos: [0.3, 0.85, 3.0], look: [0, 1.15, 0], fov: 50, roll: 3 }, { f: 933, pos: [-0.25, 1.35, 4.0], look: [0, 1.2, -1], fov: 50, roll: -2 } ],
  inside: [ { f: 934, pos: [0.5, 2.1, 9.0], look: [0.1, 1.9, 0], fov: 50, roll: 3 }, { f: 962, pos: [0, 1.75, 5.6], look: [0, 1.7, 0], fov: 46, roll: 0 }, { f: 1023, pos: [-0.1, 1.6, 5.1], look: [0, 1.55, 0], fov: 46, roll: -2 } ],
  hands: [ { f: 1024, pos: [0.3, 1.05, 3.6], look: [0, 1.45, 0], fov: 50, roll: 4 }, { f: 1046, pos: [0, 1.3, 3.7], look: [0, 1.5, 0], fov: 50, roll: -1 } ],
  end: [ { f: 1047, pos: [-0.2, 1.1, 3.9], look: [0, 1.4, 0], fov: 50, roll: -3 }, { f: 1067, pos: [0.1, 1.35, 4.7], look: [0, 1.7, -0.6], fov: 52, roll: 1 } ] };
const FOCUS = { unveil: [0, 1.4, 0.3], gleam: [0.2, 1.2, 0.2], front: [0, 1.3, 0.3], punch: [0, 0, 0], cut: [0, 0, 0], tiny: [0, 1.4, 1.5], sew: [0, 0, 0.1], hall: [0, 1, 0], years: [0, 1, 0.3], art: [0, 1.5, 0], pig: [0, 1.1, 0.4], laugh: [0, 1.2, 0.3], crowd: [0, 1.2, 0.6], plug: [0, 1.2, 0.3], back: [0, 1.1, 0.2], cliff: [0, 2, 0], camp: [0, 1.3, 0.4], thread: [0, 0, 0.1], full: [0, 1.2, 0.2], lamp: [0, 1.1, 0.2], rope: [0, 1.1, 0.2], wet: [0, 1.2, 0], tie: [0, 1.1, 0.2], walk: [0, 1.1, 0], inside: [0, 1.4, 0], hands: [0, 1.4, 0], end: [0, 1.3, 0] };
const KICKS = [[9, 0.05], [102, 0.05], [115, 0.05], [134, 0.02], [139, 0.02], [144, 0.02], [149, 0.02], [197, 0.03], [328, 0.015], [335, 0.015], [342, 0.015], [370, 0.03], [421, 0.03], [527, 0.05], [757, 0.03], [772, 0.02], [782, 0.02], [792, 0.05], [809, 0.02], [828, 0.025], [875, 0.025], [1033, 0.03]].map(([f, a]) => ({ f, a }));
const keyed = (K, f) => {
  if (f <= K[0].f) return { ...K[0] };
  if (f >= K[K.length - 1].f) return { ...K[K.length - 1] };
  for (let i = 0; i < K.length - 1; i++) if (f >= K[i].f && f <= K[i + 1].f) {
    const t = smooth((f - K[i].f) / (K[i + 1].f - K[i].f)), a = K[i], b = K[i + 1];
    return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll || 0, b.roll || 0, t) };
  }
};
/** how far (in -z) the walkers have gone; the camera and the walkers share it */
export const trekZ = (S, f) => (S.id === 'back' ? -0.022 * Math.max(0, f - 563) : S.id === 'walk' ? -0.03 * (f - 894) : S.id === 'hall' ? -0.03 * (f - 221) : S.id === 'end' ? -0.012 * (f - 1047) : 0);
export const camAt = (f) => { const S = shotAt(f), ox = OFF[S.set], z = trekZ(S, f); let c = ['lamp', 'rope', 'tie'].includes(S.id) ? keyed(CAMS.rel, f - S.a) : keyed(CAMS[S.id], f);
  c.pos = [c.pos[0] + ox + 0.012 * Math.sin(f * 0.13), c.pos[1] + 0.010 * Math.sin(f * 0.17 + 1), c.pos[2] + z]; c.look = [c.look[0] + ox, c.look[1], c.look[2] + z]; c.roll = c.roll || 0;
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 8 && k.f >= S.a) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 8); c.look = [c.look[0], c.look[1] + s * 2, c.look[2]]; c.roll += s * 22; } }
  c.flash = Math.max(f >= 527 && f < 536 ? (Math.floor((f - 527) / 2) % 2 ? 0.04 : 0.18) * (1 - (f - 527) / 9) : 0, ...SHOTS.slice(1).map((s) => (f >= s.a && f < s.a + 2 ? 0.07 * (1 - (f - s.a) / 2) : 0)));
  const F = FOCUS[S.id]; c.F = [F[0] + ox, F[1], F[2] + z]; c.shadowAt = [F[0] + ox, 0, F[2] + z]; return c; };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f); return { focus: dist(C.pos, C.F), cinf: ['bench', 'macro', 'inside', 'cliff', 'stage'].includes(S.set) ? 0 : ['mount', 'farm'].includes(S.set) ? 5 : 9, near: 0.12 }; };

// ---------- cast (all new) ----------
const CAST = {
  dizayner: { outfit: 'atelier', top: '#2fb5a8', hat: 'beret', hatCol: '#ffb71a', hair: '#5a2f6a', glasses: 'round' },
  laylo: { outfit: 'jersey', top: '#fff4dc', stripe: '#ff6f9c', hairStyle: 'pigtails', hair: '#b5532a' }, temur: { outfit: 'puffer', top: '#3f8bf0', hat: 'headphones', hatCol: '#ffd23f', hair: '#2a1f24' }, zara: { outfit: 'stripes', top: '#ffffff', stripe: '#2fb56a', hairStyle: 'bun', hair: '#2b1d3a' },
  xonim: { outfit: 'dress', top: '#9b4fe0', hat: 'sunhat', hair: '#e0a050' }, afandi: { outfit: 'puffer', top: '#ff8a1f', hat: 'flatcap', hatCol: '#7a5a3a', moustache: '#5a3a24' },
  fermer: { outfit: 'plaid', top: '#e24a3a', hat: 'flatcap', hatCol: '#c9a05c', moustache: '#c98a3c' }, uykuchi: { outfit: 'stripes', top: '#fff6dc', stripe: '#3f6fe0', hat: 'nightcap', hair: '#7a4a24' }, kuygan: { outfit: 'stripes', top: '#fff6dc', stripe: '#3f6fe0', hairStyle: 'spiky', hair: '#1a1418' },
  sayyoh: { outfit: 'hiker', top: '#2f8fd8', hat: 'bucket', hatCol: '#3f9e5a', hair: '#4a2a1a', straps: '#a81e34' }, sayyoh2: { outfit: 'hiker', top: '#ffb020', pants: '#5a7a4a', scarf: '#7a4fe0', hairStyle: 'pigtails', hair: '#8a3a1a', straps: '#0f6f78' }, sayyoh3: { outfit: 'hiker', top: '#8a5fe0', pants: '#4a5070', scarf: '#ffd23f', hat: 'beanie', hatCol: '#ff6a3d', hair: '#2a1f24', straps: '#d17f0c' },
  alp: { outfit: 'puffer', top: '#ff5a2e', harness: '#ffd23f', hat: 'climb', hatCol: '#ffd023', hair: '#3a2a22' }, alp2: { outfit: 'puffer', top: '#22a8d8', harness: '#ff5a8a', hat: 'climb', hatCol: '#ff5a4d', hair: '#c98a3c' },
  ustoz: { outfit: 'puffer', top: '#4f8f4a', hat: 'beanie', hatCol: '#d9402e', beard: '#f2efe8', hair: '#f2efe8' },
};
const BARE = { ...CAST.sayyoh, shoes: '#ffd9b8' };
const blinkAt = (f, seed) => ((f + seed * 13) % (38 + (seed * 17) % 31) < 4 ? 1 : 0);
const CS = 1.25, MPU = CS * 2.25 / 1000;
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
const walk = (f, k = 0, o = {}) => mo('Walking', f * 1.35 + k * 11, { amp: 1.5, ...o });
const tilt = (f, a, w, k = 0) => r1(a * Math.sin(f * w + k));
const osc = (f, w, k = 0) => r1(0.5 + 0.5 * Math.sin(f * w + k)), sw = (a, b, t) => ({ a, b, t });

/** both hands thrown wide and waving: nothing left to carry */
const freeArms = (f) => { const e = back(ramp(f, 1031, 1038)), a = (s, k) => { const u = (18 - 30 * e) * Math.PI / 180, w = (-62 + 24 * Math.sin(f * 0.55 + k)) * Math.PI / 180; return { mo: [[r1(s * 86 * Math.cos(u)), r1(86 * Math.sin(u))], [r1(s * 84 * Math.cos(w)), r1(84 * Math.sin(w))]], front: true }; }; return { L: a(-1, 0), R: a(1, 1.5) }; };
/** squash of the overstuffed bag: the hiker stamps on it twice, then it bursts */
export const stuffQ = (f) => { const b = [772, 782].reduce((s, c) => s + (f >= c && f < c + 9 ? 0.2 * Math.sin((f - c) / 9 * Math.PI) : 0), 0); return f < 790 ? b : -0.10 * Math.exp(-(f - 790) / 6) * Math.cos((f - 790) * 0.9); };
export const actorsAt = (f, T) => {
  const S = shotAt(f), out = [], ox = OFF[S.set], tz = trekZ(S, f);
  const A = (who, opts, pos, extra = {}) => { const o = { blink: blinkAt(f, who.length * 7), ...opts }, cy = extra.cy ?? 975, cast = extra.cast || CAST[who], { pack, ...ex } = extra;
    const r = o.mo ? o.mo.root : [0, 0], ln = o.mo && o.mo.lean ? o.mo.lean * Math.PI / 180 : 0;
    out.push({ key: who + JSON.stringify(o) + cy + (extra.pk || ''), draw: (p) => { const g = p.g; g.save(); g.translate(300, cy); g.scale(CS, CS); if (extra.pre) extra.pre(g); T.rick(g, cast, o); if (extra.post) extra.post(g); g.restore(); }, x: pos[0] + ox, y: pos[1], z: pos[2] + tz, ground: extra.g0 ?? 0, ...ex,
      pack: pack ? { ...pack, dx: r[0] * MPU + 0.33 * Math.sin(ln), dy: -r[1] * MPU, rz: -ln } : null }); };
  const bob = (k = 0) => Math.abs(Math.sin(f * 0.4 + k));
  switch (S.id) {
    case 'unveil': { const t = ramp(f, 0, 9), y = f < 9 ? 1.02 + 0.55 * (1 - t * t) : 1.02 + 0.07 * Math.abs(Math.sin((f - 9) * 0.35)) * Math.exp(-(f - 9) / 14);
      A('dizayner', { expr: f < 9 ? 'hungry' : f < 24 ? 'laugh' : 'proud', R: f < 9 ? 'up' : sw('up', 'wave', osc(f, 0.3)), propR: 'bigneedle', L: f < 9 ? 'wave' : sw('wave', 'up', osc(f, 0.35, 1)), headTilt: tilt(f, 7, 0.3) }, [0, y, -0.62], { blob: false }); break; }
    case 'gleam': A('dizayner', { expr: f < 58 ? 'bliss' : 'proud', L: sw('wave', 'point', osc(f, 0.55)), propL: 'cloth', R: 'hip', look: -0.8, headTilt: tilt(f, 6, 0.27) }, [0.98, 0, 0.25]); break;
    case 'front': A('dizayner', { expr: f < 89 ? 'think' : 'grin', L: f < 86 ? 'hang' : 'point', R: 'hip', look: -1, headTilt: r1(-6 + 3 * Math.sin(f * 0.3)) }, [lerp(1.1, 0.72, easeOut(ramp(f, 78, 90))), 0.05, 0.55], { g0: 0 }); break;
    case 'tiny': A('dizayner', { expr: f < 182 ? 'hungry' : 'proud', R: sw('holdUp', 'point', 0.45), propR: 'tab', L: sw('holdUp', 'point', r1(0.35 + 0.15 * osc(f, 0.18))), propL: 'lens', look: 0.8, headTilt: tilt(f, 5, 0.22) }, [0, 0, 1.6]); break;
    case 'hall': { A('temur', { expr: 'laugh', ...walk(f), R: 'hang' }, [-0.58, 0, 0.5], { pack: { c: 'teal' } }); A('laylo', { expr: f < 236 ? 'smile' : 'shock', ...walk(f, 1, { noL: true }), L: f < 232 ? 'hang' : 'point' }, [0.1, 0, 0], { pack: { c: 'hero' } }); A('zara', { expr: 'beam', ...walk(f, 2) }, [0.6, 0, 0.7], { pack: { c: 'yellow' } }); A('afandi', { expr: 'smile', ...walk(f, 3) }, [-0.5, 0, -2.6], { cast: { outfit: 'hoodie', top: '#ff6fa8', hairStyle: 'curly', hair: '#e2703a' }, pack: { c: 'purple' } }); break; }
    case 'years': A('xonim', { expr: f < 272 ? 'smile' : 'think', R: 'point', L: 'hip', look: 0.8, headTilt: tilt(f, 6, 0.16) }, [-0.82, 0, 0.35]); A('afandi', { expr: f < 276 ? 'think' : 'bored', L: 'hang', R: 'chin', look: -0.8, headTilt: tilt(f, 6, 0.14, 2) }, [0.82, 0, 0.35]); break;
    case 'art': { const w = f < 328; A('xonim', { expr: w ? 'think' : 'hungry', R: w ? 'chin' : sw('wave', 'up', osc(f, 0.35)), L: 'hip', look: 0.8, headTilt: w ? r1(12 * smooth(ramp(f, 300, 314))) : tilt(f, 6, 0.3) }, [-0.78, 0, 0.9]); A('temur', { expr: w ? 'stern' : 'laugh', ...(w ? { L: 'chin', R: 'hip' } : mo('Shrugging', (f - 328) * 1.1)), look: -0.7, headTilt: w ? r1(-12 * smooth(ramp(f, 306, 320))) : tilt(f, 6, 0.3, 1) }, [0.8, 0, 0.9]); break; }
    case 'pig': A('fermer', { expr: f < 370 ? 'bored' : 'shock', L: 'hip', R: f < 370 ? 'hang' : 'wave', headTilt: tilt(f, 5, 0.2) }, [0.75, 0, -1.9]); break;
    case 'laugh': { A('fermer', { expr: 'laugh', ...mo('Laughing', (f - 409) * 1.5), look: 0.5 }, [-0.78, 0.28 + 0.03 * bob(), -0.55]); A('laylo', { expr: 'laugh', L: 'point', R: 'mouth', headTilt: tilt(f, 8, 0.45) }, [0.8, 0.28 + 0.05 * bob(1), -0.5]); break; }
    case 'crowd': [['xonim', -0.86, 0.9, 0], ['afandi', 0.88, 0.9, 8], ['temur', -0.34, 0.1, 4], ['zara', 0.36, 0.1, 12]].forEach(([w, x, z, d], k) => { A(w, { expr: f < 470 ? ['think', 'bored', 'think', 'nervous', 'think'][k] : ['shock', 'nervous', 'think', 'shock', 'nervous'][k], ...(f < 462 + d ? { L: 'hip', R: 'chin' } : mo('Shrugging', (f - 462 - d) * 1.3, { once: true })), look: r1(0.6 * Math.sin(f * 0.15 + k * 2)), headTilt: tilt(f, 8, 0.16, k * 1.4) }, [x, 0, z]); }); break;
    case 'plug': { const go = easeOut(ramp(f, 494, 508)), poke = f >= 508 && f < 527 ? 0.07 * Math.abs(Math.sin((f - 508) * 0.5)) : 0, z = f >= 527 && f < 541, post = f >= 541, sh = z ? (f % 2 ? 0.03 : -0.03) : 0;
      if (f < 541) A('uykuchi', { expr: z ? 'pain' : f < 512 ? 'think' : 'grin', R: 'point', propR: 'plug', L: z ? 'up' : 'hip', look: 0.8, headTilt: z ? (f % 2 ? 9 : -9) : tilt(f, 5, 0.22) }, [lerp(1.15, 0.47, go) + poke + sh, z ? 0.1 : 0, 0.45], { flip: true, g0: 0, cast: z ? CAST.kuygan : CAST.uykuchi, tint: z && f % 2 ? '#ffe98a' : '#ffffff' });
      else A('kuygan', { expr: f < 550 ? 'dizzy' : 'nervous', ...mo('Shrugging', (f - 541) * 1.5, { once: true }), headTilt: tilt(f, 7, 0.25) }, [0.55, 0, 0.45], { tint: '#6f6468' }); if (post) { globalThis.SPIN = -f * 0.35; out[out.length - 1].key += f; } break; }
    case 'back': { A('sayyoh', { expr: 'smile', ...walk(f) }, [0, 0, 0], { pack: { c: 'hero' } }); A('sayyoh2', { expr: 'beam', ...walk(f, 1, { noR: true }), R: f > 604 ? 'up' : 'hang' }, [-0.9, 0, -1.3], { pack: { c: 'teal' } }); A('sayyoh3', { expr: 'laugh', ...walk(f, 2, { noR: true }), R: f > 610 ? 'point' : 'hang' }, [0.85, 0, -2.0], { pack: { c: 'yellow' } }); break; }
    case 'cliff': { const c = (k) => { const t = (f - 629) * 0.085 + k; return { L: sw('up', 'point', r1(0.5 + 0.5 * Math.sin(t * 2))), R: sw('up', 'point', r1(0.5 - 0.5 * Math.sin(t * 2))), mo: { root: [0, 0], lean: r1(5 * Math.sin(t * 2)), legs: [[[r1(-34 - 10 * Math.sin(t * 2)), r1(92 + 24 * Math.sin(t * 2))], [14, r1(108 + 20 * Math.sin(t * 2))]], [[r1(34 - 10 * Math.sin(t * 2)), r1(92 - 24 * Math.sin(t * 2))], [-14, r1(108 - 20 * Math.sin(t * 2))]]] } }; };
      const u = (f - 629) / 32; A('alp', { expr: 'grin', ...c(0), headTilt: tilt(f, 6, 0.2) }, [-0.28, 1.75 + 0.55 * u, 0.12], { blob: false, pack: { c: 'hero' } }); A('alp2', { expr: f < 645 ? 'pain' : 'beam', ...c(1.4), headTilt: tilt(f, 6, 0.24, 1) }, [0.42, 0.1 + 0.5 * u, 0.16], { blob: false, pack: { c: 'blue' } }); break; }
    case 'camp': A('ustoz', { expr: f < 670 ? 'think' : 'hungry', R: f < 670 ? 'holdUp' : sw('holdUp', 'up', r1(back(ramp(f, 670, 678)))), propR: 'tab', L: f < 670 ? 'chin' : sw('wave', 'up', osc(f, 0.4)), look: 0.8, headTilt: tilt(f, 6, 0.25) }, [-0.15, f < 670 ? 0 : 0.12 * Math.abs(Math.sin((f - 670) * 0.35)), 0.5], { g0: 0 }); break;
    case 'full': { const q = stuffQ(f), fly = f >= 790 ? easeOut(ramp(f, 790, 800)) : 0, hop = [772, 782].reduce((m, c) => (f >= c - 8 && f < c ? Math.max(m, 0.35 * Math.sin((f - c + 8) / 8 * Math.PI)) : m), 0);
      A('sayyoh', { expr: f < 790 ? 'pain' : 'shock', L: f < 790 ? sw('wave', 'up', osc(f, 0.6)) : 'up', R: f < 790 ? sw('up', 'wave', osc(f, 0.6)) : 'up', headTilt: tilt(f, 8, 0.5) }, [0.02, 1.2 * (1 - q) + hop + 0.75 * Math.sin(fly * 2.2), -0.28], { blob: false, tintless: 1 }); break; }
    case 'lamp': case 'rope': case 'tie': { const h = { lamp: ['lantern', 809], rope: ['rope', 828], tie: ['boots', 875] }[S.id]; A('sayyoh', { expr: f < h[1] ? 'think' : 'grin', L: f < h[1] ? 'hip' : 'hang', R: f < h[1] ? 'hip' : 'thumb', headTilt: tilt(f, 5, 0.25) }, [0, 0, 0], { cast: S.id === 'tie' ? BARE : CAST.sayyoh, pack: { c: 'hero', hang: h[0], at: h[1] } }); break; }
    case 'wet': A('sayyoh', { expr: f < 854 ? 'shock' : 'sad', R: sw('holdUp', 'point', 0.75), propR: 'wetboots', L: f < 860 ? 'wave' : 'chin', look: 0.7, headTilt: tilt(f, 7, 0.3) }, [0, 0, 0], { cast: BARE }); break;
    case 'walk': A('sayyoh', { expr: 'beam', ...walk(f) }, [0, 0, 0], { cast: BARE, pack: { c: 'hero', hang: 'boots', at: 0, sway: 1 } }); break;
    case 'inside': { const ok = f >= 996; A('sayyoh', { expr: f < 958 ? 'smile' : f < 996 ? 'bliss' : 'wink', ...(ok ? { R: 'thumb', L: 'hip' } : { L: sw('hold', 'hip', osc(f, 0.2)), R: sw('wave', 'up', osc(f, 0.25)) }), headTilt: tilt(f, 6, 0.2) }, [0.02, 0.62 + (ok ? 0.06 * bob() : 0), 0.35], { s: 0.86, g0: 0.62, cast: { ...CAST.sayyoh, straps: null } }); break; }
    case 'hands': { const j = f >= 1033; A('sayyoh', { expr: j ? 'laugh' : 'smile', ...(j ? freeArms(f) : { L: 'hold', R: 'hold' }), headTilt: tilt(f, 8, 0.4) }, [0, j ? 0.22 * Math.abs(Math.sin((f - 1033) * 0.3)) : 0, 0], { pack: { c: 'hero', behind: 1 }, g0: 0 }); break; }
    case 'end': { const y = 0.14 * bob(); A('sayyoh', { expr: 'laugh', L: sw('up', 'wave', osc(f, 0.5)), R: sw('up', 'wave', osc(f, 0.5, 2)), headTilt: tilt(f, 7, 0.35) }, [0, y, 0], { pack: { c: 'hero', hang: 'boots', at: 0, sway: 1 }, g0: 0 }); A('sayyoh2', { expr: 'beam', L: 'up', R: sw('up', 'wave', osc(f, 0.5, 1)), headTilt: tilt(f, 7, 0.35, 1) }, [-0.85, 0.14 * bob(1), -0.8], { pack: { c: 'teal', hang: 'rope', at: 0, sway: 1 }, g0: 0 }); A('sayyoh3', { expr: 'laugh', L: sw('up', 'wave', osc(f, 0.5, 2)), R: 'up', headTilt: tilt(f, 7, 0.35, 2) }, [0.85, 0.14 * bob(2), -0.8], { pack: { c: 'yellow', hang: 'lantern', at: 0, sway: 1 }, g0: 0 }); break; }
  }
  return out; };

// ---------- 2D effects ----------
const q2 = (x) => Math.round(x * 100) / 100;
export const fxAt = (f, T) => { const S = shotAt(f), out = [], ox = OFF[S.set];
  const FX = (key, draw, pos, s, extra = {}) => out.push({ key, draw, x: pos[0] + ox, y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 6, ...extra });
  const puff = (a, x, y, z, s = 1, n = 16) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); FX('puff' + t, (p) => { p.g.translate(150, 560); p.g.scale(1.4, 1.4); T.fxPuff(p, t); }, [x, y, z], s); };
  // centred burst / star: y is the centre (card canvas centre is ~1.07 m above its origin at s = 1)
  const burst = (a, x, y, z, s, n = 10, col = '#ffe45c') => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); FX('b' + t + col, (p) => { p.g.translate(50, 250); T.fxBurst(p, t, col, 12, 60, 240); }, [x, y - 1.07 * s, z], s); };
  const star = (a, x, y, z, s, n = 14, col = '#ffffff') => { if (f < a || f >= a + n) return; const t = q2((f - a) / n), k = Math.sin(t * Math.PI); FX('st' + t + col, (p) => { const g = p.g; g.translate(300, 500); g.rotate(t * 0.8); g.beginPath(); for (let i = 0; i < 8; i++) { const r = (i % 2 ? 34 : 190) * k, an = i * Math.PI / 4; g.lineTo(Math.cos(an) * r, Math.sin(an) * r); } g.closePath(); g.fillStyle = col; g.strokeStyle = '#2b1f1c'; g.lineWidth = 11; g.lineJoin = 'round'; g.stroke(); g.fill(); }, [x, y - 1.07 * s, z], s); };
  const drops = (a, b, x, y, z, s, n = 5) => { if (f < a || f > b) return; FX('dr' + f, (p) => { const g = p.g; g.translate(300, 500); for (let i = 0; i < n; i++) { const u = ((f * 0.07 + i / n) % 1), yy = 420 * u * u, xx = (i % 2 ? 46 : -46) + 14 * Math.sin(i * 2.4); g.beginPath(); g.moveTo(xx, yy - 34); g.quadraticCurveTo(xx + 20, yy, xx, yy + 14); g.quadraticCurveTo(xx - 20, yy, xx, yy - 34); g.fillStyle = '#8fdcff'; g.strokeStyle = '#2b1f1c'; g.lineWidth = 7; g.stroke(); g.fill(); } }, [x, y - 1.07 * s, z], s); };
  if (S.id === 'unveil') { burst(8, 0, 1.9, -0.95, 2.6, 14); puff(9, -0.55, 0.3, 0.9, 0.9); puff(9, 0.55, 0.3, 0.9, 0.9); star(16, -0.45, 1.75, 0.7, 0.3); star(22, 0.5, 1.5, 0.7, 0.26); }
  if (S.id === 'gleam') { [[38, -0.42, 1.65], [48, 0.45, 1.75], [56, -0.3, 0.9], [64, 0.35, 1.25], [70, -0.45, 1.5]].forEach(([a, x, y]) => star(a, x, y, 0.75, 0.3)); }
  if (S.id === 'front') burst(89, 0, 1.35, 0.5, 0.35, 9, '#ffffff');
  if (S.id === 'punch') { burst(102, -0.24, 0.25, 0.5, 0.8, 9); burst(115, 0.24, 0.25, 0.5, 0.8, 9); }
  if (S.id === 'cut') { burst(151, 0, 0.9, -0.6, 0.55, 10, '#bff4ff'); star(155, 0.45, 1.1, -0.2, 0.28); star(160, -0.4, 0.95, -0.2, 0.24); }
  if (S.id === 'tiny') { star(182, 0.3, 1.5, 1.8, 0.16); star(187, 0.42, 1.3, 1.8, 0.12); }
  if (S.id === 'sew') { puff(197, -0.8, -0.9, 0.5, 1.2, 12); puff(197, 0.8, -0.9, 0.5, 1.2, 12); star(214, 0.6, 0.5, 0.5, 0.35, 12); }
  if (S.id === 'art') [[328, 0, 2.15], [335, -0.2, 1.6], [342, 0.22, 1.45]].forEach(([a, x, y]) => burst(a, x, y, 0.55, 0.45, 9));
  if (S.id === 'pig') { puff(370, 0.45, 0.35, 0.9, 1.0); burst(370, 0.45, 1.0, 0.0, 1.1, 9); }
  if (S.id === 'laugh') burst(421, 0, 1.2, 0.0, 1.5, 11);
  if (S.id === 'plug') { for (const a of [527, 531, 535]) burst(a, -0.32 + (a % 3) * 0.06, 1.2, 0.75, 0.75, 8, '#fff27a'); for (let i = 0; i < 4; i++) puff(541 + i * 5, 0.55 + (i % 2 ? 0.14 : -0.14), 1.7, 0.5, 0.6, 16); }
  if (S.id === 'camp') burst(670, 0.17, 1.85, 0.35, 1.0, 14, '#ffd84a');
  if (S.id === 'thread') { burst(709, -0.2, 0, 0.55, 0.55, 8, '#ffffff'); burst(714, 0.2, 0, 0.55, 0.55, 8, '#ffffff'); star(757, -0.55, 0.45, 0.7, 0.35); star(757, 0.55, -0.5, 0.7, 0.35); }
  if (S.id === 'full') { puff(772, -0.5, 0, 0.7, 0.8); puff(782, 0.5, 0, 0.7, 0.8); burst(790, 0, 1.6, 0.4, 1.5, 11); }
  if (S.id === 'lamp') burst(809, 0.07, 1.1, 0.5, 0.6, 8);
  if (S.id === 'rope') burst(828, 0.07, 1.1, 0.5, 0.6, 8);
  if (S.id === 'tie') burst(875, 0.07, 1.1, 0.5, 0.6, 8);
  if (S.id === 'wet') drops(844, 870, 0.47, 0.95, 0.25, 0.55, 6);
  if (S.id === 'tie') drops(877, 893, 0, 0.62, 0.75, 0.42, 5);
  if (S.id === 'walk') { const z = trekZ(S, f); drops(894, 933, 0, 0.62, 0.75 + z, 0.42, 5); }
  if (S.id === 'inside') [[980, -0.62, 1.75], [986, 0.6, 1.55], [992, -0.5, 1.15], [1000, 0.68, 2.2], [1008, -0.7, 2.1]].forEach(([a, x, y]) => star(a, x, y, 0.75, 0.26));
  if (S.id === 'hands') burst(1033, 0, 1.9, -0.5, 1.9, 12);
  return out; };
