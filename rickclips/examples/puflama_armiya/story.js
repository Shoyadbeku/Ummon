// Shot plan for "Puflama armiya" (the inflatable decoy army), timed to voice_raw.wav (42.98 s, 30 fps).
// Word start frames (whisper): U 0, chegarasiga 25, to'rt 61, kishi 77, ko'tarib 85, tanklarni 112 | Askarlar 151, kulishdi 206 |
// chunki 221, temirdan 246, puflanadigan 299, kauchukdan 325 | Bitta 367, igna 390, shar kabi 419, yorilib 440 |
// Ustiga 473, yuk 502, mashinalariga 517, ulkan 536, karnaylar 554, tunda 592, ovozini 625 | Hamma 678, befoyda 706, o'yin 727 |
// Lekin 751, razvedkasi 793, uzoqdan 812, yuzlab 828, tanklarni 853, shovqinini 881, ulkan 940, armiya 959, ishondi 985 |
// Ular 1010, kuchini 1049, bo'sh maydonga 1059 | Haqiqiy 1120, qo'shin 1135, boshqa 1156, qarshiliksiz 1216, jangni 1246, yutib 1267.
export const FPS = 30, TOTAL = 1290;
export const SHOTS = [
  { id: 'hook', a: 0, b: 150, light: 'day' },
  { id: 'laugh', a: 151, b: 220, light: 'day' },
  { id: 'inflate', a: 221, b: 366, light: 'day' },
  { id: 'pop', a: 367, b: 472, light: 'day' },
  { id: 'speakers', a: 473, b: 591, light: 'day' },
  { id: 'night', a: 592, b: 677, light: 'night' },
  { id: 'useless', a: 678, b: 750, light: 'night' },
  { id: 'scout', a: 751, b: 850, light: 'dawn' },
  { id: 'pov', a: 851, b: 930, light: 'dawn' },
  { id: 'call', a: 931, b: 1009, light: 'dawn' },
  { id: 'strike', a: 1010, b: 1119, light: 'day' },
  { id: 'army', a: 1120, b: 1289, light: 'golden' },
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

// ---------- lights ----------
export const LIGHTS = {
  day: { az: 130, el: 50, sky: '#c4d6f2', ground: '#8a8262', hemi: 1.15, sun: '#fff1dc', sunI: 2.5, fog: '#cfe0f2', fogNear: 140, fogFar: 1500,
    skyTop: '#3f80d4', skyHor: '#c3daf2', sat: 1.1, vig: 0.2, shadowExt: 34 },
  night: { az: 60, el: 38, sky: '#4a5f95', ground: '#2a2a3a', hemi: 0.95, sun: '#a9bdff', sunI: 1.05, fog: '#1f2b4a', fogNear: 60, fogFar: 700,
    skyTop: '#0d1630', skyHor: '#2c3e6c', sunDisc: '#f4f1d8', sunSize: 0.0016, sat: 1.0, vig: 0.34, shadowExt: 30, night: 1, gain: '#dfe6ff' },
  dawn: { az: 250, el: 12, sky: '#b6a6d0', ground: '#6a5048', hemi: 1.05, sun: '#ffc08a', sunI: 2.6, fog: '#f2cfae', fogNear: 120, fogFar: 1400,
    skyTop: '#7d8cc4', skyHor: '#ffcf9c', sunDisc: '#fff0c8', sunSize: 0.003, sat: 1.1, gain: '#fff3e6', vig: 0.24, shadowExt: 30 },
  golden: { az: 200, el: 16, sky: '#a99ac8', ground: '#6a4c40', hemi: 1.05, sun: '#ffbf7a', sunI: 2.8, fog: '#f0c49a', fogNear: 120, fogFar: 1300,
    skyTop: '#6f78b8', skyHor: '#ffc88a', sunDisc: '#fff0c8', sunSize: 0.003, sat: 1.12, gain: '#fff2e2', vig: 0.26, shadowExt: 34 },
};
export const lightFor = (S, f) => {
  const L = { ...LIGHTS[S.light] };
  if (S.id === 'speakers' && f > 556) { const t = smooth(ramp(f, 556, 591)), D = LIGHTS.golden; for (const k of ['hemi', 'sunI', 'el']) L[k] = lerp(L[k], D[k], t); if (t > 0.5) Object.assign(L, { sky: D.sky, ground: D.ground, fog: D.fog, skyTop: D.skyTop, skyHor: D.skyHor, sun: D.sun, gain: D.gain, az: D.az }); }
  if (S.id === 'strike') { L.fog = '#d9d2c4'; L.fogNear = 60; L.fogFar = 700; L.shadowExt = 80; }
  if (S.id === 'pov') L.shadowExt = 90;
  if (S.id === 'army') L.shadowExt = 40;
  return L;
};

// ---------- the decoy field, bombs, bombers ----------
export const DECOYS = (() => { const r = rng(7), out = [];
  for (let z = -24; z >= -76; z -= 12.5) for (let x = -60; x <= 60; x += 11) { const px = x + (r() - 0.5) * 4, pz = z + (r() - 0.5) * 4;
    if ([[-34, -44], [38, -52], [2, -78]].some(([a, b]) => Math.hypot(a - px, b - pz) < 8)) continue; out.push([px, pz, (r() - 0.5) * 0.6 + (r() < 0.3 ? Math.PI : 0)]); }
  return out; })();
export const EXPLO = (() => { const r = rng(19), out = [];
  for (let i = 0; i < 16; i++) { const d = DECOYS[Math.floor(r() * DECOYS.length)]; out.push({ f: 1036 + Math.floor(i * 4.6 + r() * 3), x: d[0] + (r() - 0.5) * 3, z: d[1] + (r() - 0.5) * 3 }); }
  return out; })();
export const bomberAt = (f, i) => {
  const on = f >= 1010 && f <= 1119, off = [[0, 0, 0], [-20, 4, 16], [20, 2, 12]][i];
  return { on, pos: [6 + off[0], 44 + off[1], 150 + off[2] - 3.4 * (f - 1010)], bank: 0.03 * Math.sin(f * 0.05 + i) };
};
export const POP = 425;

// ---------- world state ----------
const CARRY_X = (f) => -16 + f * 0.055;
export const worldAt = (f) => {
  const S = shotAt(f), W = { inflate: 1, pop: 0, blast: 0, carry: null, army: null };
  if (f <= 230) { const bob = 0.06 * Math.abs(Math.sin(f * 0.22)); W.carry = { pos: [CARRY_X(f), 1.98 + bob, 14], yaw: Math.PI / 2, roll: 0.02 * Math.sin(f * 0.11) }; }
  if (f < 290) W.inflate = 0.12; else if (f < 360) W.inflate = 0.12 + 0.88 * back(ramp(f, 290, 352), 1.4);
  if (S.id === 'pop' || f > 472) W.pop = f < POP ? 0 : easeOut(ramp(f, POP, POP + 12));
  if (f > 472) W.pop = 1;
  if (S.id === 'night') W.blast = 1;
  if (S.id === 'pov' || S.id === 'call') W.blast = 0.6;
  if (S.id === 'army') W.army = -10 + (f - 1120) * 0.32;
  return W;
};

// ---------- cameras ----------
const C0 = (f) => CARRY_X(f);
const CAMS = {
  laugh: [
    { f: 151, pos: [-16.6, 1.55, -3.2], look: [-12.6, 1.75, 6], fov: 48 },
    { f: 220, pos: [-16.0, 1.55, -2.2], look: [-12.6, 1.75, 6], fov: 45 },
  ],
  inflate: [
    { f: 221, pos: [-6.6, 0.9, -3.2], look: [-6.0, 0.8, 4], fov: 48 },
    { f: 290, pos: [-6.6, 1.0, -3.4], look: [-6.0, 0.9, 4], fov: 48 },
    { f: 366, pos: [-6.7, 1.3, -4.0], look: [-6.0, 1.4, 4], fov: 50 },
  ],
  pop: [
    { f: 367, pos: [-6.4, 1.5, -4.6], look: [-6.0, 1.1, 3.6], fov: 50 },
    { f: 420, pos: [-6.4, 1.4, -4.0], look: [-6.0, 1.1, 3.6], fov: 46 },
    { f: 472, pos: [-6.5, 1.6, -4.8], look: [-6.0, 0.9, 3.6], fov: 50 },
  ],
  speakers: [
    { f: 473, pos: [9.0, 2.0, 13.0], look: [4.4, 2.6, 2.4], fov: 48 },
    { f: 540, pos: [7.6, 2.3, 11.0], look: [4.3, 2.9, 2.5], fov: 42 },
    { f: 591, pos: [7.0, 2.5, 10.5], look: [4.2, 3.1, 2.6], fov: 40 },
  ],
  night: [
    { f: 592, pos: [8.5, 1.7, 12.5], look: [4.4, 2.8, 2.6], fov: 50 },
    { f: 677, pos: [8.1, 1.8, 11.6], look: [4.4, 2.9, 2.6], fov: 46 },
  ],
  useless: [
    { f: 678, pos: [-14.4, 1.35, -4.4], look: [-18.0, 1.25, 2.4], fov: 42 },
    { f: 750, pos: [-14.8, 1.35, -3.6], look: [-18.0, 1.25, 2.4], fov: 38 },
  ],
  scout: [
    { f: 751, pos: [19.0, 7.5, 74.4], look: [20.0, 8.1, 80.5], fov: 40 },
    { f: 850, pos: [19.3, 7.7, 75.6], look: [20.0, 8.2, 80.5], fov: 34 },
  ],
  pov: [
    { f: 851, pos: [20, 12.5, 76], look: [-16, 1.2, -42], fov: 15 },
    { f: 930, pos: [20, 12.5, 76], look: [22, 1.2, -50], fov: 13 },
  ],
  call: [
    { f: 931, pos: [17.8, 7.9, 76.2], look: [20.0, 8.2, 80.5], fov: 36 },
    { f: 1009, pos: [18.4, 8.0, 77.2], look: [20.0, 8.3, 80.5], fov: 30 },
  ],
  strike: [
    { f: 1010, pos: [-16, 2.0, -104], look: [-4, 18, -40], fov: 52 },
    { f: 1044, pos: [-18, 10, -112], look: [-2, 3, -50], fov: 48 },
    { f: 1119, pos: [-16, 13, -118], look: [0, 1.5, -50], fov: 50 },
  ],
  army: [
    { f: 1120, pos: [228, 1.3, 40], look: [220.5, 2.2, 10], fov: 42 },
    { f: 1230, pos: [228.5, 1.5, 44], look: [221.5, 2.2, 24], fov: 46 },
    { f: 1289, pos: [229.5, 1.9, 46], look: [223.6, 1.9, 37], fov: 40 },
  ],
};
const KICKS = [{ f: POP, a: 0.05 }, { f: 1040, a: 0.03 }, { f: 1062, a: 0.04 }, { f: 1084, a: 0.035 }, { f: 1101, a: 0.03 }];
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
  if (S.id === 'hook') { // low under the carried tank, then rising to show the border
    const x = C0(f), t = smooth(ramp(f, 70, 150));
    c = { pos: lerp3([x + 4.6, 0.55, 10.4], [x + 7.5, 3.4, 4.0], t), look: lerp3([x - 0.4, 2.15, 14], [x + 3, 2.0, 20], t), fov: lerp(40, 46, t), roll: lerp(-3, 0, t) };
  } else c = keyed(CAMS[S.id], f);
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 7) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 7); c.look = [c.look[0], c.look[1] + s * 3, c.look[2] + s * 2]; c.roll = (c.roll || 0) + s * 20; } }
  const fl = (a, n, k) => (f >= a && f < a + n ? k * (1 - (f - a) / n) : 0);
  c.flash = Math.max(fl(151, 3, 0.25), fl(POP, 4, 0.6), fl(592, 4, 0.3), fl(751, 4, 0.3), fl(1010, 4, 0.35), fl(1120, 5, 0.5), ...EXPLO.map((e) => fl(e.f, 3, 0.18)));
  if (S.id === 'pov') c.shadowAt = [0, 0, -50];
  if (S.id === 'strike') c.shadowAt = [0, 0, -50];
  if (S.id === 'army') c.shadowAt = [221, 0, 22];
  return c;
};

