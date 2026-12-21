// Shot plan for "Derazasiz kazino" (the casino with no windows and no clocks), timed to voice_raw.wav (37.03 s, 30 fps).
// Word start frames (whisper, fixed by ear): Yangi 0, kazino 9, qurilayotganda 22, egasi 47, me'morga 63, binada 74, bitta ham 88,
// deraza 109, devor 124, soati 136, bo'lmasligini 145, buyurdi 164 | Dizaynerlar 182, hayron 205, qolib 218, axir 229, hashamatli 247,
// zal 263, quyosh 270, nurisiz 281, zindonga 292, o'xshab 308 | mijozlar 329, bo'g'ilib 347, chiqib 363, ketadi 371 | Ustiga-ustak 398,
// chiqish 430, eshiklarini 442, topish 457, qiyin 467, chalkash 489, yo'laklar 506, qurdirdi 522 | va 533, ichkariga 545, doimiy 559,
// bir xil 583, yorug'lik 599, o'rnatdi 614 | Lekin 638, ochilishdan 661, keyin 680, foyda 692, rekord 704, darajaga 717, chiqdi 733 |
// Deraza 741, saat 764, bo'lmagani 771, mehmonlar 795, tashqarida 809, kech 823, kirganini 830 | tong 852, otganini 861, umuman 888,
// sezmay 900, qolardi 912 | Yarim 926, soatga 946, kirgan 956, odamlar 963, olti 977, soatlab 998, qolib 1012, ketar 1018 |
// va 1027, hamma 1037, pulini 1051, o'sha yerda 1064, qoldirib 1089, chiqardi 1097.
import { M as EZ, camFromKeys, idle } from './motion.js';
export const FPS = 30, TOTAL = 1111;
export const HALL = { x0: 176, x1: 224, z0: -20, z1: 20, H: 7 };
export const DOOR = { x: 218 };
// slot machine rows (x0, z0, x1, z1, yaw): single rows facing yaw (0 = screens toward +z)
export const MAZE = [
  [180, -12, 214, -12, 0], [186, -5, 222, -5, 0], [178, 2, 196, 2, 0], [202, 2, 220, 2, 0], [184, 9, 216, 9, 0],
  [196.6, 9.6, 196.6, 15.6, Math.PI / 2], [206.6, -4.4, 206.6, 1.4, Math.PI / 2], [190.6, -11.4, 190.6, -5.6, Math.PI / 2], [214.6, 2.6, 214.6, 8.4, -Math.PI / 2],
];
const spotOf = (row, k) => { const [x0, z0, x1, z1, yaw] = MAZE[row], n = Math.floor(Math.hypot(x1 - x0, z1 - z0) / 0.82), t = (k + 0.5) / n; return { x: x0 + (x1 - x0) * t, z: z0 + (z1 - z0) * t, yaw }; };
export const HERO_SLOTS = [14, 15, 16, 17].map((k, i) => ({ ...spotOf(1, k), v: [0, 1, 2, 3][i], stool: false }));
export const SHOTS = [
  { id: 'hook', a: 0, b: 86, light: 'golden' },
  { id: 'nowin', a: 87, b: 181, light: 'build' },
  { id: 'designers', a: 182, b: 268, light: 'build' },
  { id: 'dungeon', a: 269, b: 328, light: 'build' },
  { id: 'choke', a: 329, b: 397, light: 'dungeon' },
  { id: 'maze', a: 398, b: 532, light: 'hallCut' },
  { id: 'lights', a: 533, b: 637, light: 'hall' },
  { id: 'profit', a: 638, b: 740, light: 'room' },
  { id: 'outside', a: 741, b: 851, light: 'day' },
  { id: 'dawnout', a: 852, b: 884, light: 'night' },
  { id: 'oblivious', a: 885, b: 925, light: 'hall' },
  { id: 'enter', a: 926, b: 975, light: 'hall' },
  { id: 'sixhours', a: 976, b: 1026, light: 'hall' },
  { id: 'broke', a: 1027, b: 1110, light: 'dawn' },
];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];

const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
const ramp = (f, a, b) => clamp((f - a) / (b - a));
const rng = (s) => () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };
const hexL = (a, b, t) => { const p = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16)); const A = p(a), B = p(b); return '#' + A.map((v, i) => Math.round(lerp(v, B[i], t)).toString(16).padStart(2, '0')).join(''); };

