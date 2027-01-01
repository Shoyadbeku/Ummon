// "Pichoq siri": why kitchen knives have little oval hollows. 35.04 s, 1052 frames. Word times (seconds) are in words.json
import * as THREE from './lib/three.module.js';
export const FPS = 30, TOTAL = 1052;
export const SHOTS = [
  { id: 'open', a: 0, b: 42, set: 'forge' }, { id: 'mirror', a: 43, b: 95, set: 'forge' }, { id: 'dimples', a: 96, b: 184, set: 'forge' }, { id: 'demand', a: 185, b: 217, set: 'forge' },
  { id: 'chefs', a: 218, b: 280, set: 'kit' }, { id: 'smooth', a: 281, b: 337, set: 'kit' }, { id: 'cuts', a: 338, b: 387, set: 'kit' }, { id: 'weak', a: 388, b: 453, set: 'imag' },
  { id: 'dirt', a: 454, b: 478, set: 'imag' }, { id: 'laugh', a: 479, b: 508, set: 'kit' }, { id: 'potato', a: 509, b: 578, set: 'kit' }, { id: 'stick', a: 579, b: 631, set: 'kit' },
  { id: 'vacuum', a: 632, b: 681, set: 'macro' }, { id: 'glide', a: 682, b: 733, set: 'macro' }, { id: 'cut2', a: 734, b: 757, set: 'kit' }, { id: 'air', a: 758, b: 828, set: 'macro' },
  { id: 'fall1', a: 829, b: 897, set: 'kit' }, { id: 'fall2', a: 898, b: 956, set: 'kit' }, { id: 'fast', a: 957, b: 1022, set: 'kit' }, { id: 'end', a: 1023, b: 1051, set: 'kit' } ];
export const OFF = { forge: 0, kit: 100, macro: 200, imag: 300 };
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
export const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
export const easeOut = (t) => 1 - Math.pow(1 - clamp(t), 3);
export const back = (t, s = 1.7) => { t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1; };
export const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
export const ramp = (f, a, b) => clamp((f - a) / (b - a));
export const rng = (s) => () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };



const BASE = { az: 118, el: 56, sky: '#e6ecff', ground: '#b08a80', hemi: 1.7, sun: '#fff0d2', sunI: 1.75, fog: '#fff0dc', fogNear: 22, fogFar: 90, skyTop: '#3f80d4', skyHor: '#c3daf2', sat: 1.22, vig: 0.42, shadowExt: 6, bloom: 0.5, ao: 0.5, rim: 0.12 };
export const lightFor = (S) => ({ ...BASE, ...({ forge: { sky: '#d9b8e0', ground: '#a04a28', hemi: 1.45, sun: '#ffd08a', sunI: 1.9, az: 125, el: 44, vig: 0.58, bloom: 0.8 }, kit: {}, macro: { sky: '#dfeeff', ground: '#6a8ac0', shadowExt: 6, el: 48, az: 110, vig: 0.4 }, imag: { sky: '#e8dcff', ground: '#7a5ac0', hemi: 1.6, vig: 0.4 } }[S.set]) });
export const worldAt = () => ({});

