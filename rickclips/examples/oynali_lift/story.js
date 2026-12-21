// Shot plan for "Oynali lift" (the mirror that made a slow elevator feel fast), timed to voice_raw.wav (38.76 s, 30 fps).
// Word start frames (whisper): Osmono'par 0, bino 13, lift 39, juda sekin 52, shikoyat 100, u 134, motorni 145, almashtirish 160,
// o'rniga 180, lift ichiga 188, katta 217, oyna 233, o'rnatib 247 | Bino 272, boshqaruvchilari 294, masxara 319, bizga 337, yangi 347,
// tezkor 359, lift 371, kerak 382, sartaroshxona 397, emas 419, deyishdi 428 | Liftning 451, tezligi 473, bir soniyaga 486, oshmadi 510,
// dvigatel 533, o'sha-o'sha 552, eski 569, holicha qoldi 580 | Lekin 602, bir hafta 623, o'tib 641, sekin lift 653, shikoyatlar 708,
// birdan 725, to'xtadi 745 | Odamlar 754, liftga 782, kirishi bilan 792, sochini 805, to'g'rilashga 817, kiyimini 836, tekshirishga 856,
// va oynaga 874, qarashga 899, chalg'ib qolardi 913 | Vaqt 940, qanday o'tganini 962, sezmay qolgan 987, yo'lovchilarga esa 1013,
// eski lift 1040, kutilmaganda 1064, ancha tezroq 1091, yurganday 1126, tuyila boshladi 1139.
export const FPS = 30, TOTAL = 1163;
export const TOWER = { x: 0, z: -40 }, LOB = { x: 400, z: 0 }, CAB = { x: -400, z: 0 }, SHF = { x: -200, z: 0 }, MR = { x: 200, z: 0 };
export const E1X = -2.4, E2X = 2.4, EZ = -7, PHONE = [6.95, 1.17, 2.15];
export const PIGEONS = [[-2.5, -15.5, 0.4], [-1.6, -16.2, 2.2], [1.1, -15.2, -0.8], [2.4, -16.4, 1.9], [0.2, -17.0, 3.0]];
export const SHOTS = [
  { id: 'tower', a: 0, b: 38, light: 'day' },
  { id: 'wait', a: 39, b: 99, light: 'lobby' },
  { id: 'complain', a: 100, b: 133, light: 'lobby' },
  { id: 'motor', a: 134, b: 205, light: 'roof' },
  { id: 'install', a: 206, b: 271, light: 'lobby' },
  { id: 'mock', a: 272, b: 336, light: 'lobby' },
  { id: 'demand', a: 337, b: 396, light: 'lobby' },
  { id: 'barber', a: 397, b: 450, light: 'cabin' },
  { id: 'shaft', a: 451, b: 532, light: 'shaft' },
  { id: 'oldmotor', a: 533, b: 601, light: 'roof' },
  { id: 'week', a: 602, b: 652, light: 'day' },
  { id: 'quiet', a: 653, b: 753, light: 'lobby' },
  { id: 'enter', a: 754, b: 804, light: 'lobby' },
  { id: 'hair', a: 805, b: 835, light: 'cabin' },
  { id: 'clothes', a: 836, b: 873, light: 'cabin' },
  { id: 'look', a: 874, b: 939, light: 'cabin' },
  { id: 'dream', a: 940, b: 985, light: 'cabin' },
  { id: 'ding', a: 986, b: 1039, light: 'cabin' },
  { id: 'fast', a: 1040, b: 1100, light: 'shaft' },
  { id: 'final', a: 1101, b: 1162, light: 'lobby' },
];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];

const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const easeIn = (t) => Math.pow(clamp(t), 2.2);
const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
const ramp = (f, a, b) => clamp((f - a) / (b - a));
const off = (o) => (p) => [o.x + p[0], p[1], o.z + p[2]];
const Lb = off(LOB), Cb = off(CAB), Sh = off(SHF), Mr = off(MR);