// ---------- lights ----------
const EXT = { fog: '#cfe0f2', fogNear: 160, fogFar: 1600, skyTop: '#3f80d4', skyHor: '#c3daf2', hall: 0, win: 0, room: 0 };
const INT = { fog: '#2a1a14', fogNear: 200, fogFar: 900, skyTop: '#3f80d4', skyHor: '#c3daf2', az: 100, el: 72, vig: 0.24, shadowExt: 26, room: 0 };
export const LIGHTS = {
  day: { ...EXT, az: 95, el: 48, sky: '#c4d6f2', ground: '#8a8262', hemi: 1.2, sun: '#fff1dc', sunI: 2.6, sat: 1.1, vig: 0.2, shadowExt: 60 },
  golden: { ...EXT, az: 80, el: 17, sky: '#b9acd4', ground: '#7a5c48', hemi: 1.25, sun: '#ffbf7a', sunI: 2.9, fog: '#f0c49a', sat: 1.12, gain: '#fff2e2', vig: 0.26, shadowExt: 50 },
  dusk: { ...EXT, az: 75, el: 6, sky: '#9a88b8', ground: '#4a3a40', hemi: 0.9, sun: '#ff9a5a', sunI: 2.0, fog: '#c89080', sat: 1.1, gain: '#ffe6d8', vig: 0.3, shadowExt: 60 },
  night: { ...EXT, az: 60, el: 40, sky: '#4a5f95', ground: '#2a2a3a', hemi: 0.95, sun: '#a9bdff', sunI: 0.9, fog: '#1f2b4a', fogNear: 120, fogFar: 900, sat: 1.0, vig: 0.34, shadowExt: 60, night: 1, gain: '#dfe6ff' },
  dawn: { ...EXT, az: 92, el: 10, sky: '#b6a6d0', ground: '#6a5048', hemi: 1.25, sun: '#ffc08a', sunI: 2.7, fog: '#f2cfae', sat: 1.1, gain: '#fff3e6', vig: 0.24, shadowExt: 24 },
  build: { ...INT, sky: '#eef4ff', ground: '#6a3a2a', hemi: 1.35, sun: '#f4f6ff', sunI: 1.2, hall: 0.35, win: 1, env: 0.4, sat: 1.05, expo: 1.15 },
  dungeon: { ...INT, sky: '#5a6a9a', ground: '#1a1020', hemi: 0.75, sun: '#8090c0', sunI: 0.3, hall: 0.08, win: 0, env: 0.05, sat: 0.75, vig: 0.5, gain: '#a8b6ff', expo: 1.0 },
  hall: { ...INT, sky: '#ffe2c0', ground: '#5a2418', hemi: 1.3, sun: '#ffe6c4', sunI: 1.1, hall: 1, win: 0, env: 0.3, sat: 1.12, gain: '#fff4e6', expo: 1.15 },
  hallCut: { ...INT, az: 120, el: 62, sky: '#ffe8cc', ground: '#5a2418', hemi: 1.3, sun: '#fff0d8', sunI: 2.2, hall: 0.8, win: 0, env: 0.45, sat: 1.12, gain: '#fff4e6', expo: 1.1, shadowExt: 30 },
  room: { ...INT, sky: '#ffe2c0', ground: '#4a2014', hemi: 1.15, sun: '#ffe2b8', sunI: 0.9, hall: 0, room: 1, win: 0, env: 0.35, sat: 1.15, gain: '#fff0dc', expo: 1.15, vig: 0.3 },
};
const blendL = (A, B, t) => { const L = { ...A }; for (const k of Object.keys(B)) { const a = A[k], b = B[k];
  if (typeof b === 'number') L[k] = lerp(typeof a === 'number' ? a : 0, b, t); else if (typeof b === 'string' && b[0] === '#' && typeof a === 'string') L[k] = hexL(a, b, t); else if (t > 0.5) L[k] = b; }
  if (t > 0.5) L.night = B.night; else L.night = A.night; return L; };
const chainL = (f, keys) => { // keys: [[frame, name], ...]
  if (f <= keys[0][0]) return { ...LIGHTS[keys[0][1]] };
  for (let i = 0; i < keys.length - 1; i++) if (f <= keys[i + 1][0]) return blendL(LIGHTS[keys[i][1]], LIGHTS[keys[i + 1][1]], smooth((f - keys[i][0]) / (keys[i + 1][0] - keys[i][0])));
  return { ...LIGHTS[keys[keys.length - 1][1]] }; };
