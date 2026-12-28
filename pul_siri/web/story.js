// "Pul siri": the five tiny rings hidden on banknotes. 38.17 s, 1146 frames. Word starts come from transcribe.py
export const FPS = 30, TOTAL = 1146;
export const SHOTS = [
  { id: 'open', a: 0, b: 54, set: 'studio' }, { id: 'draw', a: 55, b: 134, set: 'studio' }, { id: 'rings', a: 135, b: 178, set: 'studio' }, { id: 'sneak', a: 179, b: 210, set: 'studio' },
  { id: 'people', a: 211, b: 247, set: 'plaza' }, { id: 'tellers', a: 248, b: 310, set: 'bank' }, { id: 'years', a: 311, b: 338, set: 'bank' }, { id: 'ignore', a: 339, b: 385, set: 'plaza' },
  { id: 'art', a: 386, b: 459, set: 'gallery' }, { id: 'dots', a: 460, b: 528, set: 'gallery', flip: 1 }, { id: 'steal', a: 529, b: 571, set: 'copy' }, { id: 'print', a: 572, b: 621, set: 'copy' },
  { id: 'scan', a: 622, b: 694, set: 'copy' }, { id: 'stop', a: 695, b: 739, set: 'copy' }, { id: 'black', a: 740, b: 787, set: 'copy' }, { id: 'world', a: 788, b: 881, set: 'world' },
  { id: 'app', a: 882, b: 913, set: 'app' }, { id: 'chip', a: 914, b: 1000, set: 'chip' }, { id: 'simple', a: 1001, b: 1046, set: 'studio' }, { id: 'factory', a: 1047, b: 1145, set: 'factory' } ];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const OFF = { studio: 0, bank: 100, plaza: 200, gallery: 300, copy: 400, world: 500, app: 600, chip: 700, factory: 800 };
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const back = (t, s = 1.7) => { t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1; };
const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
const ramp = (f, a, b) => clamp((f - a) / (b - a));

// ---------- banknote geometry shared with money.js (canvas units 1024x512, world 3.2x1.6 m) ----------
export const BILL = { w: 3.2, h: 1.6 };
export const RING = { cx: 762, cy: 256, r: 17, p: [[-78, -40], [2, -82], [74, -22], [-14, 26], [44, 84]] };
RING.x = (RING.cx - 512) / 320;
export const ringXY = (i) => [(RING.cx + RING.p[i][0] - 512) / 320, (256 - RING.cy - RING.p[i][1]) / 320];
export const V1 = { by: 1.62, penU: (f) => lerp(0.06, 0.985, ramp(f, 52, 130)), ringT: (f, i) => ramp(f, 138 + i * 8, 144.5 + i * 8),
  pen: (f) => { if (f < 135) { const u = V1.penU(f); return [(u - 0.5) * BILL.w, V1.by + 0.42 * Math.sin(f * 0.33) + 0.06 * Math.sin(f * 0.9)]; }
    const i = clamp(Math.floor((f - 138) / 8), 0, 4), t = V1.ringT(f, i), at = (k, q) => { const [x, y] = ringXY(k), r = RING.r / 320, a = Math.PI / 2 - q * 6.2832; return [x + Math.cos(a) * r, V1.by + y + Math.sin(a) * r]; };
    if (t < 1 || i === 4) return at(i, t); const g = smooth((f - 144.5 - i * 8) / 1.5), A = at(i, 1), B = at(i + 1, 0); return [lerp(A[0], B[0], g), lerp(A[1], B[1], g)]; } };
export const beltAt = (f) => { const v = 0.062; return f < 1108 ? (f - 1000) * v : (108 + 4 * (1 - Math.exp(-(f - 1108) / 3))) * v; };

const BASE = { az: 118, el: 56, sky: '#dfe6ff', ground: '#a88a8a', hemi: 1.75, sun: '#fff0d2', sunI: 1.75, fog: '#eaf0ff', fogNear: 22, fogFar: 90,
  skyTop: '#3f80d4', skyHor: '#c3daf2', sat: 1.22, vig: 0.42, shadowExt: 8, bloom: 0.5, ao: 0.5, rim: 0.12 };
