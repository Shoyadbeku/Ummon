// "Katta aravacha": the owner who doubled the size of his shopping carts. 36.95 s, 1109 frames at 30 fps. Shot borders follow the word starts of the voice-over
export const FPS = 30, TOTAL = 1109;
export const SHOTS = [
  { id: 'toss', a: 0, b: 43, set: 'yard' }, { id: 'heap', a: 44, b: 99, set: 'yard' }, { id: 'twice', a: 100, b: 156 }, { id: 'parade', a: 157, b: 223, flip: 1 },
  { id: 'protest', a: 224, b: 273, set: 'office' }, { id: 'aisle', a: 274, b: 304 }, { id: 'stuck', a: 305, b: 343 }, { id: 'few', a: 344, b: 391 }, { id: 'awkward', a: 392, b: 443 },
  { id: 'warehouse', a: 444, b: 512 }, { id: 'laugh', a: 513, b: 556 }, { id: 'month', a: 557, b: 604, set: 'front' }, { id: 'receipt', a: 605, b: 652 }, { id: 'grow', a: 653, b: 699, set: 'coins' },
  { id: 'brain', a: 700, b: 756, set: 'swirl' }, { id: 'smallfill', a: 757, b: 828 }, { id: 'full', a: 829, b: 875 }, { id: 'checkout', a: 876, b: 905 }, { id: 'empty', a: 906, b: 987 },
  { id: 'sub', a: 988, b: 1029, set: 'swirl' }, { id: 'more', a: 1030, b: 1108 } ];
/** key moments (frames) */
export const K = { top: 82, big: 131, jam: 325, few: [359, 370], boxes: 446, grow: 667, rain: 678, bulb: 728, four: [784, 792, 803, 813], fourB: [912, 918, 924, 930], moth: 958, moreA: 1032, crown: 1093 };
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
export const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const sm = (t) => { t = clamp(t); return t * t * (3 - 2 * t); };
const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
export const bk = (t) => { t = clamp(t) - 1; return t * t * (2.7 * t + 1.7) + 1; };
export const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
export const ramp = (f, a, b) => clamp((f - a) / (b - a));
const rng = (s) => () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };

// ---------- light ----------
const BASE = { az: 118, el: 56, sky: '#e2e8ff', ground: '#a89088', hemi: 1.75, sun: '#fff0d2', sunI: 1.75, fog: '#f0f3ff', fogNear: 22, fogFar: 90,
  skyTop: '#3f80d4', skyHor: '#c3daf2', sat: 1.22, vig: 0.42, shadowExt: 8, bloom: 0.5, ao: 0.5, rim: 0.12 };
const mixHex = (a, b, t) => '#' + [1, 3, 5].map((i) => Math.round(lerp(parseInt(a.slice(i, i + 2), 16), parseInt(b.slice(i, i + 2), 16), t)).toString(16).padStart(2, '0')).join('');
const dayAt = (f) => clamp(Math.sin((f - 557) / 48 * Math.PI * 4 + 0.9) * 1.6 + 0.5);
export const lightFor = (S, f) => { const L = { ...BASE, ...(S.flip ? { az: -62 } : {}) };
  if (S.set === 'yard') Object.assign(L, { fogNear: 60, fogFar: 260, fog: '#ffe2b8', shadowExt: 9, az: 62, el: 48, sunI: 2.0, sun: '#ffe9bd', skyTop: '#2f8fe8', skyHor: '#ffe7b0' });
  if (S.set === 'front') { const d = dayAt(f); Object.assign(L, { fogNear: 60, fogFar: 260, shadowExt: 10, az: 75, skyTop: mixHex('#141a52', '#2f8fe8', d), skyHor: mixHex('#4a3f9a', '#c8ecff', d), fog: mixHex('#4a3f9a', '#c8ecff', d), sky: mixHex('#7f86e0', '#e2e8ff', d), hemi: lerp(1.45, 1.75, d), sunI: lerp(0.45, 1.9, d), sun: mixHex('#a9b8ff', '#fff0d2', d) }); }
  if (S.set === 'swirl' || S.set === 'coins') Object.assign(L, { shadowExt: 5, vig: 0.5, az: 70, el: 50 });
  if (S.set === 'office') Object.assign(L, { shadowExt: 5, az: 70 });
  if (S.id === 'warehouse' || S.id === 'laugh') Object.assign(L, { sky: '#cdd0ff', hemi: S.id === 'laugh' ? 1.6 : lerp(1.75, 1.35, ramp(f, 450, 500)), vig: 0.55 });
  if (S.id === 'stuck') L.vig = 0.55; if (S.id === 'empty') L.vig = 0.5;
  return L; };
export const worldAt = () => ({});