export const lightFor = (S, f) => {
  let L = { ...LIGHTS[S.light] };
  if (S.id === 'dungeon') L = chainL(f, [[276, 'build'], [306, 'dungeon']]);
  if (S.id === 'lights') L = chainL(f, [[548, 'dungeon'], [602, 'hall']]);
  if (S.id === 'outside') L = chainL(f, [[750, 'day'], [782, 'golden'], [808, 'dusk'], [832, 'night']]);
  if (S.id === 'dawnout') L = chainL(f, [[856, 'night'], [880, 'dawn']]);
  if (S.id === 'lights') L.hall = Math.max(L.hall, 1);
  if (S.id === 'enter') L.shadowExt = 14;
  return L;
};

// ---------- world state ----------
export const worldAt = (f) => {
  const S = shotAt(f), W = { build: f < 182 && S.id === 'hook', furnished: f >= 398, cutaway: S.id === 'maze' };
  W.win = [0, 1, 2, 3].map((i) => f < 87 ? 0 : smooth(ramp(f, [118, 109, 113, 122][i], [132, 123, 127, 136][i])));
  W.clock = f < 87 ? 0 : clamp((f - 140) / 24);
  if (S.id === 'lights') W.lampOn = (x, z) => smooth(ramp(f, 548 + (14 - z) * 1.8 + Math.abs(x - 200) * 0.6, 556 + (14 - z) * 1.8 + Math.abs(x - 200) * 0.6));
  if (S.id === 'choke' || S.id === 'dungeon') W.lampOn = () => 1;
  if (S.id === 'enter') { W.door = smooth(ramp(f, 930, 946)) * (1 - smooth(ramp(f, 962, 975))); W.doorLight = 0; }
  if (S.id === 'choke') W.door = smooth(ramp(f, 360, 375));
  if (S.id === 'maze') W.door = 0;
  if (S.id === 'broke') { W.door = 1 - smooth(ramp(f, 1096, 1110)) * 0.75; W.doorLight = W.door; }
  if (S.id === 'profit') { W.cash = clamp((f - 662) / 70); const r = rng(5);
    const C = []; for (let i = 0; i < 46; i++) C.push({ t0: 690 + r() * 40, x: 258.6 + r() * 3.8, z: -2.3 + r() * 1.4, s: r() * 6 });
    W.coins = (i) => { const c = C[i], d = (f - c.t0) / 30; if (d < 0) return null; const y = 5.6 - 9.8 * 0.5 * d * d * 0.55; const land = 0.9;
      return { pos: [c.x, Math.max(land, y), c.z], rx: y > land ? c.s + f * 0.35 : Math.PI / 2, ry: c.s }; }; }
  else W.cash = f < 638 ? 0 : 1;
  const spinFor = (i, a, b) => { const s = []; for (let k = 0; k < 3; k++) { const stop = b + k * 6 + i * 3, t = f < a ? 0 : Math.min(f, stop) - a; s.push(((t * 0.11 + (f >= stop ? 0 : 0)) + i * 0.17 + k * 0.29) % 1); } return s; };
  if (S.id === 'oblivious') { W.spin = (i) => spinFor(i, 885 + i * 6, 905 + i * 5); W.lever = (i) => { const d = f - (885 + i * 6); return d >= 0 && d < 10 ? -0.9 * Math.sin(d / 10 * Math.PI) : 0; }; }
  if (S.id === 'sixhours') { const per = 14; W.spin = (i) => i === 2 ? spinFor(2, 976 + Math.floor((f - 976) / per) * per, 976 + Math.floor((f - 976) / per) * per + 6) : [0.1, 0.4, 0.7];
    W.lever = (i) => { if (i !== 2) return 0; const d = (f - 976) % per; return d < 6 ? -0.9 * Math.sin(d / 6 * Math.PI) : 0; };
    const H = HERO_SLOTS[2], k = Math.floor((f - 976) / 20), u = smooth(clamp(((f - 976) % 20) / 8));
    W.glass = { pos: [H.x + 1.15, 1.0, H.z + 1.5], yaw: 0.3, roll: (k + u) * Math.PI }; }
  return W;
};

