// "Jinsi siri": why jeans have copper rivets. 40.29 s, 1209 frames. Word starts (frames) are in the project notes of transcribe.py output.
export const FPS = 30, TOTAL = 1209;
export const SHOTS = [
  { id: 'hook', a: 0, b: 48, set: 'pocket' }, { id: 'corner', a: 49, b: 75, set: 'pocket' }, { id: 'thread', a: 76, b: 114, set: 'shop' }, { id: 'rivets', a: 115, b: 163, set: 'shop' }, { id: 'demand', a: 164, b: 202, set: 'shop' },
  { id: 'years', a: 203, b: 280, set: 'studio' }, { id: 'decor', a: 281, b: 332, set: 'studio' }, { id: 'scratch', a: 333, b: 396, set: 'pocket' }, { id: 'laugh', a: 397, b: 447, set: 'studio' },
  { id: 'lens', a: 448, b: 495, set: 'park' }, { id: 'shrug', a: 496, b: 576, set: 'park' }, { id: 'miner', a: 577, b: 627, set: 'mine' }, { id: 'load', a: 628, b: 684, set: 'pocket' }, { id: 'strain', a: 685, b: 730, set: 'pocket' },
  { id: 'rip', a: 731, b: 749, set: 'pocket' }, { id: 'fall', a: 750, b: 776, set: 'mine' }, { id: 'think', a: 777, b: 813, set: 'shop' }, { id: 'force', a: 814, b: 862, set: 'pocket' }, { id: 'fix', a: 863, b: 936, set: 'pocket' },
  { id: 'tug', a: 937, b: 996, set: 'desert' }, { id: 'trick', a: 997, b: 1051, set: 'shop' }, { id: 'world', a: 1052, b: 1134, set: 'world' }, { id: 'final', a: 1135, b: 1208, set: 'pocket' } ];
export const HITS = [2, 20, 38], BANGS = [893, 916], TORN = 752;
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const easeOut = (t) => 1 - Math.pow(1 - clamp(t), 3);
const back = (t, s = 1.7) => { t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1; };
const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
const ramp = (f, a, b) => clamp((f - a) / (b - a));
const rng = (s) => () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };



export const tugX = (f) => 0.1 * Math.sin(f * 0.42);
const BASE = { az: 112, el: 52, sky: '#e6e8ff', ground: '#a88a8a', hemi: 1.7, sun: '#fff0d2', sunI: 1.75, fog: '#eaf4ff', fogNear: 24, fogFar: 95, skyTop: '#3f8fe8', skyHor: '#cfeaff', sat: 1.2, vig: 0.42, shadowExt: 8, bloom: 0.5, ao: 0.5, rim: 0.12 };
export const lightFor = (S, f) => ({ ...BASE,
  ...(S.set === 'shop' ? { gain: '#fff4e2', sun: '#ffe4b4', vig: 0.5 } : {}), ...(S.set === 'pocket' ? { az: 62, el: 40, shadowExt: 7, vig: 0.5, hemi: 1.55, sunI: 2.0 } : {}),
  ...(S.id === 'strain' || S.id === 'rip' ? { gain: '#ffeadd', vig: 0.65 } : {}), ...(S.id === 'force' ? { hemi: 1.25, vig: 0.7 } : {}),
  ...(S.set === 'park' ? { shadowExt: 11, fogNear: 40, fogFar: 160, fog: '#d8efff', az: 100, sunI: 1.9 } : {}), ...(S.set === 'mine' ? { sky: '#e0d0ff', ground: '#7a5a70', hemi: 1.35, sunI: 1.35, sun: '#ffd49a', fog: '#2a1840', fogNear: 9, fogFar: 34, vig: 0.62, az: 80, el: 62 } : {}),
  ...(S.set === 'desert' ? { shadowExt: 9, fogNear: 45, fogFar: 190, fog: '#ffe0b0', skyTop: '#2f8fe8', skyHor: '#ffe9c4', az: 70, sunI: 2.0 } : {}), ...(S.set === 'world' ? { shadowExt: 16, fogNear: 60, fogFar: 210, fog: '#d4ecff', az: 70, sunI: 1.95 } : {}) });
