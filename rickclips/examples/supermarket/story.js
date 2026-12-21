// Shot plan for "Supermarket hiylasi" (why milk and bread sit in the far corner), timed to voice_raw.wav (45.92 s, 30 fps).
// Word start frames (whisper): Yangi 0, supermarket 13, ochilganda 22 | boshqaruvchi 50, non 117, sut 141, kirish 155, eshigidan 174, eng uzoq 189,
// eng oxirgi 224, burchakka 253, yashirib 265 | Sotuvchilar 285, hayron 308, axir 329, xaridorlar 348, shoshilib 365, sutni 391, eshik oldiga 407,
// tezroq 436, sotiladi 449, deyishdi 467 | Lekin 480, eshik oldiga 507, gullar 542, shirinliklar 566, yangi pishgan 605, non 633, hidini 644,
// pechlarni 673, joylashtirdi 690 | Natijada 709, birgina sut 734, kirgan odam 783, butun do'konni 799, aylanib 844, majbur 866 |
// Yo'l-yo'lakay 884, shokolad 921, sharbat 947, chips 970, aslida 985, ro'yxatida 1002, bo'lmagan 1019, o'nlab 1030, mahsulotlarni 1055, savatiga 1075 |
// Do'konning 1101, savdosi 1136, bir oy 1151, keskin 1188, oshib 1205 | bugun 1225, dunyodagi 1237, barcha 1273, supermarketlar 1286, aynan 1312, shu 1338, hiyladan 1347.
export const FPS = 30, TOTAL = 1378;
export const SHOTS = [
  { id: 'hook', a: 0, b: 49, light: 'day' },
  { id: 'carry', a: 50, b: 150, light: 'store', az: 270 },
  { id: 'far', a: 151, b: 244, light: 'store', az: 80 },
  { id: 'hide', a: 245, b: 284, light: 'store', az: 30 },
  { id: 'staff', a: 285, b: 390, light: 'store', az: 330 },
  { id: 'argue', a: 391, b: 479, light: 'store', az: 80 },
  { id: 'flowers', a: 480, b: 565, light: 'store', az: 250 },
  { id: 'sweets', a: 566, b: 604, light: 'store', az: 250 },
  { id: 'bakery', a: 605, b: 708, light: 'store', az: 250 },
  { id: 'enter', a: 709, b: 798, light: 'store', az: 270 },
  { id: 'route', a: 799, b: 883, light: 'store', az: 70, el: 70 },
  { id: 'grab', a: 884, b: 984, light: 'store', az: 270 },
  { id: 'list', a: 985, b: 1029, light: 'store', az: 250 },
  { id: 'pile', a: 1030, b: 1100, light: 'store', az: 300 },
  { id: 'money', a: 1101, b: 1221, light: 'store', az: 270 },
  { id: 'world', a: 1222, b: 1311, light: 'day', az: 60, el: 40 },
  { id: 'wink', a: 1312, b: 1377, light: 'store', az: 40 },
];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];

const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const easeOut = (t) => 1 - Math.pow(1 - clamp(t), 3);
const easeIn = (t) => Math.pow(clamp(t), 2.2);
const back = (t, s = 1.7) => { t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1; };
const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
const ramp = (f, a, b) => clamp((f - a) / (b - a));
const rng = (s) => () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };

// shared layout (main.js builds the world from these)
export const ROUTE = [[0, 29], [0, 18.3], [9.3, 18.3], [9.3, -25.2], [-4.8, -25.2], [-4.8, -6.6], [-9.3, -6.6], [-9.3, -26.4]];
export const STACKS = [[-3.9, 21.0], [-3.6, 21.0], [-3.3, 21.0], [-3.0, 21.0], [-2.7, 21.0]];
export const LOADN = 30;