// ---------- timing shared by the picture and the props ----------
export const HITS = [0, 14, 28], DRILL = [118, 180], NDIM = 20;
export const CUTS = { potato: [531, 540, 556, 566], cut2: [750], fall1: [833, 843, 852, 861, 870, 878, 886], fast: Array.from({ length: 24 }, (_, i) => 958 + i * 2.7) };
export const CHEESE = 546, SPLAT = 659, SNAP = 433, SLASH = 353;
export const dimXY = (i) => (i % 2 === 0 || i > 17 ? [0.05 + (i > 17 ? i - 9 : i / 2) * 0.078, 0.1] : [0.089 + ((i - 1) / 2) * 0.078, 0.2]); // knife-local centre of hollow i, left to right
export const drillI = (f) => clamp((f - DRILL[0]) / (DRILL[1] - DRILL[0])) * NDIM;
const chop = (f, list, up = 0.34, w = 5) => { let d = 1e3; for (const c of list) { const t = f - c; d = Math.min(d, t < 0 ? -t / w : t < 1.5 ? 0 : (t - 1.5) / (w * 0.9)); } return up * smooth(Math.min(1, d)); };
// one knife pose: p = where the blade centre is, r = euler, s = scale
export const knifeAt = (f) => { const S = shotAt(f), P = Math.PI, o = OFF[S.set]; const K = (p, r, s, x = {}) => ({ p: [p[0] + o, p[1], p[2]], r, s: Array.isArray(s) ? s : [s, s, s], dim: 0, handle: 1, ...x });
  switch (S.id) {
    case 'open': { const h = f % 14; return K([0, 1.09 - (h < 3 ? 0.006 * (3 - h) : 0), 1.25], [-0.9, 0, 0.02 * Math.sin(f * 0.9)], 1.75, { handle: 0, hot: 1 - 0.55 * ramp(f, 20, 42) }); }
    case 'mirror': return K([-0.5, 1.38, 0.75], [0, 0, P / 2], [2.2, 3.5, 2.2], { handle: 0 });
    case 'dimples': return K([0, 1.3, 1.3], [P * 2 * smooth(ramp(f, 97, 118)), 0, 0], 2.5, { dim: drillI(f) });
    case 'chefs': return K([0, 1.27 + 0.02 * Math.sin(f * 0.15), 1.35], [-0.2, 0.25 * Math.sin((f - 218) * 0.05) + 0.1, 0.05], 1.0, { dim: 20 });
    case 'smooth': return K([-0.14, 1.13, 0.75], [-0.1 + 0.12 * Math.sin(f * 0.12), P + 0.12 * Math.sin(f * 0.09), 0.04 * Math.sin(f * 0.13)], 0.88);
    case 'cuts': { const t = f - SLASH, y = t < 0 ? lerp(1.95, 1.75, ramp(f, 338, 347)) - 0.68 * smooth(ramp(t, -6, 0)) : 1.07 + 0.55 * smooth(ramp(t, 9, 22)); const a = 1 - smooth(ramp(t, -7, 0)), b = smooth(ramp(t, 9, 22)); return K([0.02 + 0.42 * a + 0.5 * b, y, 1.28], [0, -1.25 + 0.35 * b, 0.25 * a + 0.5 * b], 1.0); }
    case 'potato': case 'cut2': case 'fall1': case 'fast': { const c = CUTS[S.id], y = 1.08 + chop(f, c, S.id === 'fast' ? 0.2 : S.id === 'cut2' ? 0.42 : 0.32, S.id === 'fast' ? 1.2 : S.id === 'cut2' ? 12 : 5); return K([0, y, 1.25], [0, P, -(y - 1.08) * 0.35], 1.0, { dim: S.id === 'potato' ? 0 : 20 }); }
    case 'stick': { const u = smooth(ramp(f, 579, 590)), sh = f > 594 ? Math.sin(f * 1.1) * 0.12 : 0; return K([-0.05 + sh * 0.5, lerp(1.08, 1.17, u), 1.25], [-0.1 * u, P + sh, 0.12 * u + sh * 0.8], 1.05); }
    case 'vacuum': return K([0.4, 1.35, 0], [0, 0, 0], 9);
    case 'glide': return K([0, 1.35, 0], [0, 0, 0], 9, { dim: 20 });
    case 'fall2': return K([-0.06, 1.42 + 0.012 * Math.sin(f * 0.4), 1.2], [-0.08, P, 0.06], 1.12, { dim: 20 });
  } return null; };
