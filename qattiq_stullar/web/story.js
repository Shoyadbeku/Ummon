// "Qattiq stullar" test, 6.33 s. Words: restorani 23-40, egasi 40-56, zaldagi 56-70, yumshoq 70-86, divanlarni 86-104, olib 104-113, tashlab 113-124 |
// o'rniga 127-143, qattiq 143-161, stullar 161-176, qo'ydirdi 176-188.
export const FPS = 30, TOTAL = 1280;
export const SHOTS = [
  { id: 'hook', a: 0, b: 39 }, { id: 'hall', a: 40, b: 69 }, { id: 'sofa', a: 70, b: 126 }, { id: 'slam', a: 127, b: 160 }, { id: 'wide', a: 161, b: 189 },
  { id: 'paint', a: 190, b: 238 }, { id: 'paintWide', a: 239, b: 304 }, { id: 'mgr', a: 305, b: 360 }, { id: 'demo', a: 361, b: 448 }, { id: 'flee', a: 449, b: 529, set: 'street' },
  { id: 'design', a: 530, b: 587 }, { id: 'eyes', a: 588, b: 646, set: 'burst' }, { id: 'office', a: 647, b: 693, set: 'office' }, { id: 'board', a: 694, b: 760, set: 'office' },
  { id: 'enter', a: 761, b: 805 }, { id: 'brain', a: 806, b: 899, set: 'burst' }, { id: 'sit20', a: 900, b: 950 }, { id: 'clock', a: 951, b: 979, set: 'clock' }, { id: 'jump', a: 980, b: 1011 },
  { id: 'eat', a: 1012, b: 1102 }, { id: 'swap', a: 1103, b: 1173 }, { id: 'queue', a: 1174, b: 1215, set: 'street' }, { id: 'money', a: 1216, b: 1279 } ];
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
const lightX = (S, f) => {
  if (S.set === 'street') { const n = S.id === 'queue' ? smooth(ramp(f, 1180, 1214)) : 0; const mixc = (a, b) => '#' + [1, 3, 5].map((i) => Math.round(lerp(parseInt(a.slice(i, i + 2), 16), parseInt(b.slice(i, i + 2), 16), n)).toString(16).padStart(2, '0')).join('');
    return { fogNear: 60, fogFar: 260, fog: '#cfe4ff', shadowExt: 12, sky: mixc('#dfe6ff', '#a9a0dc'), sun: mixc('#fff0d2', '#ff9a5a'), sunI: lerp(1.9, 1.5, n), hemi: lerp(1.75, 1.6, n), el: lerp(56, 28, n), az: 100, skyTop: mixc('#3f8fe8', '#3a2f86'), skyHor: mixc('#cfeaff', '#ff9a6a'), gain: mixc('#ffffff', '#ffe6da') }; }
  if (S.set === 'office') return { sky: '#8f9ce8', ground: '#4a3a5a', hemi: 1.2, sun: '#ffd49a', sunI: 1.5, fog: '#1c2350', vig: 0.62, gain: '#f2ecff', bloom: 0.7 };
  if (S.set === 'burst') return { ao: 0.2, vig: 0.3 };
  return {}; };
export const lightFor = (S, f) => ({ ...BASE, ...lightX(S, f), ...(S.id === 'sofa' && f < 104 ? { gain: '#fff4e0' } : {}), ...(S.id === 'slam' ? { gain: '#f4f4ff', hemi: 1.6 } : {}) });

const YANK = 105, C0 = 131, LAND = [144, 148];
const yx = (f) => { const t = ramp(f, YANK, YANK + 14); return 9 * t * t * (3 - 2 * t) ; };
export const worldAt = (f) => ({
  sofas: f < 127, sofaX: f < YANK ? (f > 97 ? -0.10 * smooth(ramp(f, 97, YANK)) : 0) : yx(f) - 0.10 * (1 - ramp(f, YANK, YANK + 3)), sofaTilt: f < YANK ? 0 : 0.10 * Math.sin(ramp(f, YANK, YANK + 14) * Math.PI),
  sink: f < YANK ? [1 + 0.7 * Math.sin(f * 0.16), 1 + 0.7 * Math.sin(f * 0.16 + 1.5)] : [0, 0], chair0: f < 127 ? 1e6 : C0, shake: f >= C0 ? Math.max(0, 1 - (f - LAND[0]) / 40) : 0,
  red: f < 239 ? lerp(0.26, 0.66, ramp(f, 196, 236)) : lerp(0.3, 1, ramp(f, 237, 262)), yel: f < 239 ? 0 : lerp(0.2, 1, ramp(f, 258, 288)) * (f >= 258 ? 1 : 0), pr: f > 758 && f < 806 ? 0.35 * Math.exp(-Math.abs(f - 764) / 9) : 0, py: f > 758 && f < 806 ? 0.35 * Math.exp(-Math.abs(f - 785) / 9) : 0,
  eat: f >= 1012 && f < 1174 ? (f < 1103 ? [1 - 0.98 * ramp(f, 1018, 1072), 1 - 0.98 * ramp(f, 1024, 1078), 1 - 0.98 * ramp(f, 1030, 1080)] : [back(ramp(f, 1148, 1156)), back(ramp(f, 1152, 1160)), back(ramp(f, 1155, 1163))]) : null,
  money: f >= 1216 ? [1219, 1226, 1233] : null,
  sq: 0.16 * Math.exp(-f / 9) * Math.cos(f * 0.75) });

