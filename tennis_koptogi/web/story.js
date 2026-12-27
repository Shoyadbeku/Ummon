// "Tennis koptogi": why tennis balls turned from white to yellow-green. 43.05 s, 1292 frames. Word starts (frames) are in the comments
export const FPS = 30, TOTAL = 1292;
export const SX = { court: 0, studio: 100, factory: 200, hall: 300, play: 400, home: 500, lab: 600, city: 700 };
export const SHOTS = [
  { id: 'open', a: 0, b: 40, set: 'studio' },        // televideniye rahbarlari
  { id: 'vint', a: 41, b: 97, set: 'court' },        // yuz yildan beri oppoq bo'lib kelgan
  { id: 'dunk', a: 98, b: 175, set: 'factory' },     // tennis koptoklarini yorqin sariq-yashil
  { id: 'demand', a: 176, b: 211, set: 'studio' },   // rangga bo'yashni talab qildi
  { id: 'feder', a: 212, b: 253, set: 'hall' },      // tennis federatsiyasi va
  { id: 'stars', a: 254, b: 334, set: 'court' },     // mashhur sportchilar bunga qattiq qarshi chiqishdi
  { id: 'sacred', a: 335, b: 402, set: 'hall' },     // axir oq koptok bu sportning
  { id: 'bow', a: 403, b: 456, set: 'hall' },        // eng muqaddas an'anasi
  { id: 'yellow', a: 457, b: 502, set: 'hall' },     // yorqin sariq koptok esa
  { id: 'play', a: 503, b: 571, set: 'play' },       // o'yinni bolalar o'yiniga o'xshatib qo'yadi
  { id: 'laugh', a: 572, b: 603, set: 'hall' },      // deyib ustidan kulishdi
  { id: 'colour', a: 604, b: 680, set: 'home' },     // lekin rangli televizorlar paydo bo'lganda
  { id: 'puzzled', a: 681, b: 730, set: 'home', flip: 1 }, // kutilmagan muammo yuzaga keldi
  { id: 'lines', a: 731, b: 795, set: 'court', bezel: 1 }, // oq koptok maydondagi oq chiziqlar
  { id: 'crowd', a: 796, b: 841, set: 'court', bezel: 1 }, // va tomoshabinlar kiyimi fonida
  { id: 'noball', a: 842, b: 914, set: 'home' },     // ekranlarda umuman ko'rinmay qolardi
  { id: 'eye', a: 915, b: 1002, set: 'lab' },        // olimlar inson ko'zi eng tez ilg'aydigan rangni
  { id: 'pick', a: 1003, b: 1091, set: 'lab' },      // tekshirib, aynan o'sha sariq-yashil tusni tanlashdi
  { id: 'city', a: 1092, b: 1188, set: 'city' },     // natijada tennis tomoshabinlari yuz million oshib
  { id: 'podium', a: 1189, b: 1291, set: 'court' },  // bu sport dunyodagi eng mashhur o'yinlardan biriga aylandi
];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const back = (t, s = 1.7) => { t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1; };
const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
const ramp = (f, a, b) => clamp((f - a) / (b - a));

// ---------- light ----------
const BASE = { az: 100, el: 54, sky: '#dfe6ff', ground: '#a88a8a', hemi: 1.7, sun: '#fff0d2', sunI: 1.75, fog: '#eaf4ff', fogNear: 24, fogFar: 95, skyTop: '#3f80d4', skyHor: '#c3daf2', sat: 1.22, vig: 0.42, shadowExt: 8, bloom: 0.5, ao: 0.5, rim: 0.12 };
const COURT = { fog: '#cfe4ff', fogNear: 60, fogFar: 260, skyTop: '#3f8fe8', skyHor: '#cfeaff', sunI: 1.95, shadowExt: 10, vig: 0.34, az: 70 };
export const lightFor = (S) => ({ ...BASE, ...(S.flip ? { az: -62 } : {}), ...(S.set === 'court' ? COURT : {}), ...(S.id === 'vint' ? { az: 25 } : {}), ...(S.bezel ? { sat: 1.12, vig: 0.2 } : {}),
  ...(S.id === 'open' ? { bloom: 0.3 } : {}), ...(S.id === 'sacred' || S.id === 'bow' ? { sky: '#b9b2e8', hemi: 1.2, sunI: 1.5, sun: '#fff0cc', vig: 0.65 } : {}),
  ...(S.id === 'demand' ? { vig: 0.55, sunI: 2.0, az: 60 } : {}), ...(S.id === 'puzzled' ? { gain: '#eaf0ff', hemi: 1.5, vig: 0.55 } : {}), ...(S.id === 'colour' || S.id === 'noball' ? { sky: '#d8d0ff', hemi: 1.45, sunI: 1.5, vig: 0.55 } : {}),
  ...(S.id === 'eye' ? { az: 60 } : {}), ...(S.set === 'city' ? { sky: '#8f8cff', ground: '#40306a', hemi: 1.15, sun: '#ffd9c0', sunI: 1.1, az: 60, el: 40, shadowExt: 24, fog: '#4a2f9a', fogNear: 60, fogFar: 200, bloom: 0.8, vig: 0.5 } : {}) });