// ---------- lens ----------
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => {
  const S = shotAt(f), C = camAt(f);
  switch (S.id) {
    case 'hook': return { focus: dist(C.pos, [C0(f), 1.7, 14]), cinf: lerp(10, 0, smooth(ramp(f, 80, 140))) };
    case 'laugh': return { focus: dist(C.pos, [-13.8, 1.6, 4]), cinf: 10 };
    case 'inflate': return { focus: dist(C.pos, [-6.4, 0.8, 3.4]), cinf: 10 };
    case 'pop': return { focus: dist(C.pos, [-5.6, 1.2, 2.6]), cinf: 10 };
    case 'speakers': return { focus: dist(C.pos, [6, 3, 1.8]), cinf: 8 };
    case 'night': return { focus: dist(C.pos, [7.6, 1.8, 5.6]), cinf: 8 };
    case 'useless': return { focus: dist(C.pos, [-18, 1.4, 1.2]), cinf: 10 };
    case 'scout': case 'call': return { focus: dist(C.pos, [20, 8.2, 80.5]), cinf: 12 };
    case 'pov': return { focus: 120, cinf: 0 };
    case 'strike': return { focus: 60, cinf: 0 };
    case 'army': return { focus: f > 1230 ? dist(C.pos, [224.5, 1.6, 37]) : 30, cinf: f > 1230 ? 10 : 0 };
  }
  return { focus: 10, cinf: 0 };
};