const CAMS = {
  hook: [ { f: 0, pos: [0.25, 1.28, -1.45], look: [0.0, 1.32, -2.5], fov: 44, roll: -5 }, { f: 15, pos: [0.2, 1.85, -0.1], look: [0.0, 1.78, -3.4], fov: 47, roll: 0 }, { f: 39, pos: [0.05, 1.85, -0.35], look: [0.0, 1.82, -3.4], fov: 45, roll: 1 } ],
  hall: [ { f: 40, pos: [-2.6, 1.7, 5.0], look: [-1.2, 1.35, 0.4], fov: 56, roll: 2 }, { f: 69, pos: [-0.7, 1.6, 6.0], look: [-0.25, 1.15, 0.4], fov: 52, roll: -1 } ],
  sofa: [ { f: 70, pos: [1.5, 0.85, 4.6], look: [0, 0.98, 0.4], fov: 42, roll: 2 }, { f: 103, pos: [-0.8, 1.2, 5.9], look: [-0.45, 1.05, 0.4], fov: 48, roll: 0 }, { f: 110, pos: [0, 1.2, 5.6], look: [0.05, 1.15, 0.4], fov: 46, roll: -3 }, { f: 126, pos: [0, 1.2, 5.3], look: [0, 1.15, 0.4], fov: 45, roll: 0 } ],
  slam: [ { f: 127, pos: [0.9, 0.55, 4.4], look: [0, 1.25, 0.4], fov: 48, roll: 4 }, { f: 146, pos: [0.4, 0.75, 4.3], look: [0, 1.05, 0.4], fov: 46, roll: 1 }, { f: 160, pos: [0.0, 1.05, 4.5], look: [0, 1.05, 0.4], fov: 43, roll: -1 } ],
  wide: [ { f: 161, pos: [0.2, 1.4, 5.4], look: [0, 1.0, 0.2], fov: 52, roll: -2 }, { f: 189, pos: [-0.1, 1.65, 7.0], look: [0, 1.05, 0.2], fov: 58, roll: 0 } ] };