export const worldAt = () => ({ });

// ---------- balls and gadgets shared with court.js ----------
export const playBalls = 6;
export const belt = (f, i) => ((i * 0.66 + (f - 98) * 0.036 + 0.4) % 9.24) - 4.62;
export const tvMode = (f) => ({ col: f < 643 ? 0 : ramp(f, 643, 658), ball: f < 720 });
export const winT = (x, y, r) => 1096 + Math.hypot(x, (y - 3.5) * 0.9) * 3.7 + r * 14;
const RAL = 19; // rally period, half = one flight
export const ballAt = (f) => {
  if (f <= 97) { const u = ((f - 41) / RAL) % 1, k = Math.floor((f - 41) / RAL), t = k % 2 ? 1 - u : u; return { pos: [0.25, 1.3 + 0.75 * Math.sin(u * Math.PI), lerp(0.6, -0.6, t)], r: 0.13 }; }
  if (f <= 334) { if (f < 298) return null; const t = ramp(f, 298, 314); if (t < 1) return { pos: [lerp(-1.5, 0.42, t), 1.1 + 0.8 * Math.sin(t * Math.PI) + 0.35 * t, lerp(7.2, 4.9, t)], r: 0.17 }; const u = (f - 314) / 20; return { pos: [0.42 + 1.3 * u, 1.45 + 2.2 * u, 4.9 + 4.5 * u], r: 0.17 }; }
  if (f <= 795) { const K = [[731, 1.9, 7.4], [748, 2.6, 10.08], [772, 4.1, 10.08], [788, 4.1, 7.9], [796, 3.4, 7.3]]; let i = 1; while (i < K.length - 1 && f > K[i][0]) i++; const t = ramp(f, K[i - 1][0], K[i][0]); return { pos: [lerp(K[i - 1][1], K[i][1], t), 0.08 + (i === 1 ? 0.45 * Math.sin(t * Math.PI) : 0), lerp(K[i - 1][2], K[i][2], t)], r: 0.08 }; }
  const t = ramp(f, 796, 841), u = (t * 2) % 1, d = t < 0.5 ? 1 : -1; return { pos: [d * lerp(-3.2, 3.2, u), 2.3 + 1.7 * Math.sin(u * Math.PI), -13.2], r: 0.27 }; };
export const podiumBall = (f) => { const Y = 0.95 + 0.04 + 0.42; if (f < 1223) { const t = (f - 1189) / 34, h = Math.abs(Math.sin(t * Math.PI * 3)); return { pos: [lerp(-1.7, 0, smooth(t)), 0.42 + 0.95 * h, 4.6], sq: h < 0.2 ? 0.14 * (1 - h / 0.2) : 0, spin: f * 0.2 }; }
  const t = ramp(f, 1223, 1236); if (t < 1) return { pos: [0, lerp(0.42, Y, t) + 2.0 * Math.sin(t * Math.PI), lerp(4.6, 3.2, t)], sq: 0, spin: f * 0.4 }; const q = f - 1236; return { pos: [0, Y + (q > 14 && f < 1276 ? 0.22 * Math.abs(Math.sin((q - 14) * 0.24)) : 0), 3.2], sq: 0.22 * Math.exp(-q / 4) * Math.cos(q * 0.9), spin: 0 }; };
export const loopBall = (f) => { if (f < 1277) return null; const t = Math.pow(ramp(f, 1277, 1291), 1.5); return { pos: [lerp(0, 0.04, t), lerp(1.41, 1.72, t) + 0.9 * Math.sin(t * Math.PI), lerp(3.2, 6.5, t)], r: lerp(0.42, 0.6, t) }; };
const ORD = [0, 3, 1, 6, 4, 2, 5];
export const LAB = { cols: ['#ff4a3d', '#3f7bf0', '#9a4fe0', '#ff9430', '#2fa85a', '#ff8fc0', '#d4f02a'],
  pos(f, i) { if (f <= 1002) { const s = 921 + i * 8, yg = i === 6, t = ramp(f, s, s + (yg ? 14 : 15)); if (yg) return { on: f >= s, x: lerp(-1.9, 0.0, smooth(t)), y: 1.05 + 0.9 * Math.sin(t * Math.PI) + 0.03 * Math.sin(f * 0.3), z: lerp(1.9, 2.0, t), r: 0.24 + (t >= 1 ? 0.05 * Math.exp(-(f - s - 14) / 5) : 0) }; return { on: f >= s && t < 1, x: lerp(-1.9, 1.9, t) * (i % 2 ? -1 : 1), y: 1.45 + (i % 3) * 0.28 + 0.4 * Math.sin(t * Math.PI), z: 1.9, r: 0.2 }; }
    const k = ORD.indexOf(i), yg = i === 6, g = yg ? back(ramp(f, 1046, 1056)) : 0, hop = 0.1 * Math.max(0, Math.sin(f * 0.25 - k * 0.7)); return { on: true, x: (k - 3) * 0.375, y: 1.1 + (yg ? 0.32 * g + 0.05 * Math.sin(f * 0.2) * g : f < 1030 ? hop : 0), z: 1.4, r: 0.17 + 0.2 * g }; },
  look(f) { let i = 0; while (i < 6 && f >= 921 + (i + 1) * 8) i++; if (f < 921) return [0.4 * Math.sin(f * 0.8), 0]; const p = LAB.pos(f, i); return [clamp(Math.atan2(p.x, 1.35), -0.75, 0.75) * 0.8, clamp(-(p.y - 1.75) * 0.55, -0.4, 0.42)]; },
  spot(f) { const K = [[1015, -3], [1021, 2], [1027, -2], [1034, 0]]; if (f >= 1034) return 0; let i = 1; while (i < 3 && f > K[i][0]) i++; return 0.375 * lerp(K[i - 1][1], K[i][1], smooth(ramp(f, K[i - 1][0], K[i][0]))); } };