const KO = new THREE.Object3D(), KV = new THREE.Vector3();
export const knifeM = (k, o) => { o.position.set(...k.p); o.rotation.set(...k.r); o.scale.set(...k.s); o.updateMatrix(); return o; };
export const onKnife = (k, x, y, z = 0) => { knifeM(k, KO); return KV.set(x - 0.5, y - 0.135, z).applyMatrix4(KO.matrix).toArray(); }; // knife-local point -> world
// hammer: h = head, w = grip
export const hammerAt = (f) => { const t = f % 14, u = t < 1 ? 0 : t < 8 ? smooth((t - 1) / 7) : 1 - Math.pow((t - 8) / 6, 2.5); return { h: [lerp(0.06, 0.3, u), lerp(1.25, 2.02, u), lerp(1.35, 1.0, u)], w: [lerp(0.5, 0.62, u), lerp(1.47, 1.55, u), 0.85] }; };
// drill tool: tip point on the blade
export const drillAt = (f) => { const i = Math.min(NDIM - 1, Math.floor(drillI(f))), j = Math.min(NDIM - 1, i + 1), u = smooth((drillI(f) % 1 - 0.55) / 0.45), a = dimXY(i), b = dimXY(j); const k = knifeAt(f); return onKnife(k, lerp(a[0], b[0], u), lerp(a[1], b[1], u), 0.03 + 0.05 * Math.sin(u * Math.PI)); };
export const pullAt = (f) => (f < SPLAT ? 0.62 * smooth(ramp(f, 634, 654)) + 0.04 * Math.sin(f * 1.3) : 0); // giant slice pulled off the blade
export const gapAt = (f) => 0.02 + 0.44 * smooth(ramp(f, 772, 806)) + 0.15 * smooth(ramp(f, 808, 828)); // air layer thickness in the cross-section

const CAMS = {
  open: [ { f: 0, pos: [0.25, 1.5, 3.1], look: [0.02, 1.27, 1.0], fov: 46, roll: -5 }, { f: 42, pos: [-0.35, 1.75, 3.9], look: [0.03, 1.3, 1.0], fov: 46, roll: 2 } ],
  mirror: [ { f: 43, pos: [0.5, 1.35, 5.3], look: [-0.02, 1.25, 0.7], fov: 46, roll: 3 }, { f: 95, pos: [0.05, 1.55, 4.75], look: [-0.02, 1.4, 0.7], fov: 45, roll: -2 } ],
  demand: [ { f: 185, pos: [0.5, 1.3, 4.9], look: [0.12, 1.2, 1.3], fov: 46, roll: 4 }, { f: 217, pos: [0.0, 1.45, 4.55], look: [0.1, 1.27, 1.3], fov: 46, roll: -2 } ],
  chefs: [ { f: 218, pos: [-0.5, 1.5, 3.4], look: [0, 1.25, 1.2], fov: 46, roll: -4 }, { f: 244, pos: [-0.1, 1.6, 4.6], look: [0, 1.38, 0.5], fov: 48, roll: 0 }, { f: 280, pos: [0.12, 1.65, 4.4], look: [0, 1.48, 0.3], fov: 46, roll: 2 } ],
  smooth: [ { f: 281, pos: [0.5, 1.25, 3.5], look: [0, 1.3, 0.5], fov: 44, roll: 3 }, { f: 337, pos: [-0.25, 1.45, 2.95], look: [-0.02, 1.35, 0.5], fov: 44, roll: -3 } ],
  cuts: [ { f: 338, pos: [-0.6, 1.55, 3.7], look: [0, 1.3, 1.0], fov: 46, roll: -3 }, { f: 387, pos: [0.25, 1.7, 3.3], look: [0, 1.25, 1.0], fov: 46, roll: 2 } ],
  weak: [ { f: 388, pos: [0.5, 1.35, 4.3], look: [0, 1.3, 0.4], fov: 46, roll: 4 }, { f: 432, pos: [0, 1.4, 3.6], look: [0, 1.35, 0.4], fov: 44, roll: -1 }, { f: 453, pos: [-0.2, 1.45, 4.2], look: [0, 1.4, 0.4], fov: 48, roll: -3 } ],
  dirt: [ { f: 454, pos: [0.7, 1.15, 4.2], look: [0.1, 1.15, 0], fov: 42, roll: 5 }, { f: 478, pos: [-0.2, 1.25, 3.0], look: [0, 1.2, 0], fov: 42, roll: -2 } ],
  laugh: [ { f: 479, pos: [0.3, 1.3, 5.3], look: [0, 1.4, 1.2], fov: 46, roll: -4 }, { f: 508, pos: [-0.1, 1.45, 4.9], look: [0, 1.42, 1.2], fov: 46, roll: 2 } ],
  potato: [ { f: 509, pos: [-0.7, 1.75, 4.1], look: [0.06, 1.35, 1.0], fov: 46, roll: -3 }, { f: 578, pos: [0.35, 1.5, 3.85], look: [0.05, 1.35, 1.0], fov: 44, roll: 2 } ],
  stick: [ { f: 579, pos: [0.35, 1.45, 4.0], look: [0.04, 1.4, 1.0], fov: 44, roll: 2 }, { f: 631, pos: [-0.3, 1.5, 3.6], look: [0.04, 1.43, 1.0], fov: 44, roll: -3 } ],
  vacuum: [ { f: 632, pos: [1.7, 1.3, 5.2], look: [0.55, 1.2, 0.5], fov: 48, roll: 3 }, { f: 655, pos: [1.4, 1.35, 5.0], look: [0.74, 1.2, 0.5], fov: 48, roll: 1 }, { f: 681, pos: [1.0, 1.5, 5.3], look: [0.78, 1.25, 0.5], fov: 48, roll: -2 } ],
  glide: [ { f: 682, pos: [-3.2, 1.0, 1.9], look: [-1.6, 1.25, 0], fov: 50, roll: -6 }, { f: 733, pos: [1.7, 1.5, 2.9], look: [0.6, 1.3, 0], fov: 50, roll: 3 } ],
  cut2: [ { f: 734, pos: [-0.5, 1.5, 2.9], look: [0.0, 1.18, 1.1], fov: 42, roll: -3 }, { f: 757, pos: [-0.1, 1.4, 2.5], look: [0.0, 1.13, 1.1], fov: 42, roll: 1 } ],
  air: [ { f: 758, pos: [-0.7, 1.35, 3.9], look: [0.02, 1.25, 0.4], fov: 46, roll: -3 }, { f: 795, pos: [0.15, 1.35, 3.3], look: [0.12, 1.25, 0.4], fov: 44, roll: 0 }, { f: 828, pos: [0.5, 1.45, 3.9], look: [0.18, 1.25, 0.4], fov: 46, roll: 2 } ],
  fall1: [ { f: 829, pos: [0.6, 1.75, 4.1], look: [0.04, 1.33, 1.1], fov: 44, roll: 3 }, { f: 897, pos: [-0.45, 1.65, 3.8], look: [0.04, 1.3, 1.15], fov: 44, roll: -2 } ],
  fall2: [ { f: 898, pos: [-0.45, 1.25, 4.1], look: [0.02, 1.48, 1.1], fov: 46, roll: -4 }, { f: 956, pos: [0.3, 1.45, 3.8], look: [0.02, 1.45, 1.1], fov: 46, roll: 2 } ],
  fast: [ { f: 957, pos: [0.5, 1.5, 3.8], look: [0, 1.38, 1.0], fov: 46, roll: 3 }, { f: 1010, pos: [-0.2, 1.7, 4.7], look: [0, 1.4, 1.0], fov: 48, roll: -2 }, { f: 1022, pos: [0, 1.6, 4.3], look: [0, 1.35, 1.0], fov: 48, roll: 2 } ],
  end: [ { f: 1023, pos: [0.3, 1.25, 5.5], look: [0, 1.4, 1.2], fov: 46, roll: 4 }, { f: 1051, pos: [0, 1.45, 5.0], look: [0, 1.42, 1.2], fov: 46, roll: 0 } ] };
