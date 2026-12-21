// Shot plan for "Eshkak" (the wooden-oar duel), timed to voice_raw.wav (39.67 s, 30 fps).
// Word start frames (whisper): U 0, qilichboz 49, jangga 74 | haqiqiy 94, yog'och 134, eshkak 152, ko'tarib 169 | Raqibi 194, uzun 236, o'tkir 263, po'lat 278 |
// U 322, eshkakni 331, haqorat 356, g'azablandi 387 | Tomoshabinlar 409, uch 457, soniyada 470, kulishdi 515 | Ustiga 529, ataylab 580, uch soat 599, kechikib 617 |
// Raqibi 644, asabdan 679, muvozanatini 711 | quyosh 749, ko'ziga 807 | Jang 848, eshkak 920, raqibning 932, po'lat 962 | bir necha 983, uzunroq 1027 |
// Raqibi 1054, yaqinlashib 1076, ulgurmasdan 1095, bir gina 1126, zarba 1142, tugatdi 1174.
export const FPS = 30, TOTAL = 1215, SHORE = 7;
export const SHOTS = [
  { id: 'hook', a: 0, b: 93, light: 'morning' },
  { id: 'oar', a: 94, b: 193, light: 'morning' },
  { id: 'rival', a: 194, b: 321, light: 'morning' },
  { id: 'insult', a: 322, b: 408, light: 'morning' },
  { id: 'crowd', a: 409, b: 528, light: 'morning' },
  { id: 'late', a: 529, b: 598, light: 'morning' },
  { id: 'lapse', a: 599, b: 643, light: 'morning' },
  { id: 'nerves', a: 644, b: 748, light: 'golden' },
  { id: 'sun', a: 749, b: 847, light: 'golden' },
  { id: 'face', a: 848, b: 982, light: 'golden' },
  { id: 'compare', a: 983, b: 1053, light: 'golden' },
  { id: 'strike', a: 1054, b: 1214, light: 'golden' },
];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];

const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const easeOut = (t) => 1 - Math.pow(1 - clamp(t), 3);
const easeIn = (t) => Math.pow(clamp(t), 3);
const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
const ramp = (f, a, b) => clamp((f - a) / (b - a));
const q = (x, n = 2) => Math.round(x * 10 ** n) / 10 ** n;

// ---------- lights ----------
export const LIGHTS = {
  morning: { az: 205, el: 42, sky: '#c4d6f2', ground: '#b59f74', hemi: 1.3, sun: '#fff3df', sunI: 2.4, fog: '#cfe2f2', fogNear: 160, fogFar: 1600,
    skyTop: '#3d84d6', skyHor: '#c6e0f4', sat: 1.1, vig: 0.2, shadowExt: 30 },
  golden: { az: 90, el: 14, sky: '#c9b4d2', ground: '#a07c5a', hemi: 1.35, sun: '#ffbd78', sunI: 2.7, fog: '#f2c79e', fogNear: 140, fogFar: 1300,
    skyTop: '#6d7cc0', skyHor: '#ffc98c', sunDisc: '#fff2cc', sunSize: 0.0032, sat: 1.12, gain: '#fff3e4', vig: 0.24, shadowExt: 30, bloom: 0.25 },
};
export const lightFor = (S, f) => {
  const L = { ...LIGHTS[S.light] };
  if (S.id === 'lapse') { const t = smooth(ramp(f, 604, 640)), D = LIGHTS.golden;
    for (const k of ['hemi', 'sunI', 'el', 'az', 'fogNear', 'fogFar']) L[k] = lerp(L[k], D[k], t);
    if (t > 0.5) Object.assign(L, { sky: D.sky, ground: D.ground, fog: D.fog, skyTop: D.skyTop, skyHor: D.skyHor, sun: D.sun, gain: D.gain, sunDisc: D.sunDisc, sunSize: D.sunSize }); L.shadowExt = 40; }
  if (S.id === 'sun' && f < 800) { L.bloom = 0.5; L.rim = 0.4; }
  if (S.id === 'compare') L.shadowExt = 10;
  if (S.id === 'late') L.shadowExt = 20;
  return L;
};

// ---------- world state ----------
const R0 = [0, 0, -1.2], RFACE = [0, 0, -4.2], RHIT = 0.2;                       // the rival's spot on the beach
const BEACH = [0.6, 0, SHORE + 2.2];           // where the boat runs aground
const ARRIVE = [848, 884];                         // the boat glides in and runs aground
const boatZ = (f) => { const S = shotAt(f);
  switch (S.id) { case 'hook': return [1.5, 33 - f * 0.065]; case 'oar': return [1.5, 26.9 - (f - 94) * 0.06];
    case 'late': return [-9, 62]; case 'lapse': return [-9, 200]; case 'nerves': return [2, 120];
    case 'sun': return [0.6, lerp(27, 20.4, (f - 749) / 98)];
    case 'face': return [BEACH[0], lerp(17.2, BEACH[2], easeOut(ramp(f, ARRIVE[0], ARRIVE[1])))];
    default: return [BEACH[0], BEACH[2]]; } };
