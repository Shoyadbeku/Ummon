// "Temir yo'l ostidagi toshlar": why bullet-train rails lie on jagged stones. 37.26 s, 1118 frames. Word starts (frames) come from transcribe.py
export const FPS = 30, TOTAL = 1118;
export const SHOTS = [
  { id: 'open', a: 0, b: 31, set: 'line' }, { id: 'train', a: 32, b: 80, set: 'line' }, { id: 'rails', a: 81, b: 106, set: 'site' }, { id: 'slab', a: 107, b: 157, set: 'site' }, { id: 'pour', a: 158, b: 222, set: 'site' }, { id: 'lay', a: 223, b: 258, set: 'site' },
  { id: 'pax', a: 259, b: 282, set: 'station' }, { id: 'bld', a: 283, b: 333, set: 'station' }, { id: 'clean', a: 334, b: 396, set: 'dream' }, { id: 'strong', a: 397, b: 444, set: 'dream' }, { id: 'scatter', a: 445, b: 525, set: 'line' }, { id: 'laugh', a: 526, b: 551, set: 'station' },
  { id: 'but', a: 552, b: 618, set: 'site' }, { id: 'save', a: 619, b: 680, set: 'cliff' }, { id: 'round', a: 681, b: 728, set: 'lab' }, { id: 'sharp', a: 729, b: 774, set: 'lab' }, { id: 'lock', a: 775, b: 826, set: 'macro' }, { id: 'heavy', a: 827, b: 871, set: 'line' }, { id: 'absorb', a: 872, b: 917, set: 'macro' },
  { id: 'rain', a: 918, b: 955, set: 'line' }, { id: 'drain', a: 956, b: 1006, set: 'macro' }, { id: 'heat', a: 1007, b: 1058, set: 'desert' }, { id: 'bend', a: 1059, b: 1087, set: 'desert' }, { id: 'end', a: 1088, b: 1117, set: 'desert' } ];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const easeOut = (t) => 1 - Math.pow(1 - clamp(t), 3);
const back = (t, s = 1.7) => { t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1; };
const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
const ramp = (f, a, b) => clamp((f - a) / (b - a));
const rng = (s) => () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };
const X = { line: 0, site: 200, station: 400, dream: 600, macro: 800, cliff: 1000, lab: 1200, desert: 1400 };
const BASE = { az: 62, el: 48, sky: '#dfeaff', ground: '#a89a80', hemi: 1.7, sun: '#fff0d2', sunI: 1.85, fog: '#cfeaff', fogNear: 60, fogFar: 330, skyTop: '#2b8df0', skyHor: '#c9efff', sat: 1.2, vig: 0.4, shadowExt: 11, bloom: 0.45, ao: 0.45, rim: 0.14 };
export const lightFor = (S, f) => ({ ...BASE,
  ...(S.id === 'open' ? { shadowExt: 14, vig: 0.5 } : {}), ...(['train', 'heavy', 'scatter'].includes(S.id) ? { shadowExt: 18 } : {}), ...(S.id === 'heavy' ? { az: 20 } : {}),
  ...(S.set === 'site' ? { sky: '#ffeedd', ground: '#b08a60', fog: '#ffe9c4', skyTop: '#3aa0f5', skyHor: '#fff0cf' } : {}), ...(S.set === 'station' ? { az: 70, el: 42, skyTop: '#3aa0f5', skyHor: '#ffe9c9', shadowExt: 12 } : {}),
  ...(S.set === 'dream' ? { sky: '#ffe6fb', ground: '#b9a4f0', skyTop: '#8a7bff', skyHor: '#ffd3ee', fog: '#ffdff2', fogNear: 24, fogFar: 120, bloom: 0.7, vig: 0.3 } : {}),
  ...(S.set === 'macro' ? { az: 70, el: 40, shadowExt: 8, fogNear: 100, fogFar: 400 } : {}), ...(S.id === 'rain' || S.id === 'drain' ? { sky: '#a9bdf0', ground: '#5f6a8a', hemi: 1.45, sun: '#cfdcff', sunI: 1.0, fog: '#8fa5cc', fogNear: 30, fogFar: 200, skyTop: '#3d5288', skyHor: '#94aad4', vig: 0.5, bloom: 0.3 } : {}),
  ...(S.set === 'cliff' ? { az: 50, el: 50, skyTop: '#2f7fe8', skyHor: '#ffe0b8', fog: '#ffe0c0', fogNear: 90, fogFar: 420, shadowExt: 16 } : {}), ...(S.set === 'lab' ? { az: 60, el: 55, sky: '#ffeede', ground: '#a07a9a', shadowExt: 7, hemi: 1.75, sunI: 1.5, vig: 0.5 } : {}),
  ...(S.set === 'desert' ? { az: 55, el: 45, sky: '#fff0d0', ground: '#d89a5a', sun: '#ffe0a0', sunI: 2.0, fog: '#ffd9a0', fogNear: 60, fogFar: 320, skyTop: S.id === 'end' ? '#38a5ee' : '#ff9a3c', skyHor: S.id === 'end' ? '#ffe9b8' : '#ffe08a', shadowExt: 10, bloom: 0.6, gain: S.id === 'end' ? '#ffffff' : '#fff2dc' } : {}) });