const FOCUS = { mirror: [0, 1.4, 0.8], demand: [0, 1, 1.6], laugh: [0, 1, 1.8], end: [0, 1, 1.8], weak: [0, 1, 0.3], dirt: [0, 1, 0], vacuum: [0, 1, 0.8], glide: [0, 1, 0], air: [0, 1, 0.4], smooth: [0, 1, 0.5], chefs: [0, 1, 0.8] };
const KICKS = [...HITS.map((f) => ({ f, a: 0.035 })), { f: SLASH, a: 0.03 }, { f: SNAP, a: 0.045 }, ...CUTS.potato.map((f) => ({ f, a: 0.014 })), { f: SPLAT, a: 0.045 }, { f: 750, a: 0.02 }, ...CUTS.fall1.map((f) => ({ f, a: 0.008 })), ...[1000, 1006, 1012, 1018].map((f) => ({ f, a: 0.012 }))];
const keyed = (K, f) => {
  if (f <= K[0].f) return { ...K[0] };
  if (f >= K[K.length - 1].f) return { ...K[K.length - 1] };
  for (let i = 0; i < K.length - 1; i++) if (f >= K[i].f && f <= K[i + 1].f) {
    const t = smooth((f - K[i].f) / (K[i + 1].f - K[i].f)), a = K[i], b = K[i + 1];
    return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll || 0, b.roll || 0, t) };
  }
};