// ---------- carts ----------
const mkHeap = () => { const r = rng(31), out = []; [[24, 2.05], [18, 1.65], [13, 1.25], [9, 0.9], [6, 0.55], [3, 0.25]].forEach(([n, R], l) => { for (let i = 0; i < n; i++) { const a = i * 2.4 + l, d = R * Math.sqrt((i + 0.5) / n); out.push([Math.cos(a) * d, 0.02 + l * 0.52 + r() * 0.12, -0.7 + Math.sin(a) * d * 0.85, (r() - 0.5) * 2.4, r() * 6.3, (r() - 0.5) * 2.4]); } }); return out; };
const mkSkip = () => { const r = rng(12), out = []; for (let i = 0; i < 16; i++) out.push([-1.4 + (i % 8) * 0.4, 0.24 + Math.floor(i / 8) * (Math.abs(i % 8 - 3.5) < 1.6 ? 0.08 : 0.34) + r() * 0.08, 0.35 + r() * 0.4, (r() - 0.5) * 0.7, r() * 6.3, (r() - 0.5) * 0.7]); return out; };
export const YARD = { toss: mkSkip(), heap: mkHeap() };
const HAND = [0, 3.3, -2.9];
/** thrown carts: [launch frame, flight frames, target, arc height, start] */
const TOSS = [[-13, 24, [0.75, 1.7, 7.0], 0.9], [3, 17, [-0.9, 1.35, 0.9], 1.7], [11, 24, [-0.95, 1.9, 7.4], 1.0], [21, 16, [0.7, 1.4, 0.9], 1.7], [29, 24, [0.35, 1.6, 7.6], 1.2]];
const HEAPT = [[40, 14, [-0.9, 2.75, 0.2], 1.6, [-5, 5, 1]], [50, 14, [0.95, 2.3, 0.4], 1.6, [5, 6, 1]], [58, 14, [-0.35, 3.05, 0.0], 1.6, [-4, 7, 1]], [66, 16, [0.05, 3.5, -0.6], 1.9, [4.5, 7, 1.5]]];
export const yardCart = (f) => (shotAt(f).id === 'heap' ? HEAPT : TOSS).map(([a, n, to, h, from], i) => { const t = (f - a) / n; if (t < 0 || (t > 1 && !from)) return null; const u = Math.min(t, 1), s = from || HAND, w = 1 - u; const land = from && t > 1 ? 0.05 * Math.exp(-(t - 1) * 3) * Math.sin((f - a - n) * 1.2) : 0;
  return { p: [lerp(s[0], to[0], u), lerp(s[1], to[1], u) + 4 * h * u * w + land, lerp(s[2], to[2], u)], r: [0.5 + w * (4 + i), 0.6 + i * 1.3 + w * 2, -0.35 + w * 3], s: 1.25 - (from ? 0.15 : 0) }; });
export const cartState = (f) => { const S = shotAt(f), j = (w, a, k = 0) => a * Math.sin(f * w + k);
  switch (S.id) {
    case 'twice': { const t = (f - K.big) / 9, q = t < 0 ? -t : 0, d = f - K.big, sq = d >= 0 && d < 9 ? 0.16 * Math.cos(d * 0.9) * (1 - d / 9) : 0; const hop = d >= 0 && d < 12 ? 0.42 * Math.sin(d / 12 * Math.PI) : 0;
      return { small: { p: [-0.86, hop, 3.0], ry: 0.55 + (d > 0 ? 0.25 * Math.min(1, d / 12) : 0), rz: hop * 0.5 }, big: t < -1.2 ? null : { p: [0.46, 3.8 * q * q, 2.45], ry: -0.42, s: [1 + sq, 1 - sq] } }; }
    case 'parade': return { big: { p: [0, 0.02 * Math.abs(Math.sin(f * 0.7)), lerp(6.6, 2.7, ramp(f, 157, 223))], ry: Math.PI + j(0.21, 0.05), rz: j(0.7, 0.012) } };
    case 'aisle': case 'stuck': { const z = f < K.jam ? lerp(-6.6, 0.15, ramp(f, 270, K.jam)) : 0.15 + 0.05 * Math.exp(-(f - K.jam) / 5) * Math.cos((f - K.jam) * 1.3), push = f > K.jam + 6 ? j(1.5, 0.012) : 0; return { big: { p: [f < K.jam ? j(0.35, 0.03) : 0, 0, z + push], ry: f < K.jam ? j(0.3, 0.05) : 0.15 + push, rz: f < K.jam ? j(0.9, 0.008) : -0.03 } }; }
    case 'few': return { big: { p: [0, 0, 2.0], ry: 0.32 + j(0.05, 0.05) } };
    case 'awkward': return { big: { p: [awkX(f), 0, 2.2], ry: 1.15 + j(0.25, 0.04), rz: j(0.9, 0.012), rx: f > 420 ? 0.02 * Math.sin(f) : 0 } };
    case 'smallfill': case 'full': return { small: { p: [0, 0, 2.6], ry: 0.3 + j(0.1, 0.05) } };
    case 'checkout': return { small: { p: [-0.55, 0, chkZ(f)], ry: j(0.4, 0.04), rz: j(0.9, 0.01) } };
    case 'empty': return { big: { p: [0, 0, 2.3], ry: 0.25 } };
    case 'more': { const e = f > K.crown ? 0.05 * Math.exp(-(f - K.crown) / 4) : 0, q = f > K.moreA + 8 && f < K.crown ? 0.012 * Math.sin(f * 1.7) : 0; return { big: { p: [0, 0, 2.3], ry: 0.18, rz: q, s: [1 + e, 1 - e + q] } }; }
  } return {}; };
const awkX = (f) => lerp(-0.35, 0.1, ramp(f, 392, 418)) + 1.0 * sm(ramp(f, 418, 446)), chkZ = (f) => lerp(-0.6, 3.5, ramp(f, 874, 906));