// ---------- lights ----------
export const LIGHTS = {
  day: { az: 100, el: 64, sky: '#c4d6f2', ground: '#8a8262', hemi: 1.25, sun: '#fff1dc', sunI: 2.5, fog: '#d3e2f2', fogNear: 160, fogFar: 1600,
    skyTop: '#3f80d4', skyHor: '#c3daf2', sat: 1.1, vig: 0.2, shadowExt: 40 },
  roof: { az: 95, el: 46, sky: '#c4d6f2', ground: '#8a8262', hemi: 1.3, sun: '#fff1dc', sunI: 2.4, fog: '#d3e2f2', fogNear: 120, fogFar: 900,
    skyTop: '#3a7ad0', skyHor: '#cfe2f6', sat: 1.1, vig: 0.2, shadowExt: 12 },
  lobby: { az: 84, el: 58, sky: '#fff1da', ground: '#9a8270', hemi: 1.55, sun: '#fff0d8', sunI: 1.7, fog: '#e8dccb', fogNear: 60, fogFar: 300,
    skyTop: '#3f80d4', skyHor: '#c3daf2', sat: 1.1, vig: 0.24, shadowExt: 14, pl: 1.6, gain: '#fff6ea', ao: 0.45 },
  cabin: { az: 90, el: 46, sky: '#fff3e0', ground: '#8f7c6c', hemi: 1.6, sun: '#fff2dc', sunI: 1.25, fog: '#e8dccb', fogNear: 60, fogFar: 300,
    skyTop: '#3f80d4', skyHor: '#c3daf2', sat: 1.08, vig: 0.26, shadowExt: 6, pl: 1.3, gain: '#fff6ea', ao: 0.4, rim: 0.12 },
  shaft: { az: 92, el: 30, sky: '#c9c4d8', ground: '#6a5a50', hemi: 1.3, sun: '#ffe3b8', sunI: 1.9, fog: '#4a4450', fogNear: 30, fogFar: 160,
    skyTop: '#2a2e40', skyHor: '#4a4450', sat: 1.08, vig: 0.3, shadowExt: 14, pl: 2.2, gain: '#fff2e2' },
  night: { az: 60, el: 38, sky: '#4a5f95', ground: '#2a2a3a', hemi: 0.95, sun: '#a9bdff', sunI: 1.0, fog: '#1f2b4a', fogNear: 100, fogFar: 1200,
    skyTop: '#0d1630', skyHor: '#2c3e6c', sunDisc: '#f4f1d8', sunSize: 0.0016, sat: 1.0, vig: 0.34, shadowExt: 40, pl: 2.4, gain: '#dfe6ff' },
  golden: { az: 160, el: 14, sky: '#b9acd4', ground: '#7a5c48', hemi: 1.15, sun: '#ffbf7a', sunI: 2.6, fog: '#f0c49a', fogNear: 140, fogFar: 1400,
    skyTop: '#6f78b8', skyHor: '#ffc88a', sunDisc: '#fff0c8', sunSize: 0.003, sat: 1.12, gain: '#fff2e2', vig: 0.26, shadowExt: 40, pl: 0.6 },
  dawn: { az: 20, el: 12, sky: '#b6a6d0', ground: '#6a5048', hemi: 1.15, sun: '#ffc08a', sunI: 2.4, fog: '#f2cfae', fogNear: 140, fogFar: 1400,
    skyTop: '#7d8cc4', skyHor: '#ffcf9c', sunDisc: '#fff0c8', sunSize: 0.003, sat: 1.1, gain: '#fff3e6', vig: 0.24, shadowExt: 40, pl: 0.8 },
};
const COLS = ['sky', 'ground', 'sun', 'fog', 'skyTop', 'skyHor', 'gain', 'sunDisc'], NUMS = ['az', 'el', 'hemi', 'sunI', 'fogNear', 'fogFar', 'sat', 'vig', 'pl', 'sunSize'];
const hx = (c) => [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16));
const mixL = (A, B, t) => { const L = { ...A }; for (const k of NUMS) L[k] = lerp(A[k] ?? 0, B[k] ?? 0, t);
  for (const k of COLS) { const d = k === 'gain' ? '#ffffff' : '#000000', a = hx(A[k] || d), b = hx(B[k] || d); L[k] = '#' + a.map((v, i) => Math.round(lerp(v, b[i], t)).toString(16).padStart(2, '0')).join(''); } return L; };
export const lightFor = (S, f) => {
  if (S.id === 'week') { // a whole week as a time-lapse: day → dusk → night → dawn → day ...
    const seq = ['day', 'golden', 'night', 'dawn', 'day', 'golden', 'night', 'dawn', 'day'], t = ramp(f, 604, 650) * (seq.length - 1), i = Math.min(seq.length - 2, Math.floor(t));
    const L = mixL(LIGHTS[seq[i]], LIGHTS[seq[i + 1]], smooth(t - i)); L.az = 100 + t * 90; L.shadowExt = 70; return L; }
  const L = { ...LIGHTS[S.light] };
  if (S.id === 'tower') L.shadowExt = 70;
  return L;
};