// ---------- lights ----------
export const LIGHTS = {
  day: { az: 70, el: 48, sky: '#c4d6f2', ground: '#8a8262', hemi: 1.25, sun: '#fff1dc', sunI: 2.6, fog: '#cfe0f2', fogNear: 160, fogFar: 1600,
    skyTop: '#3f80d4', skyHor: '#c3daf2', sat: 1.1, vig: 0.2, shadowExt: 26, expo: 1.1 },
  store: { az: 90, el: 64, sky: '#fff6e8', ground: '#e8dccb', hemi: 1.6, sun: '#fff4e2', sunI: 2.0, fog: '#f2ece2', fogNear: 200, fogFar: 2000,
    skyTop: '#3f80d4', skyHor: '#c3daf2', sat: 1.12, vig: 0.2, shadowExt: 16, expo: 1.2, env: 1.0, ao: 0.45 },
  golden: { az: 60, el: 24, sky: '#b9acd4', ground: '#7a5c48', hemi: 1.3, sun: '#ffcf8f', sunI: 2.8, fog: '#f0d0aa', fogNear: 300, fogFar: 2400,
    skyTop: '#6f78b8', skyHor: '#ffc88a', sat: 1.12, gain: '#fff4e6', vig: 0.24, shadowExt: 260, expo: 1.1 },
};
export const lightFor = (S, f) => {
  const L = { ...LIGHTS[S.light] };
  if (S.az != null) L.az = S.az; if (S.el != null) L.el = S.el;
  if (S.id === 'route') L.shadowExt = 40;
  if (S.id === 'far') L.shadowExt = 40;
  if (S.id === 'world') { L.shadowExt = lerp(60, 320, smooth(ramp(f, 1222, 1311))); L.fogNear = 700; L.fogFar = 3200; }
  return L;
};

// ---------- route helpers ----------
const SEG = (() => { const s = [0]; for (let i = 1; i < ROUTE.length; i++) s.push(s[i - 1] + Math.hypot(ROUTE[i][0] - ROUTE[i - 1][0], ROUTE[i][1] - ROUTE[i - 1][1])); return s; })();
const along = (u) => { const d = clamp(u) * SEG[SEG.length - 1]; for (let i = 1; i < ROUTE.length; i++) if (d <= SEG[i] + 1e-6) { const t = (d - SEG[i - 1]) / (SEG[i] - SEG[i - 1]), a = ROUTE[i - 1], b = ROUTE[i];
  return { x: lerp(a[0], b[0], t), z: lerp(a[1], b[1], t), yaw: Math.atan2(b[0] - a[0], b[1] - a[1]) }; } const L = ROUTE[ROUTE.length - 1]; return { x: L[0], z: L[1], yaw: Math.PI }; };
export const routeU = (f) => smooth(ramp(f, 803, 880)) * 0.94 + ramp(f, 803, 880) * 0.06;