const cartZ = (f) => lerp(-9, 1.0, easeOut(ramp(f, 570, 627)));
export const worldAt = (f) => ({ cartZ: cartZ(f) });
const flyZ = (f) => lerp(7, -40, ramp(f, 1052, 1134) * 0.75 + 0.25 * smooth(ramp(f, 1052, 1134)));
const CAMS = {
  hook: [ { f: 0, pos: [101.0, 3.05, 4.6], look: [101.0, 3.25, 0.6], fov: 34, roll: -7 }, { f: 13, pos: [100.95, 3.0, 4.9], look: [100.95, 3.15, 0.6], fov: 36, roll: -4 }, { f: 48, pos: [100.05, 2.6, 8.2], look: [100.05, 2.75, 0], fov: 46, roll: 1 } ],
  corner: [ { f: 49, pos: [99.0, 3.1, 4.6], look: [99.0, 3.2, 0], fov: 42, roll: 4 }, { f: 57, pos: [99.1, 3.1, 4.5], look: [99.1, 3.2, 0], fov: 41, roll: 3 }, { f: 66, pos: [101.0, 3.1, 4.4], look: [101.0, 3.2, 0], fov: 41, roll: -4 }, { f: 75, pos: [101.05, 3.15, 4.0], look: [101.05, 3.25, 0], fov: 40, roll: -3 } ],
  thread: [ { f: 76, pos: [0.5, 1.45, 6.0], look: [0.05, 1.35, 1.9], fov: 44, roll: 3 }, { f: 114, pos: [-0.3, 1.4, 5.3], look: [0.05, 1.4, 1.9], fov: 44, roll: -3 } ],
  rivets: [ { f: 115, pos: [-0.5, 1.95, 5.6], look: [0, 1.35, 1.4], fov: 46, roll: -4 }, { f: 163, pos: [0.35, 1.75, 4.9], look: [0, 1.3, 1.4], fov: 44, roll: 2 } ],
  demand: [ { f: 164, pos: [0.6, 1.35, 7.6], look: [0.3, 1.2, 2.6], fov: 50, roll: 3 }, { f: 202, pos: [0.1, 1.45, 7.4], look: [0.35, 1.2, 2.6], fov: 49, roll: -2 } ],
  years: [ { f: 203, pos: [199.4, 1.3, 7.4], look: [200, 1.5, 0.4], fov: 47, roll: -4 }, { f: 246, pos: [200.3, 1.45, 7.0], look: [200, 1.6, 0.4], fov: 47, roll: 1 }, { f: 280, pos: [200, 1.7, 7.5], look: [200, 1.9, 0], fov: 50, roll: 0 } ],
  decor: [ { f: 281, pos: [200.7, 1.6, 5.2], look: [200, 1.55, 0.4], fov: 55, roll: 4 }, { f: 332, pos: [199.6, 1.6, 6.2], look: [200, 1.65, 0.4], fov: 50, roll: -3 } ],
  scratch: [ { f: 333, pos: [100.4, 3.0, 7.6], look: [100.3, 3.05, 0.4], fov: 46, roll: -3 }, { f: 356, pos: [100.7, 3.0, 6.4], look: [100.5, 2.95, 0.4], fov: 42, roll: 3 }, { f: 396, pos: [100.3, 2.7, 7.6], look: [100.25, 2.7, 0.4], fov: 42, roll: -1 } ],
  laugh: [ { f: 397, pos: [200.4, 1.5, 5.0], look: [200, 1.45, 0.8], fov: 47, roll: 4 }, { f: 447, pos: [199.8, 1.4, 6.1], look: [200, 1.45, 0.6], fov: 47, roll: -3 } ],
  lens: [ { f: 448, pos: [399.6, 1.5, 6.4], look: [400, 1.2, 1], fov: 44, roll: -3 }, { f: 495, pos: [400.25, 1.15, 5.0], look: [400.08, 1.1, 1], fov: 42, roll: 2 } ],
  shrug: [ { f: 496, pos: [400.5, 1.4, 6.0], look: [400, 1.25, 1], fov: 45, roll: 3 }, { f: 528, pos: [400, 1.5, 6.2], look: [400, 1.3, 1], fov: 46, roll: 0 }, { f: 576, pos: [399.8, 3.1, 9.6], look: [400, 1.3, 0], fov: 50, roll: -2 } ],
  miner: [ { f: 577, pos: [499.2, 1.3, 5.9], look: [500, 1.6, -4], fov: 52, roll: -4 }, { f: 627, pos: [500.5, 1.55, 6.4], look: [500, 1.65, 0], fov: 54, roll: 2 } ],
  load: [ { f: 628, pos: [100.5, 3.4, 8.0], look: [100, 3.5, 0], fov: 46, roll: 3 }, { f: 684, pos: [99.7, 3.0, 7.7], look: [100, 3.1, 0], fov: 46, roll: -3 } ],
  strain: [ { f: 685, pos: [100.6, 3.4, 5.6], look: [100.8, 3.3, 0.2], fov: 42, roll: -4 }, { f: 730, pos: [101.2, 3.2, 4.4], look: [101.1, 3.25, 0.2], fov: 38, roll: 4 } ],
  rip: [ { f: 731, pos: [100.7, 3.0, 6.0], look: [100.5, 3.0, 0], fov: 46, roll: 5 }, { f: 749, pos: [100.1, 2.7, 7.6], look: [100.1, 2.5, 0], fov: 48, roll: -3 } ],
  fall: [ { f: 750, pos: [500.5, 1.2, 5.2], look: [500, 1.1, 0.4], fov: 50, roll: 4 }, { f: 776, pos: [499.8, 1.35, 6.0], look: [500, 1.15, 0.4], fov: 48, roll: -3 } ],
  think: [ { f: 777, pos: [-0.5, 2.1, 5.8], look: [0, 1.6, 1.2], fov: 47, roll: -4 }, { f: 813, pos: [0.2, 1.9, 5.4], look: [0, 1.75, 1.0], fov: 47, roll: 2 } ],
  force: [ { f: 814, pos: [100, 2.9, 7.8], look: [100, 3.0, 0], fov: 50, roll: -3 }, { f: 838, pos: [99.7, 3.1, 6.9], look: [100, 3.15, 0], fov: 54, roll: 2 }, { f: 862, pos: [100.2, 3.1, 6.6], look: [100, 3.2, 0], fov: 53, roll: -2 } ],
  fix: [ { f: 863, pos: [98.3, 3.2, 6.0], look: [99.2, 3.25, 0.4], fov: 42, roll: 4 }, { f: 896, pos: [98.6, 3.1, 5.0], look: [99.0, 3.2, 0.2], fov: 40, roll: 2 }, { f: 912, pos: [101.5, 3.1, 4.9], look: [101.0, 3.25, 0.2], fov: 40, roll: -4 }, { f: 936, pos: [100.2, 2.9, 7.6], look: [100, 2.85, 0], fov: 46, roll: 0 } ],
  tug: [ { f: 937, pos: [600.6, 1.2, 8.4], look: [600, 1.35, 0], fov: 57, roll: -4 }, { f: 996, pos: [599.7, 1.5, 8.0], look: [600, 1.4, 0], fov: 56, roll: 3 } ],
  trick: [ { f: 997, pos: [0.3, 1.5, 5.9], look: [0.12, 1.45, 1.9], fov: 42, roll: 3 }, { f: 1051, pos: [0.05, 1.5, 4.7], look: [0.2, 1.45, 1.9], fov: 40, roll: -2 } ],
  final: [ { f: 1135, pos: [99.9, 2.7, 9.0], look: [100, 2.8, 0], fov: 46, roll: 2 }, { f: 1170, pos: [100.1, 2.75, 8.4], look: [100.1, 2.85, 0], fov: 45, roll: 0 }, { f: 1200, pos: [101.0, 3.05, 4.6], look: [101.05, 3.27, 0.4], fov: 32, roll: -6 }, { f: 1208, pos: [101.0, 3.05, 4.5], look: [101.05, 3.28, 0.4], fov: 31, roll: -7 } ] };