// ---------- world state ----------
const CARRY_A = [-0.4, -3.2], CARRY_B = [-2.4, -7.9];
export const worldAt = (f) => {
  const S = shotAt(f), W = { doors: { e1: 0, e2: 0 }, arrow: {}, lobbyMirror: f >= 256, cabDoors: 0, cabFront: true, shaftY: 8, gear: f * 0.012 };
  if (S.id === 'tower') W.hookCar = lerp(-24, 22, ramp(f, 0, 24));
  if (S.id === 'wait') { W.arrow.e1 = Math.floor(f / 20) % 2; W.arrow.e2 = Math.floor((f + 9) / 26) % 2; }
  if (S.id === 'mock' || S.id === 'demand') W.doors.e1 = 1;
  if (S.id === 'install') { W.doors.e1 = 1; if (f < 256) { const t = smooth(ramp(f, 210, 248)), p = lerp3([CARRY_A[0], 0, CARRY_A[1]], [CARRY_B[0], 0, CARRY_B[1]], t);
      W.carry = { pos: [p[0], 0.14 + 0.03 * Math.abs(Math.sin(f * 0.35)), p[2]], yaw: lerp(0.9, 0, t), roll: 0.03 * Math.sin(f * 0.2) }; } }
  if (S.id === 'enter') { W.doors.e1 = smooth(ramp(f, 754, 770)); W.arrow.e1 = 1; }
  if (S.id === 'final') { W.doors.e1 = 1; W.arrow.e1 = 1; }
  if (S.id === 'oldmotor') W.rattle = true;
  if (S.id === 'shaft') { W.shaftY = lerp(10, 11.2, ramp(f, 451, 532)); W.shaftShake = true; }
  if (S.id === 'fast') W.shaftY = lerp(12, 82, easeIn(ramp(f, 1046, 1100)) * 0.85 + 0.15 * ramp(f, 1046, 1100));
  if (S.id === 'week') { W.trafficK = 14; W.cloudT = (f - 602) * 30; }
  if (S.id === 'quiet') W.ring = f < 725 && Math.floor((f - 653) / 22) % 3 !== 2;
  if (['barber', 'hair', 'clothes', 'look', 'dream'].includes(S.id)) W.cabFront = S.id === 'hair';
  if (S.id === 'ding') W.cabDoors = smooth(ramp(f, 992, 1008));
  return W;
};

// ---------- cameras ----------
const C = (f, pos, look, fov, roll = 0) => ({ f, pos, look, fov, roll });
const CAMS = {
  wait: [C(39, Lb([2.6, 1.45, -1.2]), Lb([-1.4, 1.35, -5.4]), 46), C(99, Lb([2.0, 1.5, -2.0]), Lb([-1.5, 1.4, -5.4]), 40)],
  complain: [C(100, Lb([1.8, 1.55, 0.4]), Lb([-2.2, 1.25, -4.4]), 46, -2), C(133, Lb([1.3, 1.55, -0.3]), Lb([-2.3, 1.3, -4.4]), 42, 1)],
  motor: [C(134, Mr([1.6, 1.7, 6.0]), Mr([-0.5, 1.1, -1.0]), 50), C(180, Mr([0.2, 1.6, 6.2]), Mr([-0.4, 1.15, -1.0]), 48), C(205, Mr([-1.6, 1.6, 5.8]), Mr([-0.5, 1.2, -1.0]), 46)],
  install: [C(206, Lb([1.6, 1.5, -1.6]), Lb([-1.4, 1.2, -5.2]), 50), C(250, Lb([0.8, 1.5, -3.2]), Lb([-2.4, 1.3, -7.6]), 48), C(271, Lb([0.4, 1.5, -3.6]), Lb([-2.4, 1.35, -7.6]), 44)],
  mock: [C(272, Lb([2.2, 1.5, -1.2]), Lb([-1.2, 1.4, -5.2]), 48), C(336, Lb([1.7, 1.5, -1.9]), Lb([-1.4, 1.4, -5.3]), 42)],
  demand: [C(337, Lb([0.2, 1.7, -1.6]), Lb([-1.6, 1.75, -4.3]), 40), C(396, Lb([-0.4, 1.75, -2.4]), Lb([-1.6, 1.8, -4.3]), 30)],
  barber: [C(397, Cb([0.75, 1.55, 3.6]), Cb([-0.2, 1.25, -1.6]), 54), C(450, Cb([0.55, 1.5, 3.1]), Cb([-0.3, 1.3, -1.6]), 48)],
  oldmotor: [C(533, Mr([2.2, 1.4, 2.6]), Mr([-0.6, 1.0, -1.6]), 46), C(601, Mr([2.8, 1.6, 3.6]), Mr([-0.5, 1.05, -1.6]), 50)],
  week: [C(602, [0, 1.8, 22], [0, 42, -40], 56), C(652, [0, 2.4, 17], [0, 52, -40], 60)],
  quiet: [C(653, Lb([3.4, 1.75, 3.6]), Lb([7.3, 1.6, 1.3]), 44), C(724, Lb([4.4, 1.75, 3.0]), Lb([7.3, 1.65, 1.35]), 38), C(753, Lb([5.0, 1.75, 2.6]), Lb([7.3, 1.75, 1.4]), 30)],
  enter: [C(754, Lb([2.2, 1.5, -0.6]), Lb([-1.6, 1.3, -5.6]), 48), C(804, Lb([0.9, 1.5, -3.0]), Lb([-2.4, 1.35, -7.4]), 44)],
  hair: [C(805, Cb([0, 1.55, -1.1]), Cb([0.05, 1.5, 1.2]), 56), C(835, Cb([0, 1.55, -1.08]), Cb([0.05, 1.52, 1.2]), 50)],
  clothes: [C(836, Cb([0.9, 1.6, 3.6]), Cb([-0.4, 1.25, -1.6]), 50), C(873, Cb([0.7, 1.55, 3.1]), Cb([-0.4, 1.3, -1.6]), 44)],
  look: [C(874, Cb([-0.9, 1.65, 3.7]), Cb([0.1, 1.2, -1.8]), 54), C(939, Cb([0.8, 1.6, 3.5]), Cb([-0.1, 1.2, -1.8]), 54)],
  dream: [C(940, Cb([0.1, 1.6, 3.6]), Cb([0, 1.25, -1.8]), 52), C(985, Cb([-0.1, 1.55, 3.0]), Cb([0, 1.3, -1.8]), 48)],
  ding: [C(986, Cb([0, 1.6, 6.2]), Cb([0, 1.35, -0.6]), 48), C(1039, Cb([0, 1.5, 4.9]), Cb([0, 1.4, -0.4]), 50)],
  final: [C(1101, Lb([1.0, 1.5, -0.6]), Lb([-1.6, 1.3, -5.4]), 52), C(1162, Lb([-1.3, 1.6, -2.3]), Lb([-3.1, 1.5, -5.8]), 42)],
};
const keyed = (K, f) => {
  if (f <= K[0].f) return { ...K[0] };
  if (f >= K[K.length - 1].f) return { ...K[K.length - 1] };
  for (let i = 0; i < K.length - 1; i++) if (f >= K[i].f && f <= K[i + 1].f) {
    const t = smooth((f - K[i].f) / (K[i + 1].f - K[i].f)), a = K[i], b = K[i + 1];
    return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll || 0, b.roll || 0, t) };
  }
};
const KICKS = [{ f: 359, a: 0.03 }, { f: 725, a: 0.02 }, { f: 1010, a: 0.03 }, { f: 1046, a: 0.04 }];
export const camAt = (f) => {
  const S = shotAt(f), W = worldAt(f); let c;
  if (S.id === 'tower') { // a taxi whooshes past a low lens, then the camera tilts up the tower
    const t = smooth(ramp(f, 8, 38));
    c = { pos: lerp3([1.2, 0.55, 0.4], [0.6, 1.4, 9.5], t), look: lerp3([-14, 1.0, -3.4], [0, 120, -40], t), fov: lerp(44, 62, t), roll: lerp(-6, 0, t) };
  } else if (S.id === 'shaft' || S.id === 'fast') {
    const y = W.shaftY, k = S.id === 'fast' ? ramp(f, 1040, 1100) : ramp(f, 451, 532);
    c = S.id === 'shaft' ? { pos: Sh([lerp(3.0, 2.4, k), y + 1.8 + 0.4 * k, lerp(6.2, 5.2, k)]), look: Sh([0, y + 1.3, 0]), fov: 46, roll: 0 }
      : { pos: Sh([lerp(1.6, 2.4, k), Math.max(11, y - 1.2 - 1.6 * k), 4.4]), look: Sh([0, y + 1.5, 0]), fov: lerp(48, 58, k), roll: lerp(0, 5, k) };
  } else c = keyed(CAMS[S.id], f);
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 7) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 7); c.look = [c.look[0], c.look[1] + s * 3, c.look[2] + s * 2]; c.roll = (c.roll || 0) + s * 20; } }
  const fl = (a, n, k) => (f >= a && f < a + n ? k * (1 - (f - a) / n) : 0);
  c.flash = Math.max(fl(39, 3, 0.25), fl(256, 4, 0.45), fl(602, 3, 0.25), fl(805, 3, 0.2), fl(1040, 4, 0.3), fl(1101, 4, 0.3), S.id === 'week' ? 0.04 * Math.abs(Math.sin(f * 0.9)) : 0);
  if (S.id === 'tower' || S.id === 'week') c.shadowAt = [0, 0, -14];
  if (S.id === 'motor' || S.id === 'oldmotor') c.shadowAt = Mr([0, 0, -1]);
  return c;
};