// ---------- cameras ----------
const CAMS = {
  toss: [ { f: 0, pos: [100.5, 1.0, 5.6], look: [100.05, 2.0, 0], fov: 60, roll: -7 }, { f: 14, pos: [100.2, 1.2, 5.7], look: [100, 2.1, -1], fov: 57, roll: -2 }, { f: 43, pos: [99.7, 1.35, 5.0], look: [100, 2.2, -2], fov: 54, roll: 3 } ],
  heap: [ { f: 44, pos: [99.9, 1.1, 6.9], look: [100.2, 1.95, 0], fov: 58, roll: 4 }, { f: 99, pos: [100.3, 1.0, 7.4], look: [100, 2.35, 0], fov: 60, roll: -2 } ],
  twice: [ { f: 100, pos: [-0.55, 1.0, 6.4], look: [-0.45, 0.95, 2.6], fov: 46, roll: -3 }, { f: 122, pos: [-0.35, 1.1, 6.9], look: [-0.2, 1.1, 2.6], fov: 50, roll: -1 }, { f: 134, pos: [0.0, 1.15, 8.6], look: [0.08, 1.2, 2.6], fov: 51, roll: 1 }, { f: 156, pos: [0.25, 1.25, 8.2], look: [0.08, 1.15, 2.6], fov: 50, roll: 2 } ],
  parade: [ { f: 157, pos: [0.7, 0.9, -0.6], look: [0, 1.7, 7], fov: 56, roll: 4 }, { f: 223, pos: [-0.4, 1.25, -1.6], look: [0, 1.75, 5], fov: 54, roll: -3 } ],
  protest: [ { f: 224, pos: [200.4, 1.5, 4.9], look: [200, 1.42, 0], fov: 50, roll: -4 }, { f: 273, pos: [199.85, 1.55, 4.3], look: [200, 1.42, 0], fov: 50, roll: 2 } ],
  stuck: [ { f: 305, pos: [0.12, 1.7, 3.9], look: [0, 1.1, 0], fov: 50, roll: -3 }, { f: 325, pos: [0.2, 1.65, 3.7], look: [0, 1.15, 0], fov: 49, roll: 0 }, { f: 343, pos: [-0.25, 1.7, 3.45], look: [0, 1.2, 0], fov: 49, roll: 4 } ],
  few: [ { f: 344, pos: [0.5, 3.0, 4.6], look: [0, 1.0, 1.75], fov: 49, roll: 4 }, { f: 391, pos: [-0.2, 2.75, 4.75], look: [0, 1.06, 1.7], fov: 48, roll: -2 } ],
  awkward: [ { f: 392, pos: [-1.1, 1.2, 7.9], look: [-0.72, 1.05, 2.0], fov: 47, roll: -3 }, { f: 443, pos: [-0.2, 1.3, 7.6], look: [0.12, 1.1, 2.0], fov: 49, roll: 3 } ],
  warehouse: [ { f: 444, pos: [0.3, 1.2, 5.3], look: [0, 1.25, 1.4], fov: 48, roll: 3 }, { f: 512, pos: [-0.2, 1.5, 7.1], look: [0, 1.7, 1.0], fov: 52, roll: -2 } ],
  laugh: [ { f: 513, pos: [0.5, 1.2, 7.7], look: [0, 1.3, 2], fov: 50, roll: -4 }, { f: 556, pos: [-0.15, 1.35, 7.0], look: [0, 1.3, 2], fov: 48, roll: 3 } ],
  month: [ { f: 557, pos: [400.6, 1.3, 9.2], look: [400, 3.4, 0], fov: 60, roll: -3 }, { f: 604, pos: [399.8, 1.5, 8.0], look: [400, 3.2, 0], fov: 58, roll: 2 } ],
  receipt: [ { f: 605, pos: [0.95, 1.55, 4.7], look: [0.4, 1.35, 1.6], fov: 48, roll: 3 }, { f: 652, pos: [0.1, 1.45, 7.3], look: [0.15, 1.15, 1.6], fov: 51, roll: -3 } ],
  grow: [ { f: 653, pos: [499.4, 0.9, 5.4], look: [500, 1.15, 0], fov: 50, roll: -3 }, { f: 699, pos: [500.35, 1.1, 6.2], look: [500, 1.4, 0], fov: 52, roll: 3 } ],
  brain: [ { f: 700, pos: [300.3, 1.7, 6.6], look: [300, 1.9, 0], fov: 50, roll: -4 }, { f: 756, pos: [299.85, 1.75, 5.9], look: [300, 1.95, 0], fov: 50, roll: 3 } ],
  smallfill: [ { f: 757, pos: [0.45, 1.2, 6.5], look: [0, 1.1, 2.3], fov: 45, roll: 3 }, { f: 828, pos: [-0.3, 1.55, 5.7], look: [0, 1.1, 2.3], fov: 44, roll: -1 } ],
  full: [ { f: 829, pos: [0.8, 2.5, 4.8], look: [0.1, 1.1, 2.2], fov: 46, roll: -4 }, { f: 875, pos: [0.45, 2.1, 5.2], look: [0.26, 1.2, 2.0], fov: 47, roll: 2 } ],
  checkout: [ { f: 876, pos: [0.1, 1.45, 6.9], look: [0.15, 1.15, 1.5], fov: 50, roll: 3 }, { f: 905, pos: [0.1, 1.4, 7.1], look: [0.1, 1.15, 2.4], fov: 50, roll: -2 } ],
  empty: [ { f: 906, pos: [0.4, 2.6, 4.9], look: [0, 1.05, 1.9], fov: 49, roll: -3 }, { f: 945, pos: [0.3, 3.05, 4.75], look: [0, 1.0, 1.75], fov: 48, roll: 2 }, { f: 964, pos: [0.05, 3.15, 4.7], look: [0, 1.0, 1.75], fov: 48, roll: 0 }, { f: 987, pos: [-0.2, 2.8, 5.5], look: [0, 1.05, 1.75], fov: 48, roll: -2 } ],
  sub: [ { f: 988, pos: [300.25, 1.6, 5.4], look: [300, 1.5, 0], fov: 50, roll: 6 }, { f: 1029, pos: [299.9, 1.55, 4.3], look: [300, 1.55, 0], fov: 50, roll: -6 } ],
  more: [ { f: 1030, pos: [0.4, 1.9, 5.7], look: [0, 1.1, 2.0], fov: 47, roll: -3 }, { f: 1082, pos: [0.0, 1.5, 7.0], look: [0.1, 1.4, 2.0], fov: 50, roll: 1 }, { f: 1108, pos: [0.15, 1.45, 7.2], look: [0.14, 1.42, 2.0], fov: 50, roll: 0 } ] };
