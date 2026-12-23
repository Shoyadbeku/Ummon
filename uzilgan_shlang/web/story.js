// "Uzilgan shlang": why petrol hoses are made to break off. 40.78 s, 1224 frames. Word starts (frames) come from transcribe.py
export const FPS = 30, TOTAL = 1224;
export const SHOTS = [
  { id: 'open', a: 0, b: 42 }, { id: 'eng', a: 43, b: 91 }, { id: 'strong', a: 92, b: 125, set: 'lab' }, { id: 'weak', a: 126, b: 183, set: 'lab' }, { id: 'demand', a: 184, b: 227, set: 'lab' },
  { id: 'owners', a: 228, b: 291, set: 'meet' }, { id: 'breaks', a: 292, b: 354 }, { id: 'buy', a: 355, b: 404, set: 'shop' }, { id: 'spill', a: 405, b: 469 }, { id: 'laugh', a: 470, b: 533 }, { id: 'sad', a: 534, b: 577 },
  { id: 'globe', a: 578, b: 652, set: 'globe' }, { id: 'drivers', a: 653, b: 699 }, { id: 'forget', a: 700, b: 751 }, { id: 'drive', a: 752, b: 791 }, { id: 'steel', a: 792, b: 861 }, { id: 'rip', a: 862, b: 955 }, { id: 'boom', a: 956, b: 1023 },
  { id: 'coup', a: 1024, b: 1071, set: 'xray' }, { id: 'valve', a: 1072, b: 1161, set: 'xray' }, { id: 'safe', a: 1162, b: 1223 } ];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const easeOut = (t) => 1 - Math.pow(1 - clamp(t), 3);
const back = (t, s = 1.7) => { t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1; };
const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
const ramp = (f, a, b) => clamp((f - a) / (b - a));
const rng = (s) => () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };


const BASE = { az: 62, el: 50, sky: '#dfe6ff', ground: '#a89ab8', hemi: 1.7, sun: '#fff0d2', sunI: 1.8, fog: '#d6eaff', fogNear: 50, fogFar: 240,
  skyTop: '#2f8cf0', skyHor: '#c8ebff', sat: 1.22, vig: 0.42, shadowExt: 11, bloom: 0.4, ao: 0.5, rim: 0.12 };
export const lightFor = (S, f) => ({ ...BASE, ...(S.set ? { shadowExt: 7, az: 70, el: 55 } : {}),
  ...(S.id === 'open' ? { az: 20, el: 45 } : {}), ...(S.id === 'sad' ? { sky: '#b4bdf0', hemi: 1.4, sunI: 1.2, vig: 0.62 } : {}),
  ...(S.id === 'steel' || S.id === 'rip' ? { gain: '#fff0dc', skyTop: '#ff8a4a', skyHor: '#ffe0a0', fog: '#ffd9a8', sun: '#ffd9a0' } : {}),
  ...(S.id === 'boom' ? { gain: '#ffeccf', skyTop: '#e8552e', skyHor: '#ffc870', fog: '#ffb878', sun: '#ffc080', bloom: 0.8, sunI: 1.8 + (f >= 981 ? 0.8 * Math.exp(-(f - 981) / 14) : 0) } : {}),
  ...(S.set === 'globe' ? { sky: '#b4bcff', ground: '#503a80', hemi: 1.4, sunI: 2.1, el: 35, az: 60, bloom: 0.7 } : {}), ...(S.set === 'xray' ? { hemi: 1.75, el: 40, az: 75 } : {}) });

// ---------- geometry shared by cars, hoses and cards ----------
const LZ = -2.8; // rear lane
const spline = (K, f) => { if (f <= K[0][0]) return K[0][1]; for (let i = 1; i < K.length; i++) if (f <= K[i][0]) return lerp(K[i - 1][1], K[i][1], smooth((f - K[i - 1][0]) / (K[i][0] - K[i - 1][0]))); return K[K.length - 1][1]; };
const jerk = (f, a, n = 14) => { const t = ((f - a) % n) / n; return t < 0.35 ? easeOut(t / 0.35) : 1 - smooth((t - 0.35) / 0.65); };
export const carX = (f) => { const S = shotAt(f).id;
  if (S === 'open') return f < 13 ? 2.35 + 0.22 * Math.sin(f / 13 * 1.57) + 0.03 * Math.sin(f * 2.4) : 2.57 + 0.085 * (f - 13) - 0.0006 * (f - 13) ** 2;
  if (S === 'drive') { const t = Math.max(0, f - 757); return 1.6 + 0.0042 * t * t; }
  if (S === 'steel') return 2.7 + 0.22 * jerk(f, 792);
  if (S === 'rip') return f < 931 ? 2.7 + (0.24 + 0.25 * ramp(f, 880, 930)) * jerk(f, 862) + 0.1 * ramp(f, 890, 931) : 3.0 + 3.4 * easeOut((f - 931) / 16);
  if (S === 'boom') return 6.4;
  if (S === 'safe') return 1.5;
  if (S === 'drivers') return 0.9;
  return 1.6; };