// ---------- lens ----------
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => {
  const S = shotAt(f), Cm = camAt(f);
  switch (S.id) {
    case 'tower': return { focus: 30, cinf: 0 };
    case 'week': return { focus: 60, cinf: 0 };
    case 'shaft': case 'fast': return { focus: dist(Cm.pos, Sh([0, worldAt(f).shaftY + 1.4, 0])), cinf: 6 };
    case 'hair': return { focus: 1.2, cinf: 6 };
    case 'quiet': return { focus: dist(Cm.pos, Lb([7.3, 1.4, 1.4])), cinf: 8 };
    case 'demand': return { focus: dist(Cm.pos, Lb([-1.6, 1.7, -4.2])), cinf: 8 };
    case 'motor': case 'oldmotor': return { focus: dist(Cm.pos, Mr([-0.6, 1.1, -1.4])), cinf: 7 };
  }
  return { focus: dist(Cm.pos, Cm.look) * 0.9, cinf: 6 };
};

// ---------- the cast (our own designs in the locked Ricks-style look) ----------
const CAST = {
  eng: { outfit: 'suit', top: '#7a6146', shirt: '#f6f3ee', tie: '#2e5a8a', glasses: 'round', hair: '#3a2a22', pants: '#4a3a2c' },
  mech: { outfit: 'overalls', top: '#e3e0d6', pants: '#3f6fa8', hat: 'cap', hatCol: '#e0773a' },
  boss: { outfit: 'suit', top: '#2b2f3d', tie: '#b52a32', moustache: true, hairStyle: 'bald', hair: '#9a8c7c' },
  mgr1: { outfit: 'suit', top: '#55606e', tie: '#e5c158', hat: 'bowler', hatCol: '#2a2428' },
  mgr2: { outfit: 'suit', top: '#6a4f7a', tie: '#2e8a6a', hairStyle: 'bald', hair: '#cfc8bc', glasses: 'aviator' },
  t1: { outfit: 'dress', top: '#d0506e', hairStyle: 'long', hair: '#7a4a2a' },
  t2: { outfit: 'suit', top: '#35506e', tie: '#c23b30', hat: 'fedora', hatCol: '#4a4048', band: '#2a2a30' },
  t3: { outfit: 'dress', top: '#6a8a5a', hairStyle: 'bun', hair: '#e2ded6', glasses: 'round' },
  t4: { outfit: 'hoodie', top: '#3f8f6f', hairStyle: 'spiky', hair: '#2b211c' },
  t5: { outfit: 'dress', top: '#3f6fb0', hairStyle: 'curly', hair: '#2a1c16' },
};
const blinkAt = (f, seed) => { const per = 38 + (seed * 17) % 31, ph = (f + seed * 13) % per; return ph < 2 ? 0.5 : ph < 4 ? 1 : 0; };
const q = (x, n = 2) => Math.round(x * 10 ** n) / 10 ** n;
const K = (T, who, opts, pos, extra = {}) => {
  const o = CAST[who], s = extra.cs ?? 1.25;
  return { key: who + JSON.stringify(opts) + s, draw: (p) => { const g = p.g; g.save(); g.translate(300, 975); g.scale(s, s); T.rick(g, o, opts); g.restore(); },
    x: pos[0], y: pos[1], z: pos[2], ground: extra.ground ?? pos[1], ...extra };
};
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
const HAIRFIX = (f) => ({ R: Math.floor(f / 4) % 2 ? 'up' : { mo: [[50, -62], [-4, -70]], front: false }, propR: 'comb' });
const TIE = (f) => ({ L: Math.floor(f / 5) % 2 ? 'hold' : 'cross', R: Math.floor(f / 5) % 2 ? 'cross' : 'hold' });