const LSET = { plaza: { fog: '#cfe4ff', fogNear: 60, fogFar: 260, az: 66, sunI: 1.95, skyTop: '#2f8fee', skyHor: '#cfefff', shadowExt: 10 }, bank: { az: 70 }, gallery: { az: 76 }, copy: { az: 62, sky: '#cfd8ff', hemi: 1.55 },
  world: { skyTop: '#4a2fa8', skyHor: '#4a2fa8', fog: '#4a2fa8', fogNear: 30, fogFar: 120, shadowExt: 11, az: 130, el: 50, vig: 0.36 }, app: { az: 64 }, chip: { sky: '#b8d8ff', ground: '#205a50', hemi: 1.45, sunI: 1.7, az: 70, bloom: 0.8 }, factory: { sky: '#cdbcff', ground: '#6a4a80', hemi: 1.45, sun: '#ffdca0', sunI: 1.8, az: 62, shadowExt: 9, vig: 0.5 }, studio: { az: 66 } };
export const lightFor = (S, f) => ({ ...BASE, ...LSET[S.set], ...(S.flip ? { az: 112 } : {}), ...(S.id === 'sneak' ? { hemi: 1.0, sunI: 1.2, vig: 0.7, gain: '#e4e0ff' } : {}), ...(S.id === 'steal' ? { hemi: 1.15, sunI: 1.2, vig: 0.66, gain: '#dfe6ff' } : {}),
  ...(S.id === 'years' ? { gain: ['#fff', '#fff6dc', '#ffeacf', '#e4ecff'][SEAS(f)] } : {}),
  ...((S.id === 'stop' || S.id === 'black') ? { gain: Math.sin(f * 0.5) > -0.2 ? '#ffd8d0' : '#e6ecff', hemi: 1.3, vig: 0.6 } : {}), ...(S.id === 'chip' && f >= 962 ? { gain: Math.sin(f * 0.6) > 0 ? '#ffdcd4' : '#fff0ea' } : {}), ...(S.id === 'simple' ? { vig: 0.6, gain: '#fff4dc' } : {}) });