// the katana's flight after the strike: [t] -> pos, rot
const KFLY = 1146;
export const worldAt = (f) => {
  const S = shotAt(f), W = {};
  const [bx, bz] = boatZ(f), sp = shotAt(f + 1) === S ? Math.abs(bz - boatZ(f + 1)[1]) : Math.abs(bz - boatZ(f - 1)[1]); W.boat = { pos: [bx, 0, bz], yaw: 0.04, speed: sp };
  if (f >= ARRIVE[0] && S.id !== 'late') { const g = smooth(ramp(f, ARRIVE[1] - 8, ARRIVE[1] + 4)); W.boat.pitch = 0.07 * g; W.boat.lift = 0.12 * g; if (f > ARRIVE[1] - 4) W.boat.speed = 0; }
  if (S.id === 'compare') { W.gPaddle = { pos: [-0.17, 0.07, 0.9], rot: [-Math.PI / 2, 0, 0] }; W.gKatana = { pos: [0.17, 0.07, 0.9], rot: [-Math.PI / 2, 0, 0] }; }
  if (S.id === 'strike' && f >= KFLY) { const t = clamp((f - KFLY) / 26), x = R0[0] - 0.8 - t * 2.6, y = 1.6 + Math.sin(t * Math.PI) * 2.4 - t * 1.5, z = R0[2] - 1.2 - t * 1.2;
    W.gKatana = { pos: [x, Math.max(0.35, y), z], rot: t < 1 ? [0.2, 0, -t * 9] : [0.2, 0, -9 + 0.4] }; }
  return W;
};

