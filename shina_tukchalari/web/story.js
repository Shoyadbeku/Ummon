// "Shina tukchalari": why new tyres have hundreds of tiny rubber hairs. 39.13 s, 1174 frames.
export const FPS = 30, TOTAL = 1174;
export const OX = { factory: 0, lab: 100, shop: 200, home: 300, tunnel: 400, cut: 500, road: 600, inner: 700 };
export const SHOTS = [
  { id: 'hook', a: 0, b: 44, set: 'factory' }, { id: 'eng', a: 45, b: 96, set: 'lab' }, { id: 'tread', a: 97, b: 151, set: 'lab' }, { id: 'tufts', a: 152, b: 214, set: 'lab' }, { id: 'order', a: 215, b: 258, set: 'factory' },
  { id: 'shop', a: 259, b: 310, set: 'shop' }, { id: 'pay', a: 311, b: 331, set: 'shop' }, { id: 'bad', a: 332, b: 390, set: 'shop' }, { id: 'laugh', a: 391, b: 424, set: 'shop' },
  { id: 'home', a: 425, b: 481, set: 'home' }, { id: 'pluck', a: 482, b: 548, set: 'home' }, { id: 'clean', a: 549, b: 574, set: 'home' },
  { id: 'no', a: 575, b: 624, set: 'tunnel' }, { id: 'anvil', a: 625, b: 670, set: 'lab' }, { id: 'trace', a: 671, b: 711, set: 'lab' },
  { id: 'bake', a: 712, b: 761, set: 'factory' }, { id: 'bub', a: 762, b: 849, set: 'cut' }, { id: 'speed', a: 850, b: 896, set: 'road' }, { id: 'burst', a: 897, b: 939, set: 'road' },
  { id: 'holes', a: 940, b: 1003, set: 'inner' }, { id: 'esc', a: 1004, b: 1051, set: 'cut' }, { id: 'fill', a: 1052, b: 1101, set: 'cut' }, { id: 'demold', a: 1102, b: 1134, set: 'factory' }, { id: 'end', a: 1135, b: 1173, set: 'factory' } ];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const easeOut = (t) => 1 - Math.pow(1 - clamp(t), 3);
const back = (t, s = 1.7) => { t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1; };
const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
const ramp = (f, a, b) => clamp((f - a) / (b - a));
const rng = (s) => () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };


const BASE = { az: 118, el: 56, sky: '#dfe6ff', ground: '#a88a8a', hemi: 1.75, sun: '#fff0d2', sunI: 1.75, fog: '#ffe3b8', fogNear: 14, fogFar: 60,
  skyTop: '#3f80d4', skyHor: '#c3daf2', sat: 1.22, vig: 0.42, shadowExt: 9, bloom: 0.5, ao: 0.5, rim: 0.12 };


const LS = {
  factory: { shadowExt: 9, az: 112, el: 56, fogNear: 26, fogFar: 110 }, lab: { shadowExt: 5, az: 122, el: 52 }, shop: { shadowExt: 6, az: 112, el: 56 },
  home: { shadowExt: 9, az: 118, el: 50, sky: '#dff0ff', ground: '#a8b878', fogNear: 60, fogFar: 200, skyTop: '#2f8ff0', skyHor: '#c9ecff', sunI: 1.95 }, tunnel: { shadowExt: 5, az: 100, el: 60, hemi: 1.85, fogNear: 40, fogFar: 200 },
  cut: { shadowExt: 6, az: 112, el: 42, hemi: 1.8 }, road: { shadowExt: 8, az: 66, el: 48, fog: '#ffd9a8', fogNear: 50, fogFar: 170, skyTop: '#2f9fe8', skyHor: '#ffe2b0', ground: '#d8a070', sunI: 1.95 }, inner: { shadowExt: 7, az: 80, el: 40, hemi: 1.7, sunI: 1.5, vig: 0.55 } };
const hexMix = (a, b, t) => '#' + [1, 3, 5].map((i) => Math.round(parseInt(a.slice(i, i + 2), 16) * (1 - t) + parseInt(b.slice(i, i + 2), 16) * t).toString(16).padStart(2, '0')).join('');
export const lightFor = (S, f) => { const L = { ...BASE, fog: '#eaf4ff', fogNear: 22, fogFar: 90, ...LS[S.set] };
  if (S.id === 'bake') { const t = ramp(f, 722, 742); L.gain = hexMix('#ffffff', '#ffe2c8', t); L.hemi = 1.75 - 0.35 * t; L.vig = 0.42 + 0.15 * t; }
  if (S.id === 'clean') { const t = smooth(ramp(f, 551, 565)); L.skyTop = hexMix(L.skyTop, '#141a5a', t); L.skyHor = hexMix(L.skyHor, '#5a4ab0', t); L.sky = hexMix(L.sky, '#8a94f0', t); L.fog = hexMix(L.fog, '#3a3a90', t); L.hemi = 1.75 - 0.55 * t; L.sunI = 1.95 - 1.1 * t; L.sun = hexMix(L.sun, '#b8c4ff', t); L.gain = hexMix('#ffffff', '#c8ccff', t); L.vig = 0.42 + 0.2 * t; }
  if (S.id === 'trace') { L.gain = '#fff4dc'; L.bloom = 0.8; L.vig = 0.55; } if (S.id === 'burst' && f >= 912 && f < 915) L.gain = '#fff0d0'; return L; };