const SEQ = [0, 2, 3, 1, 2, 3];
export const SEAS = (f) => SEQ[Math.floor(clamp((f - 311) / 28, 0, 0.99) * 6)];
export const worldAt = (f) => ({ });
// camera keys are local to each set
const RXW = RING.x, BY = V1.by;
const CAMS = {
  open: [ { f: 0, pos: [0.25, 1.5, 2.55], look: [0.02, 1.62, 0.3], fov: 42, roll: -7 }, { f: 16, pos: [0.1, 1.45, 3.7], look: [0, 1.75, 0], fov: 50, roll: 3 }, { f: 54, pos: [-0.2, 1.4, 5.0], look: [0, 1.95, -0.6], fov: 53, roll: -1 } ],
  sneak: [ { f: 179, pos: [0.75, 1.55, 3.3], look: [0.55, 1.45, 0], fov: 48, roll: 4 }, { f: 210, pos: [0.5, 1.5, 2.65], look: [0.46, 1.47, 0], fov: 47, roll: -2 } ],
  people: [ { f: 211, pos: [0.9, 1.3, 4.9], look: [0.05, 1.45, 0], fov: 52, roll: 4 }, { f: 247, pos: [-0.2, 1.45, 4.4], look: [0.17, 1.45, 0], fov: 52, roll: -2 } ],
  tellers: [ { f: 248, pos: [-1.5, 1.45, 3.0], look: [-1.15, 1.62, -0.4], fov: 52, roll: -4 }, { f: 310, pos: [1.2, 1.6, 3.5], look: [0.75, 1.68, -0.4], fov: 52, roll: 3 } ],
  years: [ { f: 311, pos: [0.35, 1.6, 3.5], look: [0, 1.85, -0.6], fov: 52, roll: 3 }, { f: 338, pos: [-0.15, 1.6, 2.7], look: [0, 1.78, -0.6], fov: 52, roll: -2 } ],
  ignore: [ { f: 339, pos: [0.5, 1.2, 4.6], look: [0.3, 1.8, -1], fov: 54, roll: -4 }, { f: 385, pos: [0.65, 1.5, 3.4], look: [0.6, 1.95, -1.4], fov: 54, roll: 2 } ],
  art: [ { f: 386, pos: [-0.5, 1.4, 4.0], look: [0.1, 1.75, -1], fov: 52, roll: -4 }, { f: 459, pos: [0.2, 1.6, 3.4], look: [0.0, 1.85, -1], fov: 52, roll: 2 } ],
  dots: [ { f: 460, pos: [0.6, 1.5, 3.9], look: [0.05, 1.95, -1], fov: 54, roll: 4 }, { f: 528, pos: [-0.15, 1.55, 3.5], look: [0.0, 1.9, -1], fov: 54, roll: -2 } ],
  steal: [ { f: 529, pos: [0.6, 1.0, 5.2], look: [0, 1.35, 0], fov: 50, roll: -6 }, { f: 571, pos: [-0.25, 1.35, 5.0], look: [0, 1.3, 1], fov: 48, roll: 2 } ],
  print: [ { f: 572, pos: [1.3, 0.7, 2.7], look: [0, 1.0, 0], fov: 52, roll: 7 }, { f: 590, pos: [0.35, 1.2, 3.5], look: [0, 1.25, 0], fov: 52, roll: 0 }, { f: 621, pos: [-0.35, 1.35, 3.7], look: [0, 1.35, 0], fov: 52, roll: -3 } ],
  scan: [ { f: 622, pos: [0.35, 2.5, 2.5], look: [0, 1.25, -0.2], fov: 52, roll: -3 }, { f: 655, pos: [0.1, 2.25, 2.8], look: [0, 1.25, -0.2], fov: 52, roll: 2 }, { f: 694, pos: [-0.3, 1.8, 2.9], look: [0, 1.25, -0.2], fov: 51, roll: -2 } ],
  stop: [ { f: 695, pos: [0.4, 1.4, 3.4], look: [0, 1.3, -0.3], fov: 52, roll: 5 }, { f: 716, pos: [0, 1.4, 3.1], look: [0, 1.3, -0.3], fov: 52, roll: -4 }, { f: 739, pos: [-0.2, 1.5, 2.75], look: [0.02, 1.4, -0.3], fov: 51, roll: 1 } ],
  black: [ { f: 740, pos: [0.35, 1.45, 3.1], look: [0, 1.15, 0], fov: 52, roll: -4 }, { f: 787, pos: [0, 1.5, 3.9], look: [0, 1.42, 0], fov: 50, roll: 1 } ],
  world: [ { f: 788, pos: [2.9, 1.3, 0.5], look: [2.5, 0.1, -1.7], fov: 56, roll: 8 }, { f: 814, pos: [2.0, 3.0, 2.2], look: [1.6, 0, -1.2], fov: 54, roll: 4 }, { f: 846, pos: [1.0, 7.2, 2.6], look: [0.9, 0, -0.5], fov: 54, roll: -3 }, { f: 881, pos: [-0.7, 10.4, 1.7], look: [-0.7, 0, -0.1], fov: 54, roll: -8 } ],
  app: [ { f: 882, pos: [0.5, 1.6, 4.3], look: [0.0, 1.8, -0.3], fov: 52, roll: 4 }, { f: 913, pos: [-0.1, 1.65, 3.9], look: [0.0, 1.85, -0.3], fov: 52, roll: -2 } ],
  chip: [ { f: 914, pos: [0.9, 1.2, 5.6], look: [0.1, 2.1, 0], fov: 54, roll: 5 }, { f: 942, pos: [0.35, 1.75, 4.3], look: [0.25, 2.1, 0], fov: 52, roll: 0 }, { f: 960, pos: [0.25, 1.85, 4.2], look: [0.2, 2.1, 0], fov: 52, roll: -2 }, { f: 1000, pos: [0, 1.95, 5.1], look: [0.05, 2.1, 0], fov: 52, roll: 2 } ],
  simple: [ { f: 1001, pos: [0.6, 1.8, 3.3], look: [0.3, 2.1, -1], fov: 50, roll: 5 }, { f: 1020, pos: [0.15, 1.5, 4.3], look: [0, 1.65, 0], fov: 50, roll: 0 }, { f: 1046, pos: [-0.15, 1.45, 3.8], look: [0, 1.5, 0], fov: 50, roll: -2 } ],
  factory: [ { f: 1047, pos: [0.6, 2.1, 4.0], look: [0, 1.35, -1.6], fov: 56, roll: -5 }, { f: 1078, pos: [-0.3, 2.5, 4.0], look: [0, 1.3, -1.2], fov: 56, roll: 2 }, { f: 1104, pos: [0.2, 1.9, 4.8], look: [0, 1.7, -1], fov: 54, roll: 0 }, { f: 1145, pos: [0, 1.5, 5.0], look: [0, 1.9, 0.5], fov: 52, roll: -1 } ] };