// ---------- cameras ----------
const H = (f) => { const [bx, bz] = boatZ(f); return [bx, 0.62, bz - 2.3]; };     // hero standing at the bow
const CAMS = {
  rival: [
    { f: 194, pos: [0.6, 2.1, 2.2], look: [0.35, 1.95, -1.2], fov: 42, roll: -4 },
    { f: 262, pos: [1.0, 1.75, 2.2], look: [0.2, 1.7, -1.2], fov: 36, roll: -2 },
    { f: 321, pos: [1.6, 1.45, 4.8], look: [0.3, 1.45, -1.2], fov: 40 },
  ],
  insult: [
    { f: 322, pos: [0.5, 1.6, 3.4], look: [0, 1.4, -1.2], fov: 40 },
    { f: 408, pos: [0.3, 1.6, 2.3], look: [0, 1.5, -1.2], fov: 38 },
  ],
  crowd: [
    { f: 409, pos: [-4.6, 1.6, -1.0], look: [-8.2, 1.4, -6.8], fov: 42 },
    { f: 470, pos: [-7.0, 1.55, -0.6], look: [-9.6, 1.35, -6.6], fov: 40 },
    { f: 528, pos: [-9.4, 1.7, -0.2], look: [-10.4, 1.4, -6.6], fov: 46 },
  ],
  lapse: [
    { f: 599, pos: [9, 9.5, 18], look: [-1, 0.6, -2], fov: 40 },
    { f: 643, pos: [7.5, 8.5, 16], look: [-1, 0.6, -2], fov: 38 },
  ],
  nerves: [
    { f: 644, pos: [2.2, 1.5, 5.6], look: [0, 1.2, -1.2], fov: 40 },
    { f: 748, pos: [1.0, 1.55, 3.8], look: [0, 1.35, -1.2], fov: 40 },
  ],
  face: [
    { f: 848, pos: [4.2, 1.2, 3.0], look: [0.6, 1.4, 12], fov: 44 },
    { f: 884, pos: [3.8, 1.3, 2.6], look: [0.6, 1.3, 8], fov: 44 },
    { f: 912, pos: [4.0, 1.4, 1.6], look: [0.5, 1.1, 5.4], fov: 44 },
    { f: 982, pos: [2.8, 1.7, 9.8], look: [0.2, 1.2, -0.5], fov: 32 },
  ],
  compare: [
    { f: 983, pos: [0.1, 2.5, 2.1], look: [0, 0, -0.1], fov: 44 },
    { f: 1027, pos: [0.05, 1.75, 0.35], look: [0, 0, -0.75], fov: 40 },
    { f: 1053, pos: [0, 2.0, 0.25], look: [-0.05, 0, -0.9], fov: 34 },
  ],
  strike: [
    { f: 1054, pos: [2.8, 1.7, 9.8], look: [0.2, 1.2, -0.5], fov: 32 },
    { f: 1118, pos: [4.6, 1.5, 6.8], look: [0.3, 1.2, 1.2], fov: 40 },
    { f: 1138, pos: [6.0, 1.4, 5.6], look: [0.5, 1.25, 1.8], fov: 44 },
    { f: 1150, pos: [5.6, 1.4, 5.0], look: [0.1, 1.1, 1.0], fov: 46 },
    { f: 1185, pos: [5.2, 1.5, 4.0], look: [0, 1.0, 0.6], fov: 48 },
    { f: 1196, pos: [5.0, 1.5, 4.2], look: [0.1, 1.05, 0.8], fov: 47 },
    { f: 1214, pos: [3.2, 1.5, 6.0], look: [0.4, 1.25, 2.4], fov: 42 },
  ],
};
const STRIKE = 1142;
const KICKS = [{ f: STRIKE, a: 0.06 }, { f: 1170, a: 0.03 }, { f: 356, a: 0.02 }];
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
  if (S.id === 'hook') { const h = H(f), t = smooth(ramp(f, 0, 93)); // low at the water, under the raised oar, pushing in and up
    c = { pos: lerp3([3.4, 0.45, 20.6], [2.9, 0.9, 19.4], t), look: lerp3([h[0], 2.6, h[2]], [h[0], 1.9, h[2]], t), fov: lerp(40, 42, t), roll: lerp(-6, -2, t) };
  } else if (S.id === 'oar') { const h = H(f), t = smooth(ramp(f, 94, 193));
    c = { pos: lerp3([4.6, 1.5, 22.0], [3.4, 1.45, 15.2], t), look: [h[0] - 0.2, 1.45, h[2] + 0.3], fov: 40 };
  } else if (S.id === 'late') { const h = [-9, 0.62, 62], t = smooth(ramp(f, 529, 598));
    c = { pos: lerp3([h[0] + 2.8, 2.5, h[2] - 7.0], [h[0] + 2.0, 2.2, h[2] - 5.8], t), look: [h[0], 1.2, h[2] - 2.4], fov: 40 };
  } else if (S.id === 'sun') {
    if (f < 800) { const t = smooth(ramp(f, 749, 799)); c = { pos: lerp3([-0.6, 0.9, -4.6], [-0.4, 1.1, -3.7], t), look: [0.3, 2.2, 20], fov: 44 }; }
    else { const t = smooth(ramp(f, 800, 847)); c = { pos: lerp3([0.25, 1.62, 1.9], [0.15, 1.6, 1.2], t), look: [0, 1.52, -1.2], fov: 38 }; }
  } else c = keyed(CAMS[S.id], f);
  if (S.id === 'nerves') { c.look = [c.look[0] + 0.05 * Math.sin(f * 0.37), c.look[1] + 0.04 * Math.sin(f * 0.53), c.look[2]]; c.roll = 1.5 * Math.sin(f * 0.21); }
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 8) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 8); c.look = [c.look[0], c.look[1] + s * 3, c.look[2] + s * 2]; c.roll = (c.roll || 0) + s * 20; } }
  const DBG = location.hash.match(/cam=([-0-9.,]+)/); if (DBG) { const v = DBG[1].split(',').map(Number); c = { pos: v.slice(0, 3), look: v.slice(3, 6), fov: v[6] || 40 }; }
  const fl = (a, n, k) => (f >= a && f < a + n ? k * (1 - (f - a) / n) : 0);
  c.flash = Math.max(fl(0, 5, 0.6), fl(194, 3, 0.25), fl(599, 4, 0.3), fl(848, 3, 0.25), fl(1027, 4, 0.3), fl(STRIKE, 6, 0.85));
  if (S.id === 'lapse') c.shadowAt = [0, 0, -2];
  if (S.id === 'compare') c.shadowAt = [0, 0, 0.3];
  return c;
};

// ---------- lens ----------
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => {
  const S = shotAt(f), C = camAt(f);
  switch (S.id) {
    case 'hook': case 'oar': return { focus: dist(C.pos, H(f)), cinf: 6 };
    case 'late': return { focus: dist(C.pos, [-9, 1, 62]), cinf: 8 };
    case 'rival': case 'insult': case 'nerves': return { focus: dist(C.pos, [0, 1.4, -1.2]), cinf: 9 };
    case 'crowd': return { focus: dist(C.pos, [C.look[0], 1.4, -9.6]), cinf: 8 };
    case 'sun': return f < 800 ? { focus: 18, cinf: 4 } : { focus: dist(C.pos, [0, 1.5, -1.2]), cinf: 10 };
    case 'face': case 'strike': return { focus: dist(C.pos, [0, 1.2, 1.2]), cinf: 5 };
    case 'compare': return { focus: dist(C.pos, [C.look[0], 0.05, 0.35]), cinf: 10 };
  }
  return { focus: 10, cinf: 0 };
};