const FOCUS = { hook: [100.6, 2.8, 0.9], corner: [100, 3.2, 0.2], thread: [0, 1.4, 1.9], rivets: [0, 1, 1.5], demand: [0.3, 1.2, 2.8], years: [200, 1.4, 0.9], decor: [200, 1.5, 0.7], scratch: [100.4, 3, 0.7], laugh: [200, 1.4, 0.8], lens: [400, 1.2, 1], shrug: [400, 1.2, 0.6], miner: [500, 1.2, 0.9], load: [100, 3, 0.3], strain: [101, 3.2, 0.3], rip: [100, 3, 0.4], fall: [500, 1, 0.5], think: [0, 1.4, 1], force: [100, 3.2, 0.2], fix: [100, 3.2, 0.2], tug: [600, 1.2, 0.2], trick: [0, 1.4, 1.9], final: [100.4, 3, 0.6] };
const KICKS = [...HITS.map((f) => ({ f, a: 0.04 })), { f: 172, a: 0.015 }, { f: 183, a: 0.015 }, { f: 194, a: 0.015 }, { f: 634, a: 0.03 }, { f: 645, a: 0.03 }, { f: 657, a: 0.035 }, { f: 669, a: 0.03 }, { f: 676, a: 0.03 }, { f: 734, a: 0.05 }, { f: 760, a: 0.035 }, { f: 767, a: 0.03 }, { f: 801, a: 0.015 }, ...BANGS.map((f) => ({ f, a: 0.06 })), { f: 956, a: 0.025 }];
const keyed = (K, f) => {
  if (f <= K[0].f) return { ...K[0] };
  if (f >= K[K.length - 1].f) return { ...K[K.length - 1] };
  for (let i = 0; i < K.length - 1; i++) if (f >= K[i].f && f <= K[i + 1].f) {
    const t = smooth((f - K[i].f) / (K[i + 1].f - K[i].f)), a = K[i], b = K[i + 1];
    return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll || 0, b.roll || 0, t) };
  }
};



export const camAt = (f) => { const S = shotAt(f); let c;
  if (S.id === 'world') { const z = flyZ(f), u = ramp(f, 1052, 1134); c = { pos: [700 + 0.25 * Math.sin(u * 5), lerp(2.1, 3.3, smooth(u)), z], look: [700 + 0.7 * Math.sin(u * 6 + 0.6), lerp(3.0, 3.0, u), z - 9], fov: 62, roll: 5 * Math.sin(u * 5.5) }; }
  else c = keyed(CAMS[S.id], f);
  c.pos = [c.pos[0] + 0.012 * Math.sin(f * 0.13), c.pos[1] + 0.010 * Math.sin(f * 0.17 + 1), c.pos[2]]; c.roll = c.roll || 0;
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 8) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 8); c.look = [c.look[0], c.look[1] + s * 2, c.look[2]]; c.roll += s * 22; } }
  c.flash = Math.max(0, ...SHOTS.slice(1).map((s) => (f >= s.a && f < s.a + 2 ? 0.07 * (1 - (f - s.a) / 2) : 0)), ...BANGS.map((b) => (f >= b && f < b + 3 ? 0.035 * (1 - (f - b) / 3) : 0)));
  const F = S.id === 'world' ? [700, 2, c.pos[2] - 8] : FOCUS[S.id]; c.F = F; c.shadowAt = S.set === 'pocket' ? F : [F[0], 0, F[2]]; return c; };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f); return { focus: dist(C.pos, C.F), cinf: ['pocket', 'world', 'desert', 'park'].includes(S.set) ? 0 : 10, near: 0.12 }; };