export const actorsAt = (f, T) => {
  const S = shotAt(f), out = [];
  const tint = S.light === 'shaft' ? '#ffeedd' : S.light === 'lobby' || S.light === 'cabin' ? '#fff8ee' : '#ffffff';
  const A = (who, opts, pos, extra = {}) => out.push(K(T, who, { blink: blinkAt(f, who.length * 7 + who.charCodeAt(who.length - 1)), ...opts }, pos, { tint, ...extra }));
  const walk = (f0, k = 1) => mo('Walking', f * k + f0, { arms: false, amp: 1 });
  const IN = { cs: 1.1, shadow: false };
  switch (S.id) {
    case 'tower': {
      A('t2', { expr: 'stern', ...mo('Walking', f, { noR: true }), R: 'hold', propR: 'briefcase', look: -0.4 }, [lerp(-9, -5.5, f / 38), 0.16, -11.6], { ground: 0.16 });
      A('t3', { expr: 'bored', ...mo('Walking', f + 14, { arms: false, amp: 1 }), look: 0.5 }, [lerp(10.5, 7.8, f / 38), 0.16, -10.4], { ground: 0.16 });
      break;
    }
    case 'wait': {
      A('t2', { expr: f < 70 ? 'stern' : 'angry', L: 'hold', R: 'hang', propL: 'watch', look: f % 40 < 20 ? -0.6 : 0.2, headTilt: 8, talk: talk(f, 80, 96) }, Lb([-3.6, 0, -4.4]));
      A('t3', { expr: 'angry', ...mo('Disappointed', f - 39), look: -0.4 }, Lb([-1.5, 0, -4.9]));
      A('t4', { expr: f % 60 < 30 ? 'sleepy' : 'bored', ...mo('Sad_Idle', f - 39), L: f % 60 < 30 ? 'mouth' : 'hang', look: 0 }, Lb([0.3, 0, -4.4]));
      A('t1', { expr: 'bored', ...mo('Looking_Around', f - 39, { arms: false }), L: 'hip', R: 'hip', look: -0.5 }, Lb([-2.6, 0, -3.3]));
      A('t5', { expr: 'nervous', ...mo('Shrugging', (f - 39) * 0.6), look: -0.3 }, Lb([-0.6, 0, -3.1]));
      break;
    }
    case 'complain': {
      A('eng', { expr: 'neutral', L: 'hold', propL: 'clipboard', R: 'hang', look: 0.5 }, Lb([-4.0, 0, -5.0]));
      A('boss', { expr: 'angry', ...mo('Pointing', f - 100, { noL: true }), L: 'hip', look: -0.6, talk: talk(f, 102, 133) }, Lb([-2.5, 0, -4.1]));
      A('mgr1', { expr: 'angry', ...mo('Talking_2', f - 92), look: -0.6, talk: talk(f + 2, 104, 133) }, Lb([-1.3, 0, -4.9]));
      A('mgr2', { expr: 'stern', L: 'cross', R: 'cross', look: -0.7 }, Lb([-0.9, 0, -3.6]));
      break;
    }
    case 'motor': {
      const idea = f >= 186;
      A('mech', { expr: f < 178 ? 'grin' : 'shock', ...(f < 178 ? { ...mo('Talking', f - 134, { noR: true }), R: Math.floor(f / 6) % 2 ? 'holdUp' : 'up', propR: 'wrench', talk: talk(f, 148, 176) } : mo('Surprised', f - 178, { once: true })), look: -0.5 }, Mr([0.4, 0, 0.3]));
      A('eng', { expr: idea ? 'sly' : 'think', ...(idea ? mo('Pointing_Forward', f - 186) : { ...mo('Thinking', f - 134), R: 'chin' }), look: 0.5 }, Mr([-1.0, 0, 1.4]));
      break;
    }
    case 'install': {
      const t = smooth(ramp(f, 210, 248)), done = f >= 256;
      if (!done) { const p = lerp3([CARRY_A[0], 0, CARRY_A[1]], [CARRY_B[0], 0, CARRY_B[1]], t), yaw = lerp(0.9, 0, t), dx = Math.cos(yaw) * 0.72, dz = -Math.sin(yaw) * 0.72;
        const st = t > 0 && t < 1;
        A('eng', { expr: 'grin', ...(st ? walk(0) : {}), L: 'holdUp', R: 'holdUp', look: -0.3 }, Lb([p[0] - dx, 0, p[2] - dz]));
        A('mech', { expr: 'grin', ...(st ? walk(13) : {}), L: 'holdUp', R: 'holdUp', look: 0.3, squash: 0.02 }, Lb([p[0] + dx, 0, p[2] + dz])); }
      else { A('eng', { expr: 'smugsmile', ...mo('Standing_Thumbs_Up', f - 256), look: 0.2 }, Lb([-3.7, 0, -6.0])); A('mech', { expr: 'beam', ...mo('Happy_Idle', f - 256), look: -0.3 }, Lb([-1.1, 0, -6.0])); }
      break;
    }
    case 'mock': {
      A('eng', { expr: f < 300 ? 'smirk' : 'nervous', L: 'hold', propL: 'clipboard', look: 0.6 }, Lb([-3.8, 0, -5.8]));
      A('boss', { expr: 'laugh', ...mo('Laughing', f - 272), look: -0.5 }, Lb([-1.6, 0, -4.6]));
      A('mgr1', { expr: 'laugh', ...mo('Pointing', f - 272, { noL: true }), L: 'hip', look: -0.6 }, Lb([-0.3, 0, -4.0]));
      A('mgr2', { expr: 'laugh', ...mo('Laughing', f - 250), look: -0.4 }, Lb([-2.3, 0, -3.5]));
      break;
    }
    case 'demand': {
      const fast = f >= 359 && f < 384;
      A('boss', { expr: 'angry', ...(fast ? { L: 'hip', R: f < 366 ? 'up' : 'point' } : mo('Talking_2', f - 337)), look: 0.3, talk: talk(f, 338, 394) }, Lb([-1.6, 0, -4.4]));
      A('mgr1', { expr: 'stern', L: 'cross', R: 'cross', look: 0.5 }, Lb([-0.4, 0, -5.4]));
      break;
    }
    case 'barber': {
      A('mgr2', { expr: f < 420 ? 'smugsmile' : 'wink', ...mo('Happy_Idle', f - 397, { noR: true }), ...HAIRFIX(f), look: -0.5 }, Cb([-0.35, 0, -0.45]), IN);
      A('boss', { expr: 'laugh', ...mo('Laughing', f - 380), look: -0.6 }, Cb([0.6, 0, 0.35]), IN);
      A('mgr1', { expr: 'laugh', ...mo('Laughing', f - 360), look: -0.4 }, Cb([-0.7, 0, 0.6]), IN);
      break;
    }
    case 'oldmotor': {
      A('mech', { expr: f < 570 ? 'bored' : 'sleepy', ...mo('Shrugging', (f - 533) * 0.8), look: -0.4 }, Mr([0.8, 0, 0.3]));
      break;
    }
    case 'quiet': {
      const rings = f < 725, after = f - 725;
      A('boss', rings ? { expr: f < 690 ? 'nervous' : 'angry', ...mo('Sad_Idle', f - 653, { arms: false }), L: { mo: [[-70, -44], [4, -76]], front: true }, R: { mo: [[70, -44], [-4, -76]], front: true }, look: -0.4 }
        : after < 14 ? { expr: 'shock', ...mo('Surprised', after, { once: true }), look: -0.6 } : { expr: 'think', ...mo('Thinking', after - 14), R: 'chin', look: -0.7 }, Lb([7.5, 0, 1.4]));
      break;
    }
    case 'enter': {
      const t = (k) => smooth(ramp(f, 760 + k * 7, 800 + k * 4));
      [['t1', [-0.8, -4.0], 0], ['t2', [0.2, -3.6], 1], ['t5', [-1.6, -3.4], 2]].forEach(([w, p0, k]) => {
        const tt = t(k), p = lerp3([p0[0], 0, p0[1]], [E1X + (k - 1) * 0.6, 0, -6.6 - k * 0.25], tt);
        A(w, { expr: 'smile', ...(tt > 0 && tt < 1 ? walk(k * 9) : mo('Happy_Idle', f + k * 20)), ...(w === 't2' ? { R: 'hold', propR: 'briefcase' } : {}), look: -0.4 }, Lb(p)); });
      break;
    }
    case 'hair': {
      A('t1', { expr: f < 818 ? 'smile' : 'smugsmile', ...mo('Happy_Idle', f - 805, { noR: true }), ...HAIRFIX(f), look: 0 }, Cb([0.12, 0, 0.45]), IN);
      A('t2', { expr: 'smile', ...TIE(f), look: 0.4 }, Cb([-0.75, 0, 0.95]), IN);
      A('t5', { expr: 'grin', ...mo('Happy_Idle', f - 780), look: -0.3 }, Cb([0.85, 0, 0.9]), IN);
      break;
    }
    case 'clothes': case 'look': case 'dream': case 'ding': {
      const d = S.id === 'ding', noticed = d && f >= 1010, exit = d ? smooth(ramp(f, 1018, 1039)) : 0;
      const ez = (z) => lerp(z, z + 2.6, exit);
      if (noticed && f < 1018) { A('t1', { expr: 'shock', ...mo('Surprised', f - 1010, { once: true }), look: 0.2 }, Cb([0.1, 0, -0.2]), IN);
        A('t2', { expr: 'shock', ...mo('Surprised', f - 1012, { once: true }), look: 0.2 }, Cb([-0.7, 0, -0.45]), IN);
        A('t5', { expr: 'shock', ...mo('Surprised', f - 1011, { once: true }), look: -0.2 }, Cb([0.75, 0, -0.5]), IN); }
      else if (exit > 0) { A('t1', { expr: 'beam', ...walk(0), look: 0 }, Cb([0.1, 0, ez(-0.2)]), IN); A('t2', { expr: 'beam', ...walk(9), R: 'hold', propR: 'briefcase', look: 0 }, Cb([-0.6, 0, ez(-0.45)]), IN);
        A('t5', { expr: 'beam', ...walk(17), look: 0 }, Cb([0.7, 0, ez(-0.5)]), IN); }
      else {
        const lookShot = S.id !== 'clothes';
        A('t2', { expr: S.id === 'clothes' ? (f < 856 ? 'smile' : 'smugsmile') : 'grin', ...(S.id === 'clothes' || (f % 90) < 45 ? TIE(f) : { L: 'hip', R: 'thumb' }), look: -0.5 }, Cb([-0.55, 0, -0.45]), IN);
        if (lookShot || f > 846) A('t1', { expr: 'smugsmile', ...mo('Happy_Idle', f - 836, { noR: true }), ...HAIRFIX(f), look: -0.3 }, Cb([0.2, 0, -0.25]), IN);
        if (lookShot) A('t5', { expr: (f % 70) < 35 ? 'wink' : 'smugsmile', L: 'hip', R: (f % 70) < 35 ? 'hip' : 'wave', look: -0.4 }, Cb([0.8, 0, -0.4]), IN);
      }
      break;
    }
    case 'final': {
      const t = smooth(ramp(f, 1101, 1135));
      A('t1', { expr: 'beam', ...(t < 1 ? walk(0) : mo('Cheering', f - 1135)), look: 0.4 }, Lb([lerp(E1X, -0.2, t), 0, lerp(-7.2, -4.6, t)]));
      A('t5', { expr: 'beam', ...(t < 1 ? walk(11) : mo('Standing_Clap', f - 1135)), look: 0.4 }, Lb([lerp(E1X, 0.8, t), 0, lerp(-7.4, -3.8, t)]));
      A('boss', { expr: 'beam', ...mo('Standing_Thumbs_Up', f - 1101), look: -0.5 }, Lb([-4.6, 0, -5.6]));
      A('eng', { expr: f < 1140 ? 'smugsmile' : 'wink', ...(f < 1140 ? { L: 'hold', propL: 'clipboard' } : mo('Standing_Thumbs_Up', f - 1140)), look: 0.3 }, Lb([-3.7, 0, -6.1]));
      break;
    }
  }
  // the mirror: every actor inside the cabin set gets a mirror image behind the glass (z' = -CD - z around the glass at z = -1.2)
  if (['barber', 'clothes', 'look', 'dream', 'ding'].includes(S.id)) {
    const n = out.length;
    for (let i = 0; i < n; i++) { const a = out[i], lz = a.z - CAB.z; if (Math.abs(a.x - CAB.x) > 1.4 || lz > 1.2 || lz < -1.2) continue;
      out.push({ ...a, z: CAB.z - 2.4 - lz, flip: true, tint: '#e2ecf3', shadow: false, order: 1 }); }
  }
  return out;
};

