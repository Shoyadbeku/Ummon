// Shot plan for "O'q tegmagan joylar" (Abraham Wald and the bombers), timed to voice_raw.wav (37.88 s, 30 fps).
// Word start frames (whisper, fixed by ear): U 0, o'q 22, tegmagan 32, zirh 65, qoplashni 78, barcha 104, generallarini 118, hayratda 138 |
// Jangdan 172, qaytgan 193, qanoti 223, dumi 244, teshiklariga 263, to'lib 279 | Generallar 315, o'sha 345, temir 379, qoplashni 396, xohlashdi 407 |
// Lekin 424, matematik 449, chizmaga 467 | aksincha 491, bu yerlar emas 511, dvigatel 556, uchuvchi 581, kabinasini 595, himoyalash 610, aytdi 641 |
// Zobitlar 661, kulib 697, ko'zingiz 706, o'qlar 751, qanotga 761, deyishdi 794 | Shunda 800, bitta gap 831, hammani 859, jim 872 |
// Qanotiga 898, samolyotlar 931, baribir 947, qaytib 964, kela olgan 971 | Dvigateliga 989, o'q 1015, osmondayoq 1042, qulab 1067, tushgan 1075 |
// Shuning uchun 1085, ular 1106, bu yerda 1112, yo'q 1124.
export const FPS = 30, TOTAL = 1137;
export const SHOTS = [
  { id: 'hook', a: 0, b: 112, light: 'day' },
  { id: 'shock', a: 113, b: 171, light: 'day' },
  { id: 'ret', a: 172, b: 250, light: 'day' },
  { id: 'holes', a: 251, b: 314, light: 'day' },
  { id: 'armor', a: 315, b: 378, light: 'day' },
  { id: 'plates', a: 379, b: 423, light: 'day' },
  { id: 'math', a: 424, b: 490, light: 'day' },
  { id: 'board', a: 491, b: 555, light: 'day' },
  { id: 'engine', a: 556, b: 590, light: 'day' },
  { id: 'cockpit', a: 591, b: 660, light: 'day' },
  { id: 'laugh', a: 661, b: 748, light: 'day' },
  { id: 'point', a: 749, b: 799, light: 'day' },
  { id: 'finger', a: 800, b: 858, light: 'day' },
  { id: 'freeze', a: 859, b: 897, light: 'day' },
  { id: 'survive', a: 898, b: 988, light: 'day' },
  { id: 'crash', a: 989, b: 1084, light: 'day' },
  { id: 'empty', a: 1085, b: 1136, light: 'golden' },
];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];

const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const easeOut = (t) => 1 - Math.pow(1 - clamp(t), 3);
const back = (t, s = 1.7) => { t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1; };
const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
const ramp = (f, a, b) => clamp((f - a) / (b - a));
const rng = (s) => () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };

// ---------- geometry of the hero bomber (measured in main.js: window.GEOM) ----------
export const HERO = [-55, 0, 0];
const ENGW = [[-49.8, 3.2, 6.4], [-49.8, 3.2, 3.1], [-49.8, 3.2, -3.1], [-49.8, 3.2, -6.4]];
const COCKW = [-48.6, 4.3, 0];
export const setGeom = (G) => { if (G.ENGW) G.ENGW.forEach((e, i) => { ENGW[i] = e; }); if (G.COCKW) COCKW.splice(0, 3, ...G.COCKW); };