// customer positions per shot
const enterZ = (f) => lerp(30.6, 24.4, ramp(f, 709, 790));
const grabZ = (f) => lerp(9.0, 3.4, easeOut(ramp(f, 884, 984)));
const GZ = 3.4, GX = 4.75;
// items flown into the cart: [loadIndex, frameStart, from]
const GRABS = [[0, 921, [3.55, 1.25, 4.9]], [1, 947, [5.95, 1.45, 3.9]], [2, 970, [3.55, 0.85, 3.0]]];
const RAIN = (() => { const r = rng(11), out = []; for (let i = 3; i < LOADN; i++) out.push([i, 1034 + Math.floor((i - 3) * 2.3 + r() * 2), [GX + (r() < 0.5 ? -1.2 : 1.2), 0.6 + r() * 1.3, GZ - 1.2 - r() * 2.4]]); return out; })();
const FLYN = 16; // main.js has one flying copy per LOAD type
export const worldAt = (f) => {
  const S = shotAt(f), W = { doors: 0, cart: null, path: 0, coins: 0, fly: [], coinFly: [], milkPulse: 0 };
  if (S.id === 'hook') W.doors = smooth(ramp(f, 10, 34));
  if (S.id === 'enter') { W.doors = 1 - smooth(ramp(f, 770, 798)); W.cart = { x: 0, z: enterZ(f) - 1.05, yaw: 0, items: 0 }; }
  if (S.id === 'route') { const p = along(routeU(f)); W.path = clamp(routeU(f) * 1.02); W.noCeil = true; W.cart = { x: p.x + Math.sin(p.yaw) * 1.0, z: p.z + Math.cos(p.yaw) * 1.0, yaw: p.yaw + Math.PI, items: Math.floor(routeU(f) * 8) }; }
  if (S.id === 'grab' || S.id === 'list' || S.id === 'pile') {
    const z = S.id === 'grab' ? grabZ(f) : GZ; let items = 0;
    for (const [i, a, from] of [...GRABS, ...RAIN]) { const t = (f - a) / 12; if (t >= 1) items = Math.max(items, i + 1);
      else if (t >= 0) { const to = [GX, 0.95, z - 1.05], h = Math.sin(t * Math.PI) * 0.8; W.fly.push({ i: i % FLYN, pos: [lerp(from[0], to[0], t), lerp(from[1], to[1], t) + h, lerp(from[2], to[2], t)], spin: t * 7 + i }); } }
    W.cart = { x: GX, z: z - 1.05, yaw: 0, items };
  }
  if (S.id === 'money') { W.coins = clamp(0.06 + 0.25 * smooth(ramp(f, 1104, 1180)) + 0.69 * easeIn(ramp(f, 1180, 1214)));
    for (let k = 0; k < 14; k++) { const a = 1108 + k * 7, t = (f - a) / 14; if (t < 0 || t >= 1) continue; const reg = k % 2 ? [-5.6, 2.8, 20.6] : [-1.0, 2.8, 20.6], st = STACKS[k % 5];
      W.coinFly.push({ pos: [lerp(reg[0], st[0], t), lerp(reg[1], 1.9, t) + Math.sin(t * Math.PI) * 0.9, lerp(reg[2], st[1], t)], rot: t * 14 + k }); } }
  if (S.id === 'hide') W.milkPulse = Math.max(0, Math.sin(ramp(f, 266, 282) * Math.PI));
  if (S.id === 'wink') W.milkPulse = Math.max(0, Math.sin(ramp(f, 1330, 1346) * Math.PI));
  return W;
};