const FOCUS = { open: [0, 1.4, 0.6], draw: [0, 1.6, -0.9], rings: [RXW, BY, -0.9], sneak: [0.5, 1.4, 0], people: [0, 1.3, 0.4], tellers: [0, 1.3, -0.6], years: [0, 1.4, -0.7], ignore: [0.5, 1.6, -1], art: [0, 1.6, -0.6], dots: [0, 1.6, -0.6], steal: [0, 1.2, 1.5], print: [0, 1, 0.3], scan: [0, 1.1, 0], stop: [0, 1.2, 0], black: [0, 1.1, 0.5], world: [1, 0, -1], app: [0, 1.6, 0], chip: [0, 1.8, 0], simple: [0, 1.4, 0.4], factory: [0, 1.4, 0] };
const KICKS = [{ f: 0, a: 0.03 }, { f: 231, a: 0.015 }, { f: 474, a: 0.015 }, { f: 599, a: 0.015 }, { f: 655, a: 0.025 }, { f: 678, a: 0.02 }, { f: 697, a: 0.03 }, { f: 705, a: 0.03 }, { f: 716, a: 0.045 }, { f: 745, a: 0.02 }, { f: 896, a: 0.04 }, { f: 963, a: 0.045 }, { f: 1112, a: 0.06 }];
const keyed = (K, f) => {
  if (f <= K[0].f) return { ...K[0] };
  if (f >= K[K.length - 1].f) return { ...K[K.length - 1] };
  for (let i = 0; i < K.length - 1; i++) if (f >= K[i].f && f <= K[i + 1].f) {
    const t = ((x) => 0.35 * x + 0.65 * smooth(x))((f - K[i].f) / (K[i + 1].f - K[i].f)), a = K[i], b = K[i + 1];
    return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll || 0, b.roll || 0, t) };
  }
};
const drawX = (f) => lerp(-1.45, 0.62, smooth(ramp(f, 55, 132)));
export const camAt = (f) => { const S = shotAt(f), X = OFF[S.set]; let c;
  if (S.id === 'draw') { const x = drawX(f), u = ramp(f, 55, 134); c = { pos: [x + lerp(0.5, -0.3, u), 1.45, lerp(3.0, 2.75, u)], look: [x, 1.5, -0.8], fov: 50, roll: lerp(4, -3, u) }; }
  else if (S.id === 'rings') { const u = ramp(f, 135, 178), p = V1.pen(clamp(f, 138, 177)); c = { pos: [lerp(RXW - 0.18, RXW + 0.05, u) + (p[0] - RXW) * 0.25, BY + lerp(0.1, 0.0, u), lerp(0.42, 0.5, u)], look: [lerp(RXW, p[0], 0.3), lerp(BY, p[1], 0.3), -0.9], fov: 44, roll: lerp(-6, 3, u) }; }
  else c = keyed(CAMS[S.id], f);
  c.pos = [c.pos[0] + 0.012 * Math.sin(f * 0.13), c.pos[1] + 0.010 * Math.sin(f * 0.17 + 1), c.pos[2]]; c.look = [...c.look]; c.roll = c.roll || 0;
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 8) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 8); c.look[1] += s * 2; c.roll += s * 22; } }
  c.flash = Math.max(0, ...SHOTS.slice(1).map((s) => (f >= s.a && f < s.a + 2 ? 0.07 * (1 - (f - s.a) / 2) : 0)), f >= 1112 && f < 1117 ? 0.4 * (1 - (f - 1112) / 5) : 0);
  const F = S.id === 'draw' ? [drawX(f), 1.4, -0.8] : FOCUS[S.id]; c.pos[0] += X; c.look[0] += X; c.F = [F[0] + X, F[1], F[2]]; c.shadowAt = [F[0] + X, 0, F[2]]; return c; };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f); return { focus: dist(C.pos, C.F), cinf: { plaza: 6, bank: 7, copy: 8, factory: 5, app: 5 }[S.set] || 0, near: 0.12 }; };