export const camAt = (f) => { const S = shotAt(f), o = OFF[S.set]; let c;
  if (S.id === 'dimples') { const w = keyed([{ f: 96, pos: [0.3, 1.5, 5.4], look: [0, 1.35, 1.2], fov: 48, roll: -3 }, { f: 114, pos: [-0.3, 1.5, 4.9], look: [-0.1, 1.4, 1.2], fov: 46, roll: 0 }, { f: 184, pos: [0, 0, 0], look: [0, 0, 0], fov: 46, roll: 2 }], Math.min(f, 114));
    const x = lerp(-1.0, 0.72, ramp(f, 118, 180)), u = smooth(ramp(f, 108, 128)), q = smooth(ramp(f, 168, 184)); c = { pos: lerp3(w.pos, [x + 0.35, 1.5, lerp(3.5, 4.8, q)], u), look: lerp3(w.look, [x * (1 - q * 0.75), 1.5, 1.25], u), fov: 46, roll: lerp(w.roll, 2, u) }; }
  else c = keyed(CAMS[S.id], f);
  c.pos = [c.pos[0] + o + 0.012 * Math.sin(f * 0.13), c.pos[1] + 0.010 * Math.sin(f * 0.17 + 1), c.pos[2]]; c.look = [c.look[0] + o, c.look[1], c.look[2]]; c.roll = c.roll || 0;
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 8) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 8); c.look = [c.look[0], c.look[1] + s * 2, c.look[2]]; c.roll += s * 22; } }
  c.flash = Math.max(0, ...SHOTS.slice(1).map((s) => (f >= s.a && f < s.a + 2 ? 0.07 * (1 - (f - s.a) / 2) : 0)));
  const F = FOCUS[S.id] || [0, 1, 1.25]; c.F = [F[0] + o, F[1], F[2]]; c.shadowAt = [o, 0, F[2]]; return c; };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f); return { focus: dist(C.pos, C.F), cinf: S.set === 'macro' || S.id === 'dirt' ? 0 : S.set === 'imag' ? 4 : 11, near: 0.1 }; };