// ---------- cameras ----------
const CAMS = {
  hook: [
    { f: 0, pos: [-20, 60, 58], look: [0, 50, -24], fov: 46, roll: -5 },
    { f: 46, pos: [-3, 4, 50], look: [2, 3.2, 22], fov: 48, roll: 0, path: [[-16, 30, 66]] },
    { f: 86, pos: [2.4, 1.5, 38.6], look: [3, 1.6, 31.5], fov: 44 },
  ],
  nowin: [{ f: 87, pos: [200.3, 1.55, -3.2], look: [200, 2.5, -20], fov: 54 }, { f: 181, pos: [200.2, 1.65, -5.2], look: [200, 2.6, -20], fov: 52 }],
  designers: [{ f: 182, pos: [195.6, 1.45, -2.6], look: [198.6, 1.45, -9.4], fov: 46 }, { f: 268, pos: [196.2, 1.5, -3.6], look: [198.6, 1.5, -9.4], fov: 44 }],
  dungeon: [{ f: 269, pos: [200, 0.9, 15], look: [200, 4.2, -6], fov: 62 }, { f: 328, pos: [200.8, 1.1, 10.5], look: [200, 4.0, -8], fov: 60, roll: 2 }],
  choke: [{ f: 329, pos: [213.6, 1.5, 15.2], look: [210.6, 1.4, 7.6], fov: 46 }, { f: 397, pos: [214.4, 1.45, 16.2], look: [213.4, 1.5, 9.5], fov: 48 }],
  maze: [{ f: 398, pos: [200, 40, 30], look: [200, 0, 0], fov: 46, roll: 0 }, { f: 470, pos: [208, 26, 28], look: [204, 0, 2], fov: 44, roll: 0 }, { f: 532, pos: [214, 13, 27], look: [212, 0, 8], fov: 46 }],
  lights: [{ f: 533, pos: [200, 1.4, 17.5], look: [200, 7.5, -4], fov: 64 }, { f: 590, pos: [200, 1.5, 17.2], look: [200, 6.8, -4], fov: 62 }, { f: 637, pos: [200, 1.9, 18.2], look: [200, 1.4, 8], fov: 52 }],
  profit: [{ f: 638, pos: [261.2, 1.75, 4.4], look: [260.6, 1.4, -2.2], fov: 46 }, { f: 704, pos: [260.8, 1.7, 3.1], look: [260.6, 1.45, -2.2], fov: 44 }, { f: 740, pos: [260.6, 1.65, 2.6], look: [260.6, 1.5, -2.2], fov: 46 }],
  outside: [{ f: 741, pos: [4, 2.2, 82], look: [0, 18, -14], fov: 52 }, { f: 851, pos: [2, 3.2, 66], look: [0, 19, -14], fov: 52 }],
  dawnout: [{ f: 852, pos: [2, 3.2, 66], look: [0, 19, -14], fov: 52 }, { f: 884, pos: [1, 3.6, 60], look: [0, 18, -14], fov: 50 }],
  oblivious: [{ f: 885, pos: [HERO_SLOTS[0].x - 2.2, 1.55, -1.2], look: [HERO_SLOTS[1].x, 1.5, -4.9], fov: 48 }, { f: 925, pos: [HERO_SLOTS[3].x - 0.6, 1.55, -1.4], look: [HERO_SLOTS[3].x + 1.0, 1.5, -4.9], fov: 46 }],
  enter: [{ f: 926, pos: [216.4, 1.55, 12.2], look: [218, 1.9, 20], fov: 52 }, { f: 975, pos: [216.6, 1.6, 13.4], look: [218, 1.7, 18], fov: 48 }],
  sixhours: [{ f: 976, pos: [HERO_SLOTS[2].x + 1.9, 1.5, -1.2], look: [HERO_SLOTS[2].x + 0.1, 1.4, -4.5], fov: 46 }, { f: 1026, pos: [HERO_SLOTS[2].x + 1.6, 1.45, -1.8], look: [HERO_SLOTS[2].x + 0.1, 1.4, -4.5], fov: 42 }],
  broke: [{ f: 1027, pos: [221.4, 1.35, 31.8], look: [218.2, 2.6, 20], fov: 50 }, { f: 1110, pos: [220.3, 1.3, 28.6], look: [218.4, 2.0, 21], fov: 46 }],
};
const KICKS = [{ f: 4, a: 0.03 }, { f: 704, a: 0.035 }, { f: 1037, a: 0.02 }];
export const camAt = (f) => {
  const S = shotAt(f); let c = camFromKeys(CAMS[S.id], f, { kicks: KICKS, creep: 0.0008 });
  if (S.id === 'maze') { const g = mazeGuest(f), t = smooth(ramp(f, 398, 470)), sw = 0.4 * Math.sin(f * 0.012);
    c = { pos: [g[0] + lerp(2, 1, t) + sw * 3, lerp(30, 13, t), g[2] + lerp(16, 9, t)], look: [g[0], 0.6, g[2] + 0.3], fov: lerp(46, 44, t), roll: 0 }; }
  const fl = (a, n, k) => (f >= a && f < a + n ? k * (1 - (f - a) / n) : 0);
  c.flash = Math.max(fl(87, 3, 0.2), fl(398, 4, 0.25), fl(638, 4, 0.3), fl(704, 4, 0.25), fl(741, 3, 0.2), fl(1027, 4, 0.35));
  if (S.id === 'hook') c.shadowAt = f < 50 ? [0, 0, 0] : [3, 0, 30];
  if (S.id === 'outside' || S.id === 'dawnout') c.shadowAt = [0, 0, 10];
  if (S.id === 'maze') c.shadowAt = [204, 0, 2];
  if (S.id === 'lights' || S.id === 'dungeon') c.shadowAt = [200, 0, 4];
  return c;
};