const CAST = {
  usta: { outfit: 'artist', top: '#fff4e0', apron: '#1f9aa0', hat: 'beret', hatCol: '#d8265e', hair: '#5a2f1c', moustache: '#5a2f1c', glasses: 'round' },
  ogri: { outfit: 'striped', top: '#2a2a35', pants: '#4a3f70', hat: 'beanie', hatCol: '#e2562c', goatee: '#3a2a22' }, ogri2: { outfit: 'striped', top: '#7a2a5a', pants: '#2f3a5a', hat: 'flatcap', hatCol: '#6a7a3a' },
  muz: { outfit: 'apron', top: '#ff7fb0', hat: 'paper', hair: '#3a2a22' }, xaridor: { outfit: 'dress', top: '#ff8a2a', hairStyle: 'pigtails', hair: '#7a3a1c' },
  kassa1: { outfit: 'suit', top: '#5a3f9a', tie: '#ffcf2e', hat: 'visor', hatCol: '#2fae6a', hair: '#6a3a20' }, kassa2: { outfit: 'suit', top: '#c0392b', shirt: '#fff0e0', hairStyle: 'bun', hair: '#e0a030', glasses: 'round' }, kassa3: { outfit: 'suit', top: '#1f7a8a', tie: '#ff6f9c', hat: 'visor', hatCol: '#ff8a1f', hair: '#1f1a20' },
  y1: { outfit: 'suit', top: '#c0392b', tie: '#ffcf2e', hairStyle: 'hair', hair: '#6a3a20' }, y2: { outfit: 'suit', top: '#c0392b', tie: '#ffcf2e', hairStyle: 'hair', hair: '#8a8a92', moustache: '#8a8a92' }, y3: { outfit: 'suit', top: '#c0392b', tie: '#ffcf2e', hairStyle: 'bald', hair: '#ffffff', moustache: '#ffffff', beard: '#ffffff', glasses: 'round' },
  p1: { outfit: 'hoodie', top: '#3fae5a', hairStyle: 'spiky', hair: '#e0a030' }, p2: { outfit: 'dress', top: '#8a4fe0', hat: 'straw', hairStyle: 'pigtails', hair: '#3a2418' }, p3: { outfit: 'trench', top: '#c99a5a', hat: 'fedora', hatCol: '#5a4a6a' }, p4: { outfit: 'school', top: '#8fd4ff', pants: '#d8265e', backpack: '#ffcf2e', hairStyle: 'curly', hair: '#2a1d1a' }, p5: { outfit: 'tee', top: '#ff5a4d', hat: 'phones', hair: '#5a3420' },
  oyim: { outfit: 'dress', top: '#1fa08a', hairStyle: 'bun', hair: '#2b211c' }, amaki: { outfit: 'trench', top: '#8a6fd0', hat: 'bowler', hatCol: '#3a2f4a', beard: '#c98a4a' }, dizayn: { outfit: 'hoodie', top: '#ffb71a', print: '#e2362c', hat: 'phones', hair: '#b8386a', hairStyle: 'pigtails' },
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

const flapA = (f, k = 0) => ({ L: { a: 'wave', b: 'up', t: r1(0.5 + 0.5 * Math.sin(f * 0.6 + k)) }, R: { a: 'up', b: 'wave', t: r1(0.5 + 0.5 * Math.sin(f * 0.6 + k)) } });
export const actorsAt = (f, T) => {
  const S = shotAt(f), out = [], X = OFF[S.set];
  const A = (who, opts, pos, extra = {}) => { const o = { blink: blinkAt(f, who.length * 7), ...opts }, cy = extra.cy ?? 975;
    out.push({ key: who + JSON.stringify(o) + cy + (extra.pk || ''), draw: (p) => { const g = p.g; g.save(); g.translate(300, cy); g.scale(extra.cs || CS, extra.cs || CS); T.rick(g, CAST[who], o); if (extra.post) extra.post(g); g.restore(); }, x: pos[0] + X, y: pos[1], z: pos[2], ground: extra.g0 ?? 0, ...extra }); };
  const bob = (k = 0) => Math.abs(Math.sin(f * 0.4 + k)), osc = (w, k = 0) => r1(0.5 + 0.5 * Math.sin(f * w + k));
  switch (S.id) {
    case 'open': A('usta', { expr: f < 20 ? 'hungry' : 'proud', L: f < 20 ? { a: 'up', b: 'wave', t: osc(0.5) } : 'hip', R: { a: 'up', b: 'holdUp', t: r1(0.5 * osc(0.45)) }, propR: 'pen', headTilt: tilt(f, 6, 0.3), look: tilt(f, 0.6, 0.2) }, [0, 0.07 * bob(), 0.35]); break;
    case 'draw': { const x = V1.pen(f)[0] - 0.62; A('usta', { expr: f < 95 ? 'smile' : 'bliss', R: { a: 'point', b: 'wave', t: r1(clamp(0.5 + 0.5 * Math.sin(f * 0.33))) }, L: 'hip', look: 1, headTilt: tilt(f, 5, 0.28) }, [x, 0.02 * bob(), -0.42]); break; }
    case 'sneak': A('usta', { expr: f < 198 ? 'sly' : 'wink', L: f < 194 ? 'hip' : 'mouth', R: f < 194 ? 'hang' : 'hip', look: f < 194 ? r1(Math.sign(Math.sin((f - 179) * 0.42)) * 1) : 0, headTilt: f < 194 ? r1(9 * Math.sin((f - 179) * 0.42)) : tilt(f, 5, 0.3) }, [0.2, 0, 0.1]); break;
    case 'people': { A('muz', { expr: f < 232 ? 'smile' : 'laugh', L: f < 232 ? 'hip' : 'holdUp', propL: f < 232 ? null : 'cone', R: f < 224 ? 'point' : 'wave', headTilt: tilt(f, 6, 0.3) }, [-0.42, 0.03 * bob(), -0.62]); A('xaridor', { expr: f < 232 ? 'grin' : 'beam', L: f < 236 ? 'point' : { a: 'wave', b: 'up', t: osc(0.5) }, R: 'hip', look: -0.8, headTilt: tilt(f, 6, 0.28, 1) }, [0.72, 0.03 * bob(1), 1.0]); break; }
    case 'tellers': ['kassa1', 'kassa2', 'kassa3'].forEach((w, k) => A(w, { expr: ['bored', 'smile', 'sleepy'][k], ...mo('Talking', f * 1.6 + k * 40, { legs: false, amp: 1.2 }), look: [0.9, 0.7, 0.9][k], headTilt: tilt(f, 5, 0.2, k) }, [(k - 1) * 1.3 - 0.1, 0.1, -0.75])); break;
    case 'years': { const k = f < 320 ? 'y1' : f < 329 ? 'y2' : 'y3'; A(k, { expr: { y1: 'smile', y2: 'bored', y3: 'sleepy' }[k], ...mo('Talking', f * 2, { legs: false, amp: 1.2 }), look: 0.8, headTilt: k === 'y3' ? tilt(f, 8, 0.4) : tilt(f, 5, 0.3) }, [-0.08, k === 'y3' ? 0.04 : 0.1, -0.75], { squash: 0 }); break; }
    case 'ignore': [['p1', 1, 330, -0.3, 'bored'], ['p3', -1, 334, 0.3, 'stern'], ['p2', 1, 350, 0.1, 'smile'], ['p5', -1, 354, -0.1, 'bliss'], ['p4', 1, 371, -0.75, 'bored']].forEach(([w, d, t0, z, e], k) => { const t = (f - t0) / 40; if (t < 0 || t > 1.15) return; A(w, { expr: e, ...mo('Walking', f * 1.5 + k * 11, { amp: 1.4 }), look: d * 0.6, headTilt: tilt(f, 4, 0.3, k) }, [0.45 + d * lerp(-2.0, 2.0, t), 0.03 * bob(k), z]); }); break;
    case 'art': A('oyim', { expr: f < 413 ? 'grin' : 'bliss', ...(f < 413 ? { L: 'hip', R: 'point' } : { L: { a: 'mouth', b: 'hold', t: osc(0.25) }, R: { a: 'mouth', b: 'hold', t: osc(0.25) } }), look: 0.8, headTilt: tilt(f, 8, 0.22) }, [-0.42, 0.03 * bob(), 0.0]); break;
    case 'dots': A('amaki', { expr: f < 478 ? 'think' : f < 505 ? 'stern' : 'bored', ...(f < 505 ? { L: 'hip', R: 'chin' } : mo('Shrugging', (f - 505) * 1.6, { legs: false })), look: 0.9, headTilt: tilt(f, 7, 0.2) }, [-0.45, 0, 0.05]); break;
    case 'steal': { const t = ramp(f, 520, 578); A('ogri', { expr: 'sly', ...mo('Walking', f * 1.15, { arms: false, amp: 1.5 }), L: 'mouth', R: 'holdUp', propR: 'note', look: r1(Math.sin(f * 0.3)), headTilt: tilt(f, 8, 0.3) }, [0.15 * Math.sin(f * 0.12), 0.07 * bob(), lerp(0.5, 2.6, t)]); break; }
    case 'print': A('ogri', { expr: f < 590 ? 'smirk' : 'hungry', L: f < 590 ? 'hip' : { a: 'wave', b: 'up', t: osc(0.5) }, R: f < 590 ? 'chin' : { a: 'wave', b: 'up', t: osc(0.5, 2) }, look: 0, headTilt: tilt(f, 7, 0.35) }, [0.0, 0.12 + (f > 590 ? 0.08 * bob() : 0), -0.95]); break;
    case 'scan': A('ogri', { expr: f < 655 ? 'sly' : f < 676 ? 'grin' : 'proud', L: f < 648 ? 'hold' : 'hip', R: f < 648 ? 'hold' : f < 688 ? { a: 'up', b: 'hold', t: r1(smooth(ramp(f, 668, 678))) } : 'up', look: f < 655 ? 0 : tilt(f, 1, 0.25), headTilt: tilt(f, 6, 0.3) }, [0.12, 0.1, -0.92]); break;
    case 'stop': A('ogri', { expr: f < 707 ? 'shock' : 'panic', ...(f < 707 ? { L: 'hip', R: 'wave' } : flapA(f)), headTilt: tilt(f, 8, 0.6) }, [-0.15, 0.1 + 0.05 * bob(), -0.92]); break;
    case 'black': A('ogri', { expr: f < 760 ? 'nervous' : 'shock', ...(f < 760 ? { L: 'mouth', R: 'mouth' } : flapA(f)), headTilt: tilt(f, 7, 0.4) }, [-0.15, 0.12, -0.92]); break;
    case 'app': A('dizayn', { expr: f < 895 ? 'smile' : 'shock', L: f < 895 ? 'hip' : 'up', R: f < 895 ? 'point' : 'up', look: 0.7, headTilt: tilt(f, 7, 0.35) }, [-0.5, 0.03 * bob(), 0.75]); break;
    case 'simple': A('usta', { expr: f < 1022 ? 'smirk' : 'proud', L: f < 1010 ? 'hip' : { a: 'wave', b: 'up', t: osc(0.25) }, R: f < 1010 ? 'thumb' : { a: 'wave', b: 'up', t: osc(0.25, 1) }, look: tilt(f, 0.8, 0.15), headTilt: tilt(f, 5, 0.2) }, [0, 0.03 * bob(), 0.1]); break;
    case 'factory': { const hit = f >= 1112, e1 = f < 1066 ? 'laugh' : hit ? 'dizzy' : 'panic'; globalThis.SPIN = -f * 0.35;
      A('ogri', { expr: e1, ...(hit ? { L: 'hang', R: 'hang' } : f < 1066 ? { L: 'hip', R: 'point' } : flapA(f)), headTilt: tilt(f, hit ? 10 : 7, 0.4), ...(hit ? { blink: 0 } : {}) }, [-1.02, hit ? 0 : 0.06 * bob(), -0.35], { pk: hit ? f : 0 });
      A('ogri2', { expr: f < 1072 ? 'grin' : hit ? 'dizzy' : 'pain', ...(hit ? { L: 'hang', R: 'hang' } : f < 1072 ? { L: 'point', R: 'hip' } : flapA(f, 2)), headTilt: tilt(f, hit ? 10 : 7, 0.4, 2), ...(hit ? { blink: 0 } : {}) }, [1.02, hit ? 0 : 0.06 * bob(1), -0.5], { pk: hit ? f : 0 });
      if (f >= 1117) { const t = back((f - 1117) / 8); A('usta', { expr: f < 1126 ? 'proud' : 'wink', L: 'hip', R: f < 1126 ? 'up' : 'thumb', headTilt: tilt(f, 5, 0.25) }, [0, lerp(-1.9, 0, t), 2.35]); } break; }
  }
  return out; };
const q2 = (x) => Math.round(x * 100) / 100;
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
export const fxAt = (f, T) => { const S = shotAt(f), out = [];
  const puff = (a, x, z, s = 1, n = 16, y = 0) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('puff' + t, (p) => { p.g.translate(150, 560); p.g.scale(1.4, 1.4); T.fxPuff(p, t); }, [x, y, z], s)); };
  const burst = (a, x, y, z, s, n = 10) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('b' + t, (p) => { p.g.translate(50, 450); T.fxBurst(p, t, '#ffe45c', 12, 60, 240); }, [x, y, z], s)); };
  if (S.id === 'open') { burst(1, 0.75, 1.35, 0.5, 1.1, 9); }
  if (S.id === 'rings') for (let i = 0; i < 5; i++) { const [x, y] = ringXY(i); burst(144 + i * 8, x, BY + y - 0.13, -0.84, 0.18, 7); }
  if (S.id === 'people') { burst(234, -0.1, 1.05, 0.7, 0.7, 9); }
  if (S.id === 'years') { puff(319, 0, -0.55, 1.7, 9, 0.5); puff(328, 0, -0.55, 1.7, 9, 0.5); }
  if (S.id === 'print') for (let i = 0; i < 4; i++) burst(592 + i * 5, -0.6 + i * 0.4, 2.45, 0.1, 0.5, 8);
  if (S.id === 'scan') { puff(655, -0.45, 0.6, 0.7, 12, 0.75); puff(656, 0.5, 0.6, 0.7, 12, 0.75); burst(679, 0.6, 0.72, 0.6, 0.5, 8); }
  if (S.id === 'stop') { burst(716, 0.3, 0.9, 0.55, 1.0, 9); }
  if (S.id === 'app') burst(896, 0.12, 1.4, 0.1, 1.5, 9);
  if (S.id === 'chip') burst(964, 0.02, 0.95, 1.5, 1.7, 10);
  if (S.id === 'factory') { for (let i = 0; i < 6; i++) puff(1062 + i * 8, i % 2 ? 0.5 : -0.5, -0.8, 0.8, 14, 0.8); burst(1112, 0, 1.6, 0.6, 2.2, 10); puff(1112, -0.8, 0.7, 1.4, 18, 0.7); puff(1112, 0.8, 0.7, 1.4, 18, 0.7); puff(1118, -0.4, 2.1, 1.0, 14); puff(1118, 0.4, 2.1, 1.0, 14); }
  out.forEach((o) => { o.x += OFF[S.set]; });
  return out; };