export const worldAt = (f) => ({ });
// ---------- moving things shared by the world and the actors ----------
export const hookPos = (f) => { const t = f / 44, d = 3.3 * t, yaw = -0.9; return { p: [1.25 + Math.sin(yaw) * d, 1.62 + 0.07 * Math.abs(Math.sin(f * 0.42)), 1.5 + Math.cos(yaw) * d], yaw, rot: d / 1.55 * 1.25 }; };
export const wheelRot = (f) => f * 0.84;
export const anvilY = (f) => { const HIT = 642, TOP = 2.44; if (f < HIT) { const t = ramp(f, 630, HIT); return { x: 0, y: TOP + 3.4 * (1 - t * t), r: 0.05, sq: 0 }; } const t = f - HIT, sq = 0.2 * Math.exp(-t / 5) * Math.cos(t * 0.75); if (t < 4) return { x: 0, y: TOP - 0.42 * sq / 0.2 * 0.8, r: 0.05, sq }; const u = t - 4; return { x: 0.055 * u, y: TOP - 0.2 + 0.23 * u - 0.0105 * u * u, r: -0.11 * u, sq }; };
/** a hair being pulled: shop (once, snaps back) and home (one by one) */
export const PULLS = [{ a: 484, b: 497 }, { a: 499, b: 510 }, { a: 512, b: 519 }, { a: 521, b: 530 }, { a: 532, b: 540 }];
const HAND = [0.0, 1.5, 3.02], ROOT = [0.12, 1.46, 2.8];
export const handHome = (f) => { for (const p of PULLS) if (f >= p.a && f <= p.b + 4) { const t = f <= p.b ? smooth(ramp(f, p.a, p.b)) : 1; return { t, pop: f > p.b, p: [lerp(HAND[0], -0.42, t), lerp(HAND[1], 1.24, t), HAND[2]] }; } return { t: 0, pop: false, p: HAND }; };
export const pullAt = (f) => { if (f >= 340 && f < 374) { const t = smooth(ramp(f, 342, 370)); return { a: [-0.1, 1.72, 0.42], b: [lerp(-0.16, -0.72, t), lerp(1.7, 1.5, t), 0.97], sag: 0.05 * (1 - t) }; }
  if (f >= 482 && f <= 548) { const h = handHome(f); if (h.pop || h.t <= 0) return null; return { a: ROOT, b: h.p, sag: 0.05 * (1 - h.t) }; } return null; };
export const bulgeAt = (f) => { if (f < 856 || f > 912) return null; const t = ramp(f, 856, 911), a = f * 0.84 * 0.12 + 0.6; return { p: [1.12 + Math.cos(a) * 0.4, 0.5 + Math.sin(a) * 0.4, 1.0], s: (0.35 + 1.25 * t * t) * (1 + 0.12 * Math.sin(f * 1.4)) }; };

