// Shot plan for "Qopqoqdagi teshik" (the hole in the pen cap), timed to voice_raw.wav (42.45 s, 30 fps).
// Word start frames (whisper, fixed by ear): Ruchka 0, zavodining 8, muhandisi 22, millionlab 38, tayyor 62, qopqoqlarning 72, eng 90,
// uchiga 98, kichkina 114, teshik 136, ochishni 146, talab 157 | Zavod 173, boshliqlari 190, norozi 212, chunki 238, qopqoqning 263,
// vazifasi 284, ruchka 298, siyohini 309, qurib 320, saqlash 341 | Ustiga-ustak 368, qoliplar 403, katta 427, xarajat 447 |
// Hamkasblari 481, ruchkani 508, g'alati 542, odam 556, kulishdi 575 | Lekin 592, siyohni 614, emas 632, bolalarning 644, hayotini 670 |
// Har yili 701, yuzlab 728, bolalar 749, ruchka 762, qopqog'ini 772, og'ziga 784, o'ynab 804, tasodifan 814, yutib 832, va 860, nafas 865,
// yopilib 901 | Qopqoq 931, uchidagi 953, kichkina 970, teshik 980, tomoqqa 1015, tiqilib 1025, havo 1059, o'tib 1069, ta'minlaydi 1087 |
// Bugun 1108, oddiy 1137, teshik 1156, yuzlab 1196, odamlarning 1211, hayotini 1229, saqlab 1247, qolmoqda 1256.
export const FPS = 30, TOTAL = 1274;
export const SHOTS = [
  { id: 'hook', a: 0, b: 37, light: 'hall' },
  { id: 'caps', a: 38, b: 97, light: 'hall' },
  { id: 'tip', a: 98, b: 172, light: 'hall' },
  { id: 'bosses', a: 173, b: 283, light: 'office' },
  { id: 'macro', a: 284, b: 367, light: 'table' },
  { id: 'cost', a: 368, b: 480, light: 'office' },
  { id: 'laugh', a: 481, b: 555, light: 'hall' },
  { id: 'odd', a: 556, b: 591, light: 'hall' },
  { id: 'think', a: 592, b: 643, light: 'hallGold' },
  { id: 'kids', a: 644, b: 700, light: 'day' },
  { id: 'class', a: 701, b: 831, light: 'class' },
  { id: 'gulp', a: 832, b: 930, light: 'class' },
  { id: 'air', a: 931, b: 1035, light: 'table' },
  { id: 'breathe', a: 1036, b: 1107, light: 'class' },
  { id: 'finale', a: 1108, b: 1273, light: 'golden' },
];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];

const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const easeOut = (t) => 1 - Math.pow(1 - clamp(t), 3);
const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
const ramp = (f, a, b) => clamp((f - a) / (b - a));
export const HOLE = 136, GULP = 832;
const PG = [0, 0, 110];

// ---------- lights ----------
const base = { sky: '#c4d6f2', ground: '#8a8262', fog: '#cfe0f2', fogNear: 140, fogFar: 1500, skyTop: '#3f80d4', skyHor: '#c3daf2', sat: 1.08, vig: 0.2 };
export const LIGHTS = {
  hall: { ...base, az: 150, el: 58, hemi: 1.5, sun: '#fff3e2', sunI: 2.6, fog: '#d9d4cc', fogNear: 30, fogFar: 260, shadowExt: 24, env: 0.75, expo: 1.2, lamps: 1 },
  hallGold: { ...base, az: 185, el: 14, hemi: 1.0, sun: '#ffb46a', sunI: 4.2, fog: '#c8b49c', fogNear: 30, fogFar: 260, shadowExt: 26, env: 0.4, expo: 1.15, gain: '#fff0dc', vig: 0.3, lamps: 0.3 },
  office: { ...base, az: 110, el: 52, hemi: 1.5, sun: '#fff2dc', sunI: 2.3, fog: '#e8dcc8', fogNear: 40, fogFar: 300, shadowExt: 9, env: 0.75, expo: 1.2, lamps: 1 },
  class: { ...base, az: 200, el: 48, hemi: 1.55, sun: '#fff6e8', sunI: 2.4, fog: '#e2e8ee', fogNear: 40, fogFar: 300, shadowExt: 10, env: 0.8, expo: 1.2, lamps: 0.6 },
  table: { ...base, az: 125, el: 38, hemi: 1.35, sun: '#fff1da', sunI: 2.6, fog: '#eadfce', fogNear: 60, fogFar: 400, shadowExt: 5, env: 0.7, expo: 1.15 },
  day: { ...base, az: 135, el: 48, hemi: 1.3, sun: '#fff1dc', sunI: 2.6, shadowExt: 18, expo: 1.1 },
  golden: { ...base, az: 120, el: 17, hemi: 1.3, sun: '#ffc285', sunI: 3.0, fog: '#f0c49a', fogNear: 120, fogFar: 1300, sat: 1.12, gain: '#fff2e2', vig: 0.26, shadowExt: 22, expo: 1.1 },
};
export const lightFor = (S, f) => {
  const L = { ...LIGHTS[S.light] };
  if (S.id === 'gulp' && f > 846) { const p = 0.5 + 0.5 * Math.sin((f - 846) * 0.32), k = smooth(ramp(f, 846, 880)) * (0.55 + 0.45 * p);
    L.gain = '#' + [255, Math.round(255 - 70 * k), Math.round(255 - 80 * k)].map((v) => v.toString(16).padStart(2, '0')).join(''); L.vig = 0.2 + 0.4 * k; L.sat = 1.08 - 0.25 * k; }
  if (S.id === 'tip' && f >= HOLE && f < HOLE + 10) L.bloom = 0.4;
  if (S.id === 'finale') L.shadowExt = f > 1180 ? 30 : 16;
  if (S.id === 'kids') L.shadowExt = 16;
  return L;
};