// ---------- lights ----------
export const LIGHTS = {
  day: { az: 130, el: 48, sky: '#c4d6f2', ground: '#8a8262', hemi: 1.25, sun: '#fff1dc', sunI: 2.5, fog: '#cfe0f2', fogNear: 160, fogFar: 1600,
    skyTop: '#3f80d4', skyHor: '#c3daf2', sat: 1.1, vig: 0.2, shadowExt: 34 },
  golden: { az: 40, el: 20, sky: '#b9acd4', ground: '#7a5c48', hemi: 1.3, sun: '#ffbf7a', sunI: 2.7, fog: '#f0c49a', fogNear: 140, fogFar: 1400,
    skyTop: '#6f78b8', skyHor: '#ffc88a', sunDisc: '#fff0c8', sunSize: 0.003, sat: 1.12, gain: '#fff2e2', vig: 0.26, shadowExt: 34 },
};
export const lightFor = (S, f) => {
  const L = { ...LIGHTS[S.light] }, C = camAt(f);
  // keep the sun behind the camera (no backlit black shapes)
  const dx = C.pos[0] - C.look[0], dz = C.pos[2] - C.look[2];
  L.az = Math.atan2(dz, dx) * 180 / Math.PI + (S.id === 'empty' ? 40 : 28);
  if (S.id === 'ret' || S.id === 'survive') L.shadowExt = 70;
  if (S.id === 'crash') { L.shadowExt = 60; L.fogNear = 300; L.fogFar = 2200; }
  if (S.id === 'plates' || S.id === 'holes') L.shadowExt = 26;
  return L;
};

// ---------- flight paths ----------
// returning formation: three bombers sliding in over the field toward the camera
const RET = (f, i) => { const off = [[0, 0, 0], [-30, 6, -26], [30, 4, -30]][i], t = f - 172;
  return { pos: [8 + off[0], 36 + off[1] - t * 0.2, -110 + off[2] + t * 2.5], yaw: 0, pitch: 0.06, roll: 0.03 * Math.sin(f * 0.05 + i) + (i === 1 ? 0.05 : i === 2 ? -0.05 : 0) }; };
// the survivor: comes home over the runway, touches down at TOUCH
export const TOUCH = 966;
const SURV = (f) => { const t = f - TOUCH; const z = 62 - t * 2.4 + (t > 0 ? t * t * 0.012 : 0);
  const y = t < 0 ? Math.min(34, -t * 0.62) : (t < 9 ? Math.sin((t / 9) * Math.PI) * 0.6 : 0);
  return { pos: [0, y, z], yaw: Math.PI, pitch: t < 0 ? -0.04 : -0.08 * Math.exp(-t / 6), roll: t < 0 ? 0.05 * Math.sin(f * 0.09) : 0 }; };
// the one that falls: high above, hit in an engine, drops out of the sky
export const HIT = 1015, DIVE = 1042, IMPACT = 1076;
const CR0 = [-120, 160, -60];
const CRASH = (f) => { const t = f - 989, x = CR0[0] + t * 2.2;
  if (f < DIVE) return { pos: [x, CR0[1] + (f > HIT ? -(f - HIT) * 0.12 : 0), CR0[2]], yaw: Math.PI / 2, pitch: f > HIT ? 0.03 * Math.sin((f - HIT) * 0.5) : 0, roll: f > HIT ? 0.12 * Math.sin((f - HIT) * 0.3) : 0, deadEngine: f > HIT ? 1 : -1 };
  const u = ramp(f, DIVE, IMPACT), y0 = CR0[1] - (DIVE - HIT) * 0.12;
  return { pos: [x + u * 30, Math.max(-2, y0 * (1 - u * u)), CR0[2] + u * 8], yaw: Math.PI / 2 + u * 0.4, pitch: lerp(0.1, 1.05, easeOut(u * 1.4)), roll: -u * 1.6, deadEngine: 1 }; };

// ---------- world state ----------
export const worldAt = (f) => {
  const S = shotAt(f), W = { plates: null, cowl: null, fly: null, heroProps: false, board: { dots: 1, circ: 0 } };
  if (S.id === 'hook') W.cowl = [back(ramp(f, 70, 79), 1.2), back(ramp(f, 84, 93), 1.2), 0, 0];
  if (S.id === 'plates') W.plates = [0, 1, 2, 3, 4, 5, 6, 7, 8].map((i) => back(ramp(f, 372 + i * 5, 379 + i * 5), 1.3));
  if (S.id === 'point') W.plates = [1, 1, 1, 1, 1, 1, 1, 1, 1];
  if (S.id === 'ret') W.fly = [RET(f, 0), RET(f, 1), RET(f, 2)];
  if (S.id === 'survive') W.fly = [SURV(f)];
  if (S.id === 'crash') W.fly = [null, null, null, CRASH(f)];
  W.board = { dots: 1, circ: f < 515 ? 0 : f < 800 ? ramp(f, 515, 557) * 0.8 + (f > 591 ? 0.2 : 0) : 1 };
  return W;
};