// ---------- the cast (our own designs) ----------
const CAST = {
  hero: { outfit: 'kimono', top: '#4b5468', pants: '#2c303d', obi: '#8a6a44', collar: '#e9e2d2', hat: 'topknot', hair: '#1c1512', messy: true, band: '#f1ece2', tie: '#2c303d' },
  rival: { outfit: 'kimono', top: '#c0392b', pants: '#ece6da', obi: '#e5c158', knot: true, mon: true, hat: 'topknot', hair: '#2a1f1a', tie: '#e5c158', moustache: true },
  boatman: { outfit: 'kimono', top: '#8a7350', pants: '#5e4e38', obi: '#3e3326', hat: 'straw' },
  s1: { outfit: 'kimono', top: '#3d5f8a', obi: '#c9a24a', hat: 'straw' },
  s2: { outfit: 'kimono', top: '#5f7a4a', obi: '#d9c9a0', hairStyle: 'bun', hair: '#2b211c', pattern: 'rgba(255,255,255,0.35)' },
  s3: { outfit: 'kimono', top: '#7a4f7d', obi: '#e5c158', hat: 'topknot', hair: '#33261f', moustache: true },
  s4: { outfit: 'kimono', top: '#b0703a', obi: '#5a3a22', hat: 'straw', goatee: '#5a4a3a' },
  s5: { outfit: 'kimono', top: '#d0574a', obi: '#f2e2b8', hairStyle: 'bun', hair: '#1e1714', kid: true, pattern: 'rgba(255,240,200,0.5)' },
  s6: { outfit: 'kimono', top: '#6a6f78', obi: '#9a8a6a', hairStyle: 'bald', hair: '#eeeae2', beard: '#eeeae2' },
};
const blinkAt = (f, seed) => { const per = 38 + (seed * 17) % 31, ph = (f + seed * 13) % per; return ph < 2 ? 0.5 : ph < 4 ? 1 : 0; };
// a card; extra.held = [{ p, side, ang, grip, tilt, dz, roll }] places mint props into the hands
const K = (T, who, opts, pos, extra = {}) => {
  const o = CAST[who], s = extra.cs ?? 1.25;
  const held = extra.held && extra.held.map((h) => { const [hx, hy] = T.handAt(o, opts, h.side ?? 'R'); return { ...h, hx: hx * s, hy: hy * s }; });
  return { key: who + JSON.stringify(opts) + s, draw: (p) => { const g = p.g; g.save(); g.translate(300, 975); g.scale(s, s); T.rick(g, o, opts); g.restore(); },
    x: pos[0], y: pos[1], z: pos[2], ground: extra.ground ?? pos[1], ...extra, held };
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
  const amp = o.amp ?? 1.35, sd = o.side;   // side: walking across the screen (+1 right, -1 left, |sd| = foreshortening)
  const v2 = sd ? (a, b, k) => [r1((b[2] - a[2]) * k * sd), r1(-(b[1] - a[1]) * k)] : (a, b, k) => [r1((b[0] - a[0]) * k * amp), r1(-(b[1] - a[1]) * k)];
  const chest = P('Spine2'), out = {};
  for (const [side, pre] of [['L', 'Right'], ['R', 'Left']]) {
    if (o.arms === false || o['no' + side]) continue;
    const kA = 72 / len(pre + 'Arm', pre + 'ForeArm'), sh = P(pre + 'Arm'), el = P(pre + 'ForeArm'), hd = P(pre + 'Hand');
    out[side] = { mo: [v2(sh, el, kA), v2(el, hd, kA)], front: sd ? side === 'R' : hd[2] - chest[2] > 8 };
  }
  const hips = P('Hips'), kL = 128 / len('LeftUpLeg', 'LeftLeg');
  const legs = o.legs === false ? null : ['Right', 'Left'].map((pre) => { const h = P(pre + 'UpLeg'), k = P(pre + 'Leg'), f = P(pre + 'Foot'); return [v2(h, k, kL), v2(k, f, kL)]; });
  const rest = o.rest ?? 97, rx = Math.max(-30, Math.min(30, (hips[0] - F0[0][0]) * 2.6));
  const nk = P('Neck'), hd = P('Head'), lean = sd ? Math.atan2(chest[2] - hips[2], chest[1] - hips[1]) * 57.3 * Math.sign(sd) : Math.atan2(chest[0] - hips[0], chest[1] - hips[1]) * 57.3;
  out.mo = { root: [sd ? 0 : r1(rx), r1(o.legs === false ? 0 : -(hips[1] - rest) * (sd ? 1.6 : 3.0))], lean: r1(lean * (sd ? 0.25 : 0.5)), legs };
  out.headTilt = r1((Math.atan2(hd[0] - nk[0], hd[1] - nk[1]) * 57.3) * 0.8);
  return out;
};
// fixed arm poses as [upper, fore] vectors (card units, y down)
// how far a clip carries the body (metres on our cards) after t clip-frames: root motion, or stance-foot speed for in-place clips
const CARD_M = 0.00225 * 1.25;
const GAIT = {};
const gait = (clip) => { if (GAIT[clip]) return GAIT[clip]; const F = MOC[clip].frames, h = mj('Hips'), lf = mj('LeftFoot'), rf = mj('RightFoot');
  const F0 = F[0], kL = 128 / Math.hypot(...[0, 1, 2].map((d) => F0[mj('LeftUpLeg')][d] - F0[mj('LeftLeg')][d])), n = F.length - 1;
  const root = F[n][h][2] - F[0][h][2]; let per = root / n;
  if (Math.abs(root) < 20) { let sum = 0, c = 0; for (let i = 0; i < n; i++) { const st = F[i][lf][1] < F[i][rf][1] ? lf : rf; const d = (F[i][st][2] - F[i][h][2]) - (F[i + 1][st][2] - F[i + 1][h][2]); if (d > 0) { sum += d; c++; } } per = c ? sum / c * (c / n) : 0; }
  return (GAIT[clip] = { n, kL, root, per, z: (t) => { const x = Math.max(0, t), k = Math.floor(x / n), u = x - k * n, i = Math.min(n - 1, Math.floor(u)), w = u - i;
    if (Math.abs(root) < 20) return x * per; return k * root + (F[i][h][2] + (F[i + 1][h][2] - F[i][h][2]) * w) - F[0][h][2]; } }); };