// ---------- cameras ----------
const CAMS = {
  hook: [
    { f: 0, pos: [2.6, 0.9, 43], look: [0.1, 2.0, 30], fov: 44, roll: -4 },
    { f: 30, pos: [1.2, 1.25, 37], look: [0, 1.7, 28], fov: 46, roll: -1 },
    { f: 49, pos: [0.4, 1.5, 32.6], look: [0, 1.5, 25], fov: 50 },
  ],
  far: [
    { f: 151, pos: [-9.4, 1.75, 23.5], look: [-9.4, 1.3, -30], fov: 40 },
    { f: 175, pos: [-9.4, 1.75, 21.5], look: [-9.4, 1.3, -30], fov: 38 },
    { f: 236, pos: [-9.3, 1.6, -18.6], look: [-9.0, 1.05, -29.5], fov: 42 },
    { f: 244, pos: [-9.2, 1.6, -19.4], look: [-9.0, 1.05, -29.5], fov: 42 },
  ],
  hide: [
    { f: 245, pos: [-8.0, 1.5, -21.6], look: [-9.0, 1.2, -27.0], fov: 42 },
    { f: 284, pos: [-8.3, 1.5, -22.3], look: [-9.0, 1.2, -27.0], fov: 40 },
  ],
  staff: [
    { f: 285, pos: [-6.6, 1.35, -26.5], look: [-9.4, 1.45, -22.6], fov: 46 },
    { f: 390, pos: [-6.9, 1.4, -26.1], look: [-9.4, 1.45, -22.6], fov: 40 },
  ],
  argue: [
    { f: 391, pos: [-9.6, 1.6, -18.8], look: [-9.0, 1.25, -25.2], fov: 46 },
    { f: 479, pos: [-9.5, 1.55, -19.8], look: [-9.0, 1.25, -25.2], fov: 42 },
  ],
  flowers: [
    { f: 480, pos: [-0.4, 1.35, 21.4], look: [-3.4, 1.05, 26.4], fov: 46 },
    { f: 565, pos: [-1.3, 1.2, 21.8], look: [-3.9, 0.95, 26.2], fov: 44 },
  ],
  sweets: [
    { f: 566, pos: [1.9, 1.5, 23.2], look: [3.6, 0.95, 25.8], fov: 42 },
    { f: 604, pos: [3.5, 1.45, 23.0], look: [4.9, 0.95, 26.1], fov: 40 },
  ],
  bakery: [
    { f: 605, pos: [7.0, 1.4, 22.4], look: [8.6, 1.2, 27.4], fov: 46 },
    { f: 708, pos: [7.5, 1.55, 22.0], look: [8.7, 1.3, 27.4], fov: 48 },
  ],
  route: [
    { f: 799, pos: [3, 50, 46], look: [0, 0, -2], fov: 50 },
    { f: 883, pos: [-2, 44, 40], look: [0, 0, -4], fov: 52 },
  ],
  list: [
    { f: 985, pos: [5.4, 1.45, GZ + 3.0], look: [4.75, 1.3, GZ], fov: 42 },
    { f: 1029, pos: [5.2, 1.5, GZ + 2.6], look: [4.75, 1.35, GZ], fov: 38 },
  ],
  money: [
    { f: 1101, pos: [-3.4, 2.05, 22.9], look: [-3.3, 1.15, 20.3], fov: 50 },
    { f: 1221, pos: [-3.1, 2.3, 23.6], look: [-3.3, 1.35, 20.2], fov: 50 },
  ],
  world: [
    { f: 1222, pos: [14, 22, 62], look: [0, 2, 10], fov: 50 },
    { f: 1311, pos: [120, 300, 420], look: [0, 0, -60], fov: 50 },
  ],
  wink: [
    { f: 1312, pos: [-8.1, 1.55, -21.4], look: [-9.0, 1.2, -27.0], fov: 42 },
    { f: 1377, pos: [-8.4, 1.5, -22.6], look: [-9.0, 1.25, -27.0], fov: 38 },
  ],
};
const KICKS = [{ f: 22, a: 0.03 }, { f: 266, a: 0.025 }, { f: 1188, a: 0.03 }, { f: 1205, a: 0.04 }];
const keyed = (K, f) => {
  if (f <= K[0].f) return { ...K[0] };
  if (f >= K[K.length - 1].f) return { ...K[K.length - 1] };
  for (let i = 0; i < K.length - 1; i++) if (f >= K[i].f && f <= K[i + 1].f) {
    const t = smooth((f - K[i].f) / (K[i + 1].f - K[i].f)), a = K[i], b = K[i + 1];
    return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll || 0, b.roll || 0, t) };
  }
};
const carryZ = (f) => lerp(26.6, 21.0, ramp(f, 50, 150));
export const camAt = (f) => {
  const S = shotAt(f); let c;
  if (S.id === 'carry') { const z = carryZ(f), t = ramp(f, 50, 150); c = { pos: [lerp(1.6, 0.9, t), lerp(1.2, 1.5, t), z - 3.9], look: [0, 1.35, z], fov: 44 }; }
  else if (S.id === 'enter') { const z = enterZ(f), t = ramp(f, 709, 798); c = { pos: [lerp(1.4, 0.8, t), lerp(0.9, 1.3, t), z - 4.6 - t * 0.6], look: [0, 1.15, z - 0.3], fov: 46 }; }
  else if (S.id === 'grab') { const z = grabZ(f), t = ramp(f, 884, 984); c = { pos: [lerp(5.4, 5.2, t), 1.45, z - 3.6], look: [4.7, 1.15, z - 0.2], fov: 50 }; }
  else if (S.id === 'pile') { const t = smooth(ramp(f, 1030, 1100)), a = lerp(-0.5, 0.45, t), r = lerp(3.4, 3.9, t), cx = GX, cz = GZ - 0.7;
    c = { pos: [cx + Math.sin(a) * r * 0.55, lerp(1.6, 2.0, t), cz - Math.cos(a) * r], look: [cx, 1.05, cz + 0.2], fov: 46 }; }
  else c = keyed(CAMS[S.id], f);
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 7) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 7); c.look = [c.look[0], c.look[1] + s * 3, c.look[2] + s * 2]; c.roll = (c.roll || 0) + s * 20; } }
  const fl = (a, n, k) => (f >= a && f < a + n ? k * (1 - (f - a) / n) : 0);
  c.flash = Math.max(fl(1205, 4, 0.3), fl(1222, 4, 0.25));
  if (S.id === 'route') c.shadowAt = [0, 0, 0];
  if (S.id === 'far') c.shadowAt = [-9, 0, -10];
  if (S.id === 'world') c.shadowAt = [0, 0, 0];
  if (S.id === 'hook') c.shadowAt = [0, 0, 30];
  return c;
};