const FOCUS = { toss: [100, 1.2, 1], heap: [100, 1.5, 0], twice: [0, 1, 2.6], parade: [0, 1.2, 4], protest: [200, 1.3, 0.3], stuck: [0, 1, 0.2], few: [0, 0.8, 2], awkward: [0, 1, 2.2], warehouse: [0, 1, 1.6], laugh: [0, 1.2, 2.2], month: [400, 2, 1], receipt: [0.2, 1.2, 2.4], grow: [500, 1.2, 0], brain: [300, 1.6, 0.4], smallfill: [0, 1, 2.4], full: [0, 0.8, 2.6], checkout: [0, 1, 2.4], empty: [0, 0.8, 2.1], sub: [300, 1.5, 0.5], more: [0, 1.2, 2.2] };
const KICKS = [{ f: 20, a: 0.03 }, { f: 37, a: 0.03 }, { f: 54, a: 0.02 }, { f: 64, a: 0.02 }, { f: K.top, a: 0.05 }, { f: K.big, a: 0.06 }, { f: 230, a: 0.02 }, { f: 241, a: 0.02 }, { f: 252, a: 0.03 }, { f: K.jam, a: 0.06 }, { f: 478, a: 0.03 }, { f: K.grow, a: 0.03 }, { f: K.grow + 15, a: 0.03 }, { f: K.bulb, a: 0.03 }, { f: 813, a: 0.02 }, { f: 1057, a: 0.02 }, { f: K.crown, a: 0.05 }];
const keyed = (Q, f) => {
  if (f <= Q[0].f) return { ...Q[0] };
  if (f >= Q[Q.length - 1].f) return { ...Q[Q.length - 1] };
  for (let i = 0; i < Q.length - 1; i++) if (f >= Q[i].f && f <= Q[i + 1].f) {
    const t = smooth((f - Q[i].f) / (Q[i + 1].f - Q[i].f)), a = Q[i], b = Q[i + 1];
    return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll || 0, b.roll || 0, t) };
  }
};


export const camAt = (f) => { const S = shotAt(f); let c;
  if (S.id === 'aisle') { const z = cartState(f).big.p[2], u = ramp(f, 274, 304); c = { pos: [lerp(0.35, -0.3, u), lerp(1.2, 1.6, u), z + lerp(4.4, 3.65, u)], look: [0, 1.25, z - 0.4], fov: 52, roll: lerp(4, -3, u), F: [0, 1, z] }; }
  else c = keyed(CAMS[S.id], f);
  c.pos = [c.pos[0] + 0.012 * Math.sin(f * 0.13), c.pos[1] + 0.010 * Math.sin(f * 0.17 + 1), c.pos[2]]; c.roll = c.roll || 0;
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 8 && k.f >= S.a) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 8); c.look = [c.look[0], c.look[1] + s * 2, c.look[2]]; c.roll += s * 22; } }
  c.flash = Math.max(0, ...SHOTS.slice(1).map((s) => (f >= s.a && f < s.a + 2 ? 0.07 * (1 - (f - s.a) / 2) : 0)));
  const F = c.F || FOCUS[S.id]; c.F = F; c.shadowAt = [F[0], 0, F[2]]; return c; };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f); return { focus: dist(C.pos, C.F), cinf: ['yard', 'front', 'swirl', 'coins'].includes(S.set) ? 0 : S.set ? 6 : 11, near: 0.12 }; };