// ---------- world state ----------
export const worldAt = (f) => {
  const S = shotAt(f), W = { hole: f >= HOLE, cash: null, capOn: 0, air: 0 };
  if (S.id === 'cost') W.cash = f < 425 ? 0 : (f - 425) * 0.75;
  if (S.id === 'macro') W.capOn = easeOut(ramp(f, 300, 336));
  if (S.id === 'air') W.air = smooth(ramp(f, 945, 990));
  return W;
};

// ---------- cameras ----------
const ENG = [-0.8, 0, 10.75], HERO = [-78.75, 0, 0.7];
const CAMS = {
  hook: [
    { f: 0, pos: [0.55, 0.85, 14.0], look: [-0.4, 1.3, 10.5], fov: 48, roll: -5 },
    { f: 37, pos: [0.2, 1.1, 13.1], look: [-0.4, 1.35, 10.5], fov: 46, roll: -1 },
  ],
  caps: [
    { f: 38, pos: [-18.5, 1.45, 4.9], look: [-9, 0.9, 2.4], fov: 46 },
    { f: 97, pos: [-7.5, 1.75, 5.5], look: [6, 0.9, 1.2], fov: 50 },
  ],
  tip: [
    { f: 98, pos: [0.05, 2.35, 13.1], look: [-0.4, 1.55, 10.5], fov: 46 },
    { f: 140, pos: [0.0, 2.25, 12.6], look: [-0.4, 1.6, 10.5], fov: 44 },
    { f: 172, pos: [1.9, 1.75, 15.6], look: [-0.4, 1.3, 9.6], fov: 50 },
  ],
  bosses: [
    { f: 173, pos: [80.4, 1.45, 1.9], look: [80.2, 1.3, -1.9], fov: 46 },
    { f: 283, pos: [80.25, 1.4, 1.2], look: [80.2, 1.3, -1.9], fov: 44 },
  ],
  macro: [
    { f: 284, pos: [200.9, 2.0, 2.3], look: [200, 1.95, 0], fov: 40 },
    { f: 367, pos: [200.45, 2.15, 2.0], look: [200, 2.0, 0], fov: 38 },
  ],
  cost: [
    { f: 368, pos: [79.85, 1.25, 0.35], look: [79.8, 0.85, -1.3], fov: 42 },
    { f: 420, pos: [79.9, 1.32, 0.7], look: [79.8, 0.9, -1.45], fov: 42 },
    { f: 480, pos: [80.3, 1.55, 2.3], look: [80.1, 1.35, -1.8], fov: 44 },
  ],
  laugh: [
    { f: 481, pos: [-0.1, 1.5, 18.6], look: [-0.5, 1.3, 11], fov: 48 },
    { f: 555, pos: [-0.3, 1.5, 17.6], look: [-0.5, 1.3, 11], fov: 46 },
  ],
  odd: [
    { f: 556, pos: [-1.7, 1.55, 12.9], look: [-0.8, 1.5, 10.75], fov: 42 },
    { f: 591, pos: [-1.5, 1.55, 12.4], look: [-0.8, 1.5, 10.75], fov: 38 },
  ],
  think: [
    { f: 592, pos: [-3.0, 1.45, 11.6], look: [-4.6, 1.55, 8.8], fov: 42 },
    { f: 643, pos: [-3.5, 1.5, 10.9], look: [-4.6, 1.6, 8.8], fov: 38 },
  ],
  kids: [
    { f: 644, pos: [PG[0] + 0.6, 1.0, PG[2] + 8.2], look: [PG[0] + 1.6, 0.8, PG[2] + 2.6], fov: 50 },
    { f: 700, pos: [PG[0] + 1.4, 1.1, PG[2] + 7.8], look: [PG[0] + 1.6, 0.8, PG[2] + 2.6], fov: 48 },
  ],
  class: [
    { f: 701, pos: [-79.4, 1.45, -3.9], look: [-79.2, 0.9, 1.5], fov: 52 },
    { f: 758, pos: [-79.0, 1.35, -3.3], look: [-79.0, 0.9, 1.2], fov: 50 },
    { f: 768, pos: [-78.4, 1.05, -1.3], look: [-78.75, 0.85, 0.7], fov: 44 },
    { f: 831, pos: [-78.5, 1.0, -0.9], look: [-78.75, 0.85, 0.7], fov: 42 },
  ],
  gulp: [
    { f: 832, pos: [-78.3, 1.0, -1.45], look: [-78.75, 0.82, 0.7], fov: 46 },
    { f: 930, pos: [-78.45, 0.98, -1.05], look: [-78.75, 0.82, 0.7], fov: 44 },
  ],
  air: [
    { f: 931, pos: [213.1, 1.0, -11.7], look: [212.0, 1.15, -14], fov: 44 },
    { f: 975, pos: [212.45, 2.15, -13.15], look: [212.0, 1.8, -14], fov: 40 },
    { f: 1035, pos: [212.35, 2.3, -13.0], look: [212.0, 1.95, -14], fov: 42 },
  ],
  breathe: [
    { f: 1036, pos: [-78.0, 1.1, -1.25], look: [-78.65, 0.85, 0.7], fov: 46 },
    { f: 1107, pos: [-78.3, 1.05, -0.95], look: [-78.65, 0.85, 0.7], fov: 44 },
  ],
  finale: [
    { f: 1108, pos: [PG[0] + 0.6, 1.15, PG[2] + 8.6], look: [PG[0], 1.25, PG[2] + 3.6], fov: 46 },
    { f: 1180, pos: [PG[0] + 1.2, 1.35, PG[2] + 9.8], look: [PG[0], 1.3, PG[2] + 3.6], fov: 46 },
    { f: 1273, pos: [PG[0] + 3.0, 7.5, PG[2] + 17.5], look: [PG[0], 0.8, PG[2] + 1.5], fov: 52 },
  ],
};
const keyed = (K, f) => {
  if (f <= K[0].f) return { ...K[0] };
  if (f >= K[K.length - 1].f) return { ...K[K.length - 1] };
  for (let i = 0; i < K.length - 1; i++) if (f >= K[i].f && f <= K[i + 1].f) {
    const t = smooth((f - K[i].f) / (K[i + 1].f - K[i].f)), a = K[i], b = K[i + 1];
    return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll || 0, b.roll || 0, t) };
  }
};
const KICKS = [{ f: HOLE, a: 0.03 }, { f: GULP, a: 0.025 }, { f: 1108, a: 0.02 }];
export const camAt = (f) => {
  const S = shotAt(f); const c = keyed(CAMS[S.id], f);
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 8) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 8); c.look = [c.look[0] + s, c.look[1] + s * 2, c.look[2]]; c.roll = (c.roll || 0) + s * 25; } }
  if (S.id === 'gulp' && f > 860) { const k = 0.006; c.look = [c.look[0] + k * Math.sin(f * 0.9), c.look[1] + k * Math.sin(f * 1.3), c.look[2]]; }
  const fl = (a, n, k) => (f >= a && f < a + n ? k * (1 - (f - a) / n) : 0);
  c.flash = Math.max(fl(HOLE, 5, 0.45), fl(173, 3, 0.15), fl(644, 4, 0.25), fl(931, 4, 0.25), fl(980, 4, 0.15), fl(1108, 5, 0.4));
  return c;
};