// ---------- lens ----------
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => {
  const S = shotAt(f), C = camAt(f);
  switch (S.id) {
    case 'hook': return { focus: dist(C.pos, [0, 1.5, 27]), cinf: 4 };
    case 'carry': return { focus: dist(C.pos, [0, 1.4, carryZ(f)]), cinf: 6 };
    case 'far': return { focus: 20, cinf: 0 };
    case 'hide': case 'wink': return { focus: dist(C.pos, [-9.0, 1.3, -26.2]), cinf: 6 };
    case 'staff': return { focus: dist(C.pos, [-9.2, 1.4, -23.4]), cinf: 6 };
    case 'argue': return { focus: dist(C.pos, [-9.0, 1.3, -24.6]), cinf: 5 };
    case 'flowers': return { focus: dist(C.pos, [-4, 1.0, 25.6]), cinf: 5 };
    case 'sweets': return { focus: dist(C.pos, [4.2, 0.9, 25.8]), cinf: 6 };
    case 'bakery': return { focus: dist(C.pos, [8.6, 1.3, 25.6]), cinf: 5 };
    case 'enter': return { focus: dist(C.pos, [0, 1.2, enterZ(f)]), cinf: 5 };
    case 'grab': return { focus: dist(C.pos, [4.75, 1.2, grabZ(f) - 0.5]), cinf: 5 };
    case 'list': return { focus: dist(C.pos, [4.75, 1.5, GZ]), cinf: 7 };
    case 'pile': return { focus: dist(C.pos, [GX, 1.0, GZ - 0.6]), cinf: 5 };
    case 'money': return { focus: dist(C.pos, [-3.3, 1.2, 21.0]), cinf: 6 };
  }
  return { focus: 10, cinf: 0 };
};