// ---------- lens ----------
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => {
  const S = shotAt(f), C = camAt(f);
  switch (S.id) {
    case 'hook': return { focus: f < 46 ? 60 : dist(C.pos, [3, 1.5, 31.4]), cinf: f < 46 ? 0 : 6 };
    case 'nowin': return { focus: dist(C.pos, [199.5, 1.5, -9]), cinf: 5 };
    case 'designers': return { focus: dist(C.pos, [198.4, 1.5, -8.8]), cinf: 8 };
    case 'choke': return { focus: dist(C.pos, actorPos.choke(f)), cinf: 8 };
    case 'profit': return { focus: dist(C.pos, [260.7, 1.5, -2.6]), cinf: 7 };
    case 'oblivious': return { focus: dist(C.pos, [HERO_SLOTS[2].x, 1.5, -4.2]), cinf: 6 };
    case 'enter': return { focus: dist(C.pos, actorPos.enter(f)), cinf: 6 };
    case 'sixhours': return { focus: dist(C.pos, [HERO_SLOTS[2].x, 1.5, -4.25]), cinf: 7 };
    case 'broke': return { focus: dist(C.pos, actorPos.broke(f)), cinf: 8 };
  }
  return { focus: 10, cinf: 0 };
};

// ---------- the cast (Ricks-style, our own designs) ----------
const CAST = {
  boss: { outfit: 'suit', top: '#1c1c24', shirt: '#f6f3ee', tie: '#b3172b', hat: 'fedora', hatCol: '#1e1d24', band: '#b3172b', moustache: true, pants: '#1c1c24' },
  arch: { outfit: 'suit', top: '#4f6b8a', shirt: '#eef2f6', tie: '#2a3a50', hat: 'hardhat', hatCol: '#f5c02e', glasses: 'round' },
  des1: { outfit: 'tee', top: '#2f8f83', pants: '#34364a', hairStyle: 'bun', hair: '#6b3a24', glasses: 'round' },
  des2: { outfit: 'hoodie', top: '#e0a030', pants: '#3b3f52', hairStyle: 'curly', hair: '#2a1a14' },
  guest: { outfit: 'suit', top: '#7a2a3a', shirt: '#f4efe4', tie: '#e2b84a', hair: '#3a2a22', pants: '#3a2030' },
  guestOld: { outfit: 'suit', top: '#6a2a36', shirt: '#e8e0cc', tie: '#c49a3a', hair: '#3a2a22', pants: '#3a2030', beard: '#4a3a30' },
  g2: { outfit: 'suit', top: '#2d4a6e', shirt: '#f6f3ee', hairStyle: 'long', hair: '#c58a3a', pants: '#1f2a3a' },
  g3: { outfit: 'tee', top: '#4a8a3a', hat: 'cap', hatCol: '#2a4a8a', pants: '#3a3a48' },
  g4: { outfit: 'trench', hairStyle: 'bald', hair: '#d8d2c8', glasses: 'aviator', moustache: true },
};
const blinkAt = (f, seed) => { const per = 38 + (seed * 17) % 31, ph = (f + seed * 13) % per; return ph < 2 ? 0.5 : ph < 4 ? 1 : 0; };
const q = (x, n = 2) => Math.round(x * 10 ** n) / 10 ** n;
const K = (T, who, opts, pos, extra = {}) => {
  const o = CAST[who], s = extra.cs ?? 1.25;
  return { key: who + JSON.stringify(opts) + s, draw: (p) => { const g = p.g; g.save(); g.translate(300, 975); g.scale(s, s); T.rick(g, o, opts); g.restore(); },
    x: pos[0], y: pos[1], z: pos[2], ground: extra.ground ?? pos[1], ...extra };
};
const rel = (pos, look, d, l, y = 0) => { const dx = look[0] - pos[0], dz = look[2] - pos[2], n = Math.hypot(dx, dz), ux = dx / n, uz = dz / n; return [pos[0] + ux * d - uz * l, y, pos[2] + uz * d + ux * l]; };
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