// ---------- lens ----------
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => {
  const S = shotAt(f), C = camAt(f);
  switch (S.id) {
    case 'hook': return { focus: dist(C.pos, [-0.6, 1.7, 10.6]), cinf: 8 };
    case 'caps': return { focus: 7, cinf: 5 };
    case 'tip': return { focus: dist(C.pos, [-0.5, 2.1, 10.5]), cinf: 8 };
    case 'bosses': case 'cost': return { focus: dist(C.pos, f > 368 && f < 430 ? [79.8, 0.85, -1.3] : [80.3, 1.3, -2.4]), cinf: 8 };
    case 'macro': return { focus: dist(C.pos, [200, 2.1, 0]), cinf: 12 };
    case 'laugh': return { focus: dist(C.pos, [-0.5, 1.3, 13]), cinf: 5 };
    case 'odd': return { focus: dist(C.pos, ENG), cinf: 9 };
    case 'think': return { focus: dist(C.pos, [-4.6, 1.5, 8.8]), cinf: 10 };
    case 'kids': return { focus: dist(C.pos, [PG[0] + 1, 1, PG[2] + 3]), cinf: 6 };
    case 'class': return { focus: dist(C.pos, HERO), cinf: f < 760 ? 4 : 10 };
    case 'gulp': case 'breathe': return { focus: dist(C.pos, HERO), cinf: 10 };
    case 'air': return { focus: dist(C.pos, [212, 1.75, -14]), cinf: 12 };
    case 'finale': return { focus: dist(C.pos, [PG[0], 1, PG[2] + 3.5]), cinf: f > 1180 ? 2 : 7 };
  }
  return { focus: 10, cinf: 0 };
};