export const carsAt = (f) => { const S = shotAt(f), x = carX(f);
  switch (S.id) {
    case 'open': return [{ id: 'A', c: 'blue', x, z: LZ, roll: f < 13 ? f * 0.9 : x * 2.5, dive: f < 13 ? 0.03 : 0.045 * Math.exp(-(f - 13) / 9) }, { id: 'P', c: 'pink', x: -6.4, z: 3.2, idle: 1 }];
    case 'laugh': case 'sad': return [{ id: 'P', c: 'pink', x: -2.6, z: LZ, idle: 1 }];
    case 'breaks': return [{ id: 'O', c: 'orange', x: 1.2, z: LZ, idle: 1 }];
    case 'drivers': return [{ id: 'T', c: 'teal', x, z: LZ, idle: 1 }, { id: 'P', c: 'pink', x: -3.7, z: LZ, idle: 1 }];
    case 'forget': return [{ id: 'Y', c: 'yellow', x, z: LZ, idle: 1 }];
    case 'drive': return [{ id: 'Y', c: 'yellow', x, z: LZ, roll: x * 2.5, dive: 0.03 * ramp(f, 757, 762) }];
    case 'steel': return [{ id: 'Y', c: 'yellow', x, z: LZ, roll: f * 1.3, dive: 0.05 * jerk(f, 792) }];
    case 'rip': return [{ id: 'Y', c: 'yellow', x, z: LZ, roll: f < 931 ? f * 1.5 : x * 2.5, dive: 0.06 * jerk(f, 862) }];
    case 'boom': return f < 981 ? [{ id: 'Y', c: 'yellow', x, z: LZ, idle: 1 }] : [];
    case 'safe': return [{ id: 'Y', c: 'yellow', x, z: LZ, idle: 1 }];
  } return []; };
export const pumpsAt = (f) => { const S = shotAt(f);
  switch (S.id) {
    case 'open': return [{ x: -0.95 }, { x: -3.6 }];
    case 'eng': return [{ x: -0.85 }, { x: 2.2 }, { x: -3.6 }];
    case 'breaks': return [{ x: -1.55 }, { x: 0.05 }, { x: 1.65 }];
    case 'spill': return [{ x: -0.95 }, { x: 2.2 }];
    case 'laugh': case 'sad': return [{ x: -2.5 }, { x: 2.4 }];
    case 'drivers': return [{ x: -2.1 }, { x: 2.3 }];
    case 'forget': case 'drive': return [{ x: -1.5 }];
    case 'steel': return [{ x: -0.3, rz: -0.035 * jerk(f, 792) }];
    case 'rip': { if (f < 931) return [{ x: -0.3 + 0.1 * ramp(f, 885, 930) * jerk(f, 862), rz: -(0.04 + 0.2 * ramp(f, 875, 930)) * jerk(f, 862) - 0.06 * ramp(f, 890, 930), y: 0.17 + 0.05 * ramp(f, 895, 930) * jerk(f, 862) }]; const t = ramp(f, 931, 945), b = f > 945 ? 0.12 * Math.abs(Math.sin((f - 945) * 0.5)) * Math.exp(-(f - 945) / 4) : 0; return [{ x: lerp(-0.2, 0.5, t), y: lerp(0.22, 0.55, t) + 1.2 * Math.sin(t * Math.PI) + b, z: 0.5 * t, rz: -lerp(0.3, 1.5708, t), ry: 0 }]; }
    case 'boom': return [{ x: 0.5, y: 0.55, z: 0.5, rz: -1.5708 }];
    case 'safe': return [{ x: -1.6 }, { x: -4.4 }];
  } return []; };
const NS = 1.2, filler = (x) => [x - 1.35, 0.86, LZ + 0.96], fillHose = (x) => [x - 1.35, 0.86 - 0.44 * NS, LZ + 0.96 + 0.56 * NS], spout = (x, y = 0.17) => [x + 0.66, y + 1.66, 0];
const mixp = (a, b, t) => lerp3(a, b, t), sub = (a, b) => a.map((v, i) => v - b[i]);
const arc = (a, b, sag, n = 6) => { const o = []; for (let i = 0; i <= n; i++) { const t = i / n, p = mixp(a, b, t); p[1] = Math.max(0.07, p[1] - sag * 4 * t * (1 - t)); o.push(p); } return o; };
const H = { p: null };
// hose from a to b that breaks at parameter k on frame c; returns hoses + the two coupling halves
const snapHose = (f, c, a, b, k, sag, o = {}) => { const M = mixp(a, b, k); M[1] = Math.max(0.12, M[1] - sag * 4 * k * (1 - k)); const d = sub(b, a);
  if (f < c) return { h: [{ p: arc(a, M, sag * k * 0.6) }, { p: arc(M, b, sag * (1 - k) * 0.6) }], a: { p: M, d: d.map((v) => -v), s: o.s || 1.25 }, b: { p: M, d, s: o.s || 1.25 } };
  const t = f - c, u = easeOut(t / 12), wob = Math.exp(-t / 9) * Math.sin(t * 0.9), ea = o.ea || [a[0] + 0.35, 0.55, a[2] + 0.45], eb = o.eb || [b[0] - 1.1, 0.16, b[2] + 0.3];
  const A = mixp(M, ea, u), B = mixp(M, eb, u); A[1] += 0.45 * wob; B[1] = Math.max(0.12, B[1] + 0.4 * wob); A[2] += 0.25 * wob;
  const pa = arc(a, A, 0.12), pb = arc(B, b, 0.16); const da = sub(pa[5], pa[6]), db = sub(pb[1], pb[0]);
  return { h: [{ p: pa }, { p: pb }], a: { p: A, d: da, s: o.s || 1.25 }, b: { p: B, d: db, s: o.s || 1.25 } }; };