// ---------- cameras ----------
const CAMS = {
  hook: [
    { f: 0, pos: [-51.2, 5.4, 12.6], look: [-53.6, 3.5, 8.4], fov: 40, roll: -4 },
    { f: 44, pos: [-43.4, 2.3, 11.4], look: [-48.8, 2.6, 5.2], fov: 46, roll: 0 },
    { f: 112, pos: [-42.6, 2.2, 12.4], look: [-48.8, 2.6, 5.0], fov: 48 },
  ],
  shock: [
    { f: 113, pos: [-33.2, 1.75, 18.6], look: [-40.4, 1.7, 12.6], fov: 42 },
    { f: 171, pos: [-34.4, 1.72, 17.7], look: [-40.4, 1.75, 12.6], fov: 37 },
  ],
  ret: [
    { f: 172, pos: [32, 1.4, 64], look: [6, 34, -80], fov: 46 },
    { f: 250, pos: [31, 1.3, 66], look: [10, 28, 10], fov: 50 },
  ],
  holes: [
    { f: 251, pos: [-50.0, 6.2, 13.2], look: [-53.2, 3.4, 8.4], fov: 42 },
    { f: 290, pos: [-53.8, 6.6, 9.8], look: [-58.0, 3.6, 5.0], fov: 42 },
    { f: 314, pos: [-56.4, 7.0, 8.4], look: [-61.6, 4.4, 2.4], fov: 42 },
  ],
  armor: [
    { f: 315, pos: [-40.2, 4.4, 20.8], look: [-51.6, 2.7, 7.0], fov: 48 },
    { f: 378, pos: [-41.0, 4.7, 19.8], look: [-52.0, 2.9, 6.9], fov: 46 },
  ],
  plates: [
    { f: 379, pos: [-38.6, 7.4, 21.0], look: [-51.4, 2.8, 8.0], fov: 42 },
    { f: 423, pos: [-40.4, 8.0, 19.2], look: [-52.0, 3.0, 7.6], fov: 40 },
  ],
  math: [
    { f: 424, pos: [-31.6, 1.9, 5.6], look: [-40.6, 1.7, -2.2], fov: 44 },
    { f: 490, pos: [-33.6, 1.9, 3.6], look: [-40.6, 1.75, -2.6], fov: 40 },
  ],
  board: [
    { f: 491, pos: [-36.2, 2.1, -0.4], look: [-40.6, 1.85, -3.3], fov: 40 },
    { f: 555, pos: [-36.6, 2.05, -0.7], look: [-40.6, 1.9, -3.3], fov: 37 },
  ],
  engine: [
    { f: 556, pos: [-43.0, 2.4, 10.4], look: [-49.8, 3.2, 4.6], fov: 40 },
    { f: 590, pos: [-44.2, 2.8, 8.6], look: [-49.8, 3.2, 4.4], fov: 38 },
  ],
  cockpit: [
    { f: 591, pos: [-36.4, 1.8, 7.2], look: [-48.6, 3.2, 0.4], fov: 46 },
    { f: 660, pos: [-38.0, 2.0, 6.2], look: [-48.6, 3.4, 0.4], fov: 42 },
  ],
  laugh: [
    { f: 661, pos: [-34.6, 1.75, 16.8], look: [-41.2, 1.6, 11.9], fov: 46 },
    { f: 748, pos: [-35.4, 1.75, 16.2], look: [-41.2, 1.65, 11.9], fov: 41 },
  ],
  point: [
    { f: 749, pos: [-38.6, 1.9, 17.8], look: [-52.4, 3.2, 8.0], fov: 44 },
    { f: 799, pos: [-40.0, 2.1, 16.8], look: [-52.6, 3.4, 8.0], fov: 40 },
  ],
  finger: [
    { f: 800, pos: [-35.4, 1.8, 6.2], look: [-41.2, 1.75, 1.6], fov: 40 },
    { f: 858, pos: [-37.4, 1.8, 4.8], look: [-41.2, 1.8, 1.6], fov: 32 },
  ],
  freeze: [
    { f: 859, pos: [-33.6, 1.72, 17.6], look: [-40.4, 1.72, 12.6], fov: 42 },
    { f: 897, pos: [-34.6, 1.72, 16.9], look: [-40.4, 1.72, 12.6], fov: 38 },
  ],
  empty: [
    { f: 1085, pos: [-40.0, 1.9, 104.0], look: [-56.0, 1.4, 134.0], fov: 46 },
    { f: 1136, pos: [-38.6, 3.0, 100.0], look: [-56.0, 1.2, 136.0], fov: 52 },
  ],
};
const KICKS = [{ f: 79, a: 0.05 }, { f: 93, a: 0.04 }, ...[0, 1, 2, 3, 4, 5, 6, 7, 8].map((i) => ({ f: 379 + i * 5, a: 0.012 })), { f: HIT, a: 0.03 }, { f: TOUCH, a: 0.02 }, { f: IMPACT, a: 0.05 }];
const keyed = (K, f) => {
  if (f <= K[0].f) return { ...K[0] };
  if (f >= K[K.length - 1].f) return { ...K[K.length - 1] };
  for (let i = 0; i < K.length - 1; i++) if (f >= K[i].f && f <= K[i + 1].f) {
    const t = smooth((f - K[i].f) / (K[i + 1].f - K[i].f)), a = K[i], b = K[i + 1];
    return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll || 0, b.roll || 0, t) };
  }
};
export const camAt = (f) => {
  const S = shotAt(f); let c;
  if (S.id === 'ret') {
    const P = RET(Math.min(f, 246), 0).pos, t = smooth(ramp(f, 172, 250));
    c = { pos: [30, 1.4, 66], look: lerp3([P[0], P[1], P[2]], [P[0] - 4, P[1] - 4, P[2]], t), fov: lerp(40, 54, t) };
  } else if (S.id === 'survive') {
    const P = SURV(Math.min(f, 984)).pos, t = smooth(ramp(f, 898, 988));
    c = { pos: lerp3([18, 2.4, 80], [15, 1.5, 56], t), look: [P[0], P[1] + 2.2, P[2]], fov: lerp(34, 48, t) };
  } else if (S.id === 'crash') {
    const P = CRASH(Math.min(f, DIVE)).pos, Q = CRASH(Math.min(f, IMPACT)).pos;
    if (f < DIVE) c = { pos: [P[0] - 8, P[1] + 5, P[2] + 36], look: [P[0] + 1, P[1] + 0.5, P[2]], fov: 40 };
    else { const P0 = CRASH(DIVE).pos, u = smooth(ramp(f, DIVE, IMPACT)), Qc = CRASH(Math.min(f, IMPACT - 3)).pos;
      const pos = lerp3([P0[0] - 8, P0[1] + 5, P0[2] + 36], [Qc[0] - 34, Math.max(Qc[1] + 22, 24), Qc[2] + 58], smooth(ramp(f, DIVE, DIVE + 12)));
      c = { pos, look: f < IMPACT ? [Q[0], Q[1], Q[2]] : [Q[0], 8, Q[2]], fov: lerp(40, 50, u) }; }
  } else c = keyed(CAMS[S.id], f);
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 7) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 7); c.look = [c.look[0], c.look[1] + s * 3, c.look[2] + s * 2]; c.roll = (c.roll || 0) + s * 20; } }
  const fl = (a, n, k) => (f >= a && f < a + n ? k * (1 - (f - a) / n) : 0);
  c.flash = Math.max(fl(79, 3, 0.25), fl(113, 3, 0.2), fl(424, 3, 0.15), fl(859, 3, 0.18), fl(HIT, 4, 0.35), fl(IMPACT, 6, 0.55));
  if (S.id === 'ret') c.shadowAt = [0, 0, 20];
  if (S.id === 'survive') c.shadowAt = SURV(Math.min(f, 984)).pos.map((v, i) => (i === 1 ? 0 : v));
  if (S.id === 'crash') c.shadowAt = CRASH(Math.min(f, IMPACT)).pos;
  return c;
};