const advance = (clip, t) => { const G = gait(clip); return G.z(t) * G.kL * CARD_M; };
const camRight = (f) => { const C = camAt(f), fx = C.look[0] - C.pos[0], fz = C.look[2] - C.pos[2], l = Math.hypot(fx, fz); return [-fz / l, fx / l]; };
// a walker going from p0 along dir (unit xz) starting at clip time 0 at frame f0; returns pos + motion opts that plant the feet
const walker = (clip, f0, f, p0, dir, o = {}) => { const t = Math.max(0, f - f0) * (o.speed || 1), d = advance(clip, t), [rx, rz] = camRight(f);
  let side = dir[0] * rx + dir[1] * rz; side = Math.sign(side || 1) * Math.max(0.35, Math.abs(side)) * (o.flip ? -1 : 1);
  return { pos: [p0[0] + dir[0] * d, p0[1] ?? 0, p0[2] + dir[1] * d], m: mo(clip, t, { side, ...o.mo }), look: Math.sign(side) * 0.6 }; };
const ARMS = {
  shade: { mo: [[30, -70], [-78, -14]], front: true },          // right hand flat over the eyes
  overhead: { mo: [[18, -74], [6, -74]], front: false },         // raised straight up
  guard: { mo: [[40, 40], [34, -40]], front: true },             // two-handed guard in front
  shoulder: { mo: [[34, 46], [-20, -58]], front: true },         // hand at the shoulder
};