// ---------- cast (all new) ----------
const CAST = {
  boss: { outfit: 'suit', top: '#6a35b8', tie: '#ffe04a', shirt: '#fff6e2', hat: 'bowler', hatCol: '#4a2390', moustache: '#a8541e' },
  mgrA: { outfit: 'suit', top: '#1f7f8a', tie: '#ff5a3c', hairStyle: 'spiky', hair: '#c23f1f', glasses: 'round' },
  mgrB: { outfit: 'suit', top: '#d99a1f', tie: '#2f4f9a', hairStyle: 'bald', hair: '#6a4a3a', goatee: '#6a4a3a' },
  mgrC: { outfit: 'dress', top: '#d8366a', hairStyle: 'bun', hair: '#1f1a20' },
  anvar: { outfit: 'tee', top: '#ff8f2a', pants: '#2f4f8a', hat: 'flatcap', hatCol: '#2f7a4f' },
  buvi: { outfit: 'dress', top: '#2f9a8a', hairStyle: 'bun', hair: '#e4e0e8', glasses: 'round' },
  kassir: { outfit: 'apron', top: '#ffd23f', hairStyle: 'long', hair: '#8a2f1a' },
  zarina: { outfit: 'dress', top: '#3f6fe0', hairStyle: 'long', hair: '#3a2018' },
  timur: { outfit: 'hoodie', top: '#e8402e', hat: 'beanie', hatCol: '#ffc22e' },
  farida: { outfit: 'tee', top: '#ffd0e4', pants: '#8a4fe0', hairStyle: 'curly', hair: '#5a2f8a' },
  sobir: { outfit: 'overalls', top: '#cfe8ff', pants: '#3f6a4a', hat: 'straw' },
  dilbar: { outfit: 'hoodie', top: '#46b84a', hairStyle: 'pigtails', hair: '#e09a2a' },
};
const blinkAt = (f, seed) => ((f + seed * 13) % (38 + (seed * 17) % 31) < 4 ? 1 : 0);
const CS = 1.25, talk = (f, a, b) => (f >= a && f <= b && Math.floor(f / 3) % 2 ? 1 : 0);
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


const run = (f, dir, k = 0, o = {}) => { const w = mo('Walking', f * 2.3 + k * 9, { amp: 1.7, ...o }); w.mo.lean = 11 * dir; return w; };
const tilt = (f, a, w, k = 0) => r1(a * Math.sin(f * w + k)), flap = (f, k = 0) => ((Math.floor(f / 3) + k) % 2 ? { L: 'up', R: 'wave' } : { L: 'wave', R: 'up' });
const cheer = (f, k = 0) => ({ L: { a: 'wave', b: 'up', t: r1(0.5 + 0.5 * Math.sin(f * 0.5 + k)) }, R: { a: 'wave', b: 'up', t: r1(0.5 + 0.5 * Math.sin(f * 0.5 + k + 2)) } });