// ---------- cameras (local to each set) ----------
const CAMS = {
  open: [ { f: 0, pos: [0.0, 1.4, 4.1], look: [-0.02, 1.45, 0], fov: 53, roll: -5 }, { f: 40, pos: [-0.05, 1.55, 5.4], look: [-0.03, 1.6, 0], fov: 52, roll: 2 } ],
  vint: [ { f: 41, pos: [5.4, 1.35, 0.4], look: [0, 1.3, 0], fov: 46, roll: 3 }, { f: 97, pos: [5.5, 1.6, -0.3], look: [0, 1.4, 0], fov: 46, roll: -2 } ],
  dunk: [ { f: 98, pos: [-0.9, 1.5, 5.4], look: [-0.45, 1.65, 0], fov: 50, roll: -3 }, { f: 175, pos: [0.75, 1.7, 5.2], look: [0.45, 1.6, 0], fov: 50, roll: 2 } ],
  demand: [ { f: 176, pos: [0.4, 1.4, 4.2], look: [0, 1.65, 0], fov: 46, roll: -4 }, { f: 211, pos: [0, 1.5, 3.3], look: [0, 1.65, 0], fov: 46, roll: 2 } ],
  feder: [ { f: 212, pos: [-0.4, 1.45, 5.5], look: [0, 1.7, 0], fov: 48, roll: -2 }, { f: 253, pos: [0.25, 1.5, 4.7], look: [0, 1.7, 0], fov: 48, roll: 2 } ],
  stars: [ { f: 254, pos: [0.6, 0.9, 9.8], look: [0, 1.35, 4], fov: 46, roll: 4 }, { f: 296, pos: [0, 1.25, 9.4], look: [0, 1.3, 4], fov: 47, roll: 0 }, { f: 334, pos: [-0.3, 1.3, 9.0], look: [0.05, 1.45, 4], fov: 48, roll: -3 } ],
  sacred: [ { f: 335, pos: [0.4, 1.35, 3.0], look: [0, 1.6, 0.4], fov: 40, roll: -3 }, { f: 402, pos: [-0.3, 1.5, 4.3], look: [0, 1.6, 0.4], fov: 42, roll: 2 } ],
  bow: [ { f: 403, pos: [-0.2, 1.7, 6.0], look: [0, 1.3, 0.4], fov: 48, roll: 1 }, { f: 456, pos: [0.3, 1.45, 6.7], look: [0, 1.35, 0.4], fov: 48, roll: -1 } ],
  yellow: [ { f: 457, pos: [0.5, 1.3, 4.9], look: [0, 1.45, 0.4], fov: 45, roll: 4 }, { f: 502, pos: [-0.2, 1.5, 4.5], look: [0, 1.5, 0.4], fov: 45, roll: -2 } ],
  play: [ { f: 503, pos: [0.4, 1.1, 6.4], look: [0, 1.2, 0], fov: 49, roll: -4 }, { f: 571, pos: [-0.3, 1.4, 5.9], look: [0, 1.25, 0], fov: 49, roll: 3 } ],
  laugh: [ { f: 572, pos: [-0.4, 1.2, 5.6], look: [0, 1.4, 0.4], fov: 48, roll: -5 }, { f: 603, pos: [0.3, 1.3, 5.0], look: [0, 1.45, 0.4], fov: 48, roll: 4 } ],
  colour: [ { f: 604, pos: [0.4, 1.4, 6.8], look: [0, 1.3, 0], fov: 46, roll: 2 }, { f: 643, pos: [0.1, 1.35, 6.2], look: [0, 1.3, 0], fov: 46, roll: 0 }, { f: 680, pos: [-0.15, 1.35, 5.4], look: [-0.02, 1.3, 0], fov: 46, roll: -2 } ],
  puzzled: [ { f: 681, pos: [0.4, 1.35, -1.4], look: [0, 1.2, 4], fov: 48, roll: 3 }, { f: 730, pos: [-0.2, 1.3, -0.7], look: [0, 1.2, 4], fov: 47, roll: -3 } ],
  lines: [ { f: 731, pos: [2.5, 3.6, 14.0], look: [2.5, 0.65, 9], fov: 50, roll: 0 }, { f: 748, pos: [2.7, 3.6, 13.8], look: [2.7, 0.65, 9], fov: 50, roll: 0 }, { f: 795, pos: [3.5, 3.5, 13.4], look: [3.45, 0.6, 9], fov: 49, roll: 0 } ],
  crowd: [ { f: 796, pos: [-0.8, 1.9, -2.4], look: [-0.4, 2.35, -14], fov: 46, roll: 0 }, { f: 841, pos: [0.7, 2.0, -3.4], look: [0.4, 2.5, -14], fov: 45, roll: 0 } ],
  noball: [ { f: 842, pos: [0.3, 1.35, 5.6], look: [0, 1.3, 0], fov: 46, roll: -2 }, { f: 914, pos: [-0.15, 1.35, 4.7], look: [-0.05, 1.32, 0], fov: 46, roll: 2 } ],
  eye: [ { f: 915, pos: [0.5, 1.5, 7.0], look: [0, 1.5, 0], fov: 46, roll: 3 }, { f: 970, pos: [0, 1.6, 6.3], look: [0, 1.55, 0], fov: 46, roll: 0 }, { f: 1002, pos: [-0.1, 1.6, 5.8], look: [0, 1.5, 0], fov: 44, roll: -2 } ],
  pick: [ { f: 1003, pos: [-0.5, 1.5, 7.6], look: [0, 1.35, 1], fov: 46, roll: -3 }, { f: 1044, pos: [0, 1.5, 7.3], look: [0, 1.35, 1], fov: 46, roll: 0 }, { f: 1091, pos: [0.1, 1.45, 6.1], look: [0, 1.45, 1], fov: 46, roll: 2 } ],
  city: [ { f: 1092, pos: [0.4, 2.0, 9.0], look: [0, 2.6, 0], fov: 48, roll: -2 }, { f: 1125, pos: [0.3, 2.6, 11.5], look: [0, 3.4, 0], fov: 50, roll: 0 }, { f: 1188, pos: [0, 6.0, 27], look: [0, 8.2, 0], fov: 50, roll: 1 } ],
  podium: [ { f: 1189, pos: [-0.6, 1.2, 9.6], look: [-0.2, 1.4, 3.2], fov: 48, roll: 3 }, { f: 1236, pos: [0, 1.3, 9.6], look: [0, 1.55, 3.2], fov: 48, roll: 0 }, { f: 1276, pos: [0.1, 1.55, 8.6], look: [0, 1.6, 3.2], fov: 48, roll: -2 }, { f: 1291, pos: [0.04, 1.6, 8.2], look: [0.02, 1.65, 3.2], fov: 50, roll: -5 } ] };