const CAST = {
  usta: { outfit: 'tailor', top: '#8a2f52', hairStyle: 'hair', hair: '#8d8792', moustache: '#6d6672', glasses: 'round' },
  shog1: { outfit: 'apron', top: '#3fa86a', hat: 'flatcap', hatCol: '#c9803a' }, shog2: { outfit: 'apron', top: '#e8743a', hairStyle: 'spiky', hair: '#6a3a20' },
  konchi: { outfit: 'jeans', base: 'check', top: '#d8482e', denim: '#3566c4', hat: 'hardhat', hatCol: '#ffc530', beard: '#a8622a' },
  dizayn: { outfit: 'suit', top: '#2a2438', shirt: '#ff7fb0', hat: 'beanie', hatCol: '#e2368a', glasses: 'aviator', goatee: '#2a1c22' }, moda: { outfit: 'dress', top: '#7a3fd0', hairStyle: 'bun', hair: '#e8b23a' },
  xar1: { outfit: 'jeans', top: '#ffd23f', denim: '#3f7fd8', hairStyle: 'curly', hair: '#3a221a' }, xar2: { outfit: 'jeans', base: 'hoodie', top: '#ff6f61', denim: '#2f4f9e', hairStyle: 'pigtails', hair: '#2a1c22' },
  yigit: { outfit: 'jeans', base: 'hoodie', top: '#28b58a', denim: '#3a72d0', hairStyle: 'spiky', hair: '#d98a2c' }, qiz: { outfit: 'jeans', top: '#ff8fc0', denim: '#4f8fe0', hairStyle: 'bun', hair: '#5a2f1c' },
  amaki: { outfit: 'jeans', base: 'check', top: '#4f9f5a', denim: '#2f4f9e', hairStyle: 'bald', hair: '#a8a4b0', moustache: '#8d8792' }, bola: { outfit: 'jeans', top: '#ff9430', denim: '#5a93e0', hat: 'cap', hatCol: '#e2362c' }, opa: { outfit: 'jeans', base: 'hoodie', top: '#a86af0', denim: '#3566c4', hairStyle: 'pigtails', hair: '#8a3a22' },
  pol1: { outfit: 'jeans', base: 'check', top: '#3f8bf0', denim: '#27418f', hat: 'straw' }, pol2: { outfit: 'jeans', top: '#fff1d4', denim: '#3566c4', hat: 'fedora', hatCol: '#7a4a2e', beard: '#4a2f22' }, pol3: { outfit: 'jeans', base: 'check', top: '#ffb52e', denim: '#4f8fe0', hairStyle: 'hair', hair: '#b5502a', moustache: '#b5502a' } };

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
const r2 = (v) => Math.round(v * 100) / 100;
// hammer swing: wind up, then strike exactly on each hit frame. t: 0 = raised, 1 = on the target
const swing = (f, hits, up = 11) => { let t = 0; for (const h of hits) { if (f >= h - 3 && f < h) t = Math.pow((f - h + 4) / 4, 1.5); else if (f >= h && f < h + 3) t = 1; else if (f >= h + 3 && f < h + 3 + up) t = Math.max(t, 1 - smooth((f - h - 3) / up)); } return r2(t); };
export const actorsAt = (f, T) => {
  const S = shotAt(f), out = [];
  const A = (who, opts, pos, extra = {}) => { const o = { blink: blinkAt(f, who.length * 7 + who.charCodeAt(1)), ...opts }, cy = extra.cy ?? 975;
    out.push({ key: who + JSON.stringify(o) + cy + (extra.pk || ''), draw: (p) => { const g = p.g; g.save(); g.translate(300, cy); g.scale(extra.cs || CS, extra.cs || CS); globalThis.HAM = o.ham ?? 0; T.rick(g, CAST[who], o); if (extra.post) extra.post(g); g.restore(); }, x: pos[0], y: pos[1], z: pos[2], ground: extra.g0 ?? pos[1], ...extra }); };
  const bob = (k = 0) => Math.abs(Math.sin(f * 0.4 + k)), osc = (w, k = 0) => r1(0.5 + 0.5 * Math.sin(f * w + k));
  switch (S.id) {
    case 'hook': { const t = swing(f, HITS); A('usta', { expr: t > 0.7 ? 'pain' : f > 40 ? 'proud' : 'grin', L: 'hip', R: { a: 'up', b: 'wave', t }, propR: 'hammer', ham: r2(lerp(-0.75, 1.0, t)), headTilt: r1(lerp(-7, 6, t)), squash: r2(0.05 * t) }, [100.7, 1.77, 1.2], { s: 0.85 });
      if (f > 14) A('shog1', { expr: t > 0.7 ? 'nervous' : 'shock', L: 'wave', R: { a: 'point', b: 'holdUp', t: osc(0.3) }, look: 0.9, headTilt: tilt(f, 5, 0.3) }, [99.35, 1.77, 1.15], { s: 0.78 }); break; }
    case 'thread': { const toss = f >= 97; A('usta', { expr: f < 84 ? 'think' : f < 97 ? 'stern' : 'sly', L: 'hip', R: f < 94 ? 'holdUp' : f < 97 ? 'chin' : { a: 'wave', b: 'up', t: osc(0.2) }, propR: toss ? null : 'spool', headTilt: f >= 84 && f < 97 ? r1(10 * Math.sin((f - 84) * 0.8)) : tilt(f, 4, 0.2), look: f < 97 ? 0.8 : 0.3 }, [0, 0, 1.9]); break; }
    case 'rivets': A('usta', { expr: f < 130 ? 'hungry' : 'proud', L: { a: 'wave', b: 'up', t: osc(0.4) }, R: 'holdUp', propR: 'rivet', look: tilt(f, 0.8, 0.2), headTilt: tilt(f, 6, 0.28) }, [0.05, 0.22, 0.55], { g0: 0 }); break;
    case 'demand': { const H = [172, 183, 194]; A('usta', { expr: 'stern', L: 'hip', R: { a: 'point', b: 'holdUp', t: r1(0.35 * osc(0.6)) }, talk: talk(f, 164, 198), look: 0.7, headTilt: tilt(f, 6, 0.4) }, [-0.62, 0, 2.9]); const t = swing(f, H, 7);
      A('shog1', { expr: t > 0.6 ? 'pain' : 'grin', L: { a: 'up', b: 'point', t }, R: 'hang', propL: 'hammer', ham: r2(lerp(0.5, -1.35, t)), headTilt: r1(lerp(5, -8, t)) }, [1.32, 0, 2.8]); A('shog2', { expr: 'shock', L: 'hold', R: 'hold', look: 0.6, headTilt: tilt(f, 5, 0.3) }, [0.42, 0, 1.0]); break; }
    case 'years': { const l = f >= 250; A('dizayn', { expr: l ? 'think' : 'proud', L: 'hip', R: l ? 'chin' : { a: 'point', b: 'holdUp', t: osc(0.25) }, look: 0.7, talk: talk(f, 228, 248), headTilt: tilt(f, 5, 0.25) }, [199.0, 0, 1.3]); A('moda', { expr: l ? 'bored' : 'smile', L: l ? 'chin' : 'point', R: 'hip', look: -0.7, headTilt: tilt(f, 5, 0.22, 2) }, [201.05, 0, 1.2]);
      if (f < 249) { const t = smooth(ramp(f, 200, 224)); A('xar1', { expr: 'hungry', ...(t < 1 ? run(f, 1) : {}), L: 'wave', R: 'point', headTilt: tilt(f, 6, 0.4) }, [lerp(197.2, 199.35, t), 0, 3.0]); A('xar2', { expr: 'beam', ...(t < 1 ? run(f, -1, 1) : {}), L: 'point', R: 'wave', headTilt: tilt(f, 6, 0.36, 1) }, [lerp(202.8, 200.75, t), 0, 3.1]); } break; }
    case 'decor': A('dizayn', { expr: f < 300 ? 'smirk' : 'bliss', L: f < 300 ? 'hip' : 'mouth', R: 'point', look: 0.7, headTilt: tilt(f, 7, 0.2) }, [199.0, 0, 1.0]); A('moda', { expr: f < 300 ? 'smile' : 'beam', L: 'point', R: f < 304 ? 'hip' : 'chin', look: -0.6, headTilt: tilt(f, 7, 0.22, 1) }, [201.05, 0, 0.9]); break;
    case 'scratch': A('yigit', { expr: f < 350 ? 'smile' : f < 372 ? 'panic' : 'sad', ...(f < 350 ? { L: 'hip', R: 'point' } : flap(f)), look: 0.8, headTilt: tilt(f, 7, f < 350 ? 0.2 : 0.6) }, [99.42, 1.6, 1.2], { s: 0.86 }); break;
    case 'laugh': [['xar1', 199.1, 0.7], ['moda', 200.95, 0.6], ['dizayn', 200.0, -0.5]].forEach(([w, x, z], k) => A(w, { expr: 'laugh', ...(k === 2 ? { L: 'hold', R: 'hold' } : k ? { L: 'point', R: Math.floor(f / 5) % 2 ? 'hold' : 'hip' } : { R: 'point', L: Math.floor(f / 5) % 2 ? 'hold' : 'hip' }), headTilt: tilt(f, 11, 0.55, k * 2), squash: r2(0.035 * Math.sin(f * 1.1 + k)) }, [x, k === 2 ? 0.42 : 0.05 * bob(k), z], { g0: 0 })); break;
    case 'lens': { const t = r2(back(ramp(f, 456, 466))), px = r1(-46 + 6 * Math.sin(f * 0.16)); A('yigit', { expr: f < 474 ? 'think' : 'shock', L: 'chin', R: 'hold', look: -0.3, headTilt: r1(-6 + 3 * Math.sin(f * 0.15)) }, [400, 0, 1], { pk: 'ln' + t + px, post: (g) => { if (t <= 0.02) return; g.save(); g.translate(-px - 4, -318); g.lineCap = 'round'; g.save(); g.scale(t, t); const L = (x0, y0, x1, y1, w, c) => { g.lineWidth = w; g.strokeStyle = c; g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1, y1); g.stroke(); }; L(84, 84, 170, 176, 40, '#2b1f1c'); L(86, 86, 168, 174, 24, '#c8402e'); g.beginPath(); g.arc(0, 0, 118, 0, 7); g.save(); g.clip(); g.fillStyle = '#4f86e0'; g.fillRect(-130, -130, 260, 260); for (let i = -14; i < 14; i++) L(i * 20 - 130, 130, i * 20 + 130, -130, 5, 'rgba(20,40,110,.22)'); g.setLineDash([24, 15]); L(-130, -72, 130, -72, 9, '#ffb347'); L(-74, -130, -74, 130, 9, '#ffb347'); g.setLineDash([]); g.restore(); T.drawProp(g, 'rivet', 12, 14, 1.85); g.lineWidth = 27; g.strokeStyle = '#2b1f1c'; g.beginPath(); g.arc(0, 0, 118, 0, 7); g.stroke(); g.lineWidth = 13; g.strokeStyle = '#ffcf2e'; g.stroke(); g.lineWidth = 9; g.strokeStyle = 'rgba(255,255,255,.9)'; g.beginPath(); g.arc(0, 0, 92, 3.5, 4.5); g.stroke(); g.restore(); g.restore(); } }); break; }
    case 'shrug': [['yigit', 400, 1.3, -99], ['qiz', 398.95, 0.9, -99], ['amaki', 401.05, 0.9, -99], ['bola', 399.45, -0.7, 540], ['opa', 400.6, -0.7, 544], ['xar1', 398.3, -0.6, 548], ['xar2', 401.75, -0.6, 551], ['pol3', 397.6, -2.2, 555], ['pol1', 399.95, -2.4, 557], ['moda', 402.3, -2.3, 560]].forEach(([w, x, z, t0], k) => { const t = t0 < 0 ? 1 : back(ramp(f, t0, t0 + 9)); if (t <= 0.03) return; const e = ['shock', 'think', 'nervous', 'bored'][k % 4];
      A(w, { expr: f > 548 && k < 3 ? ['nervous', 'bored', 'think'][k] : e, ...mo('Shrugging', Math.abs((f - 496 + k * 9) % 100 - 6) * 1.25, { legs: false }), look: tilt(f, 1, 0.14, k), headTilt: tilt(f, 9, 0.16, k * 1.3) }, [x, 0, z], { s: Math.max(0.05, t) }); }); break;
    case 'miner': A('konchi', { expr: f < 604 ? 'grin' : 'proud', L: 'hip', R: { a: 'up', b: 'wave', t: osc(0.35) }, propR: 'pick', headTilt: tilt(f, 6, 0.3), look: tilt(f, 0.7, 0.15) }, [499.95, 0.86 + 0.05 * bob(), cartZ(f) - 0.3], { g0: 0, blob: false }); break;
    case 'fall': { const d = f >= TORN + 3; A('konchi', { expr: d ? 'shock' : 'panic', L: d ? { a: 'up', b: 'wave', t: osc(0.9) } : 'hang', R: d ? { a: 'wave', b: 'up', t: osc(0.9) } : 'hang', look: 0, headTilt: tilt(f, 8, 0.7), squash: r2(0.05 * Math.sin(f * 0.8)) }, [500, 0, 0.35], { pk: 'tr' + r1(Math.sin(f * 0.5)), post: (g) => { const w = 6 * Math.sin(f * 0.5); for (const s of [-1, 1]) { g.fillStyle = '#fff1d4'; g.strokeStyle = '#2b1f1c'; g.lineWidth = 6; g.lineJoin = 'round'; g.beginPath(); g.moveTo(s * 22, -322); g.lineTo(s * 68, -318); g.lineTo(s * (84 + w), -246); g.lineTo(s * (64 + w), -258); g.lineTo(s * (52 + w), -236); g.lineTo(s * (38 + w), -256); g.closePath(); g.fill(); g.stroke(); } } }); break; }
    case 'think': { const i = f >= 800; A('usta', { expr: i ? 'hungry' : 'think', L: i ? 'wave' : 'hip', R: i ? 'up' : 'chin', headTilt: i ? tilt(f, 5, 0.4) : tilt(f, 7, 0.2), look: i ? 0 : -0.5, squash: i ? r2(-0.07 * Math.max(0, 1 - (f - 800) / 8)) : 0 }, [0, 0.2, 0.7], { g0: 0 }); break; }
    case 'fix': { const a = swing(f, [893]), b = swing(f, [916]); A('shog1', { expr: a > 0.6 ? 'pain' : f < 893 ? 'grin' : 'beam', L: { a: 'up', b: 'wave', t: a }, R: f < 893 ? 'hip' : { a: 'wave', b: 'up', t: osc(0.4) }, propL: 'hammer', ham: r2(lerp(0.75, -1.0, a)), headTilt: r1(lerp(7, -6, a)) }, [99.3, 1.77, 1.2], { s: 0.85 });
      A('usta', { expr: b > 0.6 ? 'pain' : f < 916 ? 'smirk' : 'proud', L: 'hip', R: { a: 'up', b: 'wave', t: b }, propR: 'hammer', ham: r2(lerp(-0.75, 1.0, b)), headTilt: r1(lerp(-7, 6, b)) }, [100.7, 1.77, 1.2], { s: 0.85 }); break; }
    case 'tug': { const p = tugX(f); [['pol1', -1.42, 0.35, 1], ['pol3', 1.45, 0.35, -1], ['pol2', -2.0, -0.55, 1], ['konchi', 2.05, -0.55, -1]].forEach(([w, x, z, s], k) => A(w, { expr: f < 968 ? ['pain', 'panic'][k % 2] : ['shock', 'dizzy', 'pain', 'panic'][k], ...run(f * 0.55, 0, k), ...(s > 0 ? { R: 'point', L: 'hold' } : { L: 'point', R: 'hold' }), headTilt: r1(-s * 8 + 5 * Math.sin(f * 0.5 + k)) }, [600 + x + p, 0, z], { roll: s * (0.2 + 0.03 * Math.sin(f * 0.5 + k)) })); break; }
    case 'trick': A('usta', { expr: f < 1030 ? 'proud' : 'wink', L: 'hip', R: 'holdUp', propR: 'rivet', look: 0.6, talk: talk(f, 998, 1026), headTilt: tilt(f, 5, 0.2) }, [0, 0, 1.9]); break;
    case 'world': { [['qiz', -0.75, -7], ['bola', 0.8, -9.5], ['yigit', -0.9, -17], ['opa', 0.85, -19.5], ['amaki', -0.85, -29], ['xar2', 0.8, -31.5], ['xar1', -0.9, -42], ['pol1', 0.85, -44], ['pol3', -0.6, -49], ['qiz', 0.5, -52]].forEach(([w, x, z], k) => { const d = flyZ(f) - z; if (d < 2.7 || d > 26) return; A(w, { expr: ['laugh', 'beam', 'proud'][k % 3], ...flap(f, k), headTilt: tilt(f, 8, 0.4, k) }, [700 + x, 0.35 * bob(k), z], { g0: 0 }); }); break; }
    case 'final': A('usta', { expr: f < 1160 ? 'proud' : 'wink', L: { a: 'wave', b: 'up', t: osc(0.4) }, R: 'thumb', headTilt: tilt(f, 5, 0.24) }, [100.42, 1.6, 1.2], { s: 0.8 }); A('yigit', { expr: 'beam', L: { a: 'wave', b: 'up', t: osc(0.4, 1) }, R: 'point', headTilt: tilt(f, 5, 0.26, 1) }, [99.45, 1.6, 1.15], { s: 0.8 }); break;
  }
  return out; };