Object.assign(CAMS, {
  paint: [ { f: 190, pos: [0.4, 1.3, 0.3], look: [-0.25, 1.75, -5], fov: 56, roll: 5 }, { f: 238, pos: [-0.3, 1.5, 0.8], look: [0.1, 1.75, -5], fov: 56, roll: -2 } ],
  paintWide: [ { f: 239, pos: [0.6, 1.0, 6.4], look: [0, 1.7, -2], fov: 62, roll: -4 }, { f: 304, pos: [-0.3, 1.7, 8.4], look: [0, 1.45, -2], fov: 58, roll: 0 } ],
  mgr: [ { f: 305, pos: [0.7, 1.3, 5.6], look: [0.4, 1.2, 1.4], fov: 48, roll: 3 }, { f: 360, pos: [-0.3, 1.35, 6.9], look: [0.0, 1.15, 1.4], fov: 49, roll: -1 } ],
  demo: [ { f: 361, pos: [-0.7, 1.0, 5.2], look: [0.0, 1.05, 0.7], fov: 44, roll: -3 }, { f: 410, pos: [0.2, 1.1, 5.2], look: [0.0, 1.05, 0.7], fov: 44, roll: 1 }, { f: 448, pos: [0.4, 1.2, 4.9], look: [0.06, 1.12, 0.7], fov: 43, roll: 0 } ],
  flee: [ { f: 449, pos: [98.6, 1.5, 7.2], look: [98.7, 1.7, 0], fov: 56, roll: 3 }, { f: 485, pos: [100, 1.7, 9.4], look: [100, 1.9, 0], fov: 56, roll: 0 }, { f: 529, pos: [101.0, 1.6, 8.0], look: [101.2, 1.8, 0], fov: 55, roll: -2 } ],
  design: [ { f: 530, pos: [-0.7, 1.3, 6.0], look: [0, 1.2, 1.6], fov: 50, roll: -3 }, { f: 587, pos: [0.4, 1.4, 5.5], look: [0, 1.2, 1.6], fov: 49, roll: 1 } ],
  eyes: [ { f: 588, pos: [300, 1.5, 4.6], look: [300, 1.45, 0], fov: 44, roll: 0 }, { f: 612, pos: [300, 1.56, 2.6], look: [300, 1.5, 0], fov: 42, roll: 6 }, { f: 646, pos: [300, 1.56, 2.1], look: [300, 1.5, 0], fov: 42, roll: -7 } ],
  office: [ { f: 647, pos: [200.9, 1.2, 4.0], look: [200, 1.25, -0.8], fov: 46, roll: 3 }, { f: 693, pos: [200.05, 1.4, 2.6], look: [200, 1.42, -0.8], fov: 44, roll: 0 } ],
  board: [ { f: 694, pos: [199.6, 1.5, 3.6], look: [200.2, 1.6, -1.8], fov: 50, roll: -2 }, { f: 738, pos: [200.2, 1.6, 3.0], look: [200.2, 1.65, -1.8], fov: 50, roll: 0 }, { f: 760, pos: [200.2, 1.6, 2.9], look: [200.2, 1.65, -1.8], fov: 48, roll: 1 } ],
  enter: [ { f: 761, pos: [-1.3, 1.2, 5.6], look: [0, 1.4, 1.6], fov: 54, roll: -4 }, { f: 805, pos: [0.9, 1.4, 4.7], look: [0, 1.4, 1.6], fov: 50, roll: 3 } ],
  brain: [ { f: 806, pos: [300, 1.7, 3.2], look: [300, 1.7, 0], fov: 46, roll: 0 }, { f: 822, pos: [300, 1.7, 4.3], look: [300, 1.72, 0], fov: 50, roll: -3 }, { f: 899, pos: [300, 1.7, 3.9], look: [300, 1.72, 0], fov: 50, roll: 4 } ],
  sit20: [ { f: 900, pos: [1.0, 0.7, 4.2], look: [0, 1.0, 0.6], fov: 46, roll: 3 }, { f: 950, pos: [-0.5, 1.1, 4.4], look: [0, 1.0, 0.6], fov: 44, roll: -1 } ],
  clock: [ { f: 951, pos: [400.3, 1.7, 3.0], look: [400, 1.7, 0], fov: 46, roll: -4 }, { f: 979, pos: [400, 1.7, 2.4], look: [400, 1.7, 0], fov: 46, roll: 2 } ],
  jump: [ { f: 980, pos: [0.3, 0.7, 4.4], look: [0, 1.15, 0.6], fov: 48, roll: -3 }, { f: 1011, pos: [-0.1, 0.9, 4.8], look: [0, 1.15, 0.6], fov: 48, roll: 1 } ],
  eat: [ { f: 1012, pos: [-0.7, 1.35, 5.0], look: [0, 1.0, 0.9], fov: 47, roll: -3 }, { f: 1078, pos: [0.3, 1.4, 4.7], look: [0, 1.0, 0.9], fov: 45, roll: 1 }, { f: 1102, pos: [0.1, 1.4, 5.0], look: [-0.2, 1.0, 0.9], fov: 48, roll: -2 } ],
  swap: [ { f: 1103, pos: [0.3, 1.7, 3.9], look: [0, 0.85, 0.9], fov: 46, roll: 2 }, { f: 1128, pos: [0.1, 1.5, 4.9], look: [0.15, 1.0, 0.9], fov: 48, roll: 0 }, { f: 1173, pos: [-0.3, 1.4, 4.7], look: [0, 1.0, 0.9], fov: 46, roll: -1 } ],
  queue: [ { f: 1174, pos: [100.2, 1.6, 8.6], look: [99.6, 2.0, 0], fov: 58, roll: 2 }, { f: 1215, pos: [98.9, 1.7, 7.4], look: [98.9, 2.0, 0], fov: 56, roll: -1 } ],
  money: [ { f: 1216, pos: [0.3, 1.5, -0.3], look: [0.0, 1.5, -3.4], fov: 50, roll: -4 }, { f: 1240, pos: [0.05, 1.8, 0.3], look: [0.0, 1.75, -3.4], fov: 50, roll: 0 }, { f: 1279, pos: [-0.05, 1.85, 0.0], look: [0.0, 1.8, -3.4], fov: 48, roll: 2 } ] });
const FOCUS = { paint: [0, 1.5, -2.2], paintWide: [0, 1.5, 0], mgr: [0, 1.2, 1.8], demo: [0, 1, 0.9], flee: [100, 1, 1], design: [0, 1.2, 2], eyes: [300, 1.5, 0], office: [200, 1.4, -0.8], board: [200, 1.6, -1.5], enter: [0, 1.4, 1.8], brain: [300, 1.7, 0], sit20: [0, 1, 0.8], clock: [400, 1.7, 0], jump: [0, 1, 0.9], eat: [0, 1, 1.2], swap: [0, 1, 1.2], queue: [99, 1.5, 1], money: [0, 1.6, -3] };
const CUTS = [190, 239, 305, 361, 449, 530, 588, 647, 694, 761, 806, 900, 951, 980, 1012, 1103, 1174, 1216];
const KICKS = [{ f: 742, a: 0.05 }, { f: 819, a: 0.04 }, { f: 850, a: 0.04 }, { f: 984, a: 0.03 }, { f: 1140, a: 0.02 }, { f: 1219, a: 0.03 }, { f: 1226, a: 0.04 }, { f: 1233, a: 0.055 }, { f: 0, a: 0.03 }, { f: YANK, a: 0.025 }, { f: C0, a: 0.04 }, { f: C0 + 3, a: 0.03 }, { f: LAND[0], a: 0.045 }, { f: LAND[1], a: 0.045 }, { f: 168, a: 0.03 }, { f: 173, a: 0.025 }];
const keyed = (K, f) => {
  if (f <= K[0].f) return { ...K[0] };
  if (f >= K[K.length - 1].f) return { ...K[K.length - 1] };
  for (let i = 0; i < K.length - 1; i++) if (f >= K[i].f && f <= K[i + 1].f) {
    const t = smooth((f - K[i].f) / (K[i + 1].f - K[i].f)), a = K[i], b = K[i + 1];
    return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll || 0, b.roll || 0, t) };
  }
};