// ---------- the cast (our own 2D designs) ----------
const CAST = {
  boss: { outfit: 'suit', top: '#2b3550', tie: '#d8432f', hairStyle: 'hair', hair: '#2e231d', moustache: '#2e231d', glasses: 'round', shoes: '#241a14' },
  aziz: { outfit: 'apron', top: '#f4f1ea', apron: '#2f8a4e', hat: 'cap', hatCol: '#2f8a4e' },
  nodira: { outfit: 'apron', top: '#ffe9c9', apron: '#2f8a4e', hairStyle: 'bun', hair: '#3a2418' },
  mijoz: { outfit: 'hoodie', top: '#3d7bd6', print: '#ffd23a', hairStyle: 'spiky', hair: '#4a3424', pants: '#2f3a4f' },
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
const PUSH = { L: 'hold', R: 'hold' };

export const actorsAt = (f, T) => {
  const S = shotAt(f), out = [];
  const tint = S.light === 'golden' ? '#ffe6cc' : '#ffffff';
  const A = (who, opts, pos, extra = {}) => out.push(K(T, who, { blink: blinkAt(f, who.length * 7), ...opts }, pos, { tint, ...extra }));
  switch (S.id) {
    case 'hook': {
      A('boss', { expr: 'beam', ...mo('Cheering', f + 20), look: 0 }, [0, 0, 26.6]);
      A('aziz', { expr: 'grin', ...mo('Standing_Clap', f), look: 0.3 }, [-1.9, 0, 26.0]);
      A('nodira', { expr: 'smile', ...mo('Standing_Clap', f + 13), look: -0.3 }, [1.9, 0, 26.0]);
      break;
    }
    case 'carry': {
      const z = carryZ(f), w = mo('Walking', f, { arms: false, amp: 1 });
      A('boss', { expr: f < 105 ? 'smirk' : 'sly', ...w, L: f >= 112 ? 'holdUp' : 'hold', R: f >= 138 ? 'holdUp' : 'hold', propL: 'bread', propR: 'milk', look: 0.2 }, [0, 0, z]);
      break;
    }
    case 'far': {
      const z = lerp(-21.5, -25.4, smooth(ramp(f, 196, 244)));
      A('boss', { expr: 'sly', ...mo('Walking', f, { arms: false, amp: 1 }), L: 'holdUp', R: 'holdUp', propL: 'bread', propR: 'milk', look: 0 }, [-9.1, 0, z]);
      break;
    }
    case 'hide': {
      const put = f >= 262;
      A('boss', { expr: f < 268 ? 'sly' : 'wink', L: 'hang', R: put ? (f < 274 ? 'point' : 'thumb') : 'holdUp', propR: put ? null : 'milk', look: f < 268 ? -0.6 : 0.4 }, [-9.35, 0, -25.9], { flip: f < 268 });
      break;
    }
    case 'staff': {
      const t = f - 300;
      A('aziz', { expr: f < 300 ? 'neutral' : f < 345 ? 'shock' : 'think', ...(f < 345 ? mo('Surprised', Math.max(0, t), { once: true }) : mo('Thinking', f - 345)), look: -0.5 }, [-8.4, 0, -23.6], { flip: true });
      A('nodira', { expr: f < 308 ? 'neutral' : f < 360 ? 'shock' : 'nervous', ...(f < 360 ? mo('Surprised', Math.max(0, t - 6), { once: true }) : mo('Shrugging', f - 360)), look: -0.4 }, [-10.2, 0, -23.0], { flip: true });
      break;
    }
    case 'argue': {
      A('aziz', { expr: 'stern', ...mo('Pointing_Forward', f - 391), talk: talk(f, 395, 440), look: 0.4 }, [-9.7, 0, -23.2]);
      A('nodira', { expr: f < 440 ? 'think' : 'nervous', ...mo('Talking_2', f - 391), talk: talk(f, 440, 476), look: 0.3 }, [-8.4, 0, -23.6], { flip: true });
      A('boss', { expr: f < 450 ? 'smirk' : 'sly', ...mo('Thinking', f - 391), look: -0.2 }, [-9.0, 0, -25.9]);
      break;
    }
    case 'flowers': {
      A('boss', { expr: 'smugsmile', ...mo('Pick_Fruit', f - 480, { legs: false }), propR: f < 520 ? 'bouquet' : null, look: -0.4 }, [-2.2, 0, 24.0], { flip: true });
      break;
    }
    case 'sweets': {
      A('nodira', { expr: 'beam', ...mo('Happy', f - 566), look: -0.3 }, [5.4, 0, 24.3]);
      break;
    }
    case 'bakery': {
      A('boss', { expr: f < 640 ? 'smugsmile' : 'beam', ...mo('Happy_Idle', f - 605), headTilt: -8, look: 0.4 }, [7.6, 0, 24.9]);
      A('aziz', { expr: 'grin', ...mo('Lifting_Object', f - 605, { noR: true }), R: 'holdUp', propR: 'bread', look: -0.3 }, [8.5, 0, 27.95], { flip: true });
      break;
    }
    case 'enter': {
      const z = enterZ(f), w = mo('Walking', f, { arms: false, amp: 1 });
      A('mijoz', { expr: f < 760 ? 'smile' : 'think', ...w, ...PUSH, look: 0 }, [0, 0, z]);
      break;
    }
    case 'route': {
      const p = along(routeU(f));
      A('mijoz', { expr: f < 850 ? 'neutral' : 'bored', ...mo('Walking', f * 1.6, { arms: false, amp: 1 }), ...PUSH }, [p.x, 0, p.z], { s: 1.8, blob: false });
      break;
    }
    case 'grab': {
      const z = grabZ(f), near = GRABS.find(([, a]) => f >= a - 8 && f < a + 8);
      A('mijoz', { expr: f < 915 ? 'smile' : 'grin', ...(near ? mo('Pick_Fruit', f - near[1] + 8, { legs: false }) : { ...mo('Walking', f, { arms: false, amp: 1 }), ...PUSH }), look: near ? (near[2][0] < GX ? -0.6 : 0.6) : 0 }, [GX, 0, z], { flip: near && near[2][0] < GX });
      break;
    }
    case 'list': {
      A('mijoz', { expr: f < 1002 ? 'think' : f < 1012 ? 'shock' : 'sly', ...(f < 1010 ? { L: 'holdUp', R: 'chin' } : mo('Shrugging', f - 1010)), propL: f < 1010 ? 'list' : null, look: f < 1002 ? 0 : 0.4 }, [GX, 0, GZ]);
      break;
    }
    case 'pile': {
      A('mijoz', { expr: f < 1060 ? 'shock' : 'beam', ...(f < 1060 ? mo('Surprised', f - 1030, { once: true }) : mo('Excited', f - 1060)), look: -0.2 }, [GX - 0.05, 0, GZ + 0.15]);
      break;
    }
    case 'money': {
      A('boss', { expr: f < 1180 ? 'smugsmile' : 'laugh', ...(f < 1180 ? mo('Standing_Thumbs_Up', f - 1101) : mo('Victory', f - 1180)), look: 0.4 }, [-2.75, 0, 19.5]);
      A('aziz', { expr: f < 1190 ? 'shock' : 'beam', ...(f < 1190 ? mo('Surprised', f - 1110, { once: true }) : mo('Joyful_Jump', f - 1190)), look: -0.4 }, [-3.85, 0, 19.6], { flip: true });
      break;
    }
    case 'world': break;
    case 'wink': {
      A('boss', { expr: f < 1340 ? 'sly' : 'wink', ...(f < 1328 ? mo('Thinking', f - 1312) : { L: 'hang', R: f < 1346 ? 'point' : 'thumb' }), look: f < 1340 ? -0.5 : 0.3 }, [-9.35, 0, -25.9], { flip: f < 1340 });
      break;
    }
  }
  return out;
};

// ---------- 2D effects (drawn on the 600x1000 card, bottom centre = world position) ----------
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
const CONF = ['#ff4d6d', '#ffd23a', '#3dc7ff', '#7ee05a', '#ff8a1f', '#c77dff'];
const confetti = (t, seed) => (p) => { const g = p.g, r = rng(seed);
  for (let i = 0; i < 46; i++) { const a = r() * Math.PI * 2, sp = 120 + r() * 300, x = 300 + Math.cos(a) * sp * t, y = 420 + Math.sin(a) * sp * t * 0.8 + 520 * t * t;
    g.save(); g.translate(x, y); g.rotate(r() * 6 + t * 9 * (r() - 0.5)); g.globalAlpha = 1 - easeIn(t); g.fillStyle = CONF[i % 6]; g.fillRect(-11, -5, 22, 10); g.restore(); }
  g.globalAlpha = 1; };
const aroma = (t, k) => (p) => { const g = p.g; g.lineCap = 'round';
  for (let i = 0; i < 3; i++) { const u = (t + i / 3) % 1, x0 = 210 + i * 90, a = Math.sin(u * Math.PI);
    g.beginPath(); for (let j = 0; j <= 30; j++) { const v = j / 30, y = 900 - u * 380 - v * 330, x = x0 + Math.sin(v * 7 + u * 6 + k) * 34 * (0.4 + v); j ? g.lineTo(x, y) : g.moveTo(x, y); }
    g.strokeStyle = `rgba(255,255,255,${(0.85 * a).toFixed(3)})`; g.lineWidth = 16; g.stroke(); g.strokeStyle = `rgba(255,196,120,${(0.6 * a).toFixed(3)})`; g.lineWidth = 7; g.stroke(); } };
const milkIcon = (g, x, y, s) => { g.save(); g.translate(x, y); g.scale(s, s); g.lineWidth = 7; g.strokeStyle = '#2e211d'; g.lineJoin = 'round';
  g.beginPath(); g.rect(-40, -60, 80, 130); g.fillStyle = '#fff'; g.fill(); g.stroke(); g.beginPath(); g.moveTo(-40, -60); g.lineTo(0, -100); g.lineTo(40, -60); g.closePath(); g.fillStyle = '#f2f2f2'; g.fill(); g.stroke();
  g.fillStyle = '#2f7fd6'; g.fillRect(-36, 4, 72, 24); g.restore(); };
const thought = (t) => (p) => { const g = p.g, k = back(t, 1.4); g.save(); g.translate(300, 600); g.scale(k, k); g.lineWidth = 9; g.strokeStyle = '#2e211d'; g.fillStyle = '#ffffff';
  for (const [x, y, r] of [[-150, 300, 22], [-110, 230, 34]]) { g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); g.stroke(); }
  g.beginPath(); for (let i = 0; i < 9; i++) { const a = i / 9 * Math.PI * 2; g.moveTo(Math.cos(a) * 150 + 60, Math.sin(a) * 110); g.arc(Math.cos(a) * 150, Math.sin(a) * 110, 60, 0, 7); }
  g.fill(); g.stroke(); g.beginPath(); g.ellipse(0, 0, 170, 125, 0, 0, 7); g.fill(); milkIcon(g, 0, 10, 1.05); g.restore(); };