export const actorsAt = (f, T) => {
  const S = shotAt(f), out = [];
  const tint = S.light === 'golden' ? '#ffe9d2' : '#ffffff';
  const A = (who, opts, pos, extra = {}) => out.push(K(T, who, { blink: blinkAt(f, who.length * 7 + (extra.seed || 0)), ...opts }, pos, { tint, ...extra }));
  const heroOnBoat = (opts, extra = {}) => { const h = H(f); A('hero', opts, [h[0], h[1] + 0.03 * Math.sin(f * 0.11), h[2]], { ground: h[1], blob: false, ...extra }); };
  const boatman = () => { const [bx, bz] = boatZ(f); A('boatman', { expr: 'calm', L: { mo: [[-30, 50], [40, -10 + 14 * Math.sin(f * 0.12)]], front: true }, R: { mo: [[30, 50], [30, -14 + 14 * Math.sin(f * 0.12)]], front: true }, look: 0.3, ...mo('Walking', 0, { arms: false, amp: 0.2 }) }, [bx + 0.1, 0.62, bz + 2.3], { ground: 0.62, blob: false }); };
  switch (S.id) {
    case 'hook': {
      const up = easeOut(ramp(f, 0, 14));
      heroOnBoat({ expr: f < 50 ? 'calm' : 'focus', L: 'hang', R: { a: 'holdUp', b: 'up', t: up }, look: 0.2 }, { held: [{ p: 'paddle', side: 'R', ang: lerp(60, 92, up), grip: 0.35 }] });
      boatman();
      break;
    }
    case 'oar': {
      const t = smooth(ramp(f, 160, 182));
      heroOnBoat({ expr: f < 134 ? 'calm' : f < 170 ? 'smirk' : 'smugsmile', L: { a: 'hold', b: 'hang', t }, R: { a: 'hold', b: 'holdUp', t }, look: f < 160 ? -0.3 : 0.4 },
        { held: [{ p: 'paddle', side: 'R', ang: lerp(178, 62, t), grip: lerp(0.45, 0.12, t), tilt: lerp(0, -0.2, t) }] });
      boatman();
      break;
    }
    case 'rival': {
      const t = smooth(ramp(f, 196, 226));
      A('rival', { expr: f < 262 ? 'smirk' : 'sly', L: 'hip', R: { a: 'hang', b: 'holdUp', t }, look: -0.2 }, R0, { held: [{ p: 'katana', side: 'R', ang: lerp(-70, 64, t), grip: 0.12, tilt: 0.12 }] });
      break;
    }
    case 'insult': {
      const shock = f < 350, m = shock ? mo('Surprised', f - 322, { once: true, noR: true }) : mo('Angry_Gesture', (f - 350) * 1.1, { noR: true });
      A('rival', { expr: shock ? 'shock' : 'furious', ...m, R: 'holdUp', look: 0.1, talk: shock ? 0 : talk(f, 360, 404), flush: shock ? 0 : smooth(ramp(f, 350, 372)) }, R0,
        { held: [{ p: 'katana', side: 'R', ang: 66, grip: 0.12, tilt: 0.12 }] });
      break;
    }
    case 'crowd': {
      const laugh = f >= 505, base = [-12.2, 0, -7.0];
      const pos = (i) => [base[0] + i * 1.35, 0, base[2] + i * 0.13 + (i % 2) * 0.35];
      const L1 = (who, i, off, pre) => A(who, laugh ? { expr: 'laugh', ...mo(i % 2 ? 'Laughing' : 'Pointing', f - 505 + off), look: 0.4, talk: talk(f, 508 + off % 10, 528) } : pre, pos(i), { seed: i });
      L1('s6', 0, 0, { expr: 'smirk', ...mo('Talking', f - 409 + 30), look: 0.5, talk: talk(f, 420, 450) });
      L1('s1', 1, 13, { expr: 'grin', ...mo('Pointing', f - 409), look: 0.6 });
      { const flip = smooth(ramp(f, 466, 476)); // the one with the hourglass: "three seconds!"
        A('s3', laugh ? { expr: 'laugh', ...mo('Laughing', f - 498), R: 'holdUp', look: 0.3 } : { expr: 'smirk', L: 'hang', R: 'holdUp', look: 0.5, talk: talk(f, 452, 490) }, pos(2), { seed: 2, held: [{ p: 'hourglass', side: 'R', ang: 90 + 180 * flip, grip: 0.5, dz: 0.16 }] }); }
      L1('s2', 3, 27, { expr: 'smile', ...mo('Talking_2', f - 409), look: 0.3, talk: talk(f, 430, 470) });
      L1('s5', 4, 7, { expr: 'grin', ...mo('Excited', f - 409), look: 0.4 });
      L1('s4', 5, 19, { expr: 'smirk', ...mo('Standing_Clap', f - 409), look: 0.2 });
      break;
    }
    case 'late': {
      const h = [-9, 0.62, 62];
      A('hero', { pose: 'sit', expr: f > 578 && f < 596 ? 'wink' : 'calm', L: 'cross', R: 'cross', look: f > 570 ? 0 : 0.6, headTilt: f > 578 && f < 596 ? 8 : 0 }, [h[0], 1.0 + 0.03 * Math.sin(f * 0.11), h[2] - 2.4], { ground: 1.0, blob: false, held: [{ p: 'paddle', side: 'R', ang: 172, grip: 0.5, tilt: 0.4 }] });
      break;
    }
    case 'lapse': { // the rival waits through the hours: jump-cut poses as the sun swings around
      const k = Math.floor((f - 599) / 9) % 5;
      const P = [{ o: { expr: 'stern', L: 'hip', R: 'hip' }, x: 0 }, { o: { expr: 'bored', pose: 'sit', L: 'cross', R: 'cross' }, x: -1.2 }, { o: { expr: 'stern', ...mo('Standard_Walk', f, { side: 1 }) }, x: 1.4 },
        { o: { expr: 'angry', L: 'cross', R: 'cross' }, x: 0.4 }, { o: { expr: 'bored', ...mo('Bored', f * 2) }, x: -0.6 }][k];
      A('rival', P.o, [R0[0] + P.x, 0, R0[2]]);
      break;
    }
    case 'nerves': {
      const seg = f < 704;
      let pos = [0, 0, R0[2]], m, look = 0, flip = false;
      if (seg) { const leg = f < 674 ? 0 : 1, f0 = leg ? 674 : 644, dir = leg ? [-1, 0] : [1, 0], x1 = -1.1 + advance('Standard_Walk', 30 * 1.05), wk = walker('Standard_Walk', f0, f, [leg ? x1 : -1.1, 0, R0[2]], dir, { speed: 1.05, mo: { noR: true } });
        pos = wk.pos; m = wk.m; look = wk.look; }
      else m = mo(f < 725 ? 'Annoyed_Head_Shake' : 'Angry', f - 704, { noR: true });
      if (!seg) pos = [0.05, 0, R0[2]];
      A('rival', { expr: seg ? 'angry' : f < 725 ? 'furious' : 'nervous', ...m, R: 'hang', look, flush: 0.5 + 0.4 * Math.sin(f * 0.2), talk: seg ? 0 : talk(f, 706, 724) }, pos,
        { flip, held: [{ p: 'katana', side: 'R', ang: -62, grip: 0.1, tilt: 0.3 }] });
      break;
    }
    case 'sun': {
      if (f < 800) { A('rival', { expr: 'squint', L: 'hang', R: ARMS.shade, look: 0 }, [-0.1, 0, R0[2]], { held: [] });
        const h = H(f); A('hero', { expr: 'calm', L: 'hang', R: 'holdUp', look: 0 }, [h[0], h[1], h[2]], { ground: h[1], blob: false, held: [{ p: 'paddle', side: 'R', ang: 96, grip: 0.4 }] });
      } else A('rival', { expr: 'squint', L: 'hip', R: ARMS.shade, look: 0.1, headTilt: -4 }, R0);
      break;
    }
    case 'face': {
      // the boat glides in, runs aground; he jumps down into the shallows and walks up to the rival
      const JUMP = 886, LAND = JUMP + 22, b = boatZ(f), bow = [b[0], 0.62, b[1] - 2.3];
      const shore = [0.5, 0, BEACH[2] - 3.9];
      if (f < JUMP) A('hero', { expr: 'focus', L: 'hang', R: 'holdUp', look: 0.1 }, [bow[0], bow[1] + (f < ARRIVE[1] ? 0.03 * Math.sin(f * 0.2) : 0), bow[2]], { ground: bow[1], blob: false, held: [{ p: 'paddle', side: 'R', ang: 92, grip: 0.4 }] });
      else if (f < LAND) { const t = (f - JUMP) / (LAND - JUMP), m = mo('Forward_Jump', 14 + t * 34, { once: true, side: -0.9, noR: true });
        A('hero', { expr: 'focus', ...m, R: 'holdUp', look: -0.3 }, [lerp(bow[0], shore[0], t), Math.max(0, lerp(bow[1], 0, t) + Math.sin(t * Math.PI) * 0.9), lerp(bow[2], shore[2] + 0.3, t)], { ground: 0, held: [{ p: 'paddle', side: 'R', ang: 100, grip: 0.4 }] }); }
      else { const W0 = LAND + 6, dir = [0, -1], wk = walker('Standard_Walk', W0, f, shore, dir), stop = 3.3, dz = shore[2] - stop;
        const walking = f >= W0 && shore[2] - wk.pos[2] < dz, p = walking ? wk.pos : f < W0 ? shore : [shore[0], 0, stop];
        const m = walking ? wk.m : mo('Great_Sword_Idle', f);
        A('hero', { expr: 'focus', ...m, R: walking ? 'holdUp' : { mo: [[26, 50], [40, -30]], front: true }, look: walking ? wk.look : 0.6 }, p, { held: [{ p: 'paddle', side: 'R', ang: walking ? 80 : 34, grip: walking ? 0.3 : 0.32, tilt: -0.1 }] }); }
      A('rival', { expr: f < 930 ? 'furious' : 'squint', ...mo('Great_Sword_Idle', f + 20), R: { mo: [[26, 50], [40, -30]], front: true }, look: 0.6, flush: 0.5 }, RFACE, { flip: true, held: [{ p: 'katana', side: 'R', ang: 34, grip: 0.12, tilt: -0.1 }] });
      break;
    }
    case 'strike': {
      const run = smooth(ramp(f, 1062, 1136)), rz = lerp(-0.9, 0.4, run), hz = 3.0;
      const slash = ramp(f, 1128, 1148), fall = f >= 1146;
      // hero: still, then one big slash, then lowers the oar to his shoulder
      let hm, hang;
      if (f < 1128) { hm = mo('Great_Sword_Idle', f); hang = 34; }
      else if (f < 1170) { hm = mo('Great_Sword_Slash', (f - 1128) * 1.15, { once: true, noR: true }); hang = slash < 0.45 ? lerp(34, 120, smooth(slash / 0.45)) : lerp(120, -30, easeIn((slash - 0.45) / 0.55)); }
      else { hm = mo('Happy_Idle', f - 1170, { noR: true }); hang = lerp(-30, 60, smooth(ramp(f, 1170, 1190))); }
      const hR = f < 1128 ? { mo: [[26, 50], [40, -30]], front: true } : f < 1170 ? { mo: [[lerp(20, 50, slash), lerp(-60, 30, slash)], [lerp(10, 60, slash), lerp(-70, 20, slash)]], front: true } : { a: 'hold', b: 'holdUp', t: smooth(ramp(f, 1170, 1190)) };
      A('hero', { expr: f < 1126 ? 'focus' : f < 1170 ? 'stern' : 'calm', ...hm, R: hR, look: f < 1185 ? 0.6 : 0 }, [0.5, 0, hz], { held: [{ p: 'paddle', side: 'R', ang: hang, grip: f >= 1170 ? lerp(0.32, 0.1, smooth(ramp(f, 1170, 1190))) : 0.32, tilt: f >= 1170 ? -0.25 : -0.1 }] });
      if (!fall) { const RS = Math.round(1142 - (RHIT - RFACE[2]) / (advance('Run', 95) / 100)), rp = f < RS ? { pos: RFACE, m: mo('Great_Sword_Idle', f + 20), look: 0.6 } : walker('Run', RS, f, RFACE, [0, 1], { speed: 0.95, flip: true, mo: { noR: true } });
        A('rival', { expr: 'furious', ...rp.m, R: { mo: [[20, -60], [10, -70]], front: false }, look: 0.6, flush: 0.7, talk: talk(f, 1080, 1130) }, [rp.pos[0], 0, Math.min(RHIT, rp.pos[2])], { flip: true, held: [{ p: 'katana', side: 'R', ang: 112, grip: 0.12 }] }); }
      else A('rival', { expr: f < 1160 ? 'shock' : 'sleepy', ...mo('Falling_Back_Death', (f - 1146) * 1.2, { once: true }), look: 0 }, [0, 0, RHIT - easeOut(ramp(f, 1146, 1166)) * 0.6], { flip: true, roll: -1.45 * easeIn(ramp(f, 1150, 1170)) + 0.12 * Math.sin(ramp(f, 1170, 1182) * Math.PI) * (f < 1182 ? 1 : 0), y: 0.42 * easeIn(ramp(f, 1150, 1170)), ground: 0 });
      break;
    }
  }
  return out;
};