export const camAt = (f) => { const S = shotAt(f), c = keyed(CAMS[S.id], f);
  c.pos = [c.pos[0] + 0.012 * Math.sin(f * 0.13), c.pos[1] + 0.010 * Math.sin(f * 0.17 + 1), c.pos[2]];
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 8) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 8); c.look = [c.look[0], c.look[1] + s * 2, c.look[2]]; c.roll += s * 22; } }
  const fl = (a, n, k) => (f >= a && f < a + n ? k * (1 - (f - a) / n) : 0);
  c.flash = Math.max(fl(40, 3, 0.22), fl(127, 3, 0.22), fl(161, 3, 0.22), fl(742, 2, 0.2), ...CUTS.map((x) => fl(x, 2, 0.07))); if (FOCUS[S.id]) { const F = FOCUS[S.id]; c.shadowAt = [F[0], 0, F[2]]; return c; } c.shadowAt = S.id === 'hook' ? [0, 0, -2] : [0, 0, 1]; return c; };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f);
  if (S.id === 'hook') return { focus: lerp(dist(C.pos, [0, 1.3, -2.4]), dist(C.pos, [0, 1.6, -3.3]), smooth(ramp(f, 8, 20))), cinf: 26, near: 0.6 };
  if (FOCUS[S.id]) return { focus: dist(C.pos, FOCUS[S.id]), cinf: S.set === 'street' ? 0 : S.id === 'money' ? 14 : 13, near: S.id === 'money' ? 0.3 : 0.12 };
  return { focus: dist(C.pos, [0, 1, 0.9]), cinf: S.id === 'wide' ? 9 : 16 }; };