const HOL = [Math.PI / 2, 0, Math.PI], holst = (x) => ({ p: [x + 0.68, 1.42, 0.06], r: HOL, s: NS }), holHose = (x) => [x + 0.68, 1.42 - 0.56 * NS, 0.06 + 0.42 * NS];
const idleH = (x) => { const a = spout(x), b = holHose(x); return { p: [a, [a[0] + 0.32, a[1] - 0.15, 0.2], [a[0] + 0.48, 1.2, 0.42], [a[0] + 0.34, 0.5, 0.62], [a[0] + 0.1, 0.42, 0.66], b] }; };
export const NZ = (f) => { const w = Math.sin(f * 0.55), x = -0.35 + 0.1 * w, y = 0.42 + 0.1 * Math.sin(f * 0.8); return [x, y, 2.55, 0.55 + 0.15 * w, 1.3, 0.45]; };
const rig = (f) => { const S = shotAt(f), x = carX(f), N = { p: filler(x), s: NS }, out = { h: [], noz: [], a: [], b: [] }; const push = (R) => { out.h.push(...R.h); out.a.push(R.a); out.b.push(R.b); };
  switch (S.id) {
    case 'open': push(snapHose(f, 13, spout(-0.95), fillHose(x), 0.5, f < 13 ? 0.02 : 0, { s: 1.5, eb: [x - 2.75, 0.2, LZ + 1.75] })); out.noz.push(N); break;
    case 'eng': out.h.push(idleH(-0.85), idleH(2.2)); out.noz.push(holst(-0.85), holst(2.2)); break;
    case 'weak': { const g = weakX(f), a = [298.86, 1.38, 0.6], b = [300 + g - 0.55, 1.56, -0.02]; push(snapHose(f, 161, a, b, 0.5, 0.05 + 0.1 * (1 - ramp(f, 138, 158)), { s: 1.35, ea: [299.3, 1.24, 0.75], eb: [300 + g - 0.75, 1.24 + 0.1 * Math.max(0, Math.sin(f * 0.4)), 0.62] })); break; }
    case 'breaks': [[-1.55, 318], [0.05, 331], [1.65, 344]].forEach(([px, c], i) => { const a = spout(px), b = [px + 0.1, 0.14, 1.35]; const q = snapHose(f, c, a, [px + 0.68, 0.5, 0.8], 0.45, -0.22, { ea: [a[0] + 0.12, 0.95, 0.35], eb: [px + 0.2, 0.13, 1.3] }); push(q); out.noz.push(holst(px)); }); break;
    case 'spill': { const n = NZ(f), a = spout(-0.95); out.h.push({ p: [a, [0.1, 1.45, 0.4], [0.25, 0.5, 0.9], [-0.4, 0.07, 1.5], [-1.0, 0.07, 2.2], [-0.95, 0.12, 2.9], [n[0] - 0.55, n[1] - 0.12, n[2] + 0.1]] }, idleH(2.2)); out.noz.push({ p: [n[0], n[1], n[2]], r: [0.5, -1.85, 0], s: NS * 1.15 }, holst(2.2)); break; }
    case 'laugh': case 'sad': out.h.push(idleH(-2.5), idleH(2.4)); out.noz.push(holst(-2.5), holst(2.4)); break;
    case 'drivers': { out.h.push({ p: arc(spout(-2.1), fillHose(x), 0.45) }, idleH(2.3)); out.noz.push(N, holst(2.3)); break; }
    case 'forget': { const a = spout(-1.5), b = fillHose(x); out.h.push({ p: [a, [a[0] + 0.35, 1.5, -0.2], [a[0] + 0.5, 0.35, -0.55], mixp(a, b, 0.7).map((v, i) => (i === 1 ? 0.12 : v)), [b[0] - 0.12, 0.2, b[2] + 0.12], b] }); N.s = NS * (1 + 0.05 * Math.max(0, Math.sin((f - 716) * 0.5))); out.noz.push(N); break; }
    case 'drive': { const a = spout(-1.5), b = fillHose(x), sl = 1 - ramp(f, 757, 778); out.h.push({ p: arc(a, b, 0.55 * sl) }); out.noz.push(N); break; }
    case 'steel': out.h.push({ p: arc(spout(-0.3), fillHose(x), 0.1 * (1 - jerk(f, 792))), c: 'steel', r: 0.085 }); out.noz.push(N); break;
    case 'rip': { const q = pumpsAt(f)[0], c = Math.cos(q.rz), s = Math.sin(q.rz), a = [q.x + 0.62 * c - 1.66 * s, q.y + 0.62 * s + 1.66 * c, q.z || 0]; out.h.push({ p: arc(a, fillHose(x), f < 931 ? 0.08 * (1 - jerk(f, 862)) : 0.3 * ramp(f, 938, 950)), c: 'steel', r: 0.085 }); out.noz.push(N); break; }
    case 'boom': if (f < 981) { out.h.push({ p: arc([2.16, 0.2, 0.5], fillHose(x), 0.3), c: 'steel', r: 0.085 }); out.noz.push(N); } break;
    case 'safe': { const R = snapHose(9999, 0, spout(-1.6), fillHose(x), 0.5, 0, { s: 1.5, ea: [-0.6, 0.75, 0.55], eb: [x - 2.2, 0.16, LZ + 2.0] }); push(R); out.noz.push(N); break; }
  } return out; };
const weakX = (f) => (f < 161 ? 0.5 + 0.07 * Math.max(0, Math.sin((f - 138) * 0.42)) * (f > 138 ? 1 : 0) : 0.55 + 0.25 * easeOut((f - 161) / 8));
export const hosesAt = (f) => rig(f).h;
export const partsAt = (f) => rig(f);
export const worldAt = (f) => ({ nz: NZ(f) });