const q2 = (x) => Math.round(x * 100) / 100;
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
// a card is 1.35 x 2.25 m (times s), drawn on 600 x 1000 units; y is its foot, so its centre sits 1.07*s higher
export const fxAt = (f, T) => { const S = shotAt(f), out = [];
  const puff = (a, x, z, s = 1, n = 16, y = 0) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('puff' + t, (p) => { p.g.translate(150, 560); p.g.scale(1.4, 1.4); T.fxPuff(p, t); }, [x, y, z], s)); };
  const burst = (a, x, y, z, s, n = 10, c = '#ffe45c') => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('b' + t + c, (p) => { p.g.translate(50, 250); T.fxBurst(p, t, c, 14, 60, 240); }, [x, y - 1.07 * s, z], s)); };
  const prop = (name, x, y, z, s, k, rot = 0) => out.push(FX('p' + name + q2(k) + q2(rot), (p) => { const g = p.g; g.translate(300, 500); g.rotate(q2(rot)); T.drawProp(g, name, 0, 0, 2.6 * Math.max(0.01, q2(k))); }, [x, y - 1.07 * s, z], s));
  const glint = (a, x, y, z, s, n = 12) => { if (f < a || f >= a + n) return; const t = (f - a) / n; prop('star', x, y, z, s, Math.sin(Math.PI * t), t * 1.2); };
  const bubble = (a, b, x, y, z, s, name, k = 2.6) => { if (f < a || f > b) return; const t = q2(back(ramp(f, a, a + 9))), w = q2(0.04 * Math.sin(f * 0.2)); out.push(FX('bub' + name + t + w, (p) => { const g = p.g; g.translate(300, 500); g.scale(t, t); g.lineWidth = 9; g.strokeStyle = '#2b1f1c'; g.fillStyle = '#ffffff'; const c = [[-130, 10, 95], [-60, -90, 105], [70, -95, 110], [140, 0, 95], [60, 85, 105], [-60, 90, 100]]; for (const pass of [0, 1]) for (const [cx, cy, r] of c) { g.beginPath(); g.arc(cx, cy, pass ? r - 5 : r, 0, 7); g.fill(); if (!pass) g.stroke(); } g.beginPath(); g.ellipse(0, 0, 150, 110, 0, 0, 7); g.fill(); for (const [cx, cy, r] of [[-40, 235, 27], [-15, 295, 17]]) { g.beginPath(); g.arc(cx, cy, r, 0, 7); g.fill(); g.stroke(); } g.rotate(w); T.drawProp(g, name, 0, 0, k); }, [x, y - 1.07 * s, z], s)); };
  const RX = 101.2, LX = 98.8, RY = 3.36;
  if (S.id === 'hook') { HITS.forEach((h) => burst(h, RX, RY, 0.95, 0.75, 10)); burst(0, RX, RY, 0.9, 0.55, 5, '#ffffff'); }
  if (S.id === 'thread' && f >= 97) { const t = (f - 97) / 17; prop('spool', lerp(0.42, 1.35, t), 1.75 + 2.2 * t - 2.9 * t * t, 2.3 + t * 0.8, 0.5, 0.75, t * 7); }
  if (S.id === 'rivets') { glint(134, 0.36, 1.62, 1.0, 0.4); glint(150, 0.36, 1.62, 1.0, 0.45); glint(124, -0.6, 1.05, 2.1, 0.3); glint(142, 0.7, 1.05, 2.1, 0.3); }
  if (S.id === 'demand') [172, 183, 194].forEach((h) => burst(h, 0.72, 0.98, 3.4, 0.5, 8));
  if (S.id === 'decor') { [[290, 'bow', -0.42, 1.95, 0.2], [297, 'gem', 0.46, 1.62, -0.15], [304, 'bow', 0.4, 0.95, -0.2], [311, 'gem', -0.45, 1.15, 0.15]].forEach(([a, n, x, y, r], i) => { if (f >= a) { prop(n, 200 + x, y, 1.1, 0.42, back(ramp(f, a, a + 8)) * 0.8, r + 0.12 * Math.sin(f * 0.2 + i)); burst(a, 200 + x, y, 1.2, 0.35, 8); } }); bubble(312, 332, 199.12, 2.5, 1.1, 0.46, 'gem', 2.4); }
  if (S.id === 'scratch' && f >= 353 && f < 391) { if (Math.floor(f / 2) % 3) burst(f - (f % 6), RX - 0.02, RY - 0.05, 0.95, 0.42, 6, '#fff2b0'); }
  if (S.id === 'laugh') { glint(405, 200.08, 1.36, 1.5, 0.3); glint(428, 199.95, 1.28, 1.5, 0.3); }
  if (S.id === 'rip') { burst(734, RX - 0.1, RY, 0.8, 1.0, 9, '#ff8a4a'); puff(736, 100.95, 1.2, 1.0, 13, 2.95); }
  if (S.id === 'fall') { puff(760, 499.4, 1.3, 0.8); puff(763, 500.8, 1.5, 0.8); puff(766, 500.2, 1.9, 0.7); burst(760, 499.4, 0.2, 1.1, 0.5, 8); burst(765, 500.8, 0.25, 1.4, 0.5, 8); }
  if (S.id === 'think') burst(800, 0, 2.95, 0.95, 0.9, 10);
  if (S.id === 'fix') { BANGS.forEach((b, i) => { const x = i ? RX : LX; burst(b, x, RY, 0.7, 1.25, 11); burst(b + 1, x, RY, 0.75, 0.7, 7, '#ffffff'); puff(b, x - 0.05, 0.8, 0.8, 14, RY - 0.45); }); glint(903, LX - 0.07, RY + 0.08, 0.7, 0.42); glint(927, RX - 0.07, RY + 0.08, 0.7, 0.42); glint(929, LX - 0.07, RY + 0.08, 0.7, 0.42, 8); }
  if (S.id === 'tug') { for (let i = 0; i < 7; i++) puff(938 + i * 8, 600 + (i % 2 ? 1.6 : -1.6), 0.9, 0.6); glint(962, 599.6, 1.55, 0.7, 0.45); glint(976, 600, 1.1, 0.7, 0.4); glint(984, 599.5, 1.1, 0.7, 0.45); }
  if (S.id === 'trick') { glint(1004, 0.43, 1.42, 2.2, 0.45); glint(1024, 0.43, 1.42, 2.2, 0.55, 14); glint(1040, 0.43, 1.42, 2.2, 0.45); }
  if (S.id === 'final') { glint(1146, RX - 0.07, RY + 0.08, 0.8, 0.45); glint(1158, LX - 0.07, RY + 0.08, 0.8, 0.45); glint(1184, RX - 0.07, RY + 0.08, 0.8, 0.5); glint(1194, RX - 0.05, RY + 0.06, 0.8, 0.6, 16); }
  return out; };