const CAMS = {
  hook: [ { f: 0, pos: [0.9, 0.8, 7.8], look: [0.75, 1.55, 1.5], fov: 54, roll: -8 }, { f: 16, pos: [0.4, 0.9, 8.4], look: [0.25, 1.55, 2], fov: 54, roll: -3 }, { f: 44, pos: [-0.6, 0.8, 8.9], look: [-0.95, 1.5, 3], fov: 56, roll: 6 } ],
  eng: [ { f: 45, pos: [0.7, 1.35, 6.8], look: [-0.05, 1.35, 0.2], fov: 48, roll: 5 }, { f: 96, pos: [-0.3, 1.45, 6.1], look: [-0.06, 1.35, 0.2], fov: 48, roll: -2 } ],
  tread: [ { f: 97, pos: [-0.4, 2.3, 5.0], look: [0.0, 1.45, 0], fov: 46, roll: -5 }, { f: 151, pos: [0.5, 1.5, 4.7], look: [0.0, 1.45, 0], fov: 45, roll: 3 } ],
  tufts: [ { f: 152, pos: [0.7, 2.6, 5.0], look: [0.05, 2.05, 0.6], fov: 44, roll: 4 }, { f: 214, pos: [-0.35, 2.75, 4.2], look: [0.0, 2.25, 0.6], fov: 42, roll: -3 } ],
  order: [ { f: 215, pos: [-0.7, 1.9, 8.6], look: [0, 1.35, 0], fov: 50, roll: -4 }, { f: 258, pos: [0.3, 2.0, 7.7], look: [0.0, 1.35, 0], fov: 50, roll: 2 } ],
  shop: [ { f: 259, pos: [0.9, 1.5, 8.2], look: [0, 1.45, 0], fov: 50, roll: 4 }, { f: 310, pos: [-0.1, 1.5, 6.7], look: [0, 1.45, 0], fov: 50, roll: -2 } ],
  pay: [ { f: 311, pos: [0.5, 1.55, 5.9], look: [0.0, 1.45, 0], fov: 46, roll: -4 }, { f: 331, pos: [0.1, 1.55, 5.4], look: [0.0, 1.45, 0], fov: 46, roll: -1 } ],
  bad: [ { f: 332, pos: [0.5, 1.6, 6.0], look: [-0.22, 1.45, 0.3], fov: 46, roll: 4 }, { f: 370, pos: [-0.3, 1.6, 5.4], look: [-0.5, 1.5, 0.3], fov: 45, roll: -2 }, { f: 390, pos: [-0.5, 1.6, 5.0], look: [-0.6, 1.5, 0.3], fov: 45, roll: -4 } ],
  laugh: [ { f: 391, pos: [-0.5, 1.2, 6.5], look: [0, 1.4, 0.3], fov: 50, roll: -5 }, { f: 424, pos: [0.3, 1.3, 5.9], look: [0, 1.42, 0.3], fov: 50, roll: 4 } ],
  home: [ { f: 425, pos: [1.6, 1.3, 9.2], look: [0.9, 1.3, 0], fov: 52, roll: 5 }, { f: 455, pos: [0.3, 1.5, 8.4], look: [0.1, 1.35, 0], fov: 52, roll: -1 }, { f: 481, pos: [-0.1, 1.5, 7.6], look: [0.0, 1.35, 0], fov: 52, roll: -2 } ],
  pluck: [ { f: 482, pos: [0.1, 1.6, 7.9], look: [-0.35, 1.15, 2.0], fov: 45, roll: 3 }, { f: 548, pos: [-0.35, 1.6, 7.2], look: [-0.35, 1.2, 2.0], fov: 45, roll: -2 } ],
  clean: [ { f: 549, pos: [-0.6, 1.5, 6.7], look: [-0.35, 1.35, 1.6], fov: 54, roll: -2 }, { f: 574, pos: [-0.1, 1.4, 7.4], look: [-0.3, 1.75, 1.6], fov: 56, roll: 2 } ],
  no: [ { f: 575, pos: [0.1, 1.4, 6.2], look: [0, 1.4, 1.5], fov: 50, roll: -7 }, { f: 624, pos: [0, 1.45, 4.9], look: [0, 1.42, 1.5], fov: 48, roll: 4 } ],
  anvil: [ { f: 625, pos: [-0.6, 1.3, 7.6], look: [0, 1.9, 0], fov: 50, roll: -3 }, { f: 641, pos: [-0.3, 1.35, 7.2], look: [0, 1.75, 0], fov: 50, roll: -1 }, { f: 670, pos: [0.3, 1.4, 6.9], look: [0, 1.7, 0], fov: 50, roll: 3 } ],
  trace: [ { f: 671, pos: [-0.8, 2.5, 4.5], look: [-0.05, 2.0, 0.6], fov: 46, roll: -4 }, { f: 711, pos: [0.4, 2.8, 4.0], look: [0.0, 2.2, 0.6], fov: 42, roll: 3 } ],
  bake: [ { f: 712, pos: [0.8, 2.3, 8.6], look: [0, 1.35, 0], fov: 50, roll: 4 }, { f: 761, pos: [-0.2, 1.7, 7.7], look: [0, 1.35, 0], fov: 49, roll: -2 } ],
  bub: [ { f: 762, pos: [0.5, 1.7, 6.6], look: [0, 1.75, 0], fov: 46, roll: 3 }, { f: 798, pos: [0, 1.35, 5.6], look: [0, 1.4, 0], fov: 44, roll: 0 }, { f: 849, pos: [-0.1, 0.95, 4.4], look: [0.0, 0.98, 0.4], fov: 44, roll: -3 } ],
  speed: [ { f: 850, pos: [2.6, 0.65, 6.0], look: [0.6, 0.95, 0], fov: 50, roll: -7 }, { f: 896, pos: [1.5, 0.65, 4.4], look: [0.55, 0.95, 0.4], fov: 52, roll: 4 } ],
  burst: [ { f: 897, pos: [1.6, 1.1, 5.4], look: [0.1, 0.95, 0.8], fov: 50, roll: 3 }, { f: 911, pos: [1.35, 0.95, 4.6], look: [0.12, 0.88, 0.8], fov: 50, roll: -2 }, { f: 921, pos: [1.0, 1.35, 6.3], look: [0.12, 1.2, 0.2], fov: 54, roll: 7 }, { f: 939, pos: [0.7, 1.4, 6.0], look: [0.2, 1.15, 0.2], fov: 54, roll: -3 } ],
  holes: [ { f: 940, pos: [0.4, 1.5, 1.2], look: [-0.1, 1.75, -5], fov: 58, roll: 4 }, { f: 978, pos: [0.0, 1.8, -1.0], look: [0, 1.86, -5], fov: 52, roll: -1 }, { f: 1003, pos: [0.0, 1.86, -4.62], look: [0, 1.86, -5], fov: 44, roll: 8 } ],
  esc: [ { f: 1004, pos: [-0.3, 1.2, 5.4], look: [0, 1.6, 0], fov: 44, roll: -3 }, { f: 1051, pos: [0.2, 2.6, 6.0], look: [0, 2.75, 0], fov: 46, roll: 2 } ],
  fill: [ { f: 1052, pos: [0.5, 1.5, 5.4], look: [0, 2.0, 0], fov: 44, roll: 3 }, { f: 1101, pos: [-0.2, 2.0, 4.9], look: [0, 2.05, 0], fov: 44, roll: -2 } ],
  demold: [ { f: 1102, pos: [-0.5, 2.1, 8.6], look: [0, 1.55, 0], fov: 50, roll: -4 }, { f: 1134, pos: [0.2, 1.8, 7.7], look: [0, 1.7, 0], fov: 50, roll: 2 } ],
  end: [ { f: 1135, pos: [0.3, 1.4, 8.0], look: [0.0, 1.35, 1.4], fov: 46, roll: 3 }, { f: 1158, pos: [0.0, 1.35, 7.5], look: [0.0, 1.35, 1.4], fov: 46, roll: 0 }, { f: 1173, pos: [0.2, 1.0, 7.8], look: [0.1, 1.45, 1.6], fov: 50, roll: -6 } ] };