const CAMS = {
  eng: [ { f: 43, pos: [1.0, 1.0, 5.6], look: [0.1, 1.45, 1.2], fov: 48, roll: 4 }, { f: 91, pos: [0.2, 1.45, 5.0], look: [0.05, 1.4, 1.2], fov: 47, roll: -2 } ],
  strong: [ { f: 92, pos: [299.4, 1.6, 6.0], look: [300, 1.5, 0], fov: 48, roll: -3 }, { f: 125, pos: [300.3, 1.75, 5.6], look: [300, 1.5, 0], fov: 48, roll: 2 } ],
  weak: [ { f: 126, pos: [299.3, 1.9, 5.2], look: [299.88, 1.6, 0.1], fov: 46, roll: 3 }, { f: 158, pos: [299.8, 1.75, 4.6], look: [299.9, 1.55, 0.1], fov: 46, roll: 0 }, { f: 183, pos: [300.1, 1.8, 5.0], look: [300.1, 1.6, 0.1], fov: 47, roll: -2 } ],
  demand: [ { f: 184, pos: [300.8, 1.7, 5.6], look: [299.9, 1.9, -0.5], fov: 46, roll: -3 }, { f: 227, pos: [300.4, 1.8, 4.7], look: [300.1, 1.75, -0.5], fov: 46, roll: 1 } ],
  owners: [ { f: 228, pos: [199.2, 1.4, 6.7], look: [200, 1.62, -0.4], fov: 46, roll: 3 }, { f: 291, pos: [200.4, 1.65, 6.0], look: [200, 1.62, -0.4], fov: 46, roll: -2 } ],
  breaks: [ { f: 292, pos: [-0.7, 1.2, 8.4], look: [0.1, 1.4, 0], fov: 48, roll: -3 }, { f: 354, pos: [0.6, 1.6, 7.8], look: [0.15, 1.3, 0], fov: 48, roll: 2 } ],
  buy: [ { f: 355, pos: [599.4, 1.5, 5.8], look: [600, 1.55, 0], fov: 46, roll: -3 }, { f: 404, pos: [600.3, 1.8, 5.2], look: [600.12, 1.6, 0], fov: 48, roll: 2 } ],
  spill: [ { f: 405, pos: [-0.5, 0.8, 7.2], look: [0.1, 0.95, 2.4], fov: 50, roll: 4 }, { f: 469, pos: [0.4, 2.0, 7.9], look: [0.1, 0.95, 2.6], fov: 50, roll: -2 } ],
  laugh: [ { f: 470, pos: [0.9, 1.5, 8.6], look: [0, 1.35, 2.4], fov: 48, roll: -4 }, { f: 533, pos: [-0.4, 1.6, 8.0], look: [0, 1.35, 2.4], fov: 47, roll: 2 } ],
  sad: [ { f: 534, pos: [0.2, 1.5, 5.8], look: [0, 1.45, 2.6], fov: 44, roll: 2 }, { f: 577, pos: [-0.1, 1.5, 5.1], look: [0, 1.5, 2.6], fov: 42, roll: -1 } ],
  globe: [ { f: 578, pos: [400, 2.0, 7.4], look: [400, 1.7, 0], fov: 48, roll: -6 }, { f: 652, pos: [400, 1.8, 6.7], look: [400, 1.7, 0], fov: 50, roll: 5 } ],
  drivers: [ { f: 653, pos: [-1.0, 1.45, 5.9], look: [-0.75, 1.4, 2], fov: 47, roll: -3 }, { f: 699, pos: [0.9, 1.5, 5.9], look: [0.7, 1.4, 2], fov: 47, roll: 2 } ],
  forget: [ { f: 700, pos: [0.5, 1.15, 1.9], look: [0.1, 1.05, -1.9], fov: 48, roll: -3 }, { f: 726, pos: [0.0, 1.15, 1.9], look: [0.35, 1.05, -1.9], fov: 48, roll: 0 }, { f: 751, pos: [0.4, 1.05, 1.0], look: [0.3, 0.85, -1.9], fov: 44, roll: 2 } ],
  steel: [ { f: 792, pos: [0.4, 1.0, 5.6], look: [0.7, 1.1, -1.2], fov: 54, roll: -4 }, { f: 861, pos: [1.5, 1.4, 5.7], look: [0.95, 1.1, -1.2], fov: 54, roll: 2 } ],
  rip: [ { f: 862, pos: [-1.2, 1.0, 6.4], look: [-0.05, 1.3, 0], fov: 50, roll: 3 }, { f: 930, pos: [-0.3, 1.2, 6.1], look: [-0.2, 1.35, 0], fov: 50, roll: -2 }, { f: 940, pos: [0.3, 1.4, 7.6], look: [0.35, 1.6, 0], fov: 54, roll: 2 }, { f: 955, pos: [0.4, 1.4, 7.8], look: [0.45, 1.35, 0], fov: 54, roll: 1 } ],
  boom: [ { f: 956, pos: [0.6, 1.2, 9.2], look: [0.4, 1.4, 0], fov: 52, roll: 3 }, { f: 980, pos: [0.4, 1.3, 9.4], look: [0.3, 1.5, 0], fov: 50, roll: 0 }, { f: 992, pos: [0.0, 1.2, 10.8], look: [0.1, 2.3, 0], fov: 56, roll: -3 }, { f: 1023, pos: [0, 1.4, 9.0], look: [0.1, 1.75, 3], fov: 50, roll: 1 } ],
  coup: [ { f: 1024, pos: [499.0, 1.2, 7.4], look: [499.6, 1.4, 0], fov: 48, roll: -4 }, { f: 1071, pos: [499.9, 1.8, 6.4], look: [499.7, 1.5, 0], fov: 48, roll: 2 } ],
  valve: [ { f: 1072, pos: [500.6, 2.0, 5.4], look: [500, 1.75, 0], fov: 46, roll: 3 }, { f: 1088, pos: [500.2, 1.9, 5.0], look: [500, 1.75, 0], fov: 46, roll: 0 }, { f: 1161, pos: [499.6, 1.7, 5.9], look: [500, 1.75, 0], fov: 46, roll: -3 } ],
  safe: [ { f: 1162, pos: [0.7, 1.1, 8.8], look: [0, 1.5, 1.6], fov: 48, roll: 4 }, { f: 1223, pos: [-0.2, 1.5, 7.6], look: [0, 1.45, 1.6], fov: 47, roll: -1 } ] };