const sparkle = (t) => (p) => { const g = p.g; for (let i = 0; i < 5; i++) { const u = (t * 1.3 + i * 0.21) % 1, a = i * 1.26, x = 300 + Math.cos(a) * 200, y = 500 + Math.sin(a) * 260, r = 46 * Math.sin(u * Math.PI);
  g.beginPath(); for (let k = 0; k < 8; k++) { const b = k * Math.PI / 4 + u, rr = k % 2 ? r * 0.25 : r; g.lineTo(x + Math.cos(b) * rr, y + Math.sin(b) * rr); } g.closePath(); g.fillStyle = '#fff6b0'; g.fill(); } };
export const fxAt = (f, T) => {
  const S = shotAt(f), out = [];
  if (S.id === 'hook') for (const [a, x, seed] of [[0, -1.6, 3], [6, 1.7, 7], [14, 0, 11], [24, -2.5, 5], [32, 2.4, 9]]) { const t = q((f - a) / 30); if (t >= 0 && t < 1) out.push(FX('cf' + seed + t, confetti(t, seed), [x, 1.2, 27.6], 2.4)); }
  if (S.id === 'bakery') for (const [x, z, k] of [[8.4, 27.0, 0], [9.8, 26.9, 2], [9.1, 25.6, 4], [9.2, 28.3, 1]]) { const t = q(((f - 605) / 60) % 1); out.push(FX('ar' + k + t, aroma(t, k), [x, 0.75, z], 1.3, { order: 6 })); }
  if (S.id === 'enter' && f > 740) { const t = q(ramp(f, 740, 752)); out.push(FX('th' + t, thought(t), [0.75, 1.9, enterZ(f) + 0.05], 0.75, { order: 7 })); }
  if ((S.id === 'hide' && f > 264) || (S.id === 'wink' && f > 1328)) { const t = q(((f % 40) / 40)); out.push(FX('sp' + t, sparkle(t), [-8.75, 0.95, -27.1], 0.45, { order: 7 })); }
  if (S.id === 'money' && f > 1186) { const t = q(((f - 1186) % 30) / 30); out.push(FX('spm' + t, sparkle(t), [-3.3, 1.0, 21.2], 1.0, { order: 7 })); }
  return out;
};