export const actorsAt = (f, T) => {
  const S = shotAt(f), out = [];
  const A = (who, opts, pos, extra = {}) => { const o = { blink: blinkAt(f, who.length * 7), ...opts }, cy = extra.cy ?? 975;
    out.push({ key: who + JSON.stringify(o) + cy + (extra.pk || '') + (extra.live ? f : ''), draw: (p) => { const g = p.g; g.save(); g.translate(300, cy); g.scale(extra.cs || CS, extra.cs || CS); T.rick(g, CAST[who], o); if (extra.post) extra.post(g); g.restore(); }, x: pos[0], y: pos[1], z: pos[2], ground: extra.g0 ?? 0, ...extra }); };
  const bob = (k = 0) => Math.abs(Math.sin(f * 0.4 + k)), osc = (w, k = 0) => r1(0.5 + 0.5 * Math.sin(f * w + k));
  switch (S.id) {
    case 'toss': { const near = Math.min(...[-13, 3, 11, 21, 29].map((a) => (f >= a - 6 && f <= a + 5 ? Math.abs(f - a) : 99))), up = near < 99; A('boss', { expr: f < 14 ? 'laugh' : up ? 'pain' : 'laugh', L: up || f < 4 ? 'up' : 'wave', R: up || f < 4 ? 'up' : 'wave', headTilt: tilt(f, 7, 0.45) }, [100, 1.3 + (up ? 0.14 : 0) * bob(), -3.2], { g0: 1.3, s: 1.2 }); break; }
    case 'heap': { const done = f > K.top + 3; A('boss', { expr: done ? 'proud' : 'sly', ...(done ? { L: { a: 'hold', b: 'cross', t: osc(0.9) }, R: { a: 'hold', b: 'cross', t: osc(0.9, 3) } } : { L: 'point', R: 'hip' }), headTilt: tilt(f, 5, 0.25) }, [100.9, done ? 0.05 * bob() : 0, 2.9]); break; }
    case 'twice': { const h = f < K.big, d = f - K.big; A('boss', { expr: f < 120 ? 'bored' : h ? 'sly' : 'laugh', ...(h ? { L: 'point', R: f < 120 ? 'chin' : 'up' } : cheer(f)), look: h ? -0.8 : 0.5, headTilt: tilt(f, 5, 0.3) }, [-0.5, d >= 0 && d < 14 ? 0.5 * Math.sin(d / 14 * Math.PI) : 0, 1.35]); break; }
    case 'parade': { const p = cartState(f).big.p, pay = f > 198; A('boss', { expr: pay ? 'laugh' : 'proud', ...(pay ? { ...cheer(f), propL: 'cash', propR: 'cash' } : { L: 'hip', R: { a: 'point', b: 'up', t: osc(0.3) } }), headTilt: tilt(f, 6, 0.3) }, [p[0], 0.52 + p[1], p[2] + 0.05], { blob: false }); break; }
    case 'protest': { const sl = (k) => ({ a: 'up', b: 'hold', t: osc(0.57, k) });
      A('mgrB', { expr: f < 250 ? 'angry' : 'pain', L: sl(0), R: sl(0.4), talk: talk(f, 226, 270), headTilt: tilt(f, 6, 0.4) }, [200, 0, -0.55], { s: 1.04 }); A('mgrA', { expr: 'angry', R: 'point', L: { a: 'wave', b: 'up', t: osc(0.6) }, talk: talk(f + 4, 236, 270), headTilt: tilt(f, 7, 0.5, 1) }, [199.1, 0, -0.2]); A('mgrC', { expr: f < 252 ? 'stern' : 'angry', L: f < 252 ? 'cross' : 'point', R: f < 252 ? 'cross' : 'up', headTilt: r1(9 * Math.sin(f * 0.6)) }, [200.92, 0, -0.2]); break; }
    case 'aisle': { const p = cartState(f).big.p; A('timur', { expr: f < 292 ? 'smile' : 'nervous', ...mo('Walking', f * 1.6, { arms: false }), L: 'hold', R: 'hold', headTilt: tilt(f, 5, 0.4) }, [p[0], 0.03 * bob(), p[2] - 1.28]); A('dilbar', { expr: 'neutral', ...mo('Walking', f * 1.4) }, [0.25, 0, p[2] - 3.0]); break; }
    case 'stuck': { const p = cartState(f).big.p, j = f >= K.jam; A('timur', { expr: j ? 'pain' : 'nervous', ...(j ? {} : mo('Walking', f * 1.6, { arms: false })), L: j ? { a: 'up', b: 'hold', t: osc(1.2) } : 'hold', R: j ? { a: 'up', b: 'hold', t: osc(1.2, 0.5) } : 'hold', headTilt: tilt(f, j ? 9 : 5, j ? 0.9 : 0.4) }, [0.05, j ? 0.12 : 0.02 * bob(), p[2] - 1.2]); A('dilbar', { expr: j ? 'angry' : 'neutral', L: j ? 'wave' : 'hang', R: j ? 'up' : 'hang', headTilt: tilt(f, 6, 0.5, 2) }, [-0.42, 0.1, p[2] - 2.2]); A('sobir', { expr: j ? 'shock' : 'neutral', L: 'hang', R: 'wave', headTilt: tilt(f, 6, 0.4) }, [0.5, 0.12, p[2] - 3.2]); break; }
    case 'few': { const d = f > 372; A('zarina', { expr: d ? 'think' : 'smile', L: d ? 'chin' : 'hold', R: d ? { a: 'point', b: 'hold', t: osc(0.3) } : 'wave', headTilt: r1(d ? 9 + 3 * Math.sin(f * 0.2) : 5 * Math.sin(f * 0.25)) }, [0.12, 0.12, 0.72]); break; }
    case 'awkward': { const x = awkX(f), fly = f > 417, q = sm(ramp(f, 417, 425)); A('buvi', { expr: f < 402 ? 'nervous' : fly ? 'panic' : 'pain', ...(fly ? { L: 'up', R: 'up', ...mo('Walking', f * 3.4, { arms: false }) } : { R: 'point', L: 'hold', ...mo('Walking', f * 0.9, { arms: false }) }), headTilt: tilt(f, fly ? 9 : 5, 0.6) }, [x - 1.36 + 0.2 * q + 0.02 * Math.sin(f * 1.2), 0.32 * q + (fly ? 0.05 * Math.sin(f * 0.8) : 0), 1.72], { s: 0.84, roll: fly ? 0.32 * q : -0.12, live: 0 }); break; }
    case 'warehouse': { const c = f > 478; A('boss', { expr: c ? 'proud' : f < 460 ? 'sly' : 'grin', ...(c ? cheer(f) : { L: { a: 'point', b: 'up', t: osc(0.35) }, R: { a: 'point', b: 'wave', t: osc(0.35, 2) } }), look: tilt(f, 1, 0.2), headTilt: tilt(f, 6, 0.28) }, [0, 0.03 * bob(), 1.9]); break; }
    case 'laugh': { A('boss', { expr: f < 535 ? 'nervous' : 'stern', L: 'hip', R: 'hip', look: tilt(f, 1, 0.3), headTilt: tilt(f, 4, 0.3) }, [0, 0, 1.7]);
      [['sobir', -0.72, 1.35, 'R'], ['farida', 0.74, 1.3, 'L'], ['timur', -0.86, 2.75, 'R'], ['dilbar', 0.88, 2.8, 'L'], ['zarina', -1.6, 1.1, 'R'], ['mgrB', 1.62, 1.1, 'L']].forEach(([w, x, z, s], k) => { const t = smooth(ramp(f, 508 + k * 3, 522 + k * 3)); A(w, { expr: 'laugh', [s]: 'point', [s === 'L' ? 'R' : 'L']: k % 2 ? 'mouth' : 'hold', headTilt: tilt(f, 9, 0.75, k) }, [x + Math.sign(x) * 1.6 * (1 - t), 0.07 * Math.abs(Math.sin(f * 0.75 + k)), z], { cy: 975 }); }); break; }
    case 'month': { ['anvar', 'zarina', 'dilbar', 'farida', 'sobir'].forEach((w, i) => { const t = ((f - 557) * 0.035 + i * 0.62) % 3.1; A(w, { expr: i % 2 ? 'smile' : 'beam', ...mo('Walking', f * 2.2 + i * 7, { arms: false }), L: 'hold', R: 'hold' }, [400 + (i % 2 ? 0.55 : -0.55), 0, lerp(0.3, 6.6, t / 3.1) - 0.92], { s: 0.86 }); }); A('boss', { expr: 'proud', ...cheer(f), headTilt: tilt(f, 6, 0.3) }, [401.45, 0.05 * bob(), 1.9], { s: 0.95 }); break; }
    case 'receipt': { A('kassir', { expr: f < 628 ? 'think' : 'shock', L: f < 628 ? 'hold' : 'up', R: f < 628 ? 'hold' : 'up', headTilt: tilt(f, 6, 0.4) }, [0.0, 0.05, 1.3]); if (f > 622) A('anvar', { expr: 'hungry', L: 'wave', R: f > 634 ? 'up' : 'wave', headTilt: tilt(f, 7, 0.5) }, [lerp(-2.0, -0.56, smooth(ramp(f, 622, 634))), 0, 3.0]); break; }
    case 'grow': { const u = f >= K.grow; A('boss', { expr: u ? 'laugh' : 'think', ...(u ? flap(f) : { L: 'chin', R: 'hip' }), look: u ? 0.3 : 0.6, headTilt: tilt(f, 6, 0.35) }, [500.0, u ? 0.24 * bob() : 0, -1.25], { s: 1.2 }); break; }
    case 'brain': A('boss', { expr: f < 728 ? 'sly' : 'wink', L: 'hip', R: f < 728 ? { a: 'chin', b: 'mouth', t: osc(0.4) } : 'thumb', headTilt: tilt(f, 6, 0.24) }, [300.6, -0.55, 1.35], { s: 0.86, blob: false }); break;
    case 'smallfill': { const g = K.four.some((c) => f > c - 9 && f < c + 2); A('anvar', { expr: g ? 'hungry' : f < 784 ? 'smile' : 'beam', L: g ? 'up' : 'hold', R: g ? 'wave' : 'hold', headTilt: tilt(f, 6, 0.26) }, [0.02, 0.02 * bob(), 1.72]); break; }
    case 'full': A('anvar', { expr: f < 848 ? 'shock' : 'proud', L: f < 848 ? 'mouth' : 'hip', R: f < 848 ? 'hold' : 'thumb', headTilt: tilt(f, 6, 0.3) }, [-0.06, 0, 1.68]); break;
    case 'checkout': { const z = chkZ(f); A('anvar', { expr: 'beam', ...mo('Walking', f * 2.1, { arms: false }), L: 'hold', R: 'hold', headTilt: tilt(f, 6, 0.45) }, [-0.55, 0.04 * bob(), z - 0.85]); A('kassir', { expr: 'smile', L: { a: 'wave', b: 'up', t: osc(0.6) }, R: 'hold', headTilt: tilt(f, 6, 0.4) }, [0.8, 0.05, 2.25]); break; }
    case 'empty': { const e = f > 950; A('anvar', { expr: f < 936 ? 'smile' : e ? (f > 972 ? 'sad' : 'shock') : 'think', L: e ? 'hang' : 'wave', R: f < 936 ? 'wave' : 'chin', headTilt: r1(e ? 8 : 5 * Math.sin(f * 0.3)) }, [0.05, 0.12, 0.98]); break; }
    case 'sub': globalThis.SPIN = f * 0.4; A('anvar', { expr: 'dizzy', L: { a: 'wave', b: 'point', t: osc(0.22) }, R: { a: 'wave', b: 'point', t: osc(0.22, 1.5) }, headTilt: tilt(f, 11, 0.24) }, [300, 0.1 + 0.08 * Math.sin(f * 0.2), 0.5], { s: 1.18, blob: false, live: 1 }); break;
    case 'more': { globalThis.SPIN = f * 0.4; const c = f > K.crown; A('anvar', { expr: f < 1040 ? 'dizzy' : c ? 'dizzy' : 'hungry', ...(c ? { L: 'up', R: 'up' } : flap(f)), headTilt: tilt(f, 9, 0.5) }, [lerp(-0.1, -0.78, sm(ramp(f, 1046, 1066))), lerp(0.12, 0.05, sm(ramp(f, 1046, 1066))) + (f > 1066 && !c ? 0.1 * bob() : 0), lerp(0.98, 1.75, sm(ramp(f, 1046, 1066)))], { live: f < 1040 || c, blob: false }); if (f > 1070) { const t = bk(ramp(f, 1070, 1084)); A('boss', { expr: f > 1086 ? 'wink' : 'sly', L: f > 1086 ? 'thumb' : 'hip', R: 'hip', headTilt: tilt(f, 5, 0.24) }, [lerp(2.3, 0.98, t), 0, 2.75]); } break; }
  }
  return out; };