// ---------- the cast (Ricks-style, own designs) ----------
const CAST = {
  eng: { outfit: 'lab', top: '#f4f4f0', pants: '#3b4a66', hat: 'hair', hair: '#3a2a22', glasses: 'round' },
  boss1: { outfit: 'suit', top: '#2e3442', pants: '#262b36', tie: '#b3282d', hat: 'bald', hair: '#d9d4cc', moustache: true },
  boss2: { outfit: 'suit', top: '#4a4038', pants: '#3a322c', tie: '#2a5aa8', hat: 'hair', hair: '#1e1714', glasses: 'round' },
  w1: { outfit: 'overalls', top: '#2f5fa8', pants: '#2f5fa8', hat: 'hardhat', hatCol: '#f5c02e' },
  w2: { outfit: 'overalls', top: '#c4612a', pants: '#3b4a66', hat: 'hardhat', hatCol: '#f2f2ee', moustache: true },
  w3: { outfit: 'overalls', top: '#3f7a46', pants: '#3f4a3a', hat: 'hardhat', hatCol: '#e8762a' },
  kid: { kid: true, outfit: 'tee', top: '#e8503a', pants: '#3a4a7a', hat: 'spiky', hair: '#4a3020' },
  kid2: { kid: true, outfit: 'tee', top: '#3fa0d8', pants: '#5a4a3a', hat: 'pigtails', hair: '#2a1a14', hairStyle: 'pigtails' },
  kid3: { kid: true, outfit: 'hoodie', top: '#f2b630', pants: '#2f3a5a', hat: 'curly', hair: '#1e1714' },
  kid4: { kid: true, outfit: 'tee', top: '#7ac74f', pants: '#3a3a4a', hat: 'hair', hair: '#7a4a22' },
  kid5: { kid: true, outfit: 'school', top: '#b05ad0', pants: '#2a2a3a', hat: 'bun', hair: '#3a2416', hairStyle: 'bun' },
  teacher: { outfit: 'vest', top: '#7a9cc6', pants: '#3a3a4a', hat: 'bun', hair: '#5a3a26', hairStyle: 'bun', glasses: 'round' },
};
const blinkAt = (f, seed) => { const per = 38 + (seed * 17) % 31, ph = (f + seed * 13) % per; return ph < 2 ? 0.5 : ph < 4 ? 1 : 0; };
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
  const amp = o.amp ?? 1.35, ka = o.kid ? 0.82 : 1, kl = o.kid ? 0.68 : 1;
  const v2 = (a, b, k) => [r1((b[0] - a[0]) * k * amp), r1(-(b[1] - a[1]) * k)];
  const chest = P('Spine2'), out = {};
  for (const [side, pre] of [['L', 'Right'], ['R', 'Left']]) {
    if (o.arms === false || o['no' + side]) continue;
    const kA = 72 * ka / len(pre + 'Arm', pre + 'ForeArm'), sh = P(pre + 'Arm'), el = P(pre + 'ForeArm'), hd = P(pre + 'Hand');
    out[side] = { mo: [v2(sh, el, kA), v2(el, hd, kA)], front: hd[2] - chest[2] > 8 };
  }
  const hips = P('Hips'), kL = 128 * kl / len('LeftUpLeg', 'LeftLeg');
  const legs = o.legs === false ? null : ['Right', 'Left'].map((pre) => { const h = P(pre + 'UpLeg'), k = P(pre + 'Leg'), f = P(pre + 'Foot'); return [v2(h, k, kL), v2(k, f, kL)]; });
  const rest = o.rest ?? 97, rx = Math.max(-30, Math.min(30, (hips[0] - F0[0][0]) * 2.6));
  const nk = P('Neck'), hd = P('Head'), lean = Math.atan2(chest[0] - hips[0], chest[1] - hips[1]) * 57.3;
  out.mo = { root: [r1(rx), r1(o.legs === false ? 0 : -(hips[1] - rest) * 3.0 * kl)], lean: r1(lean * 0.5), legs };
  out.headTilt = r1((Math.atan2(hd[0] - nk[0], hd[1] - nk[1]) * 57.3) * 0.8);
  return out;
};
const THROAT = { L: { mo: [[-20, 38], [62, -92]], front: true }, R: { mo: [[20, 38], [-62, -92]], front: true } };