// ---------- 2D effects ----------
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
const glue = (f, d, drawFn, key) => { // a 2D overlay glued in front of the lens (fills the frame)
  const Cm = camAt(f), v = [Cm.look[0] - Cm.pos[0], Cm.look[1] - Cm.pos[1], Cm.look[2] - Cm.pos[2]], L = Math.hypot(...v), u = v.map((x) => x / L);
  const h = 2 * d * Math.tan(Cm.fov * Math.PI / 360), s = (h * 1.04) / 2.25, at = Cm.pos.map((x, i) => x + u[i] * d);
  return FX(key, drawFn, [at[0], at[1] - 0.475 * 2.25 * s, at[2]], s, { order: 9 });
};
export const fxAt = (f, T) => {
  const S = shotAt(f), out = [];
  if (S.id === 'motor' && f >= 186 && f < 206) { const t = q((f - 186) / 20); out.push(FX('idea' + t, (p) => T.fxStars(p, t), Mr([-0.9, 2.3, 1.5]), 0.7)); }
  if (S.id === 'install' && f >= 254 && f < 272) { const t = q((f - 254) / 18); out.push(FX('mirrorS' + t, (p) => T.fxStars(p, t), Lb([E1X, 1.3, -7.6]), 1.6)); }
  if (S.id === 'barber' && f >= 415 && f < 440) { const t = q((f - 415) / 25); out.push(FX('shine' + t, (p) => T.fxStars(p, t), Cb([-0.4, 1.8, -0.35]), 0.5)); }
  if (S.id === 'oldmotor') for (let i = 0; i < 3; i++) { const t = q(((f + i * 11) % 34) / 34); out.push(FX('puff' + i + t, (p) => { p.g.translate(-20, 420); p.g.scale(2.0, 2.0); T.fxPuff(p, t); }, Mr([-1.6 + i * 0.55, 1.3 + t * 1.4, -2.0]), 1.0)); }
  if (S.id === 'shaft' && f % 40 < 18) { const t = q((f % 40) / 18); out.push(FX('creak' + t, (p) => T.fxCreak(p, t), Sh([1.2, worldAt(f).shaftY + 3.0, 0.9]), 0.7)); }
  if (S.id === 'quiet' && f < 725) for (let i = 0; i < 2; i++) { const t = q(((f + i * 11) % 22) / 22); out.push(FX('ring' + t, (p) => T.fxRing(p, t), Lb([PHONE[0], PHONE[1] - 0.45, PHONE[2]]), 0.6, { order: 6 })); }
  if (S.id === 'ding' && f >= 988 && f < 1004) { const t = q((f - 990) / 16); out.push(FX('ding' + t, (p) => T.fxStars(p, t), Cb([0, 2.95, 1.45]), 0.6)); }
  if (S.id === 'fast') { // speed streaks streaming down past the cabin
    const y = worldAt(f).shaftY, k = ramp(f, 1046, 1070);
    if (k > 0) for (let i = 0; i < 6; i++) { const ph = ((f * 0.9 + i * 11) % 30) / 30;
      out.push(FX('streak' + q(k, 1), (p) => { const g = p.g; g.strokeStyle = `rgba(255,255,255,${0.55 * k})`; g.lineCap = 'round'; for (let j = 0; j < 3; j++) { g.lineWidth = 10 - j * 3; g.beginPath(); g.moveTo(170 + j * 120, 80 + j * 60); g.lineTo(170 + j * 120, 900 - j * 40); g.stroke(); } },
        Sh([-1.6 + i * 0.64, y - 2 - ph * 6, 1.3]), 1.4, { order: 7 })); }
  }
  if (S.id === 'hair') out.push(glue(f, 0.35, (p) => { const g = p.g; // looking out of the mirror: brass frame + glass sheen
    g.save(); g.fillStyle = 'rgba(220,240,255,0.10)'; g.fillRect(-50, -50, 700, 1100);
    const gr = g.createLinearGradient(0, 0, 600, 1000); gr.addColorStop(0.30, 'rgba(255,255,255,0)'); gr.addColorStop(0.36, 'rgba(255,255,255,0.22)'); gr.addColorStop(0.40, 'rgba(255,255,255,0)'); gr.addColorStop(0.46, 'rgba(255,255,255,0.14)'); gr.addColorStop(0.49, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(-50, -50, 700, 1100);
    g.beginPath(); g.rect(-60, -60, 720, 1120); g.roundRect(26, 26, 548, 948, 40); g.fillStyle = '#c9963a'; g.fill('evenodd');
    g.lineWidth = 10; g.strokeStyle = '#2e211d'; g.beginPath(); g.roundRect(26, 26, 548, 948, 40); g.stroke(); g.lineWidth = 4; g.strokeStyle = '#f2cf7a'; g.beginPath(); g.roundRect(12, 12, 576, 976, 50); g.stroke(); g.restore(); }, 'mirrorframe'));
  return out;
};