const CAST = {
  usta: { outfit: 'smith', top: '#efe0bd', hat: 'bandana', hatCol: '#d0392c', beard: '#d9dce6', hairStyle: 'bald', hair: '#d9dce6' },
  ustaG: { outfit: 'smith', top: '#efe0bd', hat: 'bandana', hatCol: '#d0392c', beard: '#d9dce6', hairStyle: 'bald', hair: '#d9dce6', glasses: 'goggles' },
  shogird: { outfit: 'overalls', top: '#ffb04a', pants: '#3f6f5a', hairStyle: 'spiky', hair: '#e07a2a' },
  bosh: { outfit: 'chef', hat: 'toque', scarf: '#e2362c', moustache: '#2b1d18', hatTilt: -6 },
  zulfi: { outfit: 'chef', hat: 'toque', scarf: '#8a4fe0', hairStyle: 'pigtails', hair: '#5a2f1c', hatTilt: 7 },
  temur: { outfit: 'chef', hat: 'toque', scarf: '#20a58f', hatTilt: 3, goatee: '#7a3d20', pants: '#2f5f8a' },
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


const U = 0.0028125; // metres per drawing unit of a card
// hand pose that lands exactly on a world point, as seen by the camera (card stands at pos)
const reach = (f, pos, w, front, bend, s = 1) => { const c = camAt(f).pos, t = (pos[2] - c[2]) / (w[2] - c[2]), x = c[0] + (w[0] - c[0]) * t, y = c[1] + (w[1] - c[1]) * t; return { to: [r1((x - pos[0]) / (U * s)), r1(-(y - pos[1]) / (U * s))], front: front ? 1 : 0, bend: bend ?? 1 }; };
const HANDLE = [-0.19, 0.2];
export const actorsAt = (f, T) => {
  const S = shotAt(f), out = [], o = OFF[S.set], k = knifeAt(f);
  const A = (who, opts, pos, extra = {}) => { const q = { blink: blinkAt(f, who.length * 7), ...opts }, cy = extra.cy ?? 975;
    out.push({ key: who + JSON.stringify(q) + cy + (extra.pk || ''), draw: (p) => { const g = p.g; g.save(); g.translate(300, cy); g.scale(CS, CS); T.rick(g, CAST[who], q); g.restore(); }, x: pos[0] + o, y: pos[1], z: pos[2], ground: extra.g0 ?? 0, ...extra }); };
  const bob = (q = 0) => Math.abs(Math.sin(f * 0.4 + q)), osc = (w, q = 0) => r1(0.5 + 0.5 * Math.sin(f * w + q));
  const grip = (pos, front) => reach(f, [pos[0] + o, pos[1], pos[2]], onKnife(k, ...HANDLE), front);
  const at = (pos, w, front, bend) => reach(f, [pos[0] + o, pos[1], pos[2]], [w[0] + o, w[1], w[2]], front, bend);
  switch (S.id) {
    case 'open': { const t = f % 14, u = t < 8 ? smooth(t / 8) : 1 - Math.pow((t - 8) / 6, 2.5), P0 = [0.12, 0, 0.45]; 
      A('usta', { expr: t < 4 ? 'laugh' : 'grin', R: reach(f, P0, hammerAt(f).w, 0), L: at(P0, [-0.72, 1.12, 1.15], 0), headTilt: r1(lerp(5, -6, u)), squash: t < 3 ? 0.02 : 0 }, P0); break; }
    case 'mirror': { const b = { expr: f < 62 ? 'hungry' : f < 80 ? 'proud' : 'wink', L: 'chin', R: f < 70 ? 'hip' : { a: 'thumb', b: 'up', t: osc(0.3) }, headTilt: tilt(f, 6, 0.22) };
      A('usta', b, [0.47, 0, 1.05]); A('usta', b, [-0.5, 0.42, 1.02], { s: 0.84, flip: 1, tint: '#a9cdf2', alpha: 0.62, blob: false, shadow: false, g0: 0.42 }); break; }
    case 'dimples': { const P0 = [lerp(-0.35, 0.78, ramp(f, 118, 180)), 0.4 * smooth(ramp(f, 96, 108)), 0.6], d = drillAt(f); A(f < 112 ? 'usta' : 'ustaG', f < 116 ? { expr: 'sly', L: { a: 'hip', b: 'wave', t: osc(0.3) }, R: 'up', headTilt: tilt(f, 5, 0.3) } : { expr: 'grin', L: 'hip', R: at(P0, [d[0] + 0.2, d[1] + 0.52, d[2] + 0.1]), look: r1(clamp((d[0] - P0[0]) * 1.5, -1, 1)), headTilt: tilt(f, 4, 1.1) }, P0, { g0: 0 }); break; }
    case 'demand': globalThis.KNR = r1(8 + 10 * Math.sin(f * 0.5)); A('shogird', { expr: f < 200 ? 'shock' : 'nervous', ...mo('Shrugging', (f - 185) * 1.5), look: -0.8, headTilt: tilt(f, 8, 0.4) }, [0.62, 0, 1.0]);
      A('usta', { expr: f < 204 ? 'stern' : 'angry', R: { a: 'holdUp', b: 'thumb', t: osc(0.5) }, propR: 'dknife', kn: globalThis.KNR, L: 'hip', talk: talk(f, 186, 214), headTilt: tilt(f, 7, 0.5) }, [-0.36, 0.03 * bob(), 1.6]); break;
    case 'chefs': { const j = f >= 246 && f < 256 ? 0.16 * Math.sin((f - 246) / 10 * Math.PI) : 0, w = f >= 246;
      A('temur', { expr: w ? 'shock' : 'think', ...(w ? { L: 'wave', R: 'wave' } : { L: 'chin', R: 'hip' }), headTilt: tilt(f, 5, 0.25) }, [0, 0.12 + j, -0.35], { g0: 0 });
      A('bosh', { expr: w ? 'panic' : 'think', look: 0.7, ...(w ? { L: 'up', R: 'wave' } : { L: 'hip', R: 'chin' }), headTilt: tilt(f, 6, 0.3, 1) }, [-0.6, j, 0.2]);
      A('zulfi', { expr: 'shock', look: -0.7, ...(w ? { L: 'mouth', R: 'up' } : { L: 'point', R: 'hip' }), headTilt: tilt(f, 6, 0.28, 2) }, [0.6, j, 0.2]); break; }
    case 'smooth': { const P0 = [0, 0, 0.45], x = lerp(0.15, 0.85, 0.5 - 0.5 * Math.cos((f - 290) * 0.13)); A('bosh', { expr: f < 304 ? 'proud' : 'bliss', R: grip(P0, 1), L: reach(f, [P0[0] + o, 0, P0[2]], onKnife(k, x, 0.3), 0), talk: f < 330 ? talk(f, 283, 330) : 0, headTilt: tilt(f, 5, 0.18) }, P0); break; }
    case 'cuts': { const P0 = [0.02, 0, 0.3]; A('bosh', { expr: f < SLASH ? 'stern' : 'proud', R: grip(P0, 1), L: f < SLASH + 6 ? 'hip' : 'thumb', headTilt: tilt(f, 5, 0.25) }, P0); break; }
    case 'weak': { const s = f >= SNAP; A('bosh', { expr: s ? 'panic' : f < 412 ? 'think' : 'nervous', L: s ? 'up' : at([0, 0, 0], [-0.62, 1.2, 0.5]), R: s ? 'up' : at([0, 0, 0], [0.6, 1.2, 0.5]), headTilt: tilt(f, 6, s ? 0.7 : 0.25), talk: s ? 0 : talk(f, 390, 428) }, [0, s ? 0.05 * bob() : 0, 0]); break; }
    case 'laugh': { const q = ['bosh', 'zulfi', 'temur']; [[-0.66, 0.9], [0.7, 0.9], [0.0, 0.1]].forEach(([x, z], i) => A(q[i], { expr: 'laugh', ...mo('Laughing', (f - 479) * 1.6 + i * 40, { arms: false }), ...(i === 0 ? { R: 'point', L: 'hold' } : i === 1 ? { L: 'point', R: 'hold' } : { L: 'up', R: 'up' }), headTilt: tilt(f, 9, 0.55, i) }, [x, 0.07 * bob(i) + (i === 2 ? 0.25 : 0), z], { g0: 0 }));
      globalThis.KNR = 20; A('usta', { expr: 'sad', L: 'hang', R: 'holdUp', propR: 'dknife', headTilt: tilt(f, 4, 0.16) }, [0, -0.12, 2.0], { s: 0.86, g0: 0 }); break; }
    case 'potato': { const P0 = [0.02, 0.16, 0.35]; A('temur', { expr: f < 531 ? 'smile' : 'chomp', R: grip(P0, 1), L: at(P0, [-0.36, 1.12, 1.0], 1), headTilt: tilt(f, 5, 0.3) }, P0); break; }
    case 'cut2': { const P0 = [0.02, 0.16, 0.35]; A('temur', { expr: 'smile', R: grip(P0, 1), L: at(P0, [-0.36, 1.12, 1.0], 1) }, P0); break; }
    case 'stick': { const P0 = [0, 0.2, 0.5]; A('temur', { expr: f < 594 ? 'shock' : f < 614 ? 'angry' : 'pain', R: grip(P0, 1), L: f < 594 ? 'wave' : at(P0, [-0.5 + 0.1 * Math.sin(f * 1.3), 1.3 + 0.08 * Math.cos(f * 1.3), 1.0], 0), headTilt: tilt(f, 7, f < 594 ? 0.2 : 0.9) }, P0); break; }
    case 'vacuum': { const s = f >= SPLAT, t = smooth(ramp(f, SPLAT, SPLAT + 9)), p = pullAt(f), P0 = [lerp(1.05 + 0.15 * p, 1.1, t), s ? 0.25 * Math.sin(Math.min(1, (f - SPLAT) / 9) * Math.PI) : 0, lerp(1.0 + p * 0.4, 1.6, t)]; globalThis.SPIN = -f * 0.35;
      A('temur', s ? { expr: f < 668 ? 'shock' : 'dizzy', L: 'up', R: 'up', headTilt: tilt(f, 9, 0.4), sp: f } : { expr: f < 646 ? 'chomp' : 'pain', L: at(P0, [0.72, 1.36, 0.25 + p * 0.85], 0), R: at(P0, [0.78, 0.98, 0.25 + p * 0.85], 1), headTilt: tilt(f, 6, 0.8) }, P0, { roll: s ? -0.14 * t : -0.2 * p - 0.1 + 0.04 * Math.sin(f * 0.9), g0: 0 }); break; }
    case 'fall1': { const P0 = [0.02, 0.16, 0.35]; A('temur', { expr: f < 850 ? 'shock' : 'laugh', R: grip(P0, 1), L: at(P0, [-0.36, 1.12, 1.0], 1), headTilt: tilt(f, 6, 0.35) }, P0); break; }
    case 'fall2': { const P0 = [0.02, 0.34, 0.35]; A('temur', { expr: f < 925 ? 'hungry' : 'proud', R: grip(P0, 0), L: f < 925 ? 'wave' : 'thumb', headTilt: tilt(f, 6, 0.3) }, P0); break; }
    case 'fast': { const P0 = [0.02, 0.16 + 0.02 * bob(), 0.35]; A('temur', { expr: f < 990 ? 'grin' : f < 1008 ? 'laugh' : 'proud', R: grip(P0, 1), L: at(P0, [-0.34 + 0.03 * Math.sin(f * 2), 1.14, 1.0], 1), headTilt: tilt(f, 7, 0.8) }, P0); break; }
    case 'end': globalThis.KNR = r1(19 + 5 * Math.sin(f * 0.4)); [['bosh', -0.66, 0.9], ['zulfi', 0.7, 0.9], ['temur', 0.0, 0.1]].forEach(([w, x, z], i) => A(w, { expr: i === 0 ? 'proud' : 'laugh', ...(i === 0 ? { L: 'up', R: 'thumb' } : flap(f, i)), headTilt: tilt(f, 6, 0.4, i) }, [x, 0.14 * bob(i) + (i === 2 ? 0.34 : 0), z], { g0: 0 }));
      A('usta', { expr: f < 1038 ? 'proud' : 'wink', R: 'holdUp', propR: 'dknife', kn: globalThis.KNR, L: 'hip', headTilt: tilt(f, 5, 0.25) }, [0, 0, 1.9], { s: 0.9 }); break;
  }
  return out; };
const q2 = (x) => Math.round(x * 100) / 100;
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
export const fxAt = (f, T) => { const S = shotAt(f), out = [];
  const puff = (a, x, z, s = 1, n = 16, y = 0) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('puff' + t, (p) => { p.g.translate(150, 560); p.g.scale(1.4, 1.4); T.fxPuff(p, t); }, [x, y, z], s)); };
  const burst = (a, x, y, z, s, n = 10) => { if (f < a || f >= a + n) return; const t = q2((f - a + 2) / (n + 2)); out.push(FX('b' + t, (p) => { p.g.translate(50, 450); T.fxBurst(p, t, '#ffe45c', 12, 60, 240); }, [x, y - 0.62 * s, z], s)); };
  const o = OFF[S.set];
  if (S.id === 'open') HITS.forEach((h) => { burst(h - 2, o + 0.06, 1.2, 1.5, 0.62, 7); puff(h, o - 0.4, 1.5, 0.5, 12, 0.6); });
  if (S.id === 'cuts') { burst(SLASH - 1, o, 1.2, 1.65, 0.75, 8); }
  if (S.id === 'weak') { burst(SNAP - 1, o, 1.27, 0.95, 0.9, 9); puff(SNAP, o, 0.8, 0.9, 16, 0.8); }
  if (S.id === 'potato') { puff(CHEESE - 4, o, 1.5, 0.75, 12, 0.75); }
  if (S.id === 'vacuum') { burst(SPLAT - 1, o + 0.1, 1.15, 0.7, 1.2, 9); puff(SPLAT, o + 0.9, 1.5, 0.9, 16); puff(SPLAT + 2, o - 0.6, 1.0, 0.8, 16, 0.4); }
  if (S.id === 'fall1') CUTS.fall1.forEach((c) => puff(c, o + 0.1, 1.6, 0.3, 9, 0.8));
  return out; };