export const actorsAt = (f, T) => {
  const S = shotAt(f), out = [];
  const tint = S.light === 'golden' || S.light === 'hallGold' ? '#ffe6cc' : '#ffffff';
  const A = (who, opts, pos, extra = {}) => out.push(K(T, who, { blink: blinkAt(f, who.length * 7 + (extra.seed || 0)), ...opts }, pos, { tint, ...extra }));
  const kid = (who, opts, pos, extra = {}) => A(who, opts, pos, { cs: 1.05, ...extra });
  const km = (clip, t, o = {}) => mo(clip, t, { kid: true, ...o });
  switch (S.id) {
    case 'hook': {
      A('eng', { expr: 'beam', ...mo('Pointing', f + 20, { noR: true }), R: 'up', look: 0.5, talk: talk(f, 4, 30) }, ENG);
      break;
    }
    case 'caps': break;
    case 'tip': {
      const after = f >= HOLE;
      A('eng', { expr: after ? 'laugh' : f > 118 ? 'sly' : 'think', ...(after ? mo('Victory', f - HOLE, { once: true }) : { ...mo('Thinking', f - 98, { noR: true }), R: 'up' }), look: 0.5, talk: talk(f, 146, 170) }, ENG);
      if (f > 150) { A('w1', { expr: 'shock', ...mo('Surprised', f - 150, { once: true }), look: -0.3 }, [2.4, 0, 8.6]); A('w3', { expr: 'nervous', ...mo('Looking_Around', f - 150), look: -0.4 }, [3.6, 0, 7.4]); }
      break;
    }
    case 'bosses': {
      A('boss1', { expr: f < 212 ? 'stern' : 'angry', ...mo(f < 240 ? 'Disappointed' : 'Talking_2', f - 173), look: 0.2, talk: talk(f, 238, 283) }, [79.75, 0, -2.45]);
      A('boss2', { expr: f < 205 ? 'neutral' : 'angry', ...mo('Shrugging', f - 180), look: -0.4, talk: talk(f, 190, 230) }, [80.65, 0, -2.6]);
      break;
    }
    case 'macro': break;
    case 'cost': {
      const shocked = f >= 440;
      A('boss1', { expr: shocked ? 'shock' : 'think', ...(shocked ? mo('Surprised', f - 440, { once: true }) : { ...mo('Thinking', f - 368, { noR: true }), R: 'chin' }), look: 0.1 }, [79.75, 0, -2.45]);
      break;
    }
    case 'laugh': case 'odd': {
      A('eng', { expr: f < 556 ? 'nervous' : 'bored', ...mo('Sad_Idle', f - 481), look: 0.2 }, ENG);
      A('w1', { expr: 'laugh', ...mo('Laughing', f - 481), look: -0.5, talk: talk(f, 575, 591) }, [0.3, 0, 13.9]);
      A('w2', { expr: 'laugh', ...mo('Pointing', f - 470, { noL: true }), L: 'hip', look: -0.6, talk: talk(f, 500, 560) }, [-1.5, 0, 13.6], { flip: true });
      A('w3', { expr: 'laugh', ...mo('Laughing', f - 440), look: -0.4 }, [0.6, 0, 12.4]);
      break;
    }
    case 'think': {
      A('eng', { expr: f < 630 ? 'think' : 'smile', ...mo('Thinking', f - 592, { noL: true }), L: 'chin', look: -0.4 }, [-4.6, 0, 8.8]);
      break;
    }
    case 'kids': {
      const ang = f * 0.045; // riding the merry-go-round
      [[0, 'kid2'], [2.1, 'kid4']].forEach(([a0, who]) => { const a = -(ang + a0); kid(who, { expr: 'beam', ...km('Cheering', f + a0 * 20, { legs: false }), look: 0.3 }, [PG[0] + 2.5 + Math.cos(a) * 1.1, 0.35, PG[2] + 2.5 + Math.sin(a) * 1.1], { ground: 0.35 }); });
      kid('kid', { expr: 'laugh', ...km('Walking', f * 1.6), look: 0.4 }, [PG[0] - 0.6 + (f - 644) * 0.03, 0, PG[2] + 4.9]);
      kid('kid3', { expr: 'grin', ...km('Joyful_Jump', f - 644), look: -0.3 }, [PG[0] + 0.4, 0, PG[2] + 3.6]);
      break;
    }
    case 'class': case 'gulp': case 'breathe': {
      const hero = HERO;
      const mates = [[-84, -2.4, 'kid2'], [-77, -2.4, 'kid3'], [-84, 3.6, 'kid4'], [-77, 0.6, 'kid5'], [-80.5, 3.6, 'kid2'], [-84, 0.6, 'kid3'], [-77, 3.6, 'kid4'], [-80.5, -2.4, 'kid5']];
      const panic = S.id === 'gulp' && f > 870, calm = S.id === 'breathe';
      mates.forEach(([x, z, who], i) => kid(who, { expr: panic ? 'shock' : calm ? 'smile' : i % 2 ? 'smile' : 'neutral', ...(panic ? km('Surprised', f - 870 - i * 3, { once: true, legs: false }) : km(i % 3 ? 'Happy_Idle' : 'Talking', f + i * 23, { legs: false })), look: (x < -80.5 ? 0.4 : -0.4) }, [x, 0, z + 0.35], { seed: i }));
      if (S.id === 'class') {
        const chew = f > 770;
        kid('kid', { expr: chew ? 'smirk' : 'grin', ...km('Happy_Idle', f - 701, { noR: true, legs: false }), R: chew ? 'mouth' : 'hold', propR: chew ? null : 'pencap', over: chew ? ['pencap', 30, 62, 0.9] : null, talk: chew ? Math.floor(f / 5) % 2 : 0, look: -0.2 }, [hero[0], 0, hero[2]]);
      } else if (S.id === 'gulp') {
        const t = f - GULP;
        kid('kid', { expr: t < 10 ? 'shock' : 'nervous', ...(t < 26 ? { L: 'hang', R: 'mouth' } : THROAT), look: 0, squash: t < 10 ? 0.08 * Math.sin(t * 0.6) : 0, headTilt: t > 30 ? 6 * Math.sin(f * 0.5) : 0 }, [hero[0], 0, hero[2]]);
        if (f > 880) A('teacher', { expr: 'shock', ...mo('Walking', f * 1.5, { noR: true }), R: 'point', look: 0.6 }, [lerp(-76.2, -77.7, smooth(ramp(f, 880, 925))), 0, 1.5]);
      } else {
        const t = f - 1036;
        kid('kid', { expr: t < 18 ? 'nervous' : t < 45 ? 'smile' : 'beam', ...(t < 18 ? THROAT : km('Happy', t - 18, { legs: false })), look: 0.3, talk: t > 20 && t < 60 ? Math.floor(f / 6) % 2 : 0 }, [hero[0], 0, hero[2]]);
        A('teacher', { expr: t < 30 ? 'nervous' : 'smile', ...mo('Happy_Idle', t), look: 0.4 }, [-77.7, 0, 1.5]);
      }
      break;
    }
    case 'finale': {
      const t = f - 1108;
      kid('kid', { expr: 'laugh', ...km('Joyful_Jump', t), look: 0.2 }, [PG[0] - 0.9, 0, PG[2] + 3.6]);
      kid('kid2', { expr: 'beam', ...km('Cheering', t + 20), look: 0.3 }, [PG[0] + 0.9, 0, PG[2] + 3.2]);
      kid('kid3', { expr: 'grin', ...km('Standing_Cheering', t + 40), look: -0.2 }, [PG[0] - 2.4, 0, PG[2] + 2.0]);
      kid('kid5', { expr: 'beam', ...km('Excited', t + 10), look: 0.2 }, [PG[0] + 2.6, 0, PG[2] + 1.8]);
      A('eng', { expr: t < 60 ? 'smile' : 'beam', ...mo('Standing_Thumbs_Up', t), look: -0.3 }, [PG[0] + 0.2, 0, PG[2] + 0.6]);
      A('teacher', { expr: 'smile', ...mo('Standing_Clap', t + 15), look: 0.3 }, [PG[0] - 4.6, 0, PG[2] + 0.4]);
      break;
    }
  }
  return out;
};