// moving actors' paths (shared with the lens)
const H2 = HERO_SLOTS[2];
const actorPos = {
  choke: (f) => { const t = smooth(ramp(f, 352, 397)); return [lerp(210.8, 214.8, t), 0, lerp(8.6, 13.2, t)]; },
  enter: (f) => { const t = smooth(ramp(f, 938, 975)); return [lerp(218.1, 216.9, t), 0, lerp(21.6, 16.2, t)]; },
  broke: (f) => { const t = smooth(ramp(f, 1030, 1075)); return [lerp(218.0, 219.0, t), 0, lerp(18.8, 23.2, t)]; },
};
// lost guest's wander through the slot maze (top view)
const MAZEPATH = [[200, 0, -1.6], [205.2, 0, -1.4], [205.4, 0, 5.4], [199.5, 0, 5.6], [199.2, 0, 12.2], [210, 0, 12.4], [217.5, 0, 12.8], [218, 0, 18.6]];
const mazeGuest = (f) => pathAt(MAZEPATH, ramp(f, 400, 532) * 0.92);
const pathAt = (pts, u) => { const L = []; let tot = 0; for (let i = 0; i < pts.length - 1; i++) { const d = Math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][2] - pts[i][2]); L.push(d); tot += d; }
  let s = clamp(u) * tot; for (let i = 0; i < L.length; i++) { if (s <= L[i]) return lerp3(pts[i], pts[i + 1], s / L[i]); s -= L[i]; } return pts[pts.length - 1]; };