const FOCUS = { hook: [0, 1.5, 3], eng: [0, 1.4, 0.8], tread: [0, 1.4, 0.8], tufts: [0, 2, 1.0], order: [0, 1.2, 1], shop: [0, 1.4, 0.8], pay: [0, 1.4, 0.6], bad: [-0.4, 1.5, 0.8], laugh: [0, 1.4, 0.8], home: [0, 1, 1], pluck: [0, 1.2, 2.3], clean: [0, 1.2, 2.3], no: [0, 1.4, 1.5], anvil: [0, 1.4, 0.6], trace: [0, 2, 1.0], bake: [0, 1.2, 1], bub: [0, 1, 0.6], speed: [1, 0.8, 0.9], burst: [0.6, 0.9, 0.6], holes: [0, 1.8, -4.9], esc: [0, 1.6, 0.6], fill: [0, 1.8, 0.4], demold: [0, 1.5, 0.6], end: [0.1, 1.3, 1.6] };
const KICKS = [{ f: 0, a: 0.03 }, { f: 15, a: 0.02 }, { f: 30, a: 0.02 }, { f: 230, a: 0.02 }, { f: 318, a: 0.03 }, { f: 374, a: 0.03 }, { f: 443, a: 0.02 }, ...[498, 511, 520, 531, 541].map((f) => ({ f, a: 0.012 })), { f: 593, a: 0.03 }, { f: 642, a: 0.05 }, { f: 726, a: 0.04 }, { f: 780, a: 0.03 }, { f: 912, a: 0.07 }, { f: 1117, a: 0.03 }];
const keyed = (K, f) => {
  if (f <= K[0].f) return { ...K[0] };
  if (f >= K[K.length - 1].f) return { ...K[K.length - 1] };
  for (let i = 0; i < K.length - 1; i++) if (f >= K[i].f && f <= K[i + 1].f) {
    const t = smooth((f - K[i].f) / (K[i + 1].f - K[i].f)), a = K[i], b = K[i + 1];
    return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll || 0, b.roll || 0, t) };
  }
};



export const camAt = (f) => { const S = shotAt(f), ox = OX[S.set], c = keyed(CAMS[S.id], f);
  c.pos = [ox + c.pos[0] + 0.012 * Math.sin(f * 0.13), c.pos[1] + 0.010 * Math.sin(f * 0.17 + 1), c.pos[2]]; c.look = [ox + c.look[0], c.look[1], c.look[2]]; c.roll = c.roll || 0;
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 8 && k.f >= S.a) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 8); c.look = [c.look[0], c.look[1] + s * 2, c.look[2]]; c.roll += s * 22; } }
  c.flash = Math.max(f >= 912 && f < 915 ? 0.35 * (1 - (f - 912) / 3) : 0, ...SHOTS.slice(1).map((s) => (f >= s.a && f < s.a + 2 ? 0.07 * (1 - (f - s.a) / 2) : 0)));
  const F = FOCUS[S.id]; c.F = [ox + F[0], F[1], F[2]]; c.shadowAt = [ox + F[0], ['tufts', 'trace', 'inner'].includes(S.id) ? 2 : 0, F[2]]; return c; };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f); return { focus: dist(C.pos, C.F), cinf: ['road', 'cut', 'inner', 'home'].includes(S.set) ? 0 : ['factory', 'shop'].includes(S.set) ? 9 : 5, near: 0.12 }; };