// ---------- 2D effects ----------
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
const q = (x, n = 2) => Math.round(x * 10 ** n) / 10 ** n;
export const fxAt = (f, T) => {
  const S = shotAt(f), out = [];
  if (S.id === 'tip' && f >= HOLE && f < HOLE + 16) { const t = q((f - HOLE) / 16); out.push(FX('pop' + t, (p) => { p.g.save(); p.g.translate(0, 450); T.fxBurst(p, t, '#fff3b0', 12, 30, 200); p.g.restore(); }, [0, 1.6, 10.2], 0.6)); }
  if (S.id === 'tip' && f >= HOLE + 6 && f < HOLE + 36) { const t = q(((f - HOLE - 6) / 30) % 1); out.push(FX('st' + t, (p) => T.fxStars(p, t), [-0.8, 1.85, 10.75], 0.4)); }
  if (S.id === 'laugh' || S.id === 'odd') for (let i = 0; i < 2; i++) { const t = q(((f + i * 15) % 30) / 30); out.push(FX('ha' + i + t, (p) => T.fxBurst(p, t, '#ffe28a', 8, 20, 90), [[0.3, 2.1, 13.9], [0.6, 2.1, 12.4]][i], 0.5)); }
  if (S.id === 'cost' && f >= 425) for (let i = 0; i < 10; i++) { const fi = 425 + i * 4; if (f < fi || f >= fi + 10) continue; const t = q((f - fi) / 10); out.push(FX('cash' + i + t, (p) => { p.g.save(); p.g.translate(0, 480); T.fxPuff(p, t); p.g.restore(); }, [79.45 + (i % 3) * 0.33, 0.8, -1.05 - Math.floor(i / 3) * 0.24], 0.2)); }
  if (S.id === 'gulp' && f >= GULP && f < GULP + 12) { const t = q((f - GULP) / 12); out.push(FX('g' + t, (p) => { p.g.save(); p.g.translate(0, 450); T.fxBurst(p, t, '#ffffff', 10, 30, 150); p.g.restore(); }, [-78.75, 0.95, 0.75], 0.35)); }
  if (S.id === 'breathe') for (let i = 0; i < 3; i++) { const a = 1052 + i * 18; if (f < a || f >= a + 16) continue; const t = q((f - a) / 16); out.push(FX('br' + t, (p) => { p.g.save(); p.g.translate(200, 460); T.fxPuff(p, t); p.g.restore(); }, [-78.62, 0.72, 0.68], 0.3)); }
  if (S.id === 'air' && f >= 960) for (let i = 0; i < 3; i++) { const t = q(((f + i * 10) % 30) / 30); out.push(FX('ring' + i + t, (p) => T.fxRing(p, t), [212, 1.72 + t * 0.15, -14], 0.12, { order: 6 })); }
  if (S.id === 'finale' && f > 1150) for (let i = 0; i < 2; i++) { const t = q(((f + i * 20) % 40) / 40); out.push(FX('fs' + i + t, (p) => T.fxStars(p, t), [[-0.9, 2.0, 113.6], [0.9, 2.0, 113.2]][i], 0.45)); }
  return out;
};