// ---------- the cast (Ricks-style, our own designs) ----------
const CAST = {
  boss: { outfit: 'army', top: '#55603a', pants: '#4a5233', hat: 'cap', hatCol: '#4a5532', moustache: true, badge: '#c23b30' },
  ali: { outfit: 'army', top: '#6f7a45', hat: 'helmet', hatCol: '#5e6b3a' },
  vali: { outfit: 'army', top: '#727d48', hat: 'helmet', hatCol: '#56633a', glasses: 'round' },
  sami: { outfit: 'army', top: '#6a7542', hat: 'helmet', hatCol: '#606d3c', moustache: true, net: true },
  kim: { outfit: 'army', top: '#78824c', hat: 'helmet', hatCol: '#5a6738' },
  scout: { outfit: 'army', top: '#6b6f78', pants: '#4f535b', hat: 'helmet', hatCol: '#5a5e66', belt: '#2e2f33' },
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
const EARS = { L: { mo: [[-70, -44], [4, -76]], front: true }, R: { mo: [[70, -44], [-4, -76]], front: true } };
const CARRY = { L: 'up', R: 'up' };

export const actorsAt = (f, T) => {
  const S = shotAt(f), out = [];
  const tint = S.light === 'golden' || S.light === 'dawn' ? '#ffe6cc' : S.light === 'night' ? '#b9c6ee' : '#ffffff';
  const A = (who, opts, pos, extra = {}) => out.push(K(T, who, { blink: blinkAt(f, who.length * 7), ...opts }, pos, { tint, ...extra }));
  const carriers = (x) => { const w = mo('Walking', f, { arms: false, amp: 1 });
    A('ali', { expr: 'grin', ...w, ...CARRY }, [x - 2.0, 0, 15.25]); A('vali', { expr: 'smile', ...mo('Walking', f + 11, { arms: false, amp: 1 }), ...CARRY }, [x + 2.0, 0, 15.25]);
    A('sami', { expr: 'beam', ...mo('Walking', f + 21, { arms: false, amp: 1 }), ...CARRY }, [x - 2.0, 0, 12.75]); A('kim', { expr: 'grin', ...mo('Walking', f + 31, { arms: false, amp: 1 }), ...CARRY }, [x + 2.0, 0, 12.75]); };
  switch (S.id) {
    case 'hook': {
      const x = C0(f); carriers(x);
      A('boss', { expr: f < 70 ? 'smugsmile' : 'sly', ...mo('Walking', f + 5, { noR: true }), R: f > 60 ? 'point' : 'hang', look: 0.4 }, [x + 6.2, 0, 13.4]);
      break;
    }
    case 'laugh': {
      carriers(C0(f));
      const lg = (who, off, pos, e = 'laugh') => A(who, { expr: e, ...mo('Laughing', f - 151 + off), look: 0.5, talk: talk(f, 160 + off, 214) }, pos);
      { const cp = [-16.3, 1.55, -2.7], lk = [-12.6, 1.75, 6]; lg('ali', 0, rel(cp, lk, 6, -0.85)); lg('vali', 40, rel(cp, lk, 6.6, 0.05)); lg('kim', 80, rel(cp, lk, 6, 0.9)); }
      break;
    }
    case 'inflate': {
      const pump = Math.floor(f / 7) % 2;
      A('sami', { expr: f < 290 ? 'stern' : f < 352 ? 'shock' : 'beam', L: pump ? 'hold' : 'holdUp', R: pump ? 'hold' : 'holdUp', propR: 'pump', look: 0.6, squash: pump ? 0.04 : 0 }, rel([-6.6, 1, -3.4], [-6, 0.9, 4], 4.4, -0.8));
      if (f > 300) A('boss', { expr: 'smugsmile', ...mo('Standing_Thumbs_Up', f - 300), look: 0.3 }, rel([-6.6, 1, -3.4], [-6, 0.9, 4], 4.6, 0.85));
      break;
    }
    case 'pop': {
      const walkIn = smooth(ramp(f, 367, 400)), poked = f >= POP;
      A('kim', { expr: poked ? 'shock' : f > 400 ? 'sly' : 'smirk', ...(poked ? mo('Surprised', f - POP, { once: true }) : { ...mo('Walking', f, { noR: true }), R: f > 396 ? 'point' : 'hold' }), propR: poked ? null : 'needle', look: -0.6 }, rel([-6.4, 1.4, -4.4], [-6, 1.1, 3.6], lerp(4.6, 5.0, walkIn), lerp(2.2, 0.8, walkIn)), { flip: true });
      A('sami', { expr: poked ? 'shock' : 'beam', ...(poked ? mo('Surprised', f - POP - 4, { once: true }) : mo('Happy_Idle', f - 367)), look: 0.5 }, rel([-6.4, 1.4, -4.4], [-6, 1.1, 3.6], 4.9, -0.8));
      break;
    }
    case 'speakers': {
      A('ali', { expr: 'stern', L: 'holdUp', R: Math.floor(f / 5) % 2 ? 'holdUp' : 'up', propR: 'wrench', look: -0.3 }, [2.5, 1.62, 1.4], { ground: 1.62 });
      A('boss', { expr: f < 550 ? 'smirk' : 'smugsmile', ...mo('Pointing', f - 473), look: -0.5, talk: talk(f, 500, 540) }, rel([7.6, 2.3, 11], [4.3, 2.9, 2.5], 3.6, 0.7));
      break;
    }
    case 'night': {
      A('vali', { expr: 'shock', ...mo('Sad_Idle', f - 592, { arms: false }), ...EARS, look: 0.2 }, rel([8.5, 1.7, 12.5], [4.4, 2.8, 2.6], 4.2, -0.7));
      A('kim', { expr: 'nervous', ...mo('Disappointed', f - 592, { arms: false }), ...EARS, look: -0.2 }, rel([8.5, 1.7, 12.5], [4.4, 2.8, 2.6], 4.6, 0.75));
      break;
    }
    case 'useless': {
      A('ali', { expr: 'bored', ...mo('Shrugging', (f - 678) * 0.8), look: 0.3, talk: talk(f, 700, 730) }, rel([-14.6, 1.35, -4], [-18, 1.25, 2.4], 5, -0.7));
      A('sami', { expr: 'sleepy', ...mo('Sad_Idle', f - 678), look: -0.3 }, rel([-14.6, 1.35, -4], [-18, 1.25, 2.4], 5, 0.7));
      break;
    }
    case 'scout': case 'call': {
      const call = S.id === 'call', Ys = 6.95;
      A('scout', call ? { expr: f < 960 ? 'shock' : 'nervous', ...mo('Talking_2', f - 931, { noR: true }), R: { mo: [[50, -40], [-20, -80]], front: true }, over: ['handset', 70, 40, 1.5], talk: talk(f, 936, 1006), look: 0.2 }
        : { expr: f < 812 ? 'sly' : 'think', L: { mo: [[-37, -62], [65, -42]], front: true }, R: { mo: [[37, -62], [-65, -42]], front: true }, over: ['binoculars', 0, 18, 2.4], look: 0, ...mo('Looking_Around', f - 751, { arms: false }) }, [20, Ys, 80.5], { ground: Ys });
      break;
    }
    case 'army': {
      const W = worldAt(f);
      [2, 5, 8].forEach((i, k) => { const z = W.army - i * 13 - 1.5; A(['ali', 'vali', 'kim'][k], { expr: 'beam', ...mo(k % 2 ? 'Cheering' : 'Standing_Cheering', f + k * 30, { legs: false }), look: 0.5 }, [220 + (i % 2 ? 1.6 : -1.6), 1.7, z], { ground: 1.7, blob: false }); });
      [0, 3, 6].forEach((i, k) => { const z = W.army - i * 13 + 0.5; A(['sami', 'ali', 'vali'][k], { expr: 'grin', L: 'wave', R: 'hang', look: 0.5 }, [220 + (i % 2 ? 1.6 : -1.6), 2.3, z], { ground: 2.3, blob: false, s: 0.9 }); });
      if (f > 1200) A('boss', { expr: f < 1250 ? 'smugsmile' : 'laugh', ...(f < 1250 ? mo('Standing_Thumbs_Up', f - 1200) : mo('Laughing', f - 1250)), look: -0.4 }, [224.6, 0, 37.2]);
      break;
    }
  }
  return out;
};

// ---------- 2D effects ----------
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
const boom = (T, t) => (p) => { const g = p.g; g.save(); g.translate(0, 400); g.scale(1.2, 1.2);
  if (t < 0.7) T.fxBurst(p, t / 0.7, '#ffb347', 12, 50, 240); if (t < 0.5) T.fxBurst(p, t / 0.5, '#fff1a8', 9, 30, 150); g.restore();
  g.save(); g.translate(60, 450); g.scale(1.6, 1.6); T.fxPuff(p, Math.min(1, t * 0.9)); g.restore(); };
export const fxAt = (f, T) => {
  const S = shotAt(f), out = [];
  if (S.id === 'pop' && f >= POP && f < POP + 18) { const t = q((f - POP) / 18); out.push(FX('pop' + t, (p) => { p.g.save(); p.g.translate(0, 450); p.g.scale(1.2, 1.2); T.fxBurst(p, t, '#fff3b0', 12, 40, 240); p.g.restore(); }, [-6, 0.4, 4.2], 1.4)); out.push(FX('puffP' + t, (p) => { p.g.translate(150, 700); p.g.scale(1.4, 1.4); T.fxPuff(p, t); }, [-6, 0, 4.4], 1.6)); }
  if (S.id === 'pop' && f >= POP + 6 && f < POP + 30) { const t = q(((f - POP - 6) / 24) % 1, 2); out.push(FX('starsK' + t, (p) => T.fxStars(p, t), [-3.4, 1.9, 1.2], 0.6)); }
  if (S.id === 'inflate' && f >= 344 && f < 362) { const t = q((f - 344) / 18); out.push(FX('ding' + t, (p) => T.fxStars(p, t), [-6.2, 2.4, 4], 0.9)); }
  if (S.id === 'night' || S.id === 'pov' || S.id === 'call') { // sound rings from the horns
    const srcs = S.id === 'night' ? [[5.1, 3.2, 3.4], [3.7, 3.7, 3.4], [4.35, 4.65, 3.4]] : [[-34, 4, -44], [38, 4, -52], [2, 4, -78], [6, 4, 2]];
    srcs.forEach((sp, i) => { const t = q(((f + i * 9) % 24) / 24, 2); out.push(FX('ring' + t, (p) => T.fxRing(p, t), sp, S.id === 'night' ? 2.2 : 9, { order: 6 })); });
  }
  if (S.id === 'strike') for (const e of EXPLO) { if (f < e.f || f >= e.f + 26) continue; const t = q((f - e.f) / 26); out.push(FX('boom' + t, boom(T, t), [e.x, 0, e.z], 15, { order: 6 })); }
  if (S.id === 'pov') { // binocular mask glued in front of the lens
    const C = camAt(f), d = [C.look[0] - C.pos[0], C.look[1] - C.pos[1], C.look[2] - C.pos[2]], L = Math.hypot(...d), u = d.map((v) => v / L), s = 0.16, at = C.pos.map((v, i) => v + u[i] * 0.5);
    out.push(FX('bino', (p) => { const g = p.g; g.beginPath(); g.rect(-50, -50, 700, 1100); g.fillStyle = '#0a0a0e'; g.fill(); g.globalCompositeOperation = 'destination-out'; g.beginPath(); for (const cx of [222, 378]) { g.moveTo(cx + 120, 500); g.arc(cx, 500, 120, 0, Math.PI * 2); } g.fill(); g.globalCompositeOperation = 'source-over'; }, [at[0], at[1] - 0.475 * 2.25 * s, at[2]], s, { order: 9 }));
  }
  return out;
};