const FOCUS = { open: [0.2, 1.4, 0.8], vint: [0, 1, 0], dunk: [0, 1.4, 0.3], demand: [0, 1.4, 0], feder: [0, 1.4, 0.2], stars: [0, 1, 4.4], sacred: [0, 1.5, 0.6], bow: [0, 1, 0.8], yellow: [0, 1.4, 0.6], play: [0, 1, 0.8], laugh: [0, 1.4, 0.6], colour: [0, 1.2, 0.2], puzzled: [0, 1.2, 4.0], lines: [3, 0, 9], crowd: [0, 2, -13], noball: [0, 1.2, 0.2], eye: [0, 1.7, 1], pick: [0, 1.2, 1.2], city: [0, 4, 0], podium: [0, 1.4, 3.4] };
const KICKS = [{ f: 0, a: 0.05 }, { f: 197, a: 0.05 }, { f: 314, a: 0.035 }, { f: 466, a: 0.025 }, { f: 643, a: 0.03 }, { f: 1046, a: 0.03 }, { f: 1236, a: 0.05 }];
const keyed = (K, f) => {
  if (f <= K[0].f) return { ...K[0] }; if (f >= K[K.length - 1].f) return { ...K[K.length - 1] };
  for (let i = 0; i < K.length - 1; i++) if (f >= K[i].f && f <= K[i + 1].f) { const a = K[i], b = K[i + 1], q = (f - a.f) / (b.f - a.f), t = K.length > 2 ? lerp(q, smooth(q), 0.6) : lerp(q, smooth(q), 0.7);
    return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll || 0, b.roll || 0, t) }; } };
export const camAt = (f) => { const S = shotAt(f), c = keyed(CAMS[S.id], f), ox = SX[S.set];
  c.pos = [c.pos[0] + ox + 0.012 * Math.sin(f * 0.13), c.pos[1] + 0.010 * Math.sin(f * 0.17 + 1), c.pos[2]]; c.look = [c.look[0] + ox, c.look[1], c.look[2]]; c.roll = c.roll || 0;
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 8) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 8); c.look[1] += s * 2; c.roll += s * 22; } }
  c.flash = Math.max(0, ...SHOTS.slice(1).map((s) => (f >= s.a && f < s.a + 2 ? 0.07 * (1 - (f - s.a) / 2) : 0)), f >= 643 && f < 647 ? 0.18 * (1 - (f - 643) / 4) : 0);
  const F = [FOCUS[S.id][0] + ox, ...FOCUS[S.id].slice(1)]; c.F = F; c.shadowAt = [F[0], 0, F[2]]; return c; };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f); return { focus: dist(C.pos, C.F), cinf: S.set === 'court' || S.set === 'city' ? 0 : 7, near: 0.1 }; };