const FOCUS = { eng: [0, 1, 1.6], strong: [300, 1, 0], weak: [300, 1, 0], demand: [300, 1, 0], owners: [200, 1, 0], breaks: [0, 1, 1], buy: [600, 1, 0.3], spill: [0, 1, 3], laugh: [0, 1, 2.5], sad: [0, 1, 2.6], globe: [400, 1.7, 1.2], drivers: [0, 1, 2.2], forget: [0.3, 1, -1.8], steel: [1, 1, -1.4], rip: [0.4, 1, 0], boom: [0.3, 1, 1], coup: [500, 1.5, 0.6], valve: [500, 1.7, 0.6], safe: [0, 1, 1.8] };
const KICKS = [{ f: 13, a: 0.035 }, { f: 117, a: 0.015 }, { f: 161, a: 0.025 }, { f: 209, a: 0.03 }, { f: 262, a: 0.025 }, { f: 279, a: 0.025 }, { f: 318, a: 0.02 }, { f: 331, a: 0.02 }, { f: 344, a: 0.03 }, { f: 931, a: 0.05 }, { f: 945, a: 0.04 }, { f: 981, a: 0.09 }, { f: 985, a: 0.06 }, { f: 992, a: 0.04 }, { f: 1087, a: 0.03 }, { f: 1097, a: 0.015 }, { f: 1108, a: 0.02 }];
const keyed = (K, f) => {
  if (f <= K[0].f) return { ...K[0] };
  if (f >= K[K.length - 1].f) return { ...K[K.length - 1] };
  for (let i = 0; i < K.length - 1; i++) if (f >= K[i].f && f <= K[i + 1].f) {
    const t = smooth((f - K[i].f) / (K[i + 1].f - K[i].f)), a = K[i], b = K[i + 1];
    return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll || 0, b.roll || 0, t) };
  }
};


export const camAt = (f) => { const S = shotAt(f); let c;
  if (S.id === 'open') { const x = carX(f), u = f / 42; const e = f < 11 ? 0.06 * f / 11 : 0.06 + 0.94 * easeOut((f - 11) / 24); c = { pos: [lerp(0.95, 2.6, e) + f * 0.006, lerp(0.95, 1.35, e), lerp(2.7, 5.4, e)], look: [lerp(0.3, 2.45, e), lerp(1.22, 1.2, e), -1.4], fov: lerp(52, 54, e), roll: lerp(-8, 2, e) }; }
  else if (S.id === 'drive') { const x = carX(f), u = ramp(f, 752, 791); c = { pos: [lerp(0.8, x + 0.4, u), lerp(1.1, 1.5, u), 4.7], look: [lerp(0.6, x - 1.0, u), 1.15, -1.8], fov: lerp(48, 54, u), roll: lerp(-2, 3, u) }; }
  else c = keyed(CAMS[S.id], f);
  c.pos = [c.pos[0] + 0.012 * Math.sin(f * 0.13), c.pos[1] + 0.010 * Math.sin(f * 0.17 + 1), c.pos[2]]; c.roll = c.roll || 0;
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 8) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 8); c.look = [c.look[0], c.look[1] + s * 2, c.look[2]]; c.roll += s * 22; } }
  c.flash = Math.max(0, ...SHOTS.slice(1).map((s) => (f >= s.a && f < s.a + 2 ? 0.07 * (1 - (f - s.a) / 2) : 0)), f >= 981 && f < 988 ? 0.85 * (1 - (f - 981) / 7) : 0);
  const F = S.id === 'open' ? [carX(f), 1, LZ] : S.id === 'drive' ? [carX(f) - 0.5, 1, LZ + 1] : FOCUS[S.id]; c.F = F; c.shadowAt = [F[0], 0, F[2]]; return c; };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f); return { focus: dist(C.pos, C.F), cinf: S.set === 'globe' || S.set === 'xray' ? 0 : S.id === 'boom' || S.id === 'rip' ? 3 : 8, near: 0.12 }; };
const CAST = {
  eng: { outfit: 'engin', top: '#1fa8a0', hat: 'hardhat', hatCol: '#ffc81e', glasses: 'round', moustache: '#e0702a' },
  botir: { outfit: 'suit', top: '#6a2fb0', tie: '#ffc81e', hat: 'fedora', hatCol: '#8a4fd0', band: '#ffc81e', goatee: '#3a2a22' },
  zulfiya: { outfit: 'dress', top: '#ff7a2e', hat: 'scarf', hairStyle: 'scarf', hatCol: '#ff4f7a' },
  hakim: { outfit: 'suit', top: '#2f6f4a', tie: '#ff5f5f', hat: 'doppi', hair: '#8e8c98', beard: '#e8e6ee' },
  usta: { outfit: 'apron', top: '#3f6fd0', hat: 'beanie', hatCol: '#e0452e', beard: '#6a3a20' },
  navbat: { outfit: 'station', hat: 'cap', hatCol: '#7a3fe0' }, nav2: { outfit: 'station', hairStyle: 'bun', hair: '#2a1d1a' },
  sardor: { outfit: 'hawaii', glasses: 'aviator', hairStyle: 'spiky', hair: '#ffb52e' },
  malika: { outfit: 'dress', top: '#3f8bf0', hairStyle: 'pigtails', hair: '#ff7ab0' },
  temur: { outfit: 'tee', top: '#ff4f4f', hairStyle: 'mohawk', hair: '#22c060' }, oybek: { outfit: 'hoodie', top: '#ffb52e', hat: 'beanie', hatCol: '#22a0b8', print: '#ff4f7a' },
  fire: { outfit: 'fire', hat: 'firehat', moustache: '#4a3a30' } };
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