export const actorsAt = (f, T) => {
  const S = shotAt(f), out = [];
  const L = lightFor(S, f);
  const tint = S.id === 'dungeon' ? hexL('#ffffff', '#a3acd4', smooth(ramp(f, 276, 306))) : S.id === 'choke' ? '#a3acd4' : S.id === 'lights' ? hexL('#7d88b8', '#ffffff', smooth(ramp(f, 548, 602)))
    : S.light === 'golden' || S.light === 'dawn' ? '#ffe6cc' : S.light === 'room' || S.light === 'hall' ? '#fff1e0' : '#ffffff';
  const A = (who, opts, pos, extra = {}) => { const I = idle(f, who.length * 3 + (extra.seed || 0)); out.push(K(T, who, { blink: blinkAt(f, who.length * 7), headTilt: I.headTilt, ...opts }, [pos[0], pos[1] + (extra.noBob ? 0 : I.bob), pos[2]], { tint, ...extra })); };
  switch (S.id) {
    case 'hook': {
      if (f < 34) break;
      A('boss', { expr: f < 70 ? 'angry' : 'stern', ...(f < 66 ? mo('Talking', f - 40) : { ...mo('Pointing', f - 66, { noR: false }) }), propL: 'cigar', talk: talk(f, 50, 100), look: 0.5 }, [2.0, 0, 31.9]);
      A('arch', { expr: f < 80 ? 'neutral' : 'shock', ...mo(f < 80 ? 'Thinking' : 'Surprised', f < 80 ? f : f - 80, { once: f >= 80 }), R: 'hold', propR: 'scroll', look: -0.5 }, [4.2, 0, 31.6], { flip: true });
      break;
    }
    case 'nowin': {
      const pClock = f > 132;
      A('boss', { expr: f < 150 ? 'stern' : 'smugsmile', ...mo('Pointing', f - 105), R: pClock ? { mo: [[60, -70], [40, -70]], front: false } : 'point', propL: 'cigar', talk: talk(f, 108, 175), look: -0.3 }, [198.75, 0, -9.6]);
      A('arch', { expr: f < 112 ? 'think' : 'shock', ...mo(f < 112 ? 'Thinking' : 'Surprised', f < 112 ? f : f - 112, { once: f >= 112 }), propR: 'scroll', look: -0.6 }, [201.3, 0, -9.4], { flip: true });
      break;
    }
    case 'designers': {
      const cp = [195.9, 1.45, -3.1], lk = [198.6, 1.45, -9.4];
      A('des1', { expr: f < 228 ? 'shock' : 'nervous', ...(f < 228 ? mo('Surprised', f - 182, { once: true }) : mo('Talking_2', f - 228)), propR: f < 228 ? null : 'clipboard', talk: talk(f, 232, 262), look: 0.4 }, rel(cp, lk, 5.4, -0.75));
      A('des2', { expr: f < 228 ? 'shock' : f < 250 ? 'think' : 'gasp', ...(f < 228 ? mo('Surprised', f - 186, { once: true }) : mo('Talking', f - 228)), talk: talk(f, 245, 266), look: 0.5 }, rel(cp, lk, 6.0, 0.35));
      A('boss', { expr: 'stern', R: 'hip', L: 'cross', propL: 'cigar', look: -0.5 }, rel(cp, lk, 6.8, 1.75), { flip: true });
      break;
    }
    case 'dungeon': {
      A('des2', { expr: f < 290 ? 'nervous' : 'gasp', L: 'cross', R: 'cross', look: 0.1, squash: 0.02 * Math.sin(f * 0.9) }, [200, 0, 4.2], { s: 1 });
      break;
    }
    case 'choke': {
      const p = actorPos.choke(f), run = f > 352;
      A('guest', { expr: f < 352 ? 'gasp' : 'nervous', ...(run ? mo('Walking', (f - 352) * 1.5, { noR: true }) : { L: 'mouth', R: 'chin' }), R: run ? 'mouth' : 'chin', look: 0.6 }, p);
      A('g2', { expr: 'gasp', ...(f > 365 ? mo('Walking', (f - 365) * 1.5) : { L: 'cross', R: 'mouth' }), look: 0.5 }, f > 365 ? [lerp(208.6, 211.6, smooth(ramp(f, 365, 397))), 0, lerp(6.4, 10.5, smooth(ramp(f, 365, 397)))] : [208.6, 0, 6.4], { seed: 3 });
      break;
    }
    case 'maze': {
      const p = mazeGuest(f), C = camAt(f);
      const pitch = Math.atan2(C.pos[1] - 1, Math.hypot(C.pos[0] - p[0], C.pos[2] - p[2])) * 0.85;
      A('guest', { expr: f < 470 ? 'think' : 'nervous', ...mo(f % 60 < 44 ? 'Walking' : 'Looking_Around', f), look: Math.sin(f * 0.07) }, p, { pitch });
      A('g3', { expr: 'think', ...mo('Looking_Around', f + 20), look: -0.5 }, [186.5, 0, 5.4], { pitch: Math.atan2(C.pos[1] - 1, Math.hypot(C.pos[0] - 186.5, C.pos[2] - 5.4)) * 0.85 });
      A('g4', { expr: 'nervous', ...mo('Walking', f + 10) }, [lerp(190, 182, ramp(f, 398, 532)), 0, -8.4], { pitch: Math.atan2(C.pos[1] - 1, Math.hypot(C.pos[0] - 186, C.pos[2] + 8.4)) * 0.85, flip: true });
      break;
    }
    case 'lights': {
      if (f < 590) break;
      A('boss', { expr: f < 610 ? 'smirk' : 'smugsmile', ...mo('Victory', f - 590), propL: 'cigar', look: 0 }, [200, 0, 12.6]);
      A('g2', { expr: 'beam', ...mo('Happy_Idle', f) }, [198.4, 0, 11.4]); A('g3', { expr: 'grin', ...mo('Excited', f) }, [201.6, 0, 11.5], { flip: true });
      break;
    }
    case 'profit': {
      const laugh = f > 700;
      A('boss', { expr: laugh ? 'laugh' : f < 690 ? 'sly' : 'smugsmile', ...(laugh ? { L: Math.floor(f / 6) % 2 ? 'up' : 'wave', R: Math.floor(f / 6) % 2 ? 'wave' : 'up', squash: 0.03 * Math.sin(f * 1.1) } : mo('Standing_Thumbs_Up', f - 638)), propR: f > 665 && !laugh ? 'cashfan' : null, propL: 'cigar', talk: laugh ? talk(f, 704, 740) : 0, look: 0 }, [260.65, 0, -2.6], { s: 1.3 });
      break;
    }
    case 'outside': {
      if (f > 812) break;
      const t = ramp(f, 741, 812);
      [['g3', -2.6, 0], ['g4', 2.2, 10], ['g2', 0.2, 20]].forEach(([w, x, d], i) => A(w, { expr: 'beam', ...mo('Walking', f + d) }, [x, 0, lerp(52, 30, t) - i * 1.4], { seed: i }));
      break;
    }
    case 'oblivious': {
      ['g2', 'g3', 'guest', 'g4'].forEach((w, i) => { const h = HERO_SLOTS[i], pull = f - (885 + i * 6);
        A(w, { expr: f > 905 + i * 5 ? (i % 2 ? 'laugh' : 'beam') : 'grin', ...(f > 905 + i * 5 ? mo(i % 2 ? 'Cheering' : 'Excited', f - 905, { legs: false }) : { L: 'hang', R: pull >= 0 && pull < 10 ? 'up' : 'holdUp' }), look: -0.2 }, [h.x + 0.15, 0, h.z + 0.75], { seed: i }); });
      break;
    }
    case 'enter': {
      const p = actorPos.enter(f);
      if (f > 934) A('guest', { expr: 'beam', ...mo('Walking', (f - 934) * 1.2, { noL: true }), L: 'hip', look: -0.3 }, p);
      break;
    }
    case 'sixhours': {
      const tired = f > 998;
      A(tired ? 'guestOld' : 'guest', { expr: tired ? (f > 1012 ? 'sleepy' : 'bored') : 'grin', L: 'hang', R: (f - 976) % 14 < 6 ? 'up' : 'holdUp', look: -0.3, squash: tired ? 0.03 : 0 }, [H2.x + 0.12, 0, H2.z + 0.72], { roll: tired ? -0.04 : 0 });
      break;
    }
    case 'broke': {
      const p = actorPos.broke(f), out1 = f > 1030;
      A('guestOld', { expr: f < 1060 ? 'sleepy' : f < 1085 ? 'sad' : 'gasp', ...(f < 1076 ? mo('Walking', (f - 1030) * 1.1, { noR: true }) : mo('Disappointed', f - 1076, { noR: true })), R: f > 1050 ? { mo: [[58, -22], [46, -44]], front: false } : 'hang', propR: f > 1050 ? 'wallet' : null, look: 0.2 }, p);
      if (f > 1062) A('boss', { expr: 'laugh', ...mo('Laughing', f - 1062, { noR: true }), R: 'wave', propL: 'cigar', propR: null, talk: talk(f, 1066, 1100) }, [217.4, 0, 19.2], { order: 1 });
      break;
    }
  }
  return out;
};