// ---------- lens ----------
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => {
  const S = shotAt(f), C = camAt(f);
  switch (S.id) {
    case 'hook': return { focus: dist(C.pos, f < 40 ? [-53, 3.5, 8.5] : ENGW[0]), cinf: 8 };
    case 'shock': case 'freeze': return { focus: dist(C.pos, [-40.6, 1.7, 13]), cinf: 10 };
    case 'laugh': return { focus: dist(C.pos, [-41, 1.7, 11.5]), cinf: 10 };
    case 'holes': case 'armor': case 'plates': case 'point': return { focus: dist(C.pos, C.look), cinf: 6 };
    case 'math': return { focus: dist(C.pos, [-40, 1.7, -1.6]), cinf: 8 };
    case 'board': return { focus: dist(C.pos, [-40.4, 1.8, -3.0]), cinf: 8 };
    case 'engine': return { focus: dist(C.pos, ENGW[0]), cinf: 8 };
    case 'cockpit': return { focus: dist(C.pos, [-44, 2, 2.4]), cinf: 6 };
    case 'finger': return { focus: dist(C.pos, [-40.6, 1.7, 2.0]), cinf: 10 };
    case 'empty': return { focus: dist(C.pos, [-48, 1.6, 128]), cinf: 6 };
  }
  return { focus: 60, cinf: 0 };
};