// ---------- cast ----------
const CAST = {
  boss: { outfit: 'suit', top: '#6a2fb8', shirt: '#fff', tie: '#ffcf2e', hat: 'fedora', hatCol: '#f2f0f6', band: '#6a2fb8', moustache: '#2b211c', hair: '#2b211c' },
  fedA: { outfit: 'suit', top: '#23356e', tie: '#c81f3a', trim: '#ffcf2e', hairStyle: 'bald', hair: '#c9c4bc', beard: '#e9e6df', glasses: 'round' },
  fedB: { outfit: 'suit', top: '#7a2440', tie: '#ffcf2e', hat: 'bowler', hatCol: '#3a2a30', moustache: '#8a4a22' },
  fedC: { outfit: 'dress', top: '#1f7a6a', hairStyle: 'bun', hair: '#8f8a96', glasses: 'round' },
  star: { outfit: 'polo', top: '#e2453c', hat: 'band', under: 'curly', hair: '#8a4a22', band: '#e2453c' },
  star2: { outfit: 'polo', top: '#3f7bf0', hat: 'band', under: 'pigtails', hairStyle: 'pigtails', hair: '#e0a83c', band: '#3f7bf0' },
  star3: { outfit: 'polo', top: '#2fa85a', hat: 'band', under: 'spiky', hair: '#241a1c', band: '#2fa85a' },
  oldM: { outfit: 'suit', top: '#c9a46a', shirt: '#fff', tie: '#7a3a2a', hat: 'straw', moustache: '#6a4024' },
  oldW: { outfit: 'dress', top: '#f0e6d8', hairStyle: 'bun', hair: '#6a4024' },
  midM: { outfit: 'school', top: '#ffffff', pants: '#e8e2d2', hat: 'flatcap', hatCol: '#f2ecdc', tie: '#2f6fa8' },
  midW: { outfit: 'dress', top: '#9fd0f0', hairStyle: 'curly', hair: '#d9893c' },
  gramp: { outfit: 'hoodie', top: '#4f7a4a', hat: 'flatcap', hatCol: '#7a5a3a', moustache: '#e4e0d8', glasses: 'round' },
  mum: { outfit: 'dress', top: '#e8603c', hairStyle: 'bun', hair: '#5a3020' },
  girl: { kid: true, outfit: 'tee', top: '#ff8fc0', pants: '#5a4fd0', hairStyle: 'pigtails', hair: '#c86a2a' },
  boy: { kid: true, outfit: 'tee', top: '#4fb4ff', pants: '#e2453c', hat: 'cap', hatCol: '#ffcf2e' },
  sciA: { outfit: 'lab', shirt: '#ffb0d0', hairStyle: 'spiky', hair: '#f4f2ec', glasses: 'round', moustache: '#e4e0d8' },
  sciB: { outfit: 'lab', shirt: '#9fe0c0', tie: '#8a4fe0', hairStyle: 'bun', hair: '#c23b5a', glasses: 'goggles' },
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


const swing = (u) => { const t = clamp(u); return { a: 'holdUp', b: 'up', t: r1(Math.sin(t * Math.PI)) }; };
export const actorsAt = (f, T) => {
  const S = shotAt(f), out = [], ox = SX[S.set];
  const A = (who, opts, pos, extra = {}) => { const o = { blink: blinkAt(f, who.length * 7 + who.charCodeAt(3)), ...opts }, cy = extra.cy ?? 975;
    out.push({ key: who + JSON.stringify(o) + cy + (extra.pk || ''), draw: (p) => { const g = p.g; g.save(); g.translate(300, cy); g.scale(extra.cs || CS, extra.cs || CS); globalThis.RA = o.ra ?? 0.3; globalThis.RC = CAST[who].top; T.rick(g, CAST[who], o); g.restore(); }, x: pos[0] + ox, y: pos[1], z: pos[2], ground: extra.g0 ?? 0, ...extra }); };
  const bob = (k = 0, w = 0.4) => Math.abs(Math.sin(f * w + k)), osc = (w, k = 0) => r1(0.5 + 0.5 * Math.sin(f * w + k));
  switch (S.id) {
    case 'open': A('boss', { expr: f < 22 ? 'laugh' : 'proud', L: { a: 'wave', b: 'up', t: osc(0.45) }, R: { a: 'holdUp', b: 'up', t: osc(0.5) }, propR: 'brush', headTilt: tilt(f, 7, 0.35) }, [-0.72, 0.04 * bob(), 0.7]); break;
    case 'vint': { const e = f < 60 ? 0 : f < 79 ? 1 : 2, P = [['oldM', 'oldW'], ['midM', 'midW'], ['star3', 'star2']][e], u = ((f - 41) / RAL) % 1, k = Math.floor((f - 41) / RAL);
      const pop = Math.min(1.15, back(ramp(f, [35, 60, 79][e], [41, 66, 85][e]))); 
      const h0 = k % 2 ? ramp(u, 0.65, 1) : 1 - ramp(u, 0, 0.35), h1 = k % 2 ? 1 - ramp(u, 0, 0.35) : ramp(u, 0.65, 1);
      A(P[0], { expr: h0 > 0.4 ? 'hungry' : 'smile', L: 'hip', R: { a: 'holdUp', b: 'thumb', t: r1(h0) }, propR: 'racket', ra: r1(-0.5 + 1.5 * h0), look: 0.9, headTilt: tilt(f, 4, 0.3) }, [0, 0.06 * bob(), 0.95], { s: pop });
      A(P[1], { expr: h1 > 0.4 ? 'hungry' : 'smile', R: 'hip', L: { a: 'holdUp', b: 'thumb', t: r1(h1) }, propL: 'racket', ra: r1(0.5 - 1.5 * h1), look: -0.9, headTilt: tilt(f, 4, 0.3, 2) }, [0, 0.06 * bob(1), -0.95], { s: pop }); break; }
    case 'dunk': A('boss', { expr: f < 140 ? 'sly' : 'proud', L: f < 140 ? 'hip' : { a: 'wave', b: 'up', t: osc(0.4) }, R: f < 140 ? { a: 'point', b: 'wave', t: osc(0.25) } : 'thumb', look: f < 140 ? 0.8 : 0, headTilt: tilt(f, 6, 0.25) }, [lerp(-1.05, 1.0, smooth(ramp(f, 122, 146))), 0.05 * bob(0, 0.35), 1.3]); break;
    case 'demand': { const s = f < 197 ? smooth(ramp(f, 184, 194)) : 0; A('boss', { expr: f < 197 ? 'stern' : 'angry', L: f < 197 ? { a: 'hip', b: 'up', t: r1(s) } : 'hip', R: f < 197 ? { a: 'point', b: 'up', t: r1(s) } : { a: 'point', b: 'wave', t: osc(0.6) }, talk: talk(f, 197, 211), headTilt: tilt(f, 7, 0.5) }, [0, 0.22 + (f < 197 ? 0.1 * s : 0), -0.45], { g0: 0 }); break; }
    case 'feder': { A('fedB', { expr: f < 230 ? 'shock' : 'angry', L: 'up', R: { a: 'wave', b: 'up', t: osc(0.5) }, headTilt: tilt(f, 6, 0.4) }, [-0.84, 0.12, -0.1], { g0: 0 }); A('fedA', { expr: f < 224 ? 'shock' : 'stern', ...(f < 224 ? { L: 'up', R: 'up' } : { L: 'hip', R: { a: 'holdUp', b: 'point', t: osc(0.5) } }), talk: talk(f, 226, 253), headTilt: tilt(f, 6, 0.35, 1) }, [0, 0.2, -0.2], { g0: 0 }); A('fedC', { expr: 'panic', L: { a: 'wave', b: 'up', t: osc(0.6) }, R: 'up', headTilt: tilt(f, 6, 0.45, 2) }, [0.84, 0.12, -0.1], { g0: 0 }); break; }
    case 'stars': { const t = smooth(ramp(f, 254, 284)), z = lerp(0.9, 4.4, t), w = t < 0.97, no = f > 286 && f < 312, hit = f >= 306 && f < 324;
      A('star3', { expr: 'stern', ...(w ? run(f, 0, 1) : {}), ...(w ? {} : { L: 'hip', R: { a: 'holdUp', b: 'wave', t: osc(0.5) } }), propR: 'racket', ra: 0.2, headTilt: no ? tilt(f, 10, 0.5) : tilt(f, 3, 0.2) }, [-0.92, 0.05 * bob(1), z - 0.5]);
      A('star2', { expr: 'angry', ...(w ? run(f, 0, 2) : {}), ...(w ? {} : { R: 'hip', L: { a: 'holdUp', b: 'wave', t: osc(0.5, 1) } }), propL: 'racket', ra: -0.2, headTilt: no ? tilt(f, 10, 0.5, 1) : tilt(f, 3, 0.2) }, [0.92, 0.05 * bob(2), z - 0.5]);
      A('star', { expr: f < 300 ? 'stern' : f < 316 ? 'chomp' : 'proud', ...(w ? run(f, 0) : {}), ...(w ? {} : { L: 'hip', R: hit ? swing((f - 306) / 16) : 'holdUp' }), propR: 'racket', ra: hit ? r1(-1.2 + 2.2 * ramp(f, 308, 318)) : 0.15, headTilt: no ? tilt(f, 11, 0.55) : tilt(f, 3, 0.2) }, [0, 0.05 * bob(), z]); break; }
    case 'sacred': A('fedC', { expr: 'bliss', L: 'hold', R: 'hold', headTilt: tilt(f, 5, 0.12) }, [-1.0, 0, -0.5]); A('fedB', { expr: 'bliss', L: 'hold', R: 'hold', headTilt: tilt(f, 5, 0.12, 2) }, [1.0, 0, -0.5]); break;
    case 'bow': { const q = r1(0.5 + 0.5 * Math.sin((f - 403) * 0.24 - 1.4)); [['fedA', -1.1, 0.9, 1], ['fedC', 1.1, 0.9, -1]].forEach(([w, x, z, s]) => A(w, { expr: 'bliss', L: q > 0.6 ? 'hold' : 'up', R: q > 0.6 ? 'hold' : 'up', headTilt: r1(s * 9 * q) }, [x, 0, z], { roll: -s * 0.24 * q })); break; }
    case 'yellow': A('fedA', { expr: f < 466 ? 'proud' : f < 482 ? 'shock' : 'angry', L: f < 466 ? 'up' : 'hip', R: f < 482 ? 'up' : { a: 'point', b: 'wave', t: osc(0.5) }, look: 0.8, headTilt: tilt(f, 6, 0.4) }, [-0.78, 0, 0.2]); A('star', { expr: f < 466 ? 'smile' : f < 482 ? 'shock' : 'bored', L: f < 482 ? 'wave' : 'chin', R: 'hip', look: -0.8, headTilt: tilt(f, 6, 0.35, 1) }, [0.8, 0, 0.2]); break;
    case 'play': { A('girl', { expr: 'laugh', L: { a: 'up', b: 'wave', t: osc(0.5) }, R: { a: 'holdUp', b: 'up', t: osc(0.4) }, propR: 'racket', ra: r1(0.6 * Math.sin(f * 0.4)), headTilt: tilt(f, 8, 0.4) }, [-0.92, 0.28 * bob(0, 0.3), 1.0]); A('boy', { expr: 'hungry', L: { a: 'holdUp', b: 'up', t: osc(0.4, 2) }, propL: 'racket', ra: r1(0.6 * Math.sin(f * 0.4 + 2)), R: { a: 'up', b: 'wave', t: osc(0.5) }, headTilt: tilt(f, 8, 0.4, 2) }, [0.92, 0.28 * bob(1.5, 0.3), 1.0]);
      A('fedB', { expr: f < 536 ? 'shock' : 'pain', L: f < 536 ? 'up' : 'mouth', R: f < 536 ? 'up' : 'wave', headTilt: tilt(f, 7, 0.35) }, [0, 0, -0.6]); break; }
    case 'laugh': A('star3', { expr: 'laugh', ...mo('Laughing', (f - 560) * 1.3), headTilt: tilt(f, 9, 0.5) }, [-0.98, 0.08 * bob(0, 0.5), 0.5]); A('fedC', { expr: 'laugh', L: 'mouth', R: { a: 'point', b: 'wave', t: osc(0.5) }, headTilt: tilt(f, 9, 0.5, 1) }, [0.98, 0.08 * bob(1, 0.5), 0.5]); A('star', { expr: 'laugh', L: 'point', R: 'hold', headTilt: tilt(f, 8, 0.55) }, [-0.5, 0.08 * bob(2, 0.5) + 0.25, -0.7], { g0: 0 }); A('fedB', { expr: 'laugh', L: 'hold', R: { a: 'point', b: 'up', t: osc(0.5) }, headTilt: tilt(f, 9, 0.5, 2) }, [0.52, 0.08 * bob(3, 0.5) + 0.25, -0.7], { g0: 0 }); break;
    case 'colour': { const w = f >= 646; A('gramp', { expr: w ? 'hungry' : f < 625 ? 'bored' : 'think', L: w ? 'up' : 'hip', R: w ? { a: 'wave', b: 'up', t: osc(0.5) } : 'hang', look: 0.9, headTilt: tilt(f, 5, 0.3) }, [-1.0, w ? 0.12 * bob() : 0, 0.35]); A('girl', { expr: w ? 'laugh' : 'bored', ...(w ? flap(f) : { L: 'hang', R: 'hang' }), look: -0.9, headTilt: tilt(f, 6, 0.35) }, [1.02, w ? 0.25 * bob(1) : 0, 0.35]); break; }
    case 'puzzled': { const w = f > 698; [['gramp', -0.86], ['mum', 0], ['girl', 0.84]].forEach(([n, x], i) => { const kid = n === 'girl'; A(n, { pose: 'sit', expr: !w ? 'smile' : ['think', 'shock', 'nervous'][i], L: w ? (i === 0 ? 'chin' : 'wave') : 'hold', R: w ? (i === 1 ? 'wave' : i === 2 ? 'chin' : 'hip') : 'hold', look: w ? tilt(f, 1, 0.3, i * 2) : 0, headTilt: tilt(f, w ? 9 : 4, 0.22, i) }, [-x, kid ? 0.14 : 0, 3.75], { cy: SEAT }); }); break; }
    case 'lines': A('star2', { expr: f < 750 ? 'smile' : 'shock', L: f < 750 ? 'holdUp' : 'wave', propL: 'racket', ra: -0.3, R: f < 750 ? 'hang' : 'up', look: f < 750 ? 0 : tilt(f, 1, 0.35), headTilt: tilt(f, f < 750 ? 4 : 10, 0.3) }, [3.1, 0, 7.5]); break;
    case 'crowd': A('star3', { expr: 'dizzy', L: 'chin', R: 'holdUp', propR: 'racket', look: 0, headTilt: tilt(f, 12, 0.28) }, [0.1 + 0.25 * Math.sin(f * 0.14), 0, -8.2]); break;
    case 'noball': { const t = smooth(ramp(f, 842, 866)); A('gramp', { expr: 'think', R: 'thumb', propR: 'lens', L: 'hip', look: 1, headTilt: r1(9 + 5 * Math.sin(f * 0.25)) }, [lerp(-1.3, -0.82, t), 0, 0.45], { roll: -0.10 }); A('mum', { expr: f < 885 ? 'shock' : 'nervous', L: f < 885 ? 'point' : 'up', R: f < 885 ? 'hang' : 'up', look: -1, headTilt: tilt(f, 8, 0.35) }, [0.98, 0.04 * bob(), 0.2]); break; }
    case 'eye': A('sciA', { expr: f < 975 ? 'think' : 'hungry', L: 'hold', R: f < 975 ? 'chin' : 'up', look: 0.7, headTilt: tilt(f, 5, 0.25) }, [-1.02, 0, 0.5]); A('sciB', { expr: f < 975 ? 'smile' : 'hungry', L: { a: 'point', b: 'wave', t: osc(0.3) }, R: 'staff', propR: 'clipboard', look: -0.7, headTilt: tilt(f, 5, 0.25, 2) }, [1.02, 0, 0.5]); break;
    case 'pick': { const w = f >= 1046; A('sciA', { expr: w ? 'laugh' : 'think', ...(w ? flap(f) : { L: 'chin', R: 'hip' }), look: w ? 0 : 0.6, headTilt: tilt(f, w ? 8 : 5, 0.35) }, [-0.88, w ? 0.2 * bob(0, 0.35) : 0, 0.1]); A('sciB', { expr: w ? 'beam' : 'think', ...(w ? flap(f, 1) : { L: { a: 'point', b: 'holdUp', t: osc(0.3) }, R: 'staff', propR: 'clipboard' }), look: w ? 0 : -0.6, headTilt: tilt(f, w ? 8 : 5, 0.35, 1) }, [0.88, w ? 0.2 * bob(1.5, 0.35) : 0, 0.1]); break; }
    case 'city': [['gramp', -1.5], ['girl', -0.72], ['mum', 0.05], ['boy', 0.8], ['oldM', 1.55]].forEach(([n, x], i) => A(n, { expr: i % 2 ? 'laugh' : 'hungry', ...flap(f, i), propR: i % 2 ? 'ballY' : null, propL: i % 2 ? null : 'ballY', headTilt: tilt(f, 7, 0.35, i) }, [x * 1.15, 0.16 + 0.25 * bob(i, 0.32), 2.6], { g0: 0.16 })); break;
    case 'podium': { const w = f >= 1236; [['fedA', -0.55, 1.6], ['sciB', 0.55, 1.6], ['boss', -1.36, 2.4], ['star', 1.36, 2.4]].forEach(([n, x, z], i) => A(n, { expr: w ? ['proud', 'laugh', 'laugh', 'laugh', 'laugh', 'proud'][i] : 'hungry', ...(w ? flap(f, i) : { L: x < 0 ? 'hip' : 'point', R: x < 0 ? 'point' : 'hip', look: x < 0 ? 0.8 : -0.8 }), propR: w && n === 'star' ? 'racket' : null, headTilt: tilt(f, 7, 0.35, i) }, [x, (w ? 0.24 * bob(i, 0.33) : 0) + (z < 2 ? 0.8 : 0.22), z], { g0: 0 })); break; }
  }
  return out; };
const q2 = (x) => Math.round(x * 100) / 100;
export const fxAt = (f, T) => { const S = shotAt(f), out = [], ox = SX[S.set];
  const FX = (key, draw, pos, s) => out.push({ key, draw, x: pos[0] + ox, y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5 });
  const puff = (a, x, y, z, s = 1, n = 16) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); FX('puff' + t, (p) => { p.g.translate(150, 560); p.g.scale(1.4, 1.4); T.fxPuff(p, t); }, [x, y, z], s); };
  const burst = (a, x, y, z, s, n = 10) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); FX('b' + t, (p) => { p.g.translate(50, 450); T.fxBurst(p, t, '#ffe45c', 12, 60, 240); }, [x, y, z], s); };
  if (S.id === 'vint') for (const a of [59, 78]) { puff(a, 0.3, 0, 0.95, 0.9); puff(a, 0.3, 0, -0.95, 0.9); }
  if (S.id === 'demand') { puff(197, -0.7, 0.4, 0.7, 0.7); puff(197, 0.7, 0.4, 0.7, 0.7); }
  if (S.id === 'stars') { burst(314, 0.42, 0.85, 5.0, 0.9); for (let i = 0; i < 4; i++) puff(256 + i * 7, i % 2 ? 0.6 : -0.6, 0, 2.6 + i * 0.4, 0.7); }
  if (S.id === 'yellow') { puff(466, -0.35, 0.75, 1.0, 0.6); puff(466, 0.35, 0.75, 1.0, 0.6); }
  if (S.id === 'pick') burst(1046, 0, 0.35, 1.0, 1.3, 12);
  if (S.id === 'podium') { puff(1236, -0.5, 0.5, 3.9, 0.8); puff(1236, 0.5, 0.5, 3.9, 0.8); burst(1236, 0, 0.6, 3.0, 1.5, 12); }
  return out; };