const soot = (g) => { g.globalCompositeOperation = 'source-atop'; for (const [x, y, r, a] of [[-62, -602, 26, 0.85], [-80, -574, 17, 0.85], [58, -500, 24, 0.8], [76, -522, 15, 0.8], [-18, -646, 18, 0.7], [70, -612, 13, 0.75], [-40, -400, 34, 0.75], [30, -340, 28, 0.7], [44, -430, 20, 0.7], [-20, -300, 20, 0.7]]) { g.fillStyle = `rgba(52,44,58,${a})`; g.beginPath(); for (let i = 0; i <= 14; i++) { const q = i / 14 * 6.283, d = r * (1 + 0.2 * Math.sin(i * 2.6 + x)); g.lineTo(x + Math.cos(q) * d, y + Math.sin(q) * d * 0.85); } g.fill(); } g.globalCompositeOperation = 'source-over'; };
const SEATCY = 600, DR = (f, who, expr, o = {}) => [who, { pose: 'sit', expr, ...o }, [carX(f) - 0.28, 0.80 - 0.84, LZ + 0.02], { cy: SEATCY, cs: 0.92, blob: false, shadow: false }];
export const actorsAt = (f, T) => {
  const S = shotAt(f), out = [];
  const A = (who, opts, pos, extra = {}) => { const o = { blink: blinkAt(f, who.length * 7), ...opts }, cy = extra.cy ?? 975;
    out.push({ key: who + JSON.stringify(o) + cy + (extra.pk || ''), draw: (p) => { const g = p.g; g.save(); g.translate(300, cy); g.scale(extra.cs || CS, extra.cs || CS); T.rick(g, CAST[who], o); if (extra.post) extra.post(g); g.restore(); }, x: pos[0], y: pos[1], z: pos[2], ground: extra.g0 ?? 0, ...extra }); };
  const bob = (k = 0) => Math.abs(Math.sin(f * 0.4 + k)), osc = (w, k = 0) => r1(0.5 + 0.5 * Math.sin(f * w + k));
  switch (S.id) {
    case 'open': A(...DR(f, 'sardor', f < 13 ? 'grin' : f < 26 ? 'shock' : 'laugh', { L: 'hold', R: 'hold', headTilt: f < 13 ? -8 : tilt(f, 8, 0.5) }));
      A('navbat', { blink: 0, expr: 'panic', ...(f < 18 ? {} : run(f, 1)), ...flap(f), headTilt: tilt(f, 6, 0.5) }, [lerp(0.32, 1.35, ramp(f, 18, 42)), 0.08 * bob(), -1.62]); break;
    case 'eng': A('eng', { expr: f < 62 ? 'grin' : 'proud', R: 'holdUp', propR: 'nozzle', L: f < 70 ? 'hip' : 'point', look: tilt(f, 1, 0.14), talk: talk(f, 45, 60), headTilt: tilt(f, 6, 0.2) }, [0.42, 0, 1.7]); break;
    case 'strong': { const no = f >= 108; A('eng', { expr: no ? 'stern' : 'think', L: 'hip', R: no ? { a: 'wave', b: 'holdUp', t: osc(0.9) } : 'chin', headTilt: no ? r1(9 * Math.sin(f * 0.7)) : 5, look: 0.5 }, [299.3, 0.3, -0.35]);
      A('usta', { expr: f < 117 ? 'proud' : 'shock', ...(f < 117 ? { L: 'point', R: 'thumb' } : flap(f)), headTilt: tilt(f, 5, 0.3, 1) }, [300.72, 0.3, -0.35]); break; }
    case 'weak': { const g = weakX(f), p = f >= 161; A('eng', { expr: p ? 'beam' : f < 138 ? 'sly' : 'smile', L: 'point', R: p ? 'up' : 'hip', look: p ? 0 : -0.8, headTilt: p ? tilt(f, 7, 0.35) : 4 }, [300 + g, 0.3 + (p ? 0.05 * bob() : 0), -0.15]); break; }
    case 'demand': { const s = f >= 203 && f < 209, d = f >= 209; A('eng', { expr: d ? 'angry' : 'stern', L: s ? 'up' : d ? 'hold' : 'point', R: s ? 'up' : d ? 'hold' : 'hip', talk: talk(f, 186, 224), headTilt: tilt(f, 7, 0.4) }, [300.5, s ? 0.42 : 0.32, -0.15]); break; }
    case 'owners': [['hakim', -1.12, 0], ['botir', 0.0, 1], ['zulfiya', 1.12, 2]].forEach(([w, x, k]) => { const h = [250, 262, 279].some((c) => f >= c - 6 && f < c); A(w, { expr: k === 1 ? 'angry' : f % 30 < 15 && k ? 'pain' : 'stern', ...(k === 1 ? { L: h ? 'up' : 'hold', R: h ? 'up' : 'hold' } : { L: { a: 'wave', b: k ? 'holdUp' : 'up', t: osc(0.5, k) }, R: { a: 'wave', b: k ? 'up' : 'holdUp', t: osc(0.5, k + 1) } }), talk: talk(f + k * 4, 230, 295), headTilt: r1(8 * Math.sin(f * 0.42 + k * 2)) }, [200 + x, 0.28, -0.65 - (k === 1 ? 0 : 0.12)], { cs: 1.32 }); }); break;
    case 'breaks': { const n = [318, 331, 344].filter((c) => f >= c).length; A('botir', { expr: ['think', 'shock', 'panic', 'panic'][n], ...(n === 0 ? { L: 'hip', R: 'chin' } : n < 3 ? { L: 'wave', R: 'wave' } : flap(f)), look: [0, -1, 0, 1][n], headTilt: n ? tilt(f, 7, 0.55) : 4 }, [0.62, n && (f - [0, 318, 331, 344][n]) < 8 ? 0.16 * Math.sin((f - [0, 318, 331, 344][n]) / 8 * 3.14) : 0, 2.5]); break; }
    case 'buy': A('zulfiya', { expr: f < 380 ? 'pain' : 'sad', L: { a: 'holdUp', b: 'wave', t: osc(0.35) }, propL: 'money', R: 'hang', talk: 0, headTilt: tilt(f, 7, 0.3) }, [599.32, 0.25, -0.25]); A('usta', { expr: 'beam', L: 'hip', R: 'thumb', headTilt: tilt(f, 5, 0.25, 2) }, [600.12, 0.3, -0.8]); break;
    case 'spill': A('hakim', { expr: 'panic', ...run(f, 0), ...flap(f), headTilt: tilt(f, 9, 0.5) }, [0.82, 0.12 * bob(), 3.1]); A('navbat', { expr: 'shock', L: 'up', R: 'up', headTilt: tilt(f, 6, 0.35, 1) }, [0.2, 0, 1.0]); break;
    case 'laugh': [['botir', -1.0, 2.75], ['zulfiya', 1.02, 2.7], ['hakim', -0.95, 1.5], ['usta', 1.0, 1.4], ['navbat', 0.42, 0.7]].forEach(([w, x, z], k) => A(w, { expr: k % 2 && f % 40 < 20 ? 'proud' : 'laugh', ...(x < 0 ? { R: 'point', L: k ? { a: 'hip', b: 'up', t: osc(0.4, k) } : 'hip' } : { L: 'point', R: k === 1 ? 'hip' : { a: 'hip', b: 'up', t: osc(0.4, k) } }), headTilt: r1(9 * Math.sin(f * 0.6 + k * 1.4)) }, [x, 0.1 * bob(k), z]));
      A('eng', { expr: f < 500 ? 'nervous' : 'sad', R: 'holdUp', propR: 'coupling', L: 'hang', look: tilt(f, 1, 0.2), headTilt: tilt(f, 4, 0.2) }, [0.02, 0, 2.45], { cs: 1.12 }); break;
    case 'sad': [['usta', -0.95, 1.7], ['zulfiya', 0.95, 1.7], ['botir', -0.42, 0.5], ['nav2', 0.45, 0.4]].forEach(([w, x, z], k) => A(w, { expr: 'laugh', ...(x < 0 ? { R: 'point', L: 'hip' } : { L: 'point', R: 'hip' }), headTilt: r1(9 * Math.sin(f * 0.6 + k * 1.4)) }, [x, 0.12 * bob(k), z]));
      A('eng', { expr: 'sad', R: 'chin', L: 'hang', look: -0.3, headTilt: r1(-6 - 3 * Math.sin(f * 0.12)) }, [0, -0.02, 2.75]); break;
    case 'drivers': A('malika', { expr: 'smile', L: 'hip', R: 'holdUp', propR: 'cell', look: 0.9, headTilt: tilt(f, 5, 0.2) }, [-1.02, 0, 2.2]); A('oybek', { expr: 'sleepy', L: f % 30 < 15 ? 'mouth' : 'chin', R: 'hang', talk: f % 30 < 15 ? 1 : 0, headTilt: tilt(f, 7, 0.16) }, [0.02, 0, 1.9]); A('temur', { expr: 'bliss', L: 'hip', R: { a: 'holdUp', b: 'wave', t: osc(0.16) }, propR: 'kofe', headTilt: tilt(f, 7, 0.4) }, [1.02, 0, 2.2]); break;
    case 'forget': { const t = ramp(f, 700, 742); if (t < 1) A('oybek', { expr: 'bliss', ...run(f * 0.55, 0.3), L: 'hip', R: 'holdUp', propR: 'cell', look: 0.9, headTilt: tilt(f, 6, 0.3) }, [lerp(-0.75, 2.2, t), 0.03 * bob(), -1.05]); else A(...DR(f, 'oybek', 'beam', { L: 'hold', R: 'hold' })); break; }
    case 'drive': A(...DR(f, 'oybek', 'beam', { L: 'hold', R: 'hold', talk: talk(f, 760, 790), headTilt: tilt(f, 9, 0.4) })); A('nav2', { expr: 'panic', ...run(f, 1), ...flap(f), headTilt: tilt(f, 6, 0.5) }, [lerp(-0.5, carX(f) - 2.1, ramp(f, 752, 791)), 0.08 * bob(), -1.0]); break;
    case 'steel': A(...DR(f, 'oybek', f < 826 ? 'think' : 'angry', { L: 'hold', R: 'hold', headTilt: r1(-10 * jerk(f, 792)) })); A('nav2', { expr: 'shock', L: 'up', R: 'up', headTilt: tilt(f, 7, 0.4) }, [-0.95, 0, 1.0]); break;
    case 'rip': A(...DR(f, 'oybek', 'pain', { L: 'hold', R: 'hold', headTilt: r1(-10 * jerk(f, 862)) })); { const t = Math.max(0, f - 931), h = f < 931; A('nav2', { expr: h && f < 900 ? 'nervous' : 'panic', ...(h ? { L: 'wave', R: 'wave' } : flap(f)), headTilt: tilt(f, 8, 0.5) }, [-1.12 - 0.1 * easeOut(t / 14), h ? 0 : 0.7 * Math.max(0, Math.sin(Math.min(1, t / 14) * 3.14)), 1.2 + 0.4 * easeOut(t / 14)], { roll: h ? 0 : 0.3 * Math.sin(Math.min(1, t / 14) * 3.14) }); } break;
    case 'boom': [['nav2', -0.85, 0], ['botir', 0.8, 1]].forEach(([w, x, k]) => {
      if (f < 981) A(w, { expr: 'panic', ...run(f, k ? 1 : -1, k), ...flap(f, k), headTilt: tilt(f, 8, 0.6, k) }, [x, 0.08 * bob(k), lerp(1.7, 4.0, ramp(f, 956, 981))]);
      else { const t = ramp(f, 981, 1002), up = Math.sin(t * Math.PI), rl = t < 1 ? (k ? -1 : 1) * 6.283 * t : 0; A(w, t < 1 ? { expr: 'shock', L: 'up', R: 'up', headTilt: 0 } : { expr: k ? 'dizzy' : 'shock', L: 'hang', R: 'hang', headTilt: tilt(f, 6, 0.3, k) }, [x * lerp(1, 0.75, t) + Math.sin(rl), 1.3 * up + 1 - Math.cos(rl), lerp(4.0, 5.0, t)], { roll: rl, tint: '#d9d0d4', pk: 'soot', post: soot, blob: t >= 1 }); } }); globalThis.SPIN = -f * 0.35; if (f >= 1002) out.forEach((o) => { o.key += f; }); break;
    case 'coup': A('eng', { expr: 'proud', R: 'point', L: 'hip', look: 0.7, talk: talk(f, 1026, 1060), headTilt: tilt(f, 6, 0.24) }, [498.72, -0.1, 1.05], { cs: 1.1, g0: -0.1 }); break;
    case 'safe': { A('eng', { expr: f % 36 < 24 ? 'beam' : 'proud', L: { a: 'wave', b: 'up', t: osc(0.4) }, R: 'up', propR: 'coupling', headTilt: tilt(f, 6, 0.3) }, [0, 0.16 * bob(), 2.7]);
      [['botir', -1.12, 1.9], ['zulfiya', 1.08, 1.7], ['hakim', -0.62, 0.95]].forEach(([w, x, z], k) => A(w, { expr: k === 1 ? 'laugh' : 'proud', ...flap(f, k), headTilt: tilt(f, 6, 0.35, k) }, [x, 0.14 * bob(k + 1), z])); A('fire', { expr: 'sleepy', L: 'hang', R: 'holdUp', propR: 'ext', headTilt: r1(10 + 4 * Math.sin(f * 0.1)) }, [0.68, 0, 0.7]); A(...DR(f, 'oybek', 'nervous', { L: 'hold', R: 'hold' })); break; }
  }
  return out; };