// ---------- moving things (shared with rail.js) ----------
export const trainZ = (f) => { const id = shotAt(f).id; return id === 'open' ? lerp(-10, 1.7, Math.pow(ramp(f, 0, 31), 1.25)) : id === 'train' ? lerp(-118, -46, ramp(f, 32, 80)) : id === 'scatter' ? lerp(-72, 74, ramp(f, 445, 525)) : id === 'heavy' ? wagonZ(f) - 5.8 : null; };
export const wagonZ = (f) => lerp(-6, 0.5, ramp(f, 827, 871));
export const trackZ = (f) => (f < 700 ? lerp(-34, -3.5, 1 - Math.pow(1 - ramp(f, 619, 680), 1.5)) : lerp(-34, -4.5, Math.pow(ramp(f, 1088, 1117), 1.2)));
export const tiltAt = (f) => { const u = smooth(ramp(f, 626, 646)); return f < 652 ? 0.3 * u + 0.02 * Math.sin(f * 0.9) * u : 0.3 * Math.exp(-(f - 652) / 5) * Math.cos((f - 652) * 0.42); };
export const panelY = (f) => (f < 200 ? lerp(3.6, 1.7, smooth(ramp(f, 78, 106))) : f < 236 ? lerp(3.3, 0.02, Math.pow(ramp(f, 223, 236), 2)) : 0.02 + 0.12 * Math.abs(Math.sin((f - 236) * 0.5)) * Math.exp(-(f - 236) / 4));
export const stoneAt = (f) => { const t = smooth(ramp(f, 566, 590)); return [lerp(0.32, 0.29, t), lerp(1.42, 1.58, t) + 0.03 * Math.sin(f * 0.2), lerp(2.6, 3.1, t), lerp(0.19, 0.24, t)]; };
export const ballZ = (f) => lerp(-9, 5.6, ramp(f, 390, 414));
export const bendAt = (f, z) => { const id = shotAt(f).id; if (id === 'heat') return 0.03 * smooth(ramp(f, 1035, 1058)) * Math.sin(z * 2 + f * 0.9); const k = id === 'bend' ? back(ramp(f, 1059, 1076), 2.4) : id === 'end' ? Math.max(0, 1 - ramp(f, 1088, 1095)) * 0.4 : 0; return k * 1.15 * Math.sin(z * 0.62 + 0.9) * Math.exp(-Math.pow((z + 5) / 11, 2)); };
// ---------- cameras (coordinates local to each set) ----------
const CAMS = {
  open: [ { f: 0, pos: [0.75, 1.15, 7.0], look: [0.05, 1.75, 0], fov: 52, roll: -7 }, { f: 31, pos: [0.45, 1.35, 7.7], look: [0.0, 1.95, 0], fov: 60, roll: 3 } ],
  rails: [ { f: 81, pos: [-1.6, 0.7, 7.4], look: [0.1, 2.9, 0], fov: 54, roll: -4 }, { f: 106, pos: [-0.8, 1.2, 7.2], look: [0.05, 2.1, 0], fov: 52, roll: 1 } ],
  slab: [ { f: 107, pos: [0.3, 1.2, 7.4], look: [0, 1.2, -1], fov: 50, roll: 4 }, { f: 134, pos: [-0.2, 1.6, 6.9], look: [0, 1.3, 0], fov: 50, roll: -1 }, { f: 157, pos: [0.1, 1.7, 7.2], look: [0, 1.35, 0], fov: 48, roll: 2 } ],
  pour: [ { f: 158, pos: [-0.5, 1.3, 7.4], look: [0.2, 1.6, -3], fov: 52, roll: -4 }, { f: 222, pos: [0.9, 1.9, 6.0], look: [0.1, 1.3, -2.4], fov: 50, roll: 2 } ],
  lay: [ { f: 223, pos: [0.6, 1.1, 7.8], look: [0, 1.6, 0], fov: 52, roll: 5 }, { f: 258, pos: [0.4, 2.0, 7.6], look: [0, 1.1, 0], fov: 50, roll: -1 } ],
  pax: [ { f: 259, pos: [-3.0, 1.5, 4.0], look: [-3.0, 2.0, -3], fov: 48, roll: 5 }, { f: 282, pos: [-2.8, 1.8, 3.0], look: [-3.0, 2.05, -3], fov: 48, roll: 0 } ],
  bld: [ { f: 283, pos: [1.0, 1.0, 6.9], look: [1.6, 1.4, 1], fov: 50, roll: -5 }, { f: 333, pos: [2.0, 1.5, 6.3], look: [1.75, 1.5, 1], fov: 47, roll: 2 } ],
  laugh: [ { f: 526, pos: [2.2, 1.0, 6.0], look: [1.8, 1.7, 1], fov: 50, roll: 6 }, { f: 551, pos: [1.6, 1.3, 5.4], look: [1.75, 1.75, 1], fov: 50, roll: -4 } ],
  clean: [ { f: 334, pos: [0.2, 3.6, 9.4], look: [0, 1.2, -8], fov: 56, roll: -4 }, { f: 370, pos: [0.4, 1.7, 7.4], look: [0, 1.25, 0], fov: 50, roll: 2 }, { f: 396, pos: [-0.2, 1.6, 6.7], look: [0, 1.25, 0], fov: 50, roll: -1 } ],
  strong: [ { f: 397, pos: [0.5, 1.25, 7.6], look: [0, 1.0, -2], fov: 50, roll: 3 }, { f: 416, pos: [0.2, 1.5, 6.9], look: [0, 1.3, 0], fov: 50, roll: -1 }, { f: 444, pos: [-0.4, 1.6, 6.3], look: [0, 1.4, 0], fov: 49, roll: 2 } ],
  scatter: [ { f: 445, pos: [4.6, 1.3, 7.6], look: [1.3, 1.6, -8], fov: 56, roll: -4 }, { f: 525, pos: [4.0, 1.5, 6.4], look: [1.7, 1.45, -6], fov: 54, roll: 4 } ],
  but: [ { f: 552, pos: [0.7, 1.4, 6.6], look: [0, 1.35, 2], fov: 46, roll: 5 }, { f: 588, pos: [0.0, 1.5, 6.1], look: [0.0, 1.5, 2], fov: 42, roll: -2 }, { f: 618, pos: [-0.15, 1.5, 5.5], look: [0.02, 1.5, 2], fov: 42, roll: 2 } ],
  save: [ { f: 619, pos: [0.2, 3.0, 8.0], look: [0.9, 0.9, -14], fov: 50, roll: -4 }, { f: 650, pos: [0.5, 2.9, 7.4], look: [0.8, 1.2, -10], fov: 54, roll: 6 }, { f: 680, pos: [0.1, 2.3, 7.0], look: [0.1, 1.6, -4], fov: 58, roll: 0 } ],
  round: [ { f: 681, pos: [0.7, 1.7, 6.6], look: [0, 1.95, 1], fov: 45, roll: -3 }, { f: 728, pos: [-0.5, 2.2, 6.3], look: [0, 1.85, 1], fov: 45, roll: 4 } ],
  sharp: [ { f: 729, pos: [-1.0, 2.2, 6.3], look: [-0.1, 2.0, 1], fov: 45, roll: 4 }, { f: 774, pos: [0.7, 2.3, 5.7], look: [0, 1.95, 1], fov: 45, roll: -2 } ],
  lock: [ { f: 775, pos: [0.5, 1.7, 8.6], look: [0, 1.7, 0], fov: 46, roll: -5 }, { f: 809, pos: [0, 1.35, 7.0], look: [0, 1.4, 0], fov: 44, roll: 0 }, { f: 826, pos: [0, 1.3, 6.5], look: [0, 1.35, 0], fov: 44, roll: 2 } ],
  absorb: [ { f: 872, pos: [-1.0, 2.3, 8.4], look: [0, 2.0, 0], fov: 46, roll: -3 }, { f: 917, pos: [0.6, 1.6, 7.4], look: [0, 1.7, 0], fov: 46, roll: 2 } ],
  rain: [ { f: 918, pos: [1.0, 1.0, 8.2], look: [0, 2.0, 0], fov: 52, roll: 4 }, { f: 955, pos: [0.2, 1.4, 7.2], look: [0, 1.6, 0], fov: 50, roll: -1 } ],
  drain: [ { f: 956, pos: [0.5, 3.2, 8.4], look: [0, 2.5, 0], fov: 46, roll: 3 }, { f: 1006, pos: [-0.3, 1.0, 7.6], look: [0, 0.95, 0], fov: 46, roll: -2 } ],
  heat: [ { f: 1007, pos: [0.5, 1.4, 8.8], look: [0.3, 5.0, -10], fov: 58, roll: -4 }, { f: 1036, pos: [0.2, 1.7, 7.6], look: [0, 2.0, 0], fov: 56, roll: 1 }, { f: 1058, pos: [-0.3, 1.7, 7.0], look: [0, 1.7, 0], fov: 54, roll: -1 } ],
  bend: [ { f: 1059, pos: [0.5, 2.6, 8.2], look: [0, 0.9, -2], fov: 54, roll: 5 }, { f: 1087, pos: [-0.4, 3.3, 7.6], look: [0, 0.7, -2], fov: 56, roll: -3 } ],
  end: [ { f: 1088, pos: [-0.5, 1.9, 7.6], look: [0, 1.4, 0], fov: 54, roll: -4 }, { f: 1117, pos: [0.65, 1.2, 7.1], look: [0.05, 1.75, 0], fov: 52, roll: -6 } ] };