const CAST = {
  owner: { outfit: 'suit', top: '#2b3566', tie: '#ffcf30', hairStyle: 'hair', hair: '#4a4550', moustache: '#3a3038' },
  jasur: { outfit: 'hoodie', top: '#2f9be8', hairStyle: 'hair', hair: '#2a1f24' },
  lola: { outfit: 'hoodie', top: '#8a4fe0', hairStyle: 'pigtails', hair: '#7a3d20', print: '#ffd23f' },
  bek: { outfit: 'tee', top: '#3fae5a', hairStyle: 'curly', hair: '#2a1d1a' },
  karim: { outfit: 'suit', top: '#6b7280', tie: '#3f8bf0', hairStyle: 'bald', hair: '#8a8a92', glasses: 'round' },
  salim: { outfit: 'suit', top: '#7a4a2e', tie: '#3fae5a', hairStyle: 'hair', hair: '#2b1d18', goatee: '#2b1d18' },
  nodira: { outfit: 'suit', top: '#a0327a', shirt: '#ffe9f4', hairStyle: 'bun', hair: '#2b211c' },
  dizA: { outfit: 'tee', top: '#2b2933', pants: '#5a4fa0', hairStyle: 'curly', hair: '#e0762a' },
  dizB: { outfit: 'hoodie', top: '#28b5a8', hairStyle: 'bun', hair: '#d14f9a' },
  otabek: { outfit: 'hoodie', top: '#3fae5a', hairStyle: 'spiky', hair: '#5a3420' }, sevara: { outfit: 'school', top: '#ff9ac0', pants: '#4a3fa8', hairStyle: 'pigtails', hair: '#1f1a20' },
  doston: { outfit: 'vest', top: '#3a5a9a', hat: 'cap', hatCol: '#3a6fe0' }, umid: { outfit: 'overalls', top: '#f2e2c0', hairStyle: 'hair', hair: '#a8622a' },
  aziz: { outfit: 'school', top: '#ffd9a0', tie: '#e8402e', hairStyle: 'spiky', hair: '#c98a3c' },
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
const more = (f, S, A, T) => {
  const X = -0.5, Z = 0.72, sit = (who, k, o, y = 0) => A(who, { pose: 'sit', ...o }, [k ? 0.5 : X, y, Z]);
  const u = (f - S.a) / (S.b - S.a);
  switch (S.id) {
    case 'paint': { const s = Math.sin(f * 0.33), up = 0.5 + 0.5 * s; A('owner', { expr: 'proud', L: 'hip', R: { a: 'point', b: 'up', t: r1(up) }, propR: 'roller', headTilt: tilt(f, 5, 0.33), squash: r1(0.4 * s) / 10 }, [lerp(-0.4, 0.3, u), 0.12 + 0.05 * Math.abs(s), -2.0]); break; }
    case 'paintWide': { const t = smooth(ramp(f, 244, 290)); A('owner', { expr: f < 280 ? 'beam' : 'proud', ...(f < 288 ? run(f, 1) : {}), L: f < 288 ? 'up' : 'hip', R: 'up', propR: 'roller', headTilt: tilt(f, 6, 0.4) }, [lerp(-1.6, 0.1, t), 0, lerp(0.2, 3.6, t)]); break; }
    case 'mgr': { const lg = (w, k, x, z, L) => A(w, { expr: 'laugh', ...mo('Laughing', f - 305 + k * 47), ...(L ? { L } : {}), headTilt: tilt(f, 7, 0.55, k), squash: r1(0.3 * Math.sin(f * 0.9 + k)) / 10 }, [x, 0, z]);
      lg('nodira', 1, 0.42, 1.2); lg('karim', 0, -0.12, 1.9, 'point'); lg('salim', 2, 0.95, 1.95, 'point'); A('owner', { expr: f < 330 ? 'proud' : 'stern', L: 'hip', R: 'holdUp', propR: 'roller', look: 0.8 }, [-0.95, 0, 2.3]); break; }
    case 'demo': { const w = Math.sin(f * 0.6); sit('salim', 0, { expr: f < 388 ? 'nervous' : 'pain', L: w > 0 ? 'hip' : 'hang', R: w > 0 ? 'hang' : 'hip', headTilt: r1(9 * w), squash: r1(0.6 * Math.sin(f * 1.2)) / 10 }, 0.03 * Math.abs(w));
      A('karim', { expr: f < 426 ? 'stern' : 'sly', ...mo('Talking_2', f - 361, { noL: true }), L: f % 40 < 26 ? 'point' : 'wave', talk: talk(f, 364, 440), headTilt: tilt(f, 5, 0.25) }, [0.5, 0, 1.2]); break; }
    case 'flee': ['jasur', 'lola', 'bek', 'sevara', 'aziz', 'otabek'].forEach((w, k) => { const t = ramp(f, 446 + k * 9, 484 + k * 9); if (t <= 0 || t >= 1) return; const x = lerp(-1.75, 1.75, smooth(t) * 0.5 + t * 0.5), z = -0.15 + 2.3 * Math.sin(t * Math.PI) ** 0.8; A(w, { expr: k % 2 ? 'panic' : 'laugh', ...run(f, 1, k), ...(k % 2 ? flap(f, k) : {}) }, [100 + x, 0.13 + 0.10 * Math.abs(Math.sin(f * 0.5 + k)), z]); });
      A('karim', { expr: 'sly', L: 'hip', R: 'point', talk: talk(f, 452, 505) }, [98.15 + 0.9, 0.13, 2.9].map((v, i) => (i === 0 ? lerp(98.3, 100.0, smooth(ramp(f, 465, 520))) : v)));  break;
    case 'design': { A('dizA', { expr: f < 560 ? 'think' : 'stern', ...mo('Talking', f - 530, { noR: true }), R: 'holdUp', propR: 'swatch', talk: talk(f, 535, 580), headTilt: tilt(f, 5, 0.2) }, [-0.48, 0, 2.0]);
      A('dizB', { expr: f < 562 ? 'think' : 'shock', L: 'chin', R: f > 558 ? 'point' : 'hip', look: 0.6, headTilt: tilt(f, 5, 0.23, 2) }, [0.52, 0, 1.8]); break; }
    case 'eyes': { globalThis.SPIN = -f * 0.35; A('dizA', { expr: f < 600 ? 'shock' : 'dizzy', L: 'up', R: 'up', headTilt: r1(10 * Math.sin(f * 0.22)), spin: f }, [300, 0, 0], { blob: false }); break; }
    case 'office': A('owner', { pose: 'sit', expr: f < 668 ? 'sly' : 'smirk', L: 'chin', R: f > 670 ? { a: 'hold', b: 'wave', t: r1(smooth(ramp(f, 670, 684))) } : 'hold', headTilt: tilt(f, 4, 0.12), look: tilt(f, 0.8, 0.1) }, [200, 0.34, -0.95], { blob: false }); break;
    case 'board': A('owner', { expr: f < 740 ? 'smirk' : 'proud', L: 'hip', R: f < 742 ? { a: 'point', b: 'wave', t: r1(0.5 + 0.5 * Math.sin(f * 0.25)) } : 'thumb', propR: f < 742 ? 'pointer' : null, look: 0.8, talk: f < 740 ? talk(f, 697, 738) : 0, headTilt: tilt(f, 5, 0.2) }, [199.5, 0, -0.75]); break;
    case 'enter': { const t = smooth(ramp(f, 757, 776)); A('umid', { expr: f < 784 ? 'shock' : 'hungry', ...(f < 776 ? mo('Walking', f * 1.4) : f < 784 ? { L: 'wave', R: 'wave' } : { L: 'up', R: 'up' }), headTilt: tilt(f, 9, 0.28), look: tilt(f, 1, 0.28) }, [lerp(0.9, 0, t), 0, lerp(3.0, 1.8, t)]); break; }
    case 'brain': A('umid', { expr: f < 819 ? 'shock' : f < 850 ? 'hungry' : 'panic', ...(f < 850 ? { L: 'hold', R: 'hold' } : flap(f)), headTilt: f < 850 ? tilt(f, 4, 0.2) : tilt(f, 7, 0.9) }, [300, -0.45, 0], { blob: false }); break;
    case 'sit20': { const w = Math.sin(f * 0.5), v = Math.sin(f * 0.43 + 2); sit('umid', 0, { expr: f < 922 ? 'nervous' : 'pain', L: w > 0 ? 'hip' : 'hold', R: w > 0 ? 'hold' : 'hip', headTilt: r1(10 * w), squash: r1(0.7 * Math.sin(f)) / 10 }, 0.04 * Math.abs(w)); sit('sevara', 1, { expr: f < 932 ? 'stern' : 'panic', L: v > 0 ? 'hip' : 'hang', R: v > 0 ? 'hang' : 'hip', headTilt: r1(9 * v) }, 0.04 * Math.abs(v)); break; }
    case 'jump': ['umid', 'sevara'].forEach((w, k) => { const d = f - 984 - k * 5, h = d < 0 ? 0 : 0.6 * Math.exp(-d / 13) * Math.abs(Math.sin(d * 0.24)); if (d < 0) sit(w, k, { expr: 'panic', L: 'hip', R: 'hip', squash: 0.09 }); else A(w, { expr: d < 12 ? 'panic' : 'pain', ...(d < 12 ? flap(f, k) : { L: 'hip', R: 'hip' }), headTilt: tilt(f, 8, 0.7, k) }, [k ? 0.55 : -0.55, h, 1.15], { ground: 0 }); }); break;
    case 'eat': ['bek', 'aziz'].forEach((w, k) => { const out = 1080 + k * 5; if (f < out) { const c = Math.floor((f + k * 2) / 3) % 2; sit(w, k, { expr: f > 1070 ? 'proud' : c ? 'chomp' : 'chew', L: 'mouth', R: c ? 'mouth' : 'hold', propR: f < 1066 ? 'burger' : null, headTilt: c ? 5 : -5, squash: c ? 0.03 : -0.02 }, 0.08); }
      else { const t = ramp(f, out, out + 20); A(w, { expr: 'laugh', ...run(f, -1, k) }, [lerp(k ? 0.5 : -0.5, -3.4, t * t), 0.1 * Math.abs(Math.sin(f * 0.5)), 1.0 + (k ? 1.2 : 0.8) * Math.min(1, t * 3)]); } }); break;
    case 'swap': ['otabek', 'lola'].forEach((w, j) => { const k = j, st = 1118 + k * 5, t = ramp(f, st, st + 20); if (t <= 0) return; if (t < 1) A(w, { expr: 'hungry', ...run(f, -1, k) }, [lerp(3.2, k ? 0.5 : -0.5, 1 - (1 - t) ** 2), 0.3 * Math.sin(t * Math.PI) + 0.05, lerp(1.9, Z, t * t)]); else { const d = f - st - 20; sit(w, k, { expr: f < 1156 ? 'hungry' : 'beam', L: d < 14 ? 'up' : 'hold', R: d < 14 ? 'up' : 'mouth', propR: f > 1160 ? 'burger' : null, headTilt: tilt(f, 5, 0.4, k), squash: Math.round(12 * Math.exp(-d / 4) * Math.cos(d)) / 100 }, 0.08); } }); break;
    case 'queue': { ['sevara', 'umid', 'doston', 'jasur', 'nodira', 'bek', 'aziz'].forEach((w, k) => { const t = ramp(f, 1160 + k * 6, 1200 + k * 6); if (t <= 0 || t >= 1) return; A(w, { expr: k % 2 ? 'hungry' : 'laugh', ...run(f, -1, k), }, [100 + lerp(1.9, -1.75, t), 0.13 + 0.08 * Math.abs(Math.sin(f * 0.5 + k)), t < 0.75 ? 1.5 + (k % 3) * 0.35 : lerp(1.5 + (k % 3) * 0.35, -0.15, (t - 0.75) * 4)]); });
      A('karim', { expr: 'sad', ...mo('Disappointed', f - 1174), headTilt: tilt(f, 5, 0.2) }, [101.05, 0.13, 0.9]); break; }
    case 'money': A('owner', { expr: f < 1233 ? 'proud' : f < 1262 ? 'laugh' : 'proud', ...(f < 1233 ? { L: 'hip', R: 'hip' } : { L: { a: 'wave', b: 'up', t: r1(0.5 + 0.5 * Math.sin(f * 0.5)) }, R: { a: 'wave', b: 'up', t: r1(0.5 - 0.5 * Math.sin(f * 0.5)) }, propL: 'cash', propR: 'cash' }), headTilt: tilt(f, 7, 0.35) }, [0, 0.52 + 0.06 * Math.abs(Math.sin(f * 0.3)), -3.5], { blob: false }); break;
  } };
export const actorsAt = (f, T) => {
  const S = shotAt(f), out = [];
  const A = (who, opts, pos, extra = {}) => { const sit = opts.pose === 'sit', o = { blink: blinkAt(f, who.length * 7), ...opts }, cy = extra.cy ?? (sit ? SEAT : 975);
    out.push({ key: who + JSON.stringify(o) + cy, draw: (p) => { const g = p.g; g.save(); g.translate(300, cy); g.scale(CS, CS); T.rick(g, CAST[who], o); g.restore(); }, x: pos[0], y: pos[1], z: pos[2], ground: 0, ...extra }); };
  const bg = (who, x, z, k, expr) => A(who, { pose: 'sit', expr, L: 'hold', R: k % 2 ? 'hang' : 'holdUp', propR: k % 2 ? null : 'coffee', headTilt: r1(3 * Math.sin(f * 0.1 + k)) }, [x, 0.06, z]);
  const relax = (k) => ({ headTilt: r1((k ? 7 : -7) + 3 * Math.sin(f * 0.11 + k)), squash: Math.round((0.03 + 0.025 * Math.sin(f * 0.16 + k * 1.5)) * 200) / 200 });
  const loungers = () => { A('jasur', { pose: 'sit', expr: 'bliss', L: 'up', R: 'hold', ...relax(0) }, [-0.48, 0.02, 0.72]); A('lola', { pose: 'sit', expr: f < 88 ? 'sleepy' : 'bliss', L: 'hold', R: 'holdUp', propR: 'coffee', ...relax(1) }, [0.48, 0.02, 0.72]); };
  switch (S.id) {
    case 'hook': { const t = back(ramp(f, 5, 17), 1.9);
      A('owner', { expr: f < 24 ? 'proud' : 'sly', L: f < 26 ? { a: 'hip', b: 'up', t: r1(Math.max(0, Math.min(1, ramp(f, 8, 15) - ramp(f, 22, 27)))) } : 'hip', R: f < 26 ? { a: 'hip', b: 'up', t: r1(Math.max(0, Math.min(1, ramp(f, 8, 15) - ramp(f, 22, 27)))) } : 'chin', headTilt: r1(5 * Math.sin(f * 0.22)), look: f > 26 ? 0.8 : 0 }, [0, lerp(-1.0, 0.52, t), -3.5], { blob: false }); break; }
    case 'hall': { loungers(); bg('bek', -3.0, 0.3, 1, 'bliss'); bg('aziz', 3.0, 0.3, 2, 'smile');
      A('owner', { expr: f < 55 ? 'stern' : 'sly', ...mo('Walking', (f - 40) * 1.1, { noR: true }), R: f > 50 ? 'point' : 'hip', look: 0.8 }, [lerp(-2.2, -1.25, smooth(ramp(f, 40, 62))) + 0.1, 0, 2.2]); break; }
    case 'sofa': {
      if (f < YANK) { loungers(); if (f >= 86) A('owner', { expr: f < 96 ? 'sly' : 'proud', ...(f < 96 ? mo('Walking', f, { noR: true }) : {}), L: f < 96 ? 'hang' : 'hold', R: 'point', look: 0.6, headTilt: f > 96 ? -8 : 0 }, [lerp(-3.0, -1.62, smooth(ramp(f, 86, 98))) - 0.10 * smooth(ramp(f, 97, YANK)), 0, 0.95]); }
      else { const drop = ramp(f, 121, 127), dy = -0.35 * drop * drop, wob = (k) => r1(6 * Math.sin(f * 0.9 + k));
        A('jasur', { pose: 'sit', expr: f < 110 ? 'shock' : 'panic', L: f % 6 < 3 ? 'up' : 'wave', R: f % 6 < 3 ? 'wave' : 'up', headTilt: wob(0), look: f < 114 ? 0.8 : 0 }, [-0.48, 0.10 + 0.04 * Math.sin(f * 0.5) + dy, 0.72]);
        A('lola', { pose: 'sit', expr: f < 111 ? 'shock' : 'panic', L: f % 6 < 3 ? 'wave' : 'up', R: f % 6 < 3 ? 'up' : 'wave', headTilt: wob(2), look: f < 114 ? 0.8 : 0 }, [0.48, 0.10 + 0.04 * Math.sin(f * 0.5 + 1) + dy, 0.72]);
        if (f < YANK + 14) A('owner', { expr: 'proud', ...mo('Running' in MOC ? 'Running' : 'Walking', f * 1.8, { arms: false }), L: 'point', R: 'point', headTilt: 10 }, [-1.72 + yx(f), 0, 1.1]); }
      break; }
    case 'slam': ['jasur', 'lola'].forEach((w, k) => { const x = k ? 0.5 : -0.5, d = f - LAND[k], air = d < 0, q = Math.min(1, -d / 16);
        const y = air ? 2.3 * q * q + 0.1 * q : d < 9 ? 0.14 * Math.abs(Math.sin(d / 9 * Math.PI)) : 0;
        A(w, { pose: 'sit', expr: air ? 'panic' : 'pain', L: air ? (f % 4 < 2 ? 'up' : 'wave') : d < 9 ? 'wave' : 'hang', R: air ? (f % 4 < 2 ? 'wave' : 'up') : d < 9 ? 'wave' : 'hang', headTilt: air ? r1(8 * Math.sin(f)) : r1(10 * Math.exp(-d / 6) * Math.cos(d)), squash: air ? -0.05 : Math.round(0.2 * Math.exp(-d / 4) * Math.cos(d * 0.9) * 100) / 100 }, [x, y, 0.72]); }); break;
    case 'wide': { A('jasur', { pose: 'sit', expr: 'pain', L: 'hold', R: 'hang', headTilt: r1(4 * Math.sin(f * 0.8)) }, [-0.48, 0, 0.72]); A('lola', { pose: 'sit', expr: 'stern', L: 'hang', R: 'hold', headTilt: r1(-4 * Math.sin(f * 0.5)) }, [0.48, 0, 0.72]);
      const t = back(ramp(f, 163, 173), 1.6); A('owner', { expr: 'proud', L: 'hip', R: 'thumb', headTilt: r1(5 * Math.sin(f * 0.3)) }, [lerp(-2.6, -0.5, t), 0, 4.1]); A('bek', { pose: 'sit', expr: 'pain', L: 'hang', R: 'hip', headTilt: r1(5 * Math.sin(f * 0.7)) }, [1.2, f < 168 ? 2.2 * (1 - ramp(f, 161, 168)) ** 1 : 0, 2.25]); break; }
    default: more(f, S, A, T);
  }
  return out;
};
const q2 = (x) => Math.round(x * 100) / 100;
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
export const fxAt = (f, T) => { const S = shotAt(f), out = [];
  const puff = (a, x, z, s = 1, n = 16) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('puff' + t, (p) => { p.g.translate(150, 560); p.g.scale(1.4, 1.4); T.fxPuff(p, t); }, [x, 0, z], s)); };
  const burst = (a, x, y, z, s, n = 10) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('b' + t, (p) => { p.g.translate(50, 450); T.fxBurst(p, t, '#ffe45c', 12, 60, 240); }, [x, y, z], s)); };
  const stars = (a, x, y, z, s, n = 16) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('s' + t, (p) => T.fxStars(p, t), [x, y, z], s)); };
  if (S.id === 'sofa') { puff(YANK, -1.3, 1.0, 0.8); puff(YANK + 3, -0.2, 0.9, 0.9); puff(YANK + 6, 1.0, 0.9, 1.0); }
  if (S.id === 'slam') { puff(C0, -0.9, 1.0, 0.7); puff(C0 + 3, 0.95, 1.0, 0.7); LAND.forEach((l, k) => { const x = k ? 0.5 : -0.5; burst(l, x, 0.0, 1.0, 0.8, 8); stars(l + 2, x + 0.05, 0.86, 1.0, 0.5, 13); }); }
  if (S.id === 'wide') { for (const [x, z, d] of [[-1.4, 2.4, 33], [1.4, 2.4, 36], [-1.55, -0.3, 31], [1.55, -0.3, 32]]) puff(C0 + d, x, z, 0.8); }
  if (S.id === 'jump') { stars(985, -0.5, 0.1, 1.3, 0.5, 12); stars(990, 0.55, 0.1, 1.3, 0.5, 12); }
  if (S.id === 'eat') { puff(1080, -0.6, 1.2, 0.8); puff(1085, 0.3, 1.2, 0.8); puff(1092, -1.0, 1.6, 0.8); }
  if (S.id === 'swap') { puff(1138, -0.5, 1.0, 0.8); puff(1143, 0.5, 1.0, 0.8); }
  if (S.id === 'demo') stars(390, -0.42, 0.86, 1.0, 0.5, 22);
  if (S.id === 'flee') for (let i = 0; i < 8; i++) puff(452 + i * 9, 99 + (i % 4) * 0.6, 1.7, 0.7);
  if (S.id === 'queue') for (let i = 0; i < 5; i++) puff(1176 + i * 8, 100 - (i % 3) * 0.5, 1.7, 0.7);
  return out; };