const q2 = (x) => Math.round(x * 100) / 100;
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
export const fxAt = (f, T) => { const S = shotAt(f), out = [];
  const puff = (a, x, z, s = 1, n = 16, y = 0) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('puff' + t, (p) => { p.g.translate(150, 560); p.g.scale(1.4, 1.4); T.fxPuff(p, t); }, [x, y, z], s)); };
  const burst = (a, x, y, z, s, n = 10) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('b' + t, (p) => { p.g.translate(50, 450); T.fxBurst(p, t, '#ffe45c', 12, 60, 240); }, [x, y, z], s)); };
  if (S.id === 'open') { const R = snapHose(12, 13, spout(-0.95), fillHose(carX(12)), 0.5, 0.02).a.p; burst(13, R[0], R[1] - 0.45, R[2] + 0.15, 1.1, 10); for (let i = 0; i < 9; i++) puff(i * 5, carX(i * 5) - 1.4, -1.6, 0.7); }
  if (S.id === 'strong') puff(117, 300.1, 0.9, 0.8, 14, 1.0);
  if (S.id === 'weak') burst(161, 299.5, 0.82, 0.5, 1.0, 10);
  if (S.id === 'demand') { puff(209, 300.2, 1.0, 0.8, 14, 0.9); burst(209, 300.55, 0.6, 0.6, 0.7, 7); }
  if (S.id === 'owners') { for (const c of [262, 279]) burst(c, 200, 0.6, 0.7, 0.7, 7); }
  if (S.id === 'breaks') [[-1.55, 318], [0.05, 331], [1.65, 344]].forEach(([x, c]) => burst(c, x + 0.72, 0.85, 0.6, 0.85, 9));
  if (S.id === 'spill') for (let i = 0; i < 8; i++) puff(407 + i * 8, 0.6 + (i % 2) * 0.4, 3.5, 0.5, 14);
  if (S.id === 'drive') for (let i = 0; i < 8; i++) puff(757 + i * 4, carX(757 + i * 4) - 1.9, LZ + 1.0, 0.8);
  if (S.id === 'steel') for (let i = 0; i < 14; i++) puff(792 + i * 5, carX(f) - 1.35 - (i % 3) * 0.2, LZ + 1.15, 0.75 + (i % 2) * 0.2);
  if (S.id === 'rip') { for (let i = 0; i < 14; i++) puff(862 + i * 5, carX(862 + i * 5) - 1.35 - (i % 3) * 0.2, LZ + 1.15, 0.8); puff(931, -0.3, 0.6, 1.4, 18); puff(945, 1.4, 1.1, 1.3, 18); burst(931, -0.25, -0.1, 0.7, 1.3, 9); }
  if (S.id === 'boom') { for (const c of [958, 966, 973]) burst(c, 1.7, 0.15, 1.0, 0.7, 7); puff(1002, 0.6, 5.1, 0.8, 16); puff(1003, -0.6, 5.1, 0.8, 16); for (const [i, c] of [1006, 1012, 1018].entries()) { puff(c, i % 2 ? 0.6 : -0.64, 5.0, 0.4, 16, 1.95); } }
  if (S.id === 'valve') { burst(1087, 500, 1.2, 1.2, 1.5, 9); burst(1097, 500, 1.65, 1.2, 0.8, 7); burst(1108, 500, 0.8, 1.2, 0.8, 7); }
  return out; };