const CAST = {
  muh: { outfit: 'boiler', top: '#19a8a0', hairStyle: 'einstein', hair: '#ff8a2a', glasses: 'round', moustache: '#ff8a2a' },
  ish1: { outfit: 'overalls', top: '#ffd23a', pants: '#7a4fd8', hat: 'beanie', hatCol: '#ff5a3c' },
  ish2: { outfit: 'overalls', top: '#ff8fb8', pants: '#2f74e8', hat: 'bandana', hatCol: '#ffc62e', hairStyle: 'long', hair: '#3a2418' },
  hay1: { outfit: 'stripe', top: '#fff6e4', stripe: '#e8402f', pants: '#3a4a8a', hat: 'flatcap', hatCol: '#3f9a5a', goatee: '#4a2a1c' },
  hay2: { outfit: 'moto', top: '#3a3350', shirt: '#ff5f8a', hairStyle: 'mohawk', hair: '#ff4fa0' },
  sot: { outfit: 'apron', top: '#22a0e8', pants: '#2c3050', hairStyle: 'bald', hair: '#4a2a1c', beard: '#6a3a20' },
  poyg: { outfit: 'moto', top: '#d9342f', shirt: '#ffd23a', hat: 'aviatorcap', hatCol: '#8a5230', glasses: 'goggles' },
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


const tilt = (f, a, w, k = 0) => r1(a * Math.sin(f * w + k)), flap = (f, k = 0) => ((Math.floor(f / 3) + k) % 2 ? { L: 'up', R: 'wave' } : { L: 'wave', R: 'up' });
const run = (f, dir, k = 0) => { const w = mo('Walking', f * 2.0 + k * 9, { amp: 1.7 }); w.mo.lean = 9 * dir; return w; };
export const actorsAt = (f, T) => {
  const S = shotAt(f), out = [], ox = OX[S.set];
  const A = (who, opts, pos, extra = {}) => { const o = { blink: blinkAt(f, who.length * 7 + who.charCodeAt(1)), ...opts }, cy = extra.cy ?? 975;
    out.push({ key: who + JSON.stringify(o) + cy + (extra.pk || ''), draw: (p) => { const g = p.g; g.save(); g.translate(300, cy); g.scale(CS, CS); T.rick(g, CAST[who], o); g.restore(); }, y: pos[1], z: pos[2], ground: extra.g0 ?? 0, ...extra, x: ox + pos[0] }); };
  const sit = (who, opts, x, y, z, extra = {}) => A(who, { pose: 'sit', ...opts }, [x, y - 0.42, z], { cy: SEAT, ...extra });
  const bob = (k = 0) => Math.abs(Math.sin(f * 0.4 + k)), osc = (w, k = 0) => r1(0.5 + 0.5 * Math.sin(f * w + k));
  switch (S.id) {
    case 'hook': { const h = hookPos(f), roll = -(h.rot * 1.15) - 0.25, s = 0.86, H = 0.95 * s, C = camAt(f), yaw = Math.atan2(C.pos[0] - h.p[0], C.pos[2] - h.p[2]), sr = Math.sin(roll), cr = Math.cos(roll);
      globalThis.SPIN = f * 0.4; A('muh', { expr: 'dizzy', L: 'up', R: 'up', headTilt: tilt(f, 6, 0.5), sk: f }, [h.p[0] + H * sr * Math.cos(yaw), h.p[1] - H * cr, h.p[2] - H * sr * Math.sin(yaw)], { s, roll, blob: false });
      const t = f / 44, nn = 0.35 + 0.95 * smooth(clamp(t / 0.35)), ah = lerp(2.0, 1.1, clamp((t - 0.12) / 0.88)); A('ish1', { expr: 'panic', ...run(f * 1.3, -1), ...flap(f), headTilt: tilt(f, 7, 0.5) }, [h.p[0] + 0.62 * nn - 0.78 * ah, 0.1 * bob(), h.p[2] + 0.78 * nn + 0.62 * ah]); A('ish2', { expr: 'shock', ...run(f * 1.3, 1, 1), ...flap(f, 1), headTilt: tilt(f, 7, 0.5, 2) }, [lerp(1.66, 0.42, t), 0.1 * bob(1), lerp(3.2, 4.4, t)], { s: 0.92 }); break; }
    case 'eng': A('muh', { expr: f < 70 ? 'beam' : 'proud', ...(f < 66 ? mo('Talking', f - 45, { noR: true }) : { L: 'hip' }), R: 'point', look: 0.7, talk: talk(f, 46, 74), headTilt: tilt(f, 5, 0.24) }, [-0.98, 0, 1.0]); break;
    case 'tread': { const hop = f > 113 ? 0.12 * bob() : 0; A('muh', { expr: f < 108 ? 'shock' : 'laugh', ...(f < 108 ? { L: 'up', R: 'up' } : flap(f)), headTilt: tilt(f, 7, 0.4) }, [-0.92, hop + 0.0, -0.95]); A('ish2', { expr: f < 116 ? 'shock' : 'beam', L: 'wave', R: 'up', headTilt: tilt(f, 6, 0.36, 1) }, [0.98, 0.1 * bob(1), -1.0]); break; }
    case 'tufts': { const up = smooth(ramp(f, 156, 170)); A('muh', { expr: f < 178 ? 'hungry' : 'bliss', L: 'mouth', R: 'holdUp', propR: 'bigLens', look: tilt(f, 1, 0.15), headTilt: tilt(f, 6, 0.2) }, [-0.05, lerp(-0.1, 1.12, up), -0.1], { s: 1.12, blob: false }); break; }
    case 'order': { A('muh', { expr: f < 240 ? 'grin' : 'stern', L: 'hip', R: 'point', look: 0.7, talk: talk(f, 216, 254), headTilt: tilt(f, 6, 0.28) }, [-1.28, 0, 1.75]); A('ish1', { expr: f < 232 ? 'shock' : 'nervous', ...(f < 240 ? mo('Shrugging', f - 215) : { L: 'hang', R: 'holdUp', propR: 'wrench' }), headTilt: tilt(f, 6, 0.24, 1) }, [1.32, 0, 1.7]); break; }
    case 'shop': { A('sot', { expr: 'beam', L: { a: 'wave', b: 'up', t: osc(0.4) }, R: 'point', headTilt: tilt(f, 5, 0.25) }, [0.0, 0, -0.95], { s: 1.18 }); const t = smooth(ramp(f, 256, 286)); A('hay1', { expr: 'smile', ...(t < 1 ? run(f, 1) : { L: 'hip', R: 'point' }), look: 0.7, headTilt: tilt(f, 5, 0.3) }, [lerp(-2.6, -0.98, t), 0.05 * bob(), 1.45]); const t2 = smooth(ramp(f, 264, 296)); A('hay2', { expr: f < 298 ? 'grin' : 'hungry', ...(t2 < 1 ? run(f, -1, 1) : { R: 'hip', L: 'point' }), look: -0.7, headTilt: tilt(f, 5, 0.3, 1) }, [lerp(2.6, 0.98, t2), 0.05 * bob(1), 1.45]); break; }
    case 'pay': A('sot', { expr: 'hungry', L: 'wave', R: 'up', headTilt: tilt(f, 7, 0.4) }, [0.86, 0, -0.75]); A('hay1', { expr: 'proud', L: 'hip', R: 'holdUp', propR: 'cash', look: 0.8, headTilt: tilt(f, 6, 0.35) }, [-0.78, 0.05 * bob(), 0.95]); break;
    case 'bad': { const p = pullAt(f), t = smooth(ramp(f, 342, 370)); A('hay1', { expr: f < 348 ? 'think' : f < 374 ? 'stern' : f < 380 ? 'pain' : 'angry', L: 'hip', R: f < 374 ? 'reach' : f < 381 ? 'mouth' : 'point', rp: p ? [r1((p.b[0] + 1.12 + 0.1 * t) / 2.25 * 1000 / CS), r1(p.b[1] / 2.25 * 1000 / CS)] : [130, 440], look: 0.8, headTilt: f < 374 ? r1(-8 * t) : tilt(f, 8, 0.6) }, [-1.12 - 0.1 * t, 0, 0.95]); A('sot', { expr: f < 374 ? 'nervous' : 'sad', L: 'chin', R: 'hang', look: -0.8, headTilt: tilt(f, 5, 0.2) }, [0.36, 0.1, -0.95], { s: 1.12 }); break; }
    case 'laugh': { A('sot', { expr: 'nervous', L: 'hang', R: 'hang', headTilt: tilt(f, 5, 0.3) }, [0.0, 0.0, -0.95], { s: 1.18 }); A('hay1', { expr: 'laugh', L: 'hip', R: 'point', headTilt: tilt(f, 9, 0.7), squash: r1(0.4 * Math.sin(f * 0.9)) / 10 }, [-0.95, 0.08 * bob(), 1.0]); A('hay2', { expr: 'laugh', R: 'hold', L: 'point', headTilt: tilt(f, 9, 0.7, 2), squash: r1(0.4 * Math.sin(f * 0.9 + 1)) / 10 }, [0.95, 0.08 * bob(1), 1.0]); break; }
    case 'home': { const t = clamp((f - 425) / 30), e = 1 - (1 - t) ** 3; if (f < 458) sit('hay1', { expr: f < 443 ? 'grin' : 'beam', L: 'hold', R: f < 443 ? 'hold' : 'wave', headTilt: tilt(f, 5, 0.4) }, lerp(5.5, 0.1, e) + 0.12, 0.98, 0.42, { blob: false }); else { const j = ramp(f, 458, 470); A('hay1', { expr: 'sly', L: f < 470 ? 'up' : 'hip', R: f < 470 ? 'up' : 'holdUp', propR: f < 470 ? null : 'pincer', headTilt: tilt(f, 5, 0.3) }, [lerp(0.1, -0.15, j), 0.9 * (1 - j) + 1.0 * j * (1 - j) * 2, lerp(0.5, 2.6, j)]); } break; }
    case 'pluck': { const h = handHome(f); sit('hay1', { expr: h.pop ? 'pain' : h.t > 0.35 ? 'chomp' : 'think', L: 'hip', R: 'reach', rp: [r1((h.p[0] + 0.98) / 2.25 * 1000 / CS), r1((h.p[1] - 0.42) / 2.25 * 1000 / CS)], propR: 'pincer', look: 0.8, headTilt: r1(h.pop ? -9 : 5 - 9 * h.t) }, -0.98, 0.42, 2.95, { g0: 0 }); break; }
    case 'clean': globalThis.SPIN = f * 0.35; sit('hay1', { expr: f < 562 ? 'panic' : 'dizzy', L: Math.floor(f / 2) % 2 ? 'wave' : 'point', R: Math.floor(f / 2) % 2 ? 'point' : 'up', headTilt: tilt(f, 9, 0.8), sk: f }, -0.98, 0.42, 2.95, { g0: 0 }); break;
    case 'no': { const t = back(ramp(f, 575, 584)); A('muh', { expr: f < 602 ? 'stern' : 'proud', L: f < 602 ? 'hip' : 'thumb', R: f < 602 ? { a: 'wave', b: 'holdUp', t: osc(0.75) } : 'thumb', talk: f < 602 ? talk(f, 576, 600) : 0, headTilt: f < 602 ? r1(9 * Math.sin(f * 0.45)) : tilt(f, 5, 0.3) }, [0, -1.9 * (1 - t), 1.5]); break; }
    case 'anvil': { const hit = f >= 642; A('muh', { expr: hit ? 'proud' : 'sly', L: 'hip', R: hit ? 'thumb' : 'point', look: 0.7, headTilt: tilt(f, 5, 0.3) }, [-1.12, hit ? 0.1 * bob() : 0, 1.1]); A('ish1', { expr: hit ? 'beam' : 'panic', ...(hit ? flap(f) : { L: 'mouth', R: 'mouth' }), headTilt: tilt(f, 7, 0.5) }, [1.18, hit ? 0.1 * bob(1) : 0, 0.95]); break; }
    case 'trace': A('muh', { expr: f < 684 ? 'wink' : 'bliss', L: 'point', R: f < 684 ? 'holdUp' : 'thumb', propR: f < 684 ? 'bigLens' : null, headTilt: tilt(f, 6, 0.24) }, [0.1, 1.15, -0.1], { s: 1.1, blob: false }); break;
    case 'bake': { A('ish2', { expr: f < 726 ? 'chomp' : f < 742 ? 'pain' : 'nervous', L: f < 726 ? 'point' : 'wave', R: f < 726 ? 'point' : 'up', headTilt: tilt(f, 6, 0.4) }, [-1.35, 0, 1.75]); A('muh', { expr: f < 730 ? 'sly' : 'bliss', L: 'hold', R: f < 730 ? 'hip' : 'mouth', look: -0.6, headTilt: tilt(f, 5, 0.25) }, [1.35, 0, 1.75]); break; }
    case 'speed': sit('poyg', { expr: f < 884 ? 'laugh' : 'grin', L: 'hold', R: { a: 'up', b: 'wave', t: osc(0.5) }, headTilt: tilt(f, 6, 0.6) }, -0.12, 1.0, 0.1, { blob: false }); break;
    case 'burst': { const b = f - 912; sit('poyg', { expr: b < 0 ? 'nervous' : 'panic', ...(b < 0 ? { L: 'hold', R: 'hold' } : flap(f)), headTilt: b < 0 ? 8 : tilt(f, 12, 0.7) }, -0.1, 1.0 + (b >= 0 ? 0.55 * Math.max(0, Math.sin(Math.min(b, 16) / 16 * Math.PI)) : 0), 0.05, { blob: false }); break; }
    case 'holes': if (f < 992) A('muh', { expr: f < 965 ? 'beam' : 'wink', L: 'hip', R: 'point', look: 0.7, talk: talk(f, 941, 964), headTilt: tilt(f, 5, 0.25) }, [-0.62, 0, -3.6]); break;
    case 'demold': { const o = f > 1112; A('muh', { expr: o ? 'laugh' : 'hungry', ...(o ? flap(f) : { L: 'hold', R: 'hold' }), headTilt: tilt(f, 6, 0.4) }, [-1.3, o ? 0.12 * bob() : 0, 1.7]); A('ish2', { expr: o ? 'beam' : 'shock', ...(o ? flap(f, 1) : { L: 'mouth', R: 'mouth' }), headTilt: tilt(f, 6, 0.4, 1) }, [1.3, o ? 0.12 * bob(1) : 0, 1.7]); break; }
    case 'end': { const go = f >= 1160; A('muh', { expr: f < 1146 ? 'proud' : go ? 'shock' : 'wink', L: go ? 'up' : 'thumb', R: go ? 'up' : 'point', look: go ? 0.8 : 0, headTilt: tilt(f, 5, 0.28) }, [-0.85, 0, 1.3]); A('ish1', { expr: go ? 'panic' : 'smile', L: go ? 'up' : 'hip', R: go ? 'up' : 'wave', headTilt: tilt(f, 5, 0.28, 2) }, [-1.62, 0, -0.5]); break; }
  }
  return out; };
const q2 = (x) => Math.round(x * 100) / 100;
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
/** air bubble with a face; (x, y) = centre, d = diameter in metres */
const BUBS = [[-0.98, 0.62, 0.42, 'sly'], [-0.42, 0.95, 0.46, 'grin'], [0.2, 0.6, 0.5, 'smirk'], [0.72, 0.98, 0.4, 'nervous'], [1.12, 0.58, 0.38, 'laugh'], [-1.45, 0.98, 0.36, 'smile'], [1.5, 0.95, 0.36, 'grin']], CH = [-1.2, -0.4, 0.4, 1.2];
export const fxAt = (f, T) => { const S = shotAt(f), out = [], ox = OX[S.set];
  const puff = (a, x, y, z, s = 1, n = 16) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('puff' + t, (p) => { p.g.translate(90, 560); p.g.scale(1.4, 1.4); T.fxPuff(p, t); }, [ox + x, y, z], s)); };
  const burst = (a, x, y, z, s, n = 10, c = '#ffe45c') => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('b' + t + c, (p) => { p.g.translate(50, 250); T.fxBurst(p, t, c, 12, 60, 240); }, [ox + x, y - 1.07 * s, z], s)); };
  const bub = (x, y, z, d, expr, st = 1, look = 0, rot = 0) => { const s = d / 0.9, st2 = q2(st), l2 = r1(look), ro = q2(rot), bl = blinkAt(f, Math.round(d * 1000)); out.push(FX('bg' + expr + st2 + l2 + ro + bl, (p) => { const g = p.g; g.translate(300, 500); g.rotate(ro); g.scale(1 / Math.sqrt(st2), Math.sqrt(st2)); T.bubbleGuy(g, expr, l2, bl); }, [ox + x, y - 1.07 * s, z], s)); };
  if (S.id === 'hook') { for (let i = 0; i < 8; i++) { const h = hookPos(i * 6); puff(i * 6, h.p[0] + 0.7, 0.05, h.p[2] - 0.5, 0.9, 14); } }
  if (S.id === 'bad') burst(374, -0.85, 1.5, 1.15, 0.5, 9);
  if (S.id === 'home') { for (let i = 0; i < 5; i++) puff(428 + i * 5, lerp(5.5, 0.1, 1 - (1 - (i * 5 + 3) / 30) ** 3) + 1.4, 0.05, 1.2, 0.8, 15); puff(470, -0.15, 0.0, 2.7, 0.7, 12); }
  if (S.id === 'pluck') PULLS.forEach((p) => burst(p.b + 1, -0.05, 1.45, 3.1, 0.35, 7));
  if (S.id === 'no') { puff(577, -0.4, 0.0, 1.8, 0.9, 14); puff(577, 0.4, 0.0, 1.8, 0.9, 14); }
  if (S.id === 'anvil') { burst(642, 0, 2.4, 0.9, 1.1, 10); puff(643, -0.6, 0.3, 1.2, 0.8, 14); puff(643, 0.6, 0.3, 1.2, 0.8, 14); }
  if (S.id === 'bake') { for (let i = 0; i < 9; i++) puff(727 + i * 4, [-1.25, 1.25, -0.4, 0.8][i % 4], 0.85, 1.5, 0.75, 16); burst(726, 0, 1.15, 1.7, 0.8, 8, '#ffb04a'); }
  if (S.id === 'bub') { BUBS.forEach(([x, y, d, e], i) => { const k = back(ramp(f, 786 + i * 6, 796 + i * 6)); if (k <= 0.02) return; const tr = f > 822; bub(x * 0.86 + 0.05 * Math.sin(f * 0.13 + i * 2), y - 0.02 + 0.06 * Math.sin(f * 0.17 + i * 1.3), 0.68 + i * 0.004, d * k * (1 + 0.04 * Math.sin(f * 0.4 + i)), tr ? ['sly', 'laugh', 'grin', 'nervous', 'laugh', 'smirk', 'grin'][i] : e, 1 + 0.12 * Math.sin(f * 0.3 + i), Math.sin(f * 0.1 + i)); }); puff(780, -0.8, 1.35, 0.9, 0.7, 14); puff(780, 0.8, 1.35, 0.9, 0.7, 14); }
  if (S.id === 'speed') { for (let i = 0; i < 12; i++) puff(850 + i * 4, -1.5 - (i % 3) * 0.3, 0.02, 1.1, 0.7, 14); } if ((S.id === 'speed' || S.id === 'burst') && f < 912) { const g = bulgeAt(f); if (g) { const yaw = S.id === 'burst' ? -0.75 : 0, [x, y0, z0] = g.p, z = z0 + (yaw ? 0.45 : 0.12), y = Math.max(y0, 0.3 * g.s + 0.2); bub(x * Math.cos(yaw) + z * Math.sin(yaw), y, -x * Math.sin(yaw) + z * Math.cos(yaw), 0.3 * g.s + 0.08, f < 880 ? 'sly' : f < 902 ? 'grin' : 'laugh', 1 + 0.08 * Math.sin(f * 1.3), 0, 0.2 * Math.sin(f * 0.5)); } }
  if (S.id === 'burst') { burst(912, 0.3, 0.6, 2.0, 1.5, 12); burst(914, 0.15, 0.9, 1.95, 1.0, 11, '#ff8a3a'); for (let i = 0; i < 9; i++) puff(913 + i * 3, 0.9 - i * 0.14, 0.05 + (i % 3) * 0.15, 1.5, 1.0, 17); const b = f - 912; if (b >= 0) bub(0.5 + 0.02 * b, 0.95 + 0.075 * b, 2.0, 0.5 * back(clamp(b / 7)), 'laugh', 1, 0, 0.25 * Math.sin(b * 0.4)); }
  if (S.id === 'holes') { [[-0.387, 2.58, 960], [0.387, 2.58, 966], [0, 1.86, 972], [0.387, 1.14, 978]].forEach(([x, y, a], i) => { burst(a, x, y, -4.7, 0.3, 9); }); }
  if (S.id === 'esc') { CH.forEach((cx, i) => { for (let j = 0; j < 2; j++) { const a = 1004 + i * 3 + j * 17, t = ramp(f, a, a + 30); if (t >= 1 && j === 0 && f > a + 44) continue; const y = t < 0.22 ? lerp(0.7 - 0.15 * j, 1.15, t / 0.22) : lerp(1.15, 4.6, smooth((t - 0.22) / 0.78) ** 0.9), inC = y > 1.42 && y < 3.2, near = clamp(1 - Math.abs(y - 2.3) / 1.0), wd = y < 1.2 ? 0.42 : y < 1.42 ? lerp(0.42, 0.24, (y - 1.2) / 0.22) : inC ? 0.24 : lerp(0.24, 0.5, clamp((y - 3.2) / 0.5)), full = 0.42; const st = clamp((full / wd) ** 1.6, 1, 2.4); void near; const off = y < 1.42 ? lerp((i % 2 ? 0.16 : -0.16), 0, clamp((y - 0.6) / 0.6)) : y > 3.3 ? 0.18 * Math.sin((y - 3.3) * 3 + i) : 0; bub(cx * 1 + off, y, 0.72 + j * 0.01, inC ? 0.33 : lerp(0.42, wd, 0.5) * (y > 3.3 ? 1.1 : 1), y > 3.0 ? 'laugh' : inC ? 'chomp' : 'hungry', inC ? 2.0 : st > 1.4 ? 1.4 : 1, 0); puff(a + 19, cx, 3.1, 0.8, 0.45, 12); } }); }
  if (S.id === 'fill') { CH.forEach((cx, i) => burst(1078 + i * 3, cx, 2.85, 0.75, 0.22, 7)); puff(1086, -0.9, 1.45, 0.9, 0.7, 14); puff(1086, 0.9, 1.45, 0.9, 0.7, 14); }
  if (S.id === 'demold') { for (let i = 0; i < 6; i++) puff(1104 + i * 3, [-1.2, 1.2, -0.5, 0.6, -1, 1][i], 1.1, 1.3, 1.0, 18); burst(1117, 0, 2.1, -0.4, 1.7, 12); }
  if (S.id === 'end') for (let i = 0; i < 3; i++) puff(1162 + i * 4, 0.7, 0.05, 1.3, 0.7, 12);
  return out; };