// ---------- the cast (Ricks-style, our own designs) ----------
const CAST = {
  wald: { outfit: 'suit', top: '#3b3f52', shirt: '#f6f3ee', tie: '#9a2f2f', glasses: 'round', hair: '#2a1f1a', hairStyle: 'hair' },
  boss: { outfit: 'army', top: '#55603a', pants: '#4a5233', hat: 'cap', hatCol: '#4a5532', moustache: true, badge: '#c23b30', belt: '#3a2a1c' },
  gen2: { outfit: 'army', top: '#7a6a48', pants: '#5e5138', hat: 'cap', hatCol: '#6a5a3c', glasses: 'round', badge: '#e5c158' },
  gen3: { outfit: 'army', top: '#5d6a48', pants: '#4a553a', hat: 'cap', hatCol: '#4e5a3c', moustache: true, beard: '#d9d4cc', badge: '#2e4f9a' },
  mech: { outfit: 'overalls', top: '#e9e2d0', pants: '#4f6d8a', hat: 'beanie', hatCol: '#c0392b' },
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

export const actorsAt = (f, T) => {
  const S = shotAt(f), out = [];
  const tint = S.light === 'golden' ? '#ffe6cc' : '#ffffff';
  const A = (who, opts, pos, extra = {}) => out.push(K(T, who, { blink: blinkAt(f, who.length * 7), ...opts }, pos, { tint, ...extra }));
  const C = camAt(f), cp = C.pos, lk = C.look;
  const gens = (pos3, fn) => ['boss', 'gen2', 'gen3'].forEach((w, i) => A(w, fn(i, w), pos3[i]));
  const GPOS = [[-41.4, 0, 11.0], [-40.2, 0, 12.6], [-39.4, 0, 14.4]];
  switch (S.id) {
    case 'hook': {
      const K2 = CAMS.hook[1], at = rel(K2.pos, K2.look, 4.4, 0.62);
      A('wald', { expr: f < 72 ? 'stern' : 'smugsmile', ...mo('Pointing', f + 20, { noR: true }), R: 'point', look: -0.6, talk: talk(f, 6, 60) }, at, { flip: true });
      break;
    }
    case 'shock': {
      gens(GPOS, (i) => ({ expr: f < 118 + i * 4 ? 'stern' : 'shock', ...mo('Surprised', f - 116 - i * 5, { once: true }), look: -0.3 }));
      break;
    }
    case 'holes': {
      A('mech', { expr: f < 280 ? 'nervous' : 'shock', L: 'hold', R: 'hang', propL: 'clipboard', ...mo('Looking_Around', f - 251, { arms: false }), look: -0.4 }, [-53.3, 3.58, 6.0], { ground: 3.58 });
      break;
    }
    case 'armor': {
      const A0 = CAMS.armor[0], GA = [rel(A0.pos, A0.look, 9.4, 1.0), rel(A0.pos, A0.look, 10.6, -0.2), rel(A0.pos, A0.look, 11.8, 1.6)];
      gens(GA, (i) => (i === 0 ? { expr: f < 392 ? 'stern' : 'smugsmile', ...mo('Pointing_Forward', f - 315), look: -0.5, talk: talk(f, 318, 360) }
        : { expr: i === 1 ? 'grin' : 'smirk', ...mo(i === 1 ? 'Standing_Clap' : 'Talking', f - 315 + i * 20), look: -0.4, talk: i === 2 ? talk(f, 340, 376) : 0 }));
      break;
    }
    case 'plates': {
      A('mech', { expr: f < 400 ? 'stern' : 'beam', L: 'holdUp', R: Math.floor(f / 5) % 2 ? 'holdUp' : 'up', propR: 'wrench', look: -0.3 }, [-53.0, 3.58, 4.6], { ground: 3.58 });
      break;
    }
    case 'math': {
      const w = smooth(ramp(f, 424, 462)), at = lerp3([-36.0, 0, -0.2], [-38.6, 0, -1.6], w);
      A('wald', w < 1 ? { expr: 'think', ...mo('Walking', f), look: -0.5 } : { expr: 'think', ...mo('Thinking', f - 462), look: -0.7 }, at, { flip: true });
      break;
    }
    case 'board': {
      A('wald', { expr: f < 530 ? 'stern' : 'smirk', ...mo('Talking_2', f - 491, { noR: true }), R: f > 512 ? 'point' : 'hang', look: 0.6, talk: talk(f, 491, 555) }, rel(CAMS.board[0].pos, CAMS.board[0].look, 3.8, -0.4));
      break;
    }
    case 'cockpit': {
      A('wald', { expr: f < 640 ? 'stern' : 'smugsmile', ...mo('Pointing', f - 591, { noR: true }), R: 'up', look: -0.5, talk: talk(f, 596, 655) }, rel(cp, lk, 4.4, 0.4), { flip: true });
      break;
    }
    case 'laugh': {
      gens(GPOS, (i) => ({ expr: 'laugh', ...mo('Laughing', f - 661 + i * 35), look: -0.3, talk: i === 0 ? talk(f, 706, 746) : 0 }));
      A('wald', { expr: f < 700 ? 'neutral' : 'bored', ...mo('Sad_Idle', f - 661), look: 0.6 }, [-43.6, 0, 8.4]);
      break;
    }
    case 'point': {
      A('boss', { expr: 'angry', ...mo('Talking', f - 749, { noR: true }), R: 'point', look: -0.6, talk: talk(f, 751, 798) }, rel(cp, lk, 6.2, 0.3), { flip: true });
      break;
    }
    case 'finger': {
      const up = f > 812;
      A('wald', { expr: f < 840 ? 'stern' : 'smirk', ...mo('Talking', f - 800, { noR: true }), R: up ? 'up' : 'hang', look: 0.3, talk: talk(f, 821, 856) }, [-40.8, 0, 2.2]);
      break;
    }
    case 'freeze': {
      gens(GPOS, (i) => ({ expr: i === 1 ? 'nervous' : 'shock', L: 'hang', R: 'hang', look: -0.3 }));
      break;
    }
    case 'empty': {
      const E0 = CAMS.empty[0];
      A('wald', { expr: 'think', ...mo('Thinking', f - 1085), look: 0.5 }, rel(E0.pos, E0.look, 6.4, 0.9));
      A('boss', { expr: 'nervous', ...mo('Sad_Idle', f - 1085), look: -0.4 }, rel(E0.pos, E0.look, 7.4, -0.5));
      A('gen2', { expr: 'think', ...mo('Disappointed', f - 1085), look: -0.5 }, rel(E0.pos, E0.look, 9.0, 0.15));
      break;
    }
  }
  return out;
};

// ---------- 2D effects ----------
// centred FX card: `c` is the world point the drawing centre (card px 300,500) lands on
const FXc = (key, draw, c, s, extra = {}) => ({ key, draw, x: c[0], y: c[1] - 0.475 * 2.25 * s, z: c[2], s, blob: false, shadow: false, order: 5, ...extra });
const smoke = (t, dark = 0.5, seed = 1) => (p) => { const g = p.g, r = rng(seed * 97 + 3);
  for (let i = 0; i < 7; i++) { const a = r() * 6.28, d = 40 + 160 * t * r(), rr = (70 + 50 * r()) * (0.45 + 0.8 * t);
    const l = Math.round(lerp(78, 30, dark) + 10 * r()); g.fillStyle = `hsla(30,6%,${l}%,${q((1 - t) * 0.9)})`; g.beginPath(); g.ellipse(300 + Math.cos(a) * d, 500 + Math.sin(a) * d * 0.7, rr, rr * 0.85, 0, 0, 7); g.fill(); } };
const fire = (t, seed = 1) => (p) => { const g = p.g, r = rng(seed * 31 + 7);
  for (let i = 0; i < 9; i++) { const a = r() * 6.28, d = 30 + 90 * r(), rr = (40 + 50 * r()) * (1 - 0.5 * t);
    g.fillStyle = i % 3 ? '#ff9a2e' : '#ffe066'; g.beginPath(); g.ellipse(300 + Math.cos(a) * d, 500 + Math.sin(a) * d - 40 * t, rr, rr * 1.2, 0, 0, 7); g.fill(); } };
const ring = (t) => (p) => { const g = p.g; for (let k = 0; k < 2; k++) { const u = t - k * 0.35; if (u <= 0 || u >= 1) continue;
  g.beginPath(); g.ellipse(300, 500, 90 + 190 * u, 90 + 190 * u, 0, 0, 7); g.strokeStyle = k ? 'rgba(255,224,102,0.7)' : '#ffd84a'; g.lineWidth = 16 * (1 - u) + 5; g.stroke(); } };
const boom = (T, t) => (p) => { const g = p.g; g.save(); g.translate(50, 250);
  if (t < 0.7) T.fxBurst(p, t / 0.7, '#ffb347', 12, 50, 240); if (t < 0.5) T.fxBurst(p, t / 0.5, '#fff1a8', 9, 30, 150); g.restore(); };
const clang = (T, t) => (p) => { const g = p.g; g.save(); g.translate(50, 250); T.fxBurst(p, t, '#fff3b0', 10, 30, 200); g.restore(); };
const rot = (yaw, pitch, roll, v) => { // YXZ euler applied to a local point
  let [x, y, z] = v; let c = Math.cos(roll), s = Math.sin(roll); [x, y] = [x * c - y * s, x * s + y * c];
  c = Math.cos(pitch); s = Math.sin(pitch); [y, z] = [y * c - z * s, y * s + z * c];
  c = Math.cos(yaw); s = Math.sin(yaw); [x, z] = [x * c + z * s, -x * s + z * c]; return [x, y, z]; };
const onPlane = (F, local) => { const v = rot(F.yaw || 0, F.pitch || 0, F.roll || 0, local); return [F.pos[0] + v[0], F.pos[1] + v[1], F.pos[2] + v[2]]; };
export const fxAt = (f, T) => {
  const S = shotAt(f), out = [];
  if (S.id === 'hook') for (const [i, a] of [[0, 79], [1, 93]]) if (f >= a && f < a + 12) { const t = q((f - a) / 12); out.push(FXc('clang' + i + t, clang(T, t), [ENGW[i][0] + 1.2, ENGW[i][1] + 0.6, ENGW[i][2]], 1.4, { order: 6 })); }
  if (S.id === 'plates') for (let i = 0; i < 9; i++) { const a = 379 + i * 5; if (f >= a && f < a + 8) { const t = q((f - a) / 8); out.push(FXc('pl' + i + t, clang(T, t), [-53 + (i % 3) * 0.3, 3.9, 5 + i * 0.9], 0.9, { order: 6 })); } }
  if (S.id === 'engine') [0, 1].forEach((i) => { const t = q(((f - 556 + i * 8) % 22) / 22); out.push(FXc('ring' + t, ring(t), [ENGW[i][0] + 0.6, ENGW[i][1], ENGW[i][2]], 1.5, { order: 6 })); });
  if (S.id === 'cockpit' && f > 596) { const t = q(((f - 596) % 24) / 24); out.push(FXc('ringc' + t, ring(t), [COCKW[0] + 0.5, COCKW[1] - 0.1, COCKW[2]], 2.0, { order: 6 })); }
  if (S.id === 'ret') [0, 2].forEach((i) => { for (let k = 0; k < 10; k++) { const fe = f - k * 3, F = RET(fe, i), t = q(k / 10); out.push(FXc('sm' + i + '_' + k + t, smoke(t, 0.55, i * 10 + ((fe / 3) | 0) % 5), onPlane(F, [i ? 7 : -8, 3.4, 1 - k * 0.5]), 2.6 + 3 * t)); } });
  if (S.id === 'survive') for (let k = 0; k < 10; k++) { const fe = f - k * 3; if (fe > TOUCH + 4) continue; const F = SURV(fe), t = q(k / 10); out.push(FXc('ss' + k + t, smoke(t, 0.45, ((fe / 3) | 0) % 5), onPlane(F, [-8, 3.4, 1 - k * 0.4]), 2.2 + 2.4 * t)); }
  if (S.id === 'survive' && f >= TOUCH && f < TOUCH + 16) { const t = q((f - TOUCH) / 16), P0 = SURV(TOUCH).pos; out.push(FXc('dust' + t, smoke(t, 0.05, 2), [P0[0] + 3, 0.8, P0[2] - 3], 3.5 + 3 * t)); out.push(FXc('dust2' + t, smoke(t, 0.05, 3), [P0[0] - 3, 0.8, P0[2] - 3], 3.5 + 3 * t)); }
  if (S.id === 'crash') {
    if (f >= HIT && f < HIT + 14) { const t = q((f - HIT) / 14), F = CRASH(f); out.push(FXc('hit' + t, boom(T, t), onPlane(F, [-3.1, 3.3, 5.4]), 4.5, { order: 7 })); }
    if (f > HIT) for (let k = 0; k < 14; k++) { const fe = f - k * 2; if (fe <= HIT) continue; const F = CRASH(Math.min(fe, IMPACT - 1)), t = q(k / 14);
      out.push(FXc('cs' + k + t, smoke(t, 0.85, ((fe / 2) | 0) % 7), onPlane(F, [-3.1, 3.3, 3 - k * 0.6]), 3 + 6 * t));
      if (k < 3) out.push(FXc('cf' + k + t, fire(t, ((fe / 2) | 0) % 5), onPlane(F, [-3.1, 3.3, 4.2]), 2.2)); }
    if (f >= IMPACT) { const P = CRASH(IMPACT).pos, t = q(ramp(f, IMPACT, IMPACT + 9), 2), u = q(ramp(f, IMPACT, 1084), 2);
      out.push(FXc('gs' + u, smoke(0.2 + u * 0.5, 0.92, 4), [P[0], 6 + u * 14, P[2]], 26 + 26 * u, { order: 6 }));
      out.push(FXc('gf' + u, fire(u * 0.6, 3), [P[0], 3, P[2] + 2], 18 * (1 - 0.4 * u), { order: 7 }));
      if (t < 1) out.push(FXc('gb' + t, boom(T, t), [P[0], 4, P[2] + 4], 34, { order: 8 })); }
  }
  return out;
};