// ---------- 2D effects ----------
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
export const fxAt = (f, T) => {
  const S = shotAt(f), out = [];
  const stars = (a, n, pos, s, k = 'st') => { if (f >= a && f < a + n) { const t = q((f - a) / n); out.push(FX(k + t, (p) => T.fxStars(p, t), pos, s)); } };
  const burst = (a, n, pos, s, col, k = 'bu') => { if (f >= a && f < a + n) { const t = q((f - a) / n); out.push(FX(k + t, (p) => { p.g.save(); p.g.translate(0, 450); T.fxBurst(p, t, col, 12, 40, 240); p.g.restore(); }, pos, s)); } };
  const puff = (a, n, pos, s, k = 'pf') => { if (f >= a && f < a + n) { const t = q((f - a) / n); out.push(FX(k + t, (p) => { p.g.translate(150, 700); p.g.scale(1.4, 1.4); T.fxPuff(p, t); }, pos, s)); } };
  if (false) { const h = H(f); for (let i = 0; i < 3; i++) { const t = q(((f + i * 9) % 26) / 26); out.push(FX('spl' + t + i, (p) => { p.g.save(); p.g.translate(300, 900); p.g.scale(1.2, 0.7); p.g.translate(-300, -900); T.fxSplash(p, t); p.g.restore(); }, [h[0] + (i - 1) * 0.6, 0, h[2] - 1.6], 1.3, { order: 3 })); } }
  if (S.id === 'rival') { stars(263, 16, [0.62, 2.3, -0.95], 0.55, 'gl'); stars(281, 16, [1.0, 2.75, -0.95], 0.45, 'gl2'); }
  if (S.id === 'insult') for (const a of [352, 372, 392]) { puff(a, 18, [-0.45, 1.9, -1.0], 0.55, 'pl' + a); puff(a + 6, 18, [0.45, 1.95, -1.0], 0.55, 'pr' + a); }
  if (S.id === 'crowd') stars(472, 14, [-9.5, 2.0, -9.6], 0.5, 'hg');
  if (S.id === 'nerves') for (let a = 650; a < 748; a += 24) puff(a, 18, [0, 2.0, -1.0], 0.5, 'np' + a);
  if (S.id === 'face') { if (f >= 905 && f < 931) { const t = q((f - 905) / 26); out.push(FX('splz' + t, (p) => T.fxSplash(p, t), [0.5, 0, BEACH[2] - 3.7], 1.6)); } }
  if (S.id === 'compare') { stars(1027, 18, [-0.17, 0.12, -1.1], 0.3, 'cmp'); burst(1027, 10, [-0.17, -0.05, -1.08], 0.22, '#fff3b0', 'cmb'); }
  if (S.id === 'strike') { burst(STRIKE, 14, [0.1, 1.0, 0.6], 1.6, '#fff3b0', 'hit'); stars(STRIKE + 4, 26, [0, 1.75, 0.45], 0.6, 'hs'); puff(1166, 22, [0, 0, 0.1], 1.5, 'fallp'); puff(1172, 18, [-3.5, 0, -2.6], 0.8, 'kp'); }
  return out;
};