const q2 = (x) => Math.round(x * 100) / 100;
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
export const fxAt = (f, T) => { const S = shotAt(f), out = [];
  const puff = (a, x, z, s = 1, n = 16, y = 0) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('puff' + t, (p) => { p.g.translate(150, 560); p.g.scale(1.4, 1.4); T.fxPuff(p, t); }, [x, y, z], s)); };
  const burst = (a, x, y, z, s, n = 10) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('b' + t, (p) => { p.g.translate(50, 450); T.fxBurst(p, t, '#ffe45c', 12, 60, 240); }, [x, y, z], s)); };
  const bubble = (a, b, x, y, z, s, prop, k = 2.6) => { if (f < a || f > b) return; const t = q2(bk(ramp(f, a, a + 9))), w = q2(0.04 * Math.sin(f * 0.2)); out.push(FX('bub' + prop + t + w, (p) => { const g = p.g; g.translate(300, 500); g.scale(t, t); g.lineWidth = 9; g.strokeStyle = '#2b1f1c'; g.fillStyle = '#ffffff'; const c = [[-130, 10, 95], [-60, -90, 105], [70, -95, 110], [140, 0, 95], [60, 85, 105], [-60, 90, 100]]; for (const pass of [0, 1]) for (const [cx, cy, r] of c) { g.beginPath(); g.arc(cx, cy, pass ? r - 5 : r, 0, 7); g.fill(); if (!pass) g.stroke(); } g.beginPath(); g.ellipse(0, 0, 150, 110, 0, 0, 7); g.fill(); for (const [cx, cy, r] of [[-60, 235, 27], [-95, 295, 17]]) { g.beginPath(); g.arc(cx, cy, r, 0, 7); g.fill(); g.stroke(); } g.rotate(w); T.drawProp(g, prop, 0, 25, k); }, [x, y, z], s)); };
  if (S.id === 'toss') { puff(20, 99.1, 1.7, 0.9, 14, 1.1); puff(37, 100.7, 1.7, 0.9, 14, 1.1); burst(20, 99.1, 0.7, 1.8, 0.8, 8); burst(37, 100.7, 0.7, 1.8, 0.8, 8); }
  if (S.id === 'heap') { puff(54, 99.1, 0.9, 0.9, 14, 2.6); puff(64, 100.9, 1.0, 0.9, 14, 2.2); puff(72, 99.6, 0.9, 0.9, 14, 2.9); burst(K.top, 100.05, 2.6, 0.6, 1.4, 11); puff(K.top, 99.5, 0.8, 1.1, 17, 3.0); puff(K.top + 1, 100.6, 0.8, 1.1, 17, 3.0); }
  if (S.id === 'twice') { for (const [x, d] of [[-0.35, 0], [1.15, 1], [0.4, 2]]) puff(K.big + d, x, 3.35, 1.1, 18); burst(K.big, 0.42, 0.2, 3.3, 1.5, 9); }
  if (S.id === 'parade') for (let i = 0; i < 7; i++) puff(160 + i * 9, i % 2 ? 0.7 : -0.7, cartState(160 + i * 9).big.p[2] - 0.6, 0.6);
  if (S.id === 'stuck') { for (const s of [-1, 1]) { burst(K.jam, s * 0.72, 0.4, 1.0, 1.0, 10); puff(K.jam, s * 0.6, 1.1, 0.9, 16, 0.5); } for (let i = 0; i < 2; i++) burst(K.jam + 8 + i * 6, (i ? 1 : -1) * 0.7, 0.5, 0.9, 0.55, 6); }
  if (S.id === 'awkward') for (let i = 0; i < 6; i++) puff(418 + i * 4, awkX(418 + i * 4) - 0.7, 2.7, 0.65);
  if (S.id === 'warehouse') for (let i = 0; i < 9; i++) puff(454 + i * 6, [-1.2, 1.3, -0.5, 0.7, -1.6, 1.6, 0, -1.2, 1.2][i], 1.6, 0.8, 14, Math.floor(i / 3) * 0.5);
  if (S.id === 'grow') { for (let i = 0; i < 4; i++) burst(K.grow + i * 5, 500.62, 1.1 + i * 0.14, 0.5, 0.8, 8); }
  if (S.id === 'smallfill') K.four.forEach((c, i) => burst(c, [-0.1, 0.15, -0.1, 0.1][i], 0.45, 3.0, 0.55, 8));
  if (S.id === 'full') bubble(846, 875, 0.74, 1.5, 1.5, 0.46, 'fullcart', 2.0);
  if (S.id === 'empty') { K.fourB.forEach((c, i) => burst(c, [-0.2, 0.15, -0.1, 0.2][i], 0.3, 2.7, 0.4, 7));
    if (f >= K.moth) { const t = (f - K.moth) / 30, w = Math.floor(f / 2) % 2; out.push(FX('moth' + w, (p) => { const g = p.g; g.translate(300, 500); T.drawProp(g, w ? 'mothA' : 'mothB', 0, 0, 1.7); }, [0.12 + 0.38 * Math.sin(t * 5), -0.25 + 1.1 * Math.min(1.1, t), 2.45 + 0.1 * Math.cos(t * 7)], 0.5)); } }
  if (S.id === 'more') for (let i = 0; i < 10; i++) burst(K.moreA + 4 + i * 5.5 | 0, (i % 2 ? 0.3 : -0.3), 0.3 + i * 0.09, 3.0, 0.6, 7);
  if (S.id === 'more') { burst(K.crown, 0, 1.4, 2.9, 1.3, 10); }
  return out; };