// ---------- 2D effects ----------
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
export const fxAt = (f, T) => {
  const S = shotAt(f), out = [];
  if (S.id === 'nowin') { // bricked windows / clock: puffs
    [[196, 3.2, -19.4, 109], [204, 3.2, -19.4, 113], [200, 3.9, -19.3, 140]].forEach(([x, y, z, a]) => { if (f >= a + 6 && f < a + 26) { const t = q((f - a - 6) / 20); out.push(FX('puffW' + t, (p) => { p.g.translate(150, 520); p.g.scale(1.3, 1.3); T.fxPuff(p, t); }, [x, y - 1.6, z], 1.9)); } });
    if (f >= 164 && f < 180) { const t = q((f - 164) / 16); out.push(FX('crash' + t, (p) => { p.g.save(); p.g.translate(0, 450); T.fxBurst(p, t, '#fff3b0', 10, 40, 200); p.g.restore(); }, [200.6, 0, -18.4], 1.2)); }
  }
  if (S.id === 'designers' && f >= 205 && f < 225) { const t = q((f - 205) / 20); out.push(FX('shockS' + t, (p) => T.fxStars(p, t), [197.3, 2.0, -8.2], 0.5)); }
  if (S.id === 'profit' && f >= 704 && f < 724) { const t = q((f - 704) / 20); out.push(FX('cpop' + t, (p) => T.fxCoinPop(p, t), [260.6, -0.25, -1.3], 1.5, { order: 6 })); out.push(FX('burstP' + t, (p) => { p.g.save(); p.g.translate(0, 300); T.fxBurst(p, t, '#ffe08a', 14, 60, 260); p.g.restore(); }, [260.6, 0.3, -2.9], 2.2, { order: 1 })); }
  if (S.id === 'broke' && f > 1056 && f < 1100) { const t = q((f - 1056) / 44); const p = actorPos.broke(f); out.push(FX('moth' + t, (pp) => T.fxMoth(pp, t), [p[0] + 0.45, 1.05, p[2] + 0.2], 0.9, { order: 6 })); }
  if (S.id === 'sixhours' && f > 1000) { const t = q(((f - 1000) % 30) / 30); out.push(FX('zz' + t, (p) => { const g = p.g; g.save(); g.translate(300, 600 - t * 300); g.globalAlpha = 1 - t; T.fxPuff(p, 0.2 + t * 0.3); g.restore(); }, [H2.x - 0.2, 2.1, H2.z + 0.8], 0.6)); }
  return out;
};