for (const S of SHOTS) (CAMS[S.id] || []).forEach((k) => { k.pos[0] += X[S.set]; k.look[0] += X[S.set]; });
const FOCUS = { open: [0, 1, 1], rails: [0, 1, 1], slab: [0, 1, 0], pour: [0, 1, -1], lay: [0, 1, 0], pax: [-3, 1, -2], bld: [1.8, 1, 1], laugh: [1.8, 1, 1], clean: [0, 1, 0], strong: [0, 1, 0], scatter: [1.5, 1, -2], but: [0, 1.4, 2], save: [0, 1, -6], round: [0, 1, 1.5], sharp: [0, 1, 1.5], lock: [0, 1, 1], absorb: [0, 1, 1], rain: [0, 1, 1], drain: [0, 1, 1], heat: [0, 1, 1], bend: [0, 0, 0], end: [0, 1, 0] };
const KICKS = [[109, 0.02], [145, 0.05], [236, 0.06], [419, 0.05], [526, 0.02], [588, 0.03], [646, 0.03], [655, 0.05], [709, 0.04], [809, 0.06], [1064, 0.03], [1090, 0.04]].map(([f, a]) => ({ f, a }));
const keyed = (K, f) => {
  if (f <= K[0].f) return { ...K[0] };
  if (f >= K[K.length - 1].f) return { ...K[K.length - 1] };
  for (let i = 0; i < K.length - 1; i++) if (f >= K[i].f && f <= K[i + 1].f) {
    const t = smooth((f - K[i].f) / (K[i + 1].f - K[i].f)), a = K[i], b = K[i + 1];
    return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll || 0, b.roll || 0, t) };
  }
};
export const camAt = (f) => { const S = shotAt(f); let c, F = FOCUS[S.id];
  if (S.id === 'train') { const z = trainZ(f), u = ramp(f, 32, 80); c = { pos: [lerp(6.4, 4.4, smooth(u)), lerp(1.5, 2.3, u), z + lerp(7.5, 9.5, u)], look: [0.6, 2.0, z - lerp(3.5, 0.5, u)], fov: 50, roll: lerp(-6, 3, u) }; F = [0, 1, z - 3]; }
  else if (S.id === 'heavy') { const z = wagonZ(f), u = ramp(f, 827, 871); c = { pos: [lerp(5.4, 4.2, u), lerp(1.5, 2.2, u), z + lerp(10.6, 11.4, u)], look: [0.2, 2.35, z + 1.6], fov: 47, roll: lerp(5, -3, u) }; F = [0, 1, z]; }
  else { c = keyed(CAMS[S.id], f); F = [F[0] + X[S.set], F[1], F[2]]; }
  c.pos = [c.pos[0] + 0.012 * Math.sin(f * 0.13), c.pos[1] + 0.010 * Math.sin(f * 0.17 + 1), c.pos[2]]; c.roll = c.roll || 0;
  const rumble = S.id === 'open' ? 0.012 : S.id === 'scatter' && f > 470 ? 0.02 : S.id === 'absorb' ? 0.012 : S.id === 'heavy' ? 0.012 : 0; if (rumble) c.look = [c.look[0], c.look[1] + rumble * 3 * Math.sin(f * 2.3), c.look[2]];
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 8) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 8); c.look = [c.look[0], c.look[1] + s * 2, c.look[2]]; c.roll += s * 22; } }
  c.flash = Math.max(0, ...SHOTS.slice(1).map((s) => (f >= s.a && f < s.a + 2 ? 0.07 * (1 - (f - s.a) / 2) : 0)));
  c.F = F; c.shadowAt = [F[0], 0, F[2]]; return c; };
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f); return { focus: Math.hypot(C.pos[0] - C.F[0], C.pos[1] - C.F[1], C.pos[2] - C.F[2]), cinf: S.set === 'lab' ? 7 : S.id === 'but' ? 9 : 0, near: 0.12 }; };
const V = (t, o = {}) => ({ outfit: 'vest', top: t, hat: 'hardhat', hatCol: '#ffc41f', ...o });
const CAST = {
  eng: { outfit: 'engineer', top: '#0f8f9c', hat: 'hardhat', hatCol: '#f4f8ff', moustache: '#6a4a3a', glasses: 'round' },
  bakir: V('#3f6fd8', { goatee: '#3a2a20' }), sobir: V('#c24f8a', { hatCol: '#ff7a2f' }), tolib: V('#3fa85a', { hatCol: '#5ab8ff', moustache: '#2b1d18' }),
  opa: { outfit: 'dress', top: '#d8437a', hairStyle: 'bun', hair: '#5a2a18' }, buva: { outfit: 'tee', top: '#7a9a3a', pants: '#5a4a3a', hat: 'flatcap', hatCol: '#8a6a4a', beard: '#f2f0ea' }, talaba: { outfit: 'hoodie', top: '#ffb52e', hat: 'beanie', hatCol: '#3f5bd8' },
  bola: { kid: true, outfit: 'school', top: '#8fe0ff', pants: '#e0503a', hairStyle: 'spiky', hair: '#3a2418' }, sayyoh: { outfit: 'tee', top: '#ff7a5a', pants: '#3b5b9a', hat: 'straw' }, xonim: { outfit: 'suit', top: '#5a3fa8', shirt: '#ffe9f4', hairStyle: 'long', hair: '#c9702a' },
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
const LAID = 0.6; // standing height on the sleepers
export const actorsAt = (f, T) => {
  const S = shotAt(f), out = [];
  const A = (who, opts, pos, extra = {}) => { const o = { blink: S.id === 'open' ? 0 : blinkAt(f, who.length * 7), ...opts }, cy = extra.cy ?? 975, y0 = extra.g0 ?? pos[1];
    out.push({ key: who + JSON.stringify(o) + cy + (extra.pk || ''), draw: (p) => { const g = p.g; g.save(); g.translate(300 + (extra.dx || 0), cy); g.scale(extra.cs || CS, extra.cs || CS); T.rick(g, CAST[who], o); g.restore(); }, ...extra, x: X[S.set] + pos[0] - (extra.dx || 0) / 600 * 1.35, y: pos[1], z: pos[2], ground: y0 }); };
  const bob = (k = 0) => Math.abs(Math.sin(f * 0.4 + k)), osc = (w, k = 0) => r1(0.5 + 0.5 * Math.sin(f * w + k));
  switch (S.id) {
    case 'open': A('eng', { expr: f < 14 ? 'sly' : 'proud', L: { a: 'wave', b: 'up', t: osc(0.5) }, R: 'holdUp', propR: 'rock', headTilt: tilt(f, 5, 0.3) }, [0.0, LAID, 3.7]); break;
    case 'train': break;
    case 'rails': A('eng', { expr: 'beam', L: 'point', R: 'up', propR: 'plan', look: 0.4, headTilt: tilt(f, 5, 0.25) }, [1.0, 0, 1.6]); A('bakir', { expr: 'hungry', ...flap(f), look: 0.6, headTilt: tilt(f, 6, 0.3) }, [-1.05, 0, 2.0]); break;
    case 'slab': { const no = f >= 134; A('eng', { expr: no ? 'stern' : f < 122 ? 'think' : 'bored', L: 'hip', R: no ? { a: 'wave', b: 'holdUp', t: osc(0.8) } : 'chin', look: no ? 0 : -0.8, headTilt: no ? r1(9 * Math.sin(f * 0.42)) : tilt(f, 4, 0.2), talk: talk(f, 136, 154) }, [1.0, 0.56, 1.2]);
      A('sobir', { expr: no ? 'shock' : 'proud', L: no ? 'up' : 'hip', R: no ? 'up' : 'point', headTilt: tilt(f, 5, 0.28, 1) }, [-1.0, 0.56, 1.1]); break; }
    case 'pour': A('eng', { expr: f < 190 ? 'proud' : 'grin', L: 'point', R: f < 190 ? 'hip' : 'thumb', look: -0.5, headTilt: tilt(f, 5, 0.25), talk: talk(f, 180, 212) }, [0.85, 0, 2.0]); break;
    case 'lay': { const h = f - 236, j = h > 0 && h < 12 ? 0.32 * Math.sin(h / 12 * Math.PI) : 0; A('eng', { expr: h < 0 ? 'stern' : 'proud', L: h < 0 ? 'up' : 'hip', R: h < 0 ? 'point' : 'thumb', headTilt: tilt(f, 5, 0.3) }, [-0.95, 0.42, 2.2]); A('tolib', { expr: 'shock', ...(h < 0 ? { L: 'wave', R: 'hang' } : flap(f)), headTilt: tilt(f, 6, 0.4) }, [1.1, 0.42 + j, 1.4], { g0: 0.42 }); break; }
    case 'pax': [['talaba', -4.35, 0.0], ['opa', -3.45, 0.35], ['buva', -2.5, 0.35], ['xonim', -1.65, 0.0]].forEach(([w, x, z], k) => A(w, { expr: k === 1 && f > 270 ? 'nervous' : 'shock', ...(k % 2 ? { L: 'mouth', R: 'wave' } : { L: 'up', R: 'mouth' }), look: 0.3, headTilt: tilt(f, 7, 0.32, k) }, [x, 1.0, -2.7 + z])); break;
    case 'bld': { [['bola', 0.55, -2.4], ['sayyoh', 3.0, -2.4]].forEach(([w, x, z], k) => A(w, { expr: 'shock', ...flap(f + k * 4, k) }, [x, 1.0, z])); const t = f - 283;
      A('bakir', { expr: f < 306 ? 'think' : 'shock', ...(f < 306 ? { L: 'chin', R: 'holdUp', propR: 'rock' } : { L: 'wave', R: 'holdUp', propR: 'rock' }), look: 0.7, headTilt: tilt(f, 7, 0.22) }, [0.95, 0.6, 2.0]); A('tolib', { expr: f < 311 ? 'shock' : 'nervous', ...mo('Shrugging', t * 1.15), headTilt: tilt(f, 7, 0.26, 2) }, [2.5, 0.6, 1.9]); A('sobir', { expr: 'hungry', L: f < 311 ? 'hang' : 'up', R: 'up', headTilt: tilt(f, 6, 0.35, 1) }, [1.75, 0.6 + (f > 311 ? 0.1 * bob() : 0), 1.0], { g0: 0.6 }); break; }
    case 'clean': { const m = f * 0.32, x = -0.55 + 0.35 * Math.sin(m); A('sobir', { expr: f < 372 ? 'smile' : 'proud', L: 'hold', R: { a: 'hold', b: 'holdUp', t: osc(0.32) }, propR: 'mop', headTilt: tilt(f, 6, 0.32) }, [x, LAID, 1.6]); A('tolib', { expr: 'bliss', L: 'point', R: 'thumb', headTilt: tilt(f, 6, 0.25, 1), talk: talk(f, 340, 392) }, [1.25, LAID, 0.6]); break; }
    case 'strong': { const h = f - 419; globalThis.SWING = r1(h < -8 ? -0.5 : h < 0 ? lerp(-0.5, 2.35, Math.pow((h + 8) / 8, 2)) : 2.35 - 1.2 * Math.min(1, h / 6)); const sh = h >= 0 && h < 16 ? 0.05 * Math.sin(h * 2.6) * (1 - h / 16) : 0;
      A('bakir', { expr: h < 0 ? 'chomp' : h < 14 ? 'dizzy' : 'beam', L: 'hip', R: h < -8 ? 'up' : h < 0 ? { a: 'up', b: 'hang', t: r1((h + 8) / 8) } : h < 12 ? { a: 'hang', b: 'holdUp', t: r1(h / 12) } : 'holdUp', propR: 'sledge', headTilt: r1(h > 0 && h < 16 ? 9 * Math.sin(h * 2.4) : 0) }, [-0.75 + sh, LAID, 1.5], { pk: 'w' + globalThis.SWING, dx: -110 }); A('tolib', { expr: f < 419 ? 'grin' : 'laugh', L: f < 419 ? 'point' : 'up', R: f < 419 ? 'hip' : 'thumb', headTilt: tilt(f, 6, 0.3) }, [1.2, LAID, 0.3]); break; }
    case 'scatter': { const p = f > 488; [['tolib', 2.95, 2.0], ['bakir', 3.95, 1.0]].forEach(([w, x, z], k) => A(w, { expr: f < 478 ? 'nervous' : p ? 'pain' : 'panic', ...(p ? (k ? { L: 'mouth', R: 'up' } : { L: 'up', R: 'mouth' }) : { L: 'wave', R: k ? 'hang' : 'wave' }), look: -0.6, headTilt: tilt(f, 7, 0.45, k), squash: p ? 0.12 : 0 }, [x + 0.012 * Math.sin(f * 1.7 + k), 0, z])); break; }
    case 'laugh': [['bola', 0.6, -2.3], ['sayyoh', 3.0, -2.3]].forEach(([w, x, z], k) => A(w, { expr: 'laugh', ...flap(f, k) }, [x, 1.0 + 0.08 * bob(k), z], { g0: 1 })); [['bakir', 0.95, 2.0], ['sobir', 1.75, 1.0], ['tolib', 2.5, 1.9]].forEach(([w, x, z], k) => A(w, { expr: 'laugh', L: k === 1 ? 'up' : 'hold', R: k === 1 ? 'up' : k ? 'hold' : 'point', headTilt: r1(9 * Math.sin(f * 0.55 + k * 1.4)) }, [x, 0.6 + 0.09 * bob(k), z], { g0: 0.6 })); break;
    case 'but': A('eng', { expr: f < 572 ? 'sly' : f < 600 ? 'smirk' : 'wink', L: 'hip', R: f < 574 ? 'holdUp' : 'up', headTilt: tilt(f, 5, 0.18), talk: talk(f, 554, 582) }, [-0.32, 0, 2.3]); break;
    case 'save': { const ok = f > 654; A('eng', { expr: ok ? 'proud' : 'nervous', L: ok ? 'thumb' : 'up', R: ok ? 'hip' : 'wave', look: ok ? 0 : 0.8, headTilt: tilt(f, 6, ok ? 0.25 : 0.5) }, [-1.15, 0.5, -0.4]); break; }
    case 'round': { const h = f > 706; A('eng', { expr: h ? 'smirk' : 'think', L: 'hip', R: h ? 'point' : 'chin', headTilt: tilt(f, 5, 0.22) }, [-0.85, 1.3, -0.9]); A('sobir', { expr: h ? 'panic' : 'smile', ...(h ? flap(f) : { L: 'hang', R: 'thumb' }), headTilt: tilt(f, 7, h ? 0.6 : 0.25) }, [0.95, 1.3 + (h ? 0.12 * bob() : 0), -0.9], { g0: 1.3 }); break; }
    case 'sharp': A('eng', { expr: f < 752 ? 'proud' : 'grin', L: 'hip', R: f < 752 ? 'point' : 'thumb', headTilt: tilt(f, 5, 0.22), talk: talk(f, 731, 770) }, [-0.85, 1.3, -0.9]); A('sobir', { expr: 'shock', L: 'wave', R: 'chin', look: -0.4, headTilt: tilt(f, 6, 0.24, 1) }, [0.95, 1.3, -0.9]); break;
    case 'lock': break;
    case 'heavy': break;
    case 'absorb': A('eng', { expr: f < 892 ? 'smile' : 'bliss', L: 'hip', R: 'holdUp', propR: 'coffee', headTilt: tilt(f, 5, 0.16) }, [0.75, -0.99, 2.7]); break;
    case 'rain': A('eng', { expr: 'smile', L: 'hip', R: 'holdUp', propR: 'umbrella', headTilt: tilt(f, 5, 0.2) }, [-0.75, LAID, 2.4], { cs: 1.05 }); A('bakir', { expr: f < 940 ? 'pain' : 'sad', ...(f < 940 ? flap(f) : { L: 'hang', R: 'hang' }), headTilt: tilt(f, 6, 0.4) }, [1.15, LAID, 1.6], { cs: 1.05 }); break;
    case 'drain': A('eng', { expr: 'proud', L: 'point', R: 'hip', look: -0.6, headTilt: tilt(f, 5, 0.22) }, [0.8, -0.99, 2.7]); break;
    case 'heat': A('sobir', { expr: f < 1034 ? 'pain' : 'dizzy', L: 'wave', R: f < 1034 ? { a: 'mouth', b: 'wave', t: osc(0.6) } : 'hang', headTilt: tilt(f, 8, 0.25) }, [0.95, LAID, 1.6]); A('tolib', { expr: 'nervous', L: 'up', R: 'hang', headTilt: tilt(f, 7, 0.2, 1) }, [-1.0, LAID, 1.0]); globalThis.SPIN = r1(-f * 0.3); if (f >= 1034) out[0].key += f; break;
    case 'bend': A('sobir', { expr: 'panic', ...flap(f), headTilt: tilt(f, 8, 0.5) }, [2.35, 0.1 * bob(), -1.2], { g0: 0 }); A('tolib', { expr: 'shock', L: 'up', R: 'up', headTilt: tilt(f, 8, 0.45, 1) }, [-2.4, 0.1 * bob(1), -1.6], { g0: 0 }); break;
    case 'end': A('eng', { expr: f < 1102 ? 'proud' : 'wink', L: f < 1100 ? 'point' : { a: 'wave', b: 'up', t: osc(0.5) }, R: 'holdUp', propR: 'rock', headTilt: tilt(f, 5, 0.3) }, [-0.12, LAID, 3.6]); break;
  }
  return out; };
const q2 = (x) => Math.round(x * 100) / 100;
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
export const fxAt = (f, T) => { const S = shotAt(f), out = [], x0 = X[S.set];
  const puff = (a, x, z, s = 1, n = 16, y = 0) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('puff' + t, (p) => { p.g.translate(150, 560); p.g.scale(1.4, 1.4); T.fxPuff(p, t); }, [x + x0, y, z], s)); };
  const burst = (a, x, y, z, s, n = 10) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('b' + t, (p) => { p.g.translate(50, 450); T.fxBurst(p, t, '#ffe45c', 12, 60, 240); }, [x + x0, y, z], s)); };
  if (S.id === 'lay') { for (const [x, z] of [[-1.7, 2.6], [1.7, 2.6], [-2.2, 0.4], [2.2, 0.4], [0, 3.6]]) puff(236, x, z, 1.4, 18, 0.3); }
  if (S.id === 'rails') for (let i = 0; i < 3; i++) burst(88 + i * 6, [-0.9, 0.9, 0][i], panelY(f) - 0.4, 3.4, 0.35, 8);
  if (S.id === 'pour') for (let i = 0; i < 9; i++) puff(172 + i * 6, [-1.5, 1.4, 0][i % 3], 0.7, 1.3, 16, 0.1);
  if (S.id === 'strong') { burst(419, -0.12, 0.25, 1.75, 0.8, 9); }
  if (S.id === 'scatter') for (let i = 0; i < 8; i++) puff(486 + i * 5, 1.9 + (i % 3) * 0.5, -1 + (i % 4), 1.5, 16, 0.2);
  if (S.id === 'save') { for (let i = 0; i < 8; i++) puff(632 + i * 3, 1.7, trackZ(632 + i * 3) + 0.4, 1.3, 14, 0.2); burst(655, 1.0, 0.2, trackZ(f) + 1.2, 1.7, 10); }
  if (S.id === 'round') { puff(710, -1.6, 2.4, 1, 14, 0.9); puff(710, 1.7, 2.4, 1, 14, 0.9); }
  if (S.id === 'lock') { burst(809, 0, 0.1, 2.3, 1.6, 10); }
  if (S.id === 'heavy') for (let i = 0; i < 6; i++) puff(829 + i * 7, i % 2 ? 1.9 : 2.3, wagonZ(829 + i * 7) + 5, 1.1, 14, 0.2);
  if (S.id === 'bend') { burst(1064, 0, 0.1, 1.6, 1.3, 9); puff(1064, 1.4, 1.5, 1.4, 16); puff(1064, -1.6, 0.5, 1.4, 16); }
  if (S.id === 'end') { for (const x of [-1.9, 1.9]) puff(1090, x, 2.4, 1.5, 16, 0.3); }
  return out; };
