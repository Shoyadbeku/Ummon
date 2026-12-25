// "Paxta pul": why banknotes are cloth, not paper. 41.6 s, 1248 frames. Word starts (frames) are in words.json
export const FPS = 30, TOTAL = 1248;
export const OX = { hall: 0, field: 100, council: 200, tailor: 300, square: 400, lab: 500, laundry: 600, stage: 700 };
export const SHOTS = [
  { id: 'hook', a: 0, b: 38, set: 'hall' }, { id: 'press', a: 39, b: 75, set: 'hall' }, { id: 'tree', a: 76, b: 126, set: 'field' }, { id: 'sew', a: 127, b: 156, set: 'tailor' }, { id: 'cotton', a: 157, b: 205, set: 'field' }, { id: 'offer', a: 206, b: 251, set: 'hall' },
  { id: 'oppose', a: 252, b: 304, set: 'council' }, { id: 'scale', a: 305, b: 353, set: 'council' }, { id: 'tower', a: 354, b: 400, set: 'council' }, { id: 'cost', a: 401, b: 489, set: 'hall' },
  { id: 'crowd', a: 490, b: 516, set: 'square' }, { id: 'suit', a: 517, b: 560, set: 'tailor' }, { id: 'laugh', a: 561, b: 596, set: 'square' }, { id: 'but', a: 597, b: 637, set: 'lab' }, { id: 'test', a: 638, b: 689, set: 'lab' },
  { id: 'pocket', a: 690, b: 749, set: 'stage' }, { id: 'fold', a: 750, b: 804, set: 'stage' }, { id: 'wash', a: 805, b: 853, set: 'laundry' }, { id: 'mush', a: 854, b: 909, set: 'laundry' }, { id: 'hero', a: 910, b: 963, set: 'stage' },
  { id: 'thousand', a: 964, b: 1016, set: 'lab' }, { id: 'water', a: 1017, b: 1059, set: 'laundry' }, { id: 'line', a: 1060, b: 1086, set: 'field' }, { id: 'folk', a: 1087, b: 1138, set: 'square' }, { id: 'wallet', a: 1139, b: 1167, set: 'stage' }, { id: 'notpaper', a: 1168, b: 1199, set: 'stage' }, { id: 'end', a: 1200, b: 1247, set: 'square' } ];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const easeOut = (t) => 1 - Math.pow(1 - clamp(t), 3);
const back = (t, s = 1.7) => { t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1; };
const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
const ramp = (f, a, b) => clamp((f - a) / (b - a));
const rng = (s) => () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };



const BASE = { az: 62, el: 52, sky: '#e6eaff', ground: '#b09090', hemi: 1.8, sun: '#fff0d2', sunI: 1.7, fog: '#f4ecff', fogNear: 24, fogFar: 90, skyTop: '#2f8bea', skyHor: '#cfeeff', sat: 1.2, vig: 0.4, shadowExt: 8, bloom: 0.5, ao: 0.5, rim: 0.12 };
export const lightFor = (S, f) => ({ ...BASE, ...(S.set === 'field' || S.set === 'square' ? { fog: '#cfeeff', fogNear: 45, fogFar: 230, shadowExt: 11, sunI: 1.9, az: 50 } : {}), ...(S.set === 'stage' ? { fogNear: 60, fogFar: 200, shadowExt: 6 } : {}),
  ...(S.id === 'cost' ? { gain: f > 445 ? '#ffe6da' : '#ffffff', vig: 0.55 } : {}), ...(S.id === 'but' ? { hemi: 0.75 + 1.05 * ramp(f, 602, 612), sunI: 0.7 + 1.0 * ramp(f, 602, 612), vig: 0.6 } : {}), ...(S.id === 'mush' ? { vig: 0.55 } : {}) });
export const worldAt = (f) => ({ });
const CAMS = {
  hook: [ { f: 0, pos: [0.1, 1.5, 5.35], look: [0, 1.54, 3], fov: 47, roll: -5 }, { f: 9, pos: [0.05, 1.45, 5.6], look: [0, 1.55, 3], fov: 47, roll: -2 }, { f: 38, pos: [-0.25, 1.35, 7.3], look: [0, 1.7, 3], fov: 52, roll: 3 } ],
  press: [ { f: 39, pos: [-1.0, 1.4, 5.6], look: [-0.1, 1.75, -1.6], fov: 58, roll: -4 }, { f: 75, pos: [0.4, 1.7, 5.1], look: [-0.1, 1.75, -1.6], fov: 56, roll: 2 } ],
  tree: [ { f: 76, pos: [0.5, 1.1, 5.4], look: [0.1, 1.75, -0.6], fov: 54, roll: 4 }, { f: 97, pos: [0.2, 1.3, 5.0], look: [0.05, 1.5, -0.6], fov: 52, roll: 0 }, { f: 126, pos: [-0.2, 1.4, 4.0], look: [0.0, 1.2, -0.6], fov: 50, roll: -3 } ],
  sew: [ { f: 127, pos: [-0.9, 1.9, 4.9], look: [-0.05, 1.6, 0.4], fov: 52, roll: -4 }, { f: 156, pos: [0.1, 2.0, 4.4], look: [-0.05, 1.6, 0.4], fov: 52, roll: 2 } ],
  cotton: [ { f: 157, pos: [-0.5, 1.2, 4.3], look: [-0.15, 1.2, 0], fov: 50, roll: 3 }, { f: 182, pos: [0.0, 1.3, 4.6], look: [0, 1.15, 0], fov: 52, roll: 0 }, { f: 205, pos: [0.25, 1.4, 4.4], look: [0, 1.0, 0], fov: 52, roll: -2 } ],
  offer: [ { f: 206, pos: [0.4, 2.1, 6.4], look: [0, 1.25, 2.4], fov: 50, roll: 3 }, { f: 220, pos: [0, 1.8, 7.0], look: [0, 1.6, 2.4], fov: 50, roll: 0 }, { f: 251, pos: [-0.4, 1.6, 7.4], look: [0, 1.7, 2.4], fov: 50, roll: -2 } ],
  oppose: [ { f: 252, pos: [0.5, 1.3, 4.6], look: [0, 1.45, -0.6], fov: 52, roll: 3 }, { f: 283, pos: [0.1, 1.4, 4.1], look: [0, 1.45, -0.6], fov: 52, roll: 0 }, { f: 304, pos: [-0.3, 1.4, 3.7], look: [0, 1.5, -0.6], fov: 53, roll: -3 } ],
  scale: [ { f: 305, pos: [-0.4, 1.7, 5.1], look: [0, 1.75, 0], fov: 50, roll: -3 }, { f: 353, pos: [0.2, 1.85, 4.7], look: [0, 1.75, 0], fov: 50, roll: 2 } ],
  tower: [ { f: 354, pos: [0.3, 1.6, 4.0], look: [0, 1.5, 0], fov: 50, roll: 2 }, { f: 372, pos: [0.2, 1.5, 4.2], look: [0, 1.7, 0], fov: 52, roll: 1 }, { f: 400, pos: [-0.3, 1.1, 4.8], look: [0.05, 2.35, 0], fov: 58, roll: -4 } ],
  cost: [ { f: 401, pos: [0.7, 1.6, 4.6], look: [0, 2.0, -1.6], fov: 58, roll: -3 }, { f: 440, pos: [0.1, 1.5, 4.5], look: [0, 2.0, -1.6], fov: 57, roll: 0 }, { f: 460, pos: [-0.2, 1.5, 4.1], look: [0, 2.05, -1.6], fov: 58, roll: 3 }, { f: 489, pos: [-0.2, 1.45, 4.4], look: [0, 1.95, -1.6], fov: 60, roll: -2 } ],
  crowd: [ { f: 490, pos: [0.6, 1.1, 7.0], look: [0, 1.6, 0], fov: 50, roll: 3 }, { f: 516, pos: [0.1, 1.3, 6.0], look: [0, 1.45, 0], fov: 50, roll: -1 } ],
  suit: [ { f: 517, pos: [-0.5, 1.4, 7.7], look: [0, 1.35, 2.6], fov: 48, roll: -3 }, { f: 560, pos: [0.3, 1.5, 7.2], look: [0, 1.35, 2.6], fov: 48, roll: 3 } ],
  laugh: [ { f: 561, pos: [-0.3, 1.3, 4.7], look: [0, 1.35, 0], fov: 50, roll: -5 }, { f: 596, pos: [0.3, 1.45, 5.5], look: [0, 1.35, 0], fov: 50, roll: 4 } ],
  but: [ { f: 597, pos: [0.4, 1.3, 5.6], look: [0, 1.45, 1.6], fov: 48, roll: 4 }, { f: 637, pos: [-0.1, 1.45, 4.6], look: [0, 1.5, 1.6], fov: 46, roll: -2 } ],
  test: [ { f: 638, pos: [0, 1.7, 5.7], look: [0, 1.8, 0], fov: 50, roll: -2 }, { f: 654, pos: [-0.2, 1.7, 4.3], look: [-0.15, 1.75, 0], fov: 50, roll: 1 }, { f: 666, pos: [0, 1.7, 5.4], look: [0, 1.85, 0], fov: 50, roll: 0 }, { f: 689, pos: [0.3, 1.7, 5.4], look: [0.05, 1.9, 0], fov: 51, roll: -2 } ],
  pocket: [ { f: 690, pos: [0.4, 1.6, 5.0], look: [0, 1.95, 0], fov: 52, roll: -4 }, { f: 749, pos: [-0.3, 1.7, 4.5], look: [0, 1.75, 0], fov: 52, roll: 3 } ],
  fold: [ { f: 750, pos: [-0.4, 1.5, 4.7], look: [0, 1.55, 0], fov: 52, roll: 3 }, { f: 780, pos: [0, 1.55, 4.3], look: [0, 1.55, 0], fov: 50, roll: 0 }, { f: 804, pos: [0.3, 1.5, 4.9], look: [0, 1.4, 0], fov: 52, roll: -3 } ],
  wash: [ { f: 805, pos: [0.6, 1.7, 5.2], look: [0, 1.4, 0], fov: 50, roll: -3 }, { f: 853, pos: [-0.1, 1.35, 4.7], look: [0.12, 1.3, 0], fov: 50, roll: 2 } ],
  mush: [ { f: 854, pos: [0.2, 1.25, 4.5], look: [0.12, 1.25, 0], fov: 50, roll: 2 }, { f: 868, pos: [0.1, 1.3, 4.9], look: [0.12, 1.2, 0], fov: 52, roll: 0 }, { f: 909, pos: [-0.3, 1.3, 5.4], look: [0.12, 1.2, 0.2], fov: 52, roll: -3 } ],
  hero: [ { f: 910, pos: [0.4, 1.3, 4.8], look: [0, 1.75, 0], fov: 54, roll: 4 }, { f: 963, pos: [-0.3, 1.4, 5.4], look: [0, 1.75, 0], fov: 52, roll: -2 } ],
  thousand: [ { f: 964, pos: [0.4, 1.5, 5.9], look: [0, 1.4, 0], fov: 50, roll: 3 }, { f: 1016, pos: [-0.2, 1.5, 5.5], look: [0, 1.4, 0], fov: 50, roll: -2 } ],
  water: [ { f: 1017, pos: [0.3, 1.2, 3.4], look: [0, 1.15, 0], fov: 48, roll: -5 }, { f: 1059, pos: [-0.1, 1.15, 2.6], look: [0, 1.12, 0], fov: 46, roll: 5 } ],
  line: [ { f: 1060, pos: [-0.4, 1.2, 4.9], look: [0, 1.65, 0], fov: 50, roll: -3 }, { f: 1086, pos: [0.2, 1.4, 4.3], look: [0, 1.65, 0], fov: 50, roll: 1 } ],
  folk: [ { f: 1087, pos: [0.4, 1.3, 6.6], look: [0, 1.5, 0], fov: 50, roll: 3 }, { f: 1138, pos: [-0.2, 1.4, 5.2], look: [0, 1.4, 0], fov: 50, roll: -2 } ],
  wallet: [ { f: 1139, pos: [0.3, 1.5, 4.6], look: [0, 1.35, 0.4], fov: 50, roll: -3 }, { f: 1167, pos: [-0.2, 1.7, 5.2], look: [0, 1.5, 0.4], fov: 52, roll: 2 } ],
  notpaper: [ { f: 1168, pos: [-0.3, 1.3, 5.4], look: [0, 1.15, 0.5], fov: 48, roll: 3 }, { f: 1199, pos: [0.2, 1.3, 5.9], look: [0, 1.2, 0.5], fov: 48, roll: -2 } ],
  end: [ { f: 1200, pos: [0.6, 2.2, 6.6], look: [0, 1.75, 0.2], fov: 50, roll: 4 }, { f: 1247, pos: [-0.2, 2.6, 5.7], look: [0, 1.7, 0.2], fov: 50, roll: -2 } ] };
const FOCUS = { hook: [0, 1.5, 3.1], press: [0, 1.5, -1], tree: [0, 1, -0.4], sew: [0, 1.4, 0.8], cotton: [0, 1, 0.8], offer: [0, 1.4, 2.6], oppose: [0, 1.4, -0.6], scale: [0, 1.6, 0.1], tower: [0, 1.6, 0.1], cost: [0, 1.6, -0.6], crowd: [0, 1.4, 0], suit: [0, 1.3, 2.6], laugh: [0, 1.4, 0], but: [0, 1.4, 1.6], test: [0, 1.6, 0.1], pocket: [0, 1.5, 0.2], fold: [0, 1.7, 0.6], wash: [0, 1.1, 0.4], mush: [0, 1, 0.4], hero: [0, 1.8, 0.4], thousand: [0, 1.4, 0.1], water: [0, 1.1, 0.1], line: [0, 1.6, 0], folk: [0, 1.4, 0], wallet: [0, 1.4, 0.4], notpaper: [0, 1, 0.8], end: [0, 1.6, 0.2] };
const KICKS = [{ f: 9, a: 0.03 }, { f: 96, a: 0.03 }, { f: 118, a: 0.04 }, { f: 211, a: 0.04 }, { f: 283, a: 0.03 }, { f: 296, a: 0.03 }, { f: 336, a: 0.03 }, { f: 446, a: 0.03 }, { f: 462, a: 0.04 }, { f: 655, a: 0.03 }, { f: 674, a: 0.02 }, { f: 783, a: 0.03 }, { f: 870, a: 0.04 }, { f: 1187, a: 0.03 }, { f: 1226, a: 0.02 }];
const keyed = (K, f) => {
  if (f <= K[0].f) return { ...K[0] };
  if (f >= K[K.length - 1].f) return { ...K[K.length - 1] };
  for (let i = 0; i < K.length - 1; i++) if (f >= K[i].f && f <= K[i + 1].f) {
    const t = smooth((f - K[i].f) / (K[i + 1].f - K[i].f)), a = K[i], b = K[i + 1];
    return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll || 0, b.roll || 0, t) };
  }
};



export const camAt = (f) => { const S = shotAt(f), ox = OX[S.set], c = keyed(CAMS[S.id], f);
  c.pos = [c.pos[0] + ox + 0.012 * Math.sin(f * 0.13), c.pos[1] + 0.010 * Math.sin(f * 0.17 + 1), c.pos[2]]; c.look = [c.look[0] + ox, c.look[1], c.look[2]]; c.roll = c.roll || 0;
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 8 && k.f >= S.a) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 8); c.look = [c.look[0], c.look[1] + s * 2, c.look[2]]; c.roll += s * 22; } }
  c.flash = Math.max(0, ...SHOTS.slice(1).map((s) => (f >= s.a && f < s.a + 2 ? 0.07 * (1 - (f - s.a) / 2) : 0)));
  const F = FOCUS[S.id]; c.F = [F[0] + ox, F[1], F[2]]; c.shadowAt = [c.F[0], 0, F[2]]; return c; };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f); return { focus: dist(C.pos, C.F), cinf: S.set === 'stage' ? 0 : S.set === 'square' || S.set === 'field' ? 7 : 11, near: 0.1 }; };
const CAST = {
  expert: { outfit: 'waistcoat', top: '#7a35c9', tie: '#ff8a1f', trim: '#ffc527', pants: '#2a2f5a', hairStyle: 'quiff', hair: '#f0702a' },
  econA: { outfit: 'suit', top: '#2e3a58', tie: '#ea3327', hat: 'tophat', moustache: '#8a8a94' },
  econB: { outfit: 'dress', top: '#12a08a', hairStyle: 'bun', hair: '#9a9aa8', glasses: 'round' },
  econC: { outfit: 'suit', top: '#8a5a2c', tie: '#ffc527', hat: 'bowler', hatCol: '#4a2f22', goatee: '#4a2f22' },
  tailor: { outfit: 'apron', top: '#ff6fa8', hairStyle: 'pigtails', hair: '#f2b530' },
  baker: { outfit: 'apron', top: '#3f8bff', hat: 'flatcap', hatCol: '#3a6a4a' }, girl: { outfit: 'dress', top: '#ffb81f', hairStyle: 'bun', hair: '#2a1a2c' }, farmer: { outfit: 'overalls', top: '#ffd2a0', hat: 'straw' },
  skater: { outfit: 'hoodie', top: '#ff5a3c', hat: 'beanie', hatCol: '#2fb8a8' }, gran: { outfit: 'dress', top: '#c04a8a', hairStyle: 'bun', hair: '#e6e2ea', glasses: 'round' }, detective: { outfit: 'trench', hat: 'fedora', hatCol: '#8a6a40' }, punk: { outfit: 'tee', top: '#2a2a3a', pants: '#c02a5a', hairStyle: 'spiky', hair: '#ff4fa0' },
  rustam: { outfit: 'tee', top: '#35c08a', pants: '#2f62b8', hairStyle: 'curly', hair: '#6a3a1c' }, zebo: { outfit: 'hoodie', top: '#ffffff', print: '#ff5a9a', hairStyle: 'pigtails', hair: '#b8431f' } };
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


// trampoline jumpers: [who, x, z, phase, height]
const JUMP = [['econA', -0.98, -0.32, 0.5, 0.55], ['econC', 0.98, -0.32, 0.18, 0.6], ['expert', 0, 0.28, 0.0, 0.8]], hop = (f, ph) => (((f - 1204) / 22 + ph) % 1 + 1) % 1;
export const mix01 = { dips: (f) => JUMP.map(([, x, z, ph]) => { const u = hop(f, ph), d = Math.min(u, 1 - u); return [x, z, 0.24 * Math.max(0, 1 - d / 0.16)]; }) };
export const actorsAt = (f, T) => {
  const S = shotAt(f), out = [], ox = OX[S.set];
  const A = (who, opts, pos, extra = {}) => { const o = { blink: blinkAt(f, who.length * 7), ...opts }, cy = extra.cy ?? 975;
    out.push({ key: who + JSON.stringify(o) + cy, draw: (p) => { const g = p.g; g.save(); g.translate(300, cy); g.scale(CS, CS); T.rick(g, CAST[who], o); g.restore(); }, x: pos[0] + ox, y: pos[1], z: pos[2], ground: extra.g0 ?? 0, ...extra }); };
  const bob = (k = 0) => Math.abs(Math.sin(f * 0.4 + k)), osc = (w, k = 0) => r1(0.5 + 0.5 * Math.sin(f * w + k));
  const HA = (k) => ({ expr: 'laugh', ...(k % 3 === 0 ? { L: 'hold', R: 'point' } : k % 3 === 1 ? { L: 'point', R: 'hold' } : { L: 'hold', R: 'hold' }), headTilt: tilt(f, 7, 0.55, k), squash: r1(0.35 * Math.sin(f * 0.9 + k)) / 10 });
  switch (S.id) {
    case 'hook': { const t = ramp(f, 8, 20), j = Math.sin(t * Math.PI); if (f < 10) A('expert', { blink: 0, expr: 'hungry', L: 'hang', R: 'hang', headTilt: tilt(f, 6, 0.5) }, [0, -0.42 + 0.05 * easeOut(f / 8), 2.86], { s: 1.27, blob: false, shadow: false });
      else A('expert', { blink: 0, expr: f < 24 ? 'laugh' : 'grin', L: { a: 'up', b: 'wave', t: osc(0.4) }, R: 'up', propR: 'cnote', headTilt: tilt(f, 6, 0.3) }, [0, -0.36 + 0.36 * smooth(t) + 0.2 * j, lerp(3.35, 4.1, smooth(t))], { s: lerp(1.27, 1.05, smooth(t)), blob: f > 17 }); break; }
    case 'press': A('expert', { expr: f < 58 ? 'proud' : 'beam', L: 'hip', R: 'point', headTilt: tilt(f, 5, 0.3), talk: talk(f, 41, 74) }, [-0.78, 0, 1.5], { s: 0.95 }); break;
    case 'tree': { const no = f >= 114; A('expert', { expr: no ? 'stern' : f > 86 ? 'shock' : 'think', L: no ? 'cross' : 'hip', R: no ? { a: 'wave', b: 'holdUp', t: osc(0.8) } : 'point', headTilt: no ? r1(9 * Math.sin(f * 0.6)) : tilt(f, 5, 0.25) }, [-0.72, 0, 0.5]); break; }
    case 'sew': A('tailor', { expr: 'beam', L: 'up', R: 'wave', headTilt: tilt(f, 6, 0.35) }, [0.1, 0.95, 0.05], { blob: false }); break;
    case 'cotton': { A('expert', { expr: f < 182 ? 'bliss' : 'proud', L: f < 182 ? { a: 'point', b: 'wave', t: osc(0.35) } : 'hip', R: f < 182 ? 'hip' : { a: 'point', b: 'wave', t: osc(0.35) }, headTilt: tilt(f, 6, 0.25) }, [0, 0, -0.5]); break; }
    case 'offer': A('expert', { expr: f < 212 ? 'grin' : 'proud', L: f < 214 ? 'hold' : 'up', R: f < 214 ? 'hold' : 'up', headTilt: tilt(f, 5, 0.25), talk: 0 }, [0, 0.75 * (1 - smooth(ramp(f, 214, 224))), 1.75], { g0: 0 });
      if (f > 224) [['baker', -1.02], ['girl', 1.02]].forEach(([w, x], k) => A(w, { expr: 'hungry', ...flap(f, k), headTilt: tilt(f, 5, 0.3, k) }, [x * lerp(1.7, 1, smooth(ramp(f, 224, 236))), 0.05 * bob(k), 3.3])); break;
    case 'oppose': [['econA', -0.95, 0], ['econB', 0, 1], ['econC', 0.95, 2]].forEach(([w, x, k]) => { const up = f < 283 ? 0 : [283, 296].some((h) => f >= h - 5 && f < h) ? 1 : 0; A(w, { expr: f < 268 ? (k === 1 ? 'think' : 'stern') : 'angry', ...(f < 275 ? { L: 'cross', R: 'cross' } : up || (f >= 275 && f < 283) ? { L: 'up', R: 'up' } : { L: 'hold', R: 'hold' }), talk: f > 283 ? talk(f + k, 283, 304) : 0, headTilt: r1((f > 268 ? 8 : 4) * Math.sin(f * (f > 268 ? 0.55 : 0.2) + k)) }, [x, 0.12 + (up ? 0.1 : 0), -0.95 + (k === 1 ? -0.1 : 0)], { g0: 0 }); }); break;
    case 'scale': A('econB', { expr: f < 330 ? 'think' : 'shock', L: 'hip', R: f < 330 ? 'chin' : 'wave', look: -0.7, headTilt: tilt(f, 5, 0.25) }, [0.36, 0.55, -1.0], { g0: 0 }); break;
    case 'tower': A('econA', { expr: f < 366 ? 'stern' : 'panic', L: 'point', R: f < 366 ? 'hip' : 'up', look: 0.8, headTilt: f < 366 ? 4 : tilt(f, 8, 0.6) }, [-0.15, 0.2, -1.1], { g0: 0 }); break;
    case 'cost': { const p = f > 444; [['econC', -0.72, 0.6], ['econB', 0.76, 0.5]].forEach(([w, x, z], k) => A(w, { expr: p ? 'panic' : f < 425 ? 'nervous' : 'shock', ...(p ? flap(f, k) : { L: k ? 'point' : 'chin', R: k ? 'chin' : 'point' }), headTilt: tilt(f, p ? 9 : 4, p ? 0.7 : 0.3, k) }, [x, p ? 0.1 * bob(k) : 0, z])); break; }
    case 'crowd': [['punk', -1.05, -1.3], ['gran', 1.0, -1.4], ['baker', -0.75, 0.2], ['girl', 0.78, 0.2], ['detective', 0, -1.7]].forEach(([w, x, z], k) => { const t = smooth(ramp(f, 490 + k * 2, 502 + k * 2)); A(w, { expr: f < 502 ? 'shock' : 'laugh', L: k % 2 ? 'point' : 'hip', R: k % 2 ? 'hip' : 'point', headTilt: tilt(f, 6, 0.5, k) }, [x * lerp(1.9, 1, t), 0.05 * bob(k), z]); }); break;
    case 'suit': { out.push({ key: 'mas' + f, draw: (p) => { p.g.translate(300, 975); T.mascot(p.g, f); }, x: ox, y: 0.25, z: 2.6, ground: 0.25, s: 0.98 }); A('expert', { expr: f < 540 ? 'beam' : 'grin', L: 'hip', R: { a: 'holdUp', b: 'point', t: osc(0.5) }, propR: 'needle2', look: 0.8, headTilt: tilt(f, 6, 0.4) }, [-0.86, 0, 3.0], { s: 0.9 }); A('tailor', { expr: 'shock', L: 'mouth', R: 'hang', look: -0.8, headTilt: tilt(f, 5, 0.3) }, [0.9, 0, 2.2], { s: 0.92 }); break; }
    case 'laugh': A('expert', { expr: f < 578 ? 'nervous' : 'sad', L: 'hang', R: 'hang', headTilt: r1(5 * Math.sin(f * 0.12)) }, [0, 0, 0.55]); [['punk', -0.98, 0.2], ['girl', 0.98, 0.2], ['econC', -0.62, -1.1], ['econA', 0.62, -1.1], ['gran', -1.5, -2.2], ['skater', 1.5, -2.2]].forEach(([w, x, z], k) => { const h = HA(k % 2 ? 1 : 0); if (x < 0) { h.L = 'hold'; h.R = 'point'; } else { h.L = 'point'; h.R = 'hold'; } A(w, h, [x, 0.07 * bob(k), z]); }); break;
    case 'but': { const t = smooth(ramp(f, 597, 616)); A('expert', { expr: f < 616 ? 'stern' : 'sly', ...(t < 1 ? mo('Walking', f * 1.4, { arms: false }) : {}), L: 'wave', R: 'wave', propL: 'pnote', propR: 'cnote', headTilt: tilt(f, 4, 0.2) }, [0, 0, lerp(0.7, 1.8, t)]); break; }
    case 'test': { const w = f >= 668; A('expert', { expr: w ? 'proud' : 'think', L: w ? 'up' : 'hip', R: w ? 'up' : 'chin', headTilt: tilt(f, 5, 0.3) }, [0, w ? 0.1 * bob() : 0, -1.0]);
      [['econA', -1.0], ['econC', 1.0]].forEach(([n, x], k) => A(n, { expr: f < 655 ? 'smirk' : 'shock', L: f < 655 ? 'cross' : 'chin', R: 'cross', look: -x * 0.4, headTilt: tilt(f, 5, 0.3, k) }, [x * 0.5, -1.9 + 1.36 * back(ramp(f, 657 + k * 3, 667 + k * 3)), 2.4], { blob: false, shadow: false, s: 0.9 })); break; }
    case 'pocket': { const d = smooth(ramp(f, 712, 738)); if (f >= 698) { const j = Math.abs(Math.sin((f - 698) * 0.3)); A('rustam', { expr: f < 712 ? 'smile' : f < 740 ? 'pain' : 'beam', ...(f < 740 ? flap(f) : { L: 'hip', R: 'thumb' }), headTilt: tilt(f, 6, 0.4), squash: r1(0.6 * (1 - j)) / 10 }, [0, lerp(3.05, 2.06, d) + (f < 740 ? 0.22 * j : 0) + 1.6 * Math.pow(1 - ramp(f, 698, 706), 2), 0.05], { s: 0.55, blob: false }); } break; }
    case 'fold': A('rustam', { expr: f < 768 ? 'smile' : f < 783 ? 'nervous' : 'shock', L: f < 783 ? 'point' : 'wave', R: f < 783 ? 'point' : 'wave', headTilt: f < 783 ? tilt(f, 5, 0.4) : tilt(f, 9, 0.7) }, [0, 0.38, -0.5], { g0: 0 }); break;
    case 'wash': A('zebo', { expr: f < 832 ? 'smile' : 'beam', L: f < 818 ? 'wave' : 'hip', R: f < 818 ? 'up' : 'point', look: -0.7, headTilt: tilt(f, 5, 0.3) }, [1.0, 0, 0.9], { s: 0.88 }); break;
    case 'mush': { const h = f >= 884; A('zebo', { expr: f < 868 ? 'smile' : h ? 'sad' : 'panic', L: f < 868 ? 'hip' : h ? 'hold' : 'up', R: f < 868 ? 'hang' : h ? 'holdUp' : 'up', propR: h ? 'goo' : null, headTilt: f < 868 ? 3 : tilt(f, h ? 4 : 9, h ? 0.2 : 0.6) }, [0.95, 0, 1.0], { s: 0.88 }); break; }
    case 'hero': A('expert', { expr: f < 935 ? 'proud' : 'wink', L: 'up', R: 'up', headTilt: tilt(f, 5, 0.25) }, [0, 0.04 * bob(), 0.0], { s: 0.88 }); break;
    case 'thousand': A('expert', { expr: 'smugsmile', L: 'hip', R: f % 40 < 24 ? 'holdUp' : 'mouth', propR: 'coffeecup', headTilt: tilt(f, 4, 0.15) }, [-0.93, 0, 0.8], { s: 0.95 }); globalThis.SPIN = f * 0.35; A('econA', { expr: f < 985 ? 'shock' : f < 1004 ? 'dizzy' : 'panic', ...(f < 1004 ? { L: 'chin', R: 'hang' } : { L: 'up', R: 'up' }), headTilt: tilt(f, 9, 0.7) }, [0.96, 0, 0.7], { s: 0.95 }); out[out.length - 1].key += f; break;
    case 'water': break;
    case 'line': A('zebo', { expr: 'laugh', ...flap(f), headTilt: tilt(f, 6, 0.4) }, [0.78, 0.08 * bob(), 0.7], { s: 0.86 }); A('expert', { expr: 'beam', L: 'hip', R: 'up', headTilt: tilt(f, 5, 0.3) }, [-0.78, 0, 0.6], { s: 0.86 }); break;
    case 'folk': [['farmer', -0.92, 0.1], ['girl', 0, 0.55], ['skater', 0.92, 0.1], ['detective', -0.55, -1.5], ['gran', 0.55, -1.5], ['rustam', -1.7, -2.4], ['punk', 1.7, -2.4]].forEach(([w, x, z], k) => { const up = f > 1108 + k * 2; A(w, { expr: up ? ['grin', 'laugh', 'beam'][k % 3] : 'smile', L: 'hip', R: up ? { a: 'holdUp', b: 'wave', t: osc(0.3, k) } : 'hang', propR: up ? 'wallet' : null, headTilt: tilt(f, 5, 0.3, k) }, [x, 0.04 * bob(k), z]); }); break;
    case 'wallet': break;
    case 'notpaper': { const k = f >= 1184 && f < 1194; A('expert', { expr: f < 1184 ? 'stern' : 'laugh', ...(k ? { mo: { root: [0, 0], lean: -12, legs: [[[-6, 118], [-10, 122]], [[70, 70], [110, 20]]] } } : {}), L: f < 1184 ? { a: 'wave', b: 'holdUp', t: osc(0.8) } : 'up', R: f < 1184 ? 'hip' : 'wave', headTilt: r1(8 * Math.sin(f * 0.5)) }, [-0.38, 0, 0.7]); break; }
    case 'end': JUMP.forEach(([w, x, z, ph, h], i) => { const u = hop(f, ph), d = Math.min(u, 1 - u), y = 4 * u * (1 - u) * h - 0.24 * Math.max(0, 1 - d / 0.16); A(w, { expr: i === 2 ? (f < 1226 ? 'laugh' : 'wink') : ['laugh', 'beam'][i % 2], ...(i === 2 && f > 1226 ? { L: 'up', R: 'thumb' } : flap(f, i)), headTilt: tilt(f, 6, 0.3, i), squash: d < 0.1 ? 0.06 : 0 }, [x, 0.97 + y, 0.2 + z], { g0: 0.97, s: 0.86 }); }); break;
  }
  return out; };
const q2 = (x) => Math.round(x * 100) / 100;
export const fxAt = (f, T) => { const S = shotAt(f), out = [], ox = OX[S.set];
  const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0] + ox, y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
  const puff = (a, x, y, z, s = 1, n = 16) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('puff' + t, (p) => { p.g.translate(150, 560); p.g.scale(1.4, 1.4); T.fxPuff(p, t); }, [x, y, z], s)); };
  const burst = (a, x, y, z, s, n = 10) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('b' + t, (p) => { p.g.translate(50, 450); T.fxBurst(p, t, '#ffe45c', 12, 60, 240); }, [x, y, z], s)); };
  const spark = (x, y, z, s, k = 0) => { const t = q2(((f * 0.05 + k * 0.37) % 1)), a = Math.sin(t * Math.PI); out.push(FX('sp' + t, (p) => { const g = p.g; g.translate(300, 500); g.scale(a, a); g.rotate(t); g.beginPath(); for (let i = 0; i < 8; i++) { const r = i % 2 ? 42 : 170, q = i * Math.PI / 4; g.lineTo(Math.cos(q) * r, Math.sin(q) * r); } g.closePath(); g.fillStyle = '#fffbe0'; g.fill(); g.lineWidth = 16; g.strokeStyle = '#2b1f1c'; g.lineJoin = 'round'; g.stroke(); }, [x, y - 1.8 * s, z], s * 1.65)); };
  if (S.id === 'hook') burst(10, 0, 0.1, 3.12, 1.7, 12);
  if (S.id === 'tree') { for (let i = 0; i < 3; i++) puff(80 + i * 3, 0.4 + i * 0.15, 0, 0.1, 0.6); puff(96, 0.45, -0.1, 0.4, 1.4); burst(98, 0.45, 0.2, 0.3, 1.0); burst(118, 0.45, 0.2, 0.5, 1.2); }
  if (S.id === 'cotton') { burst(159, -0.72, 0.6, 1.0, 0.8); burst(184, 0.72, 0.6, 1.0, 0.8); }
  if (S.id === 'offer') { burst(211, 0, 0.4, 3.0, 1.4); puff(211, -0.7, 0.6, 3.1, 0.8); puff(211, 0.7, 0.6, 3.1, 0.8); if (f > 230) [[-0.9, 2.95], [0.95, 2.8], [0.5, 3.15]].forEach(([x, y], k) => spark(x, y, 2.9, 0.16, k)); }
  if (S.id === 'oppose') for (const h of [283, 296]) for (const x of [-0.95, 0, 0.95]) burst(h, x, 0.55, 0.3, 0.6, 7);
  if (S.id === 'scale') { burst(336, -0.8, 0.8, 0.5, 0.8); puff(336, -0.8, 0.8, 0.5, 0.6); }
  if (S.id === 'cost') { for (let i = 0; i < 9; i++) puff(446 + i * 5, i % 2 ? 0.9 : -0.9, 2.1 + 0.2 * (i % 3), -1.0, 0.9, 14); burst(462, 0, 1.9, -0.8, 1.2); }
  if (S.id === 'test') { burst(655, -0.76, 0.75, 0.5, 1.0); burst(674, 0.76, 0.75, 0.75, 1.1); }
  if (S.id === 'fold') { burst(783, 0, 0.0, 0.9, 1.3); }
  if (S.id === 'wash') puff(829, 0, 0.6, 0.5, 0.8);
  if (S.id === 'mush') { burst(868, 0, 0.1, 0.6, 1.1); }
  if (S.id === 'hero') [[-0.85, 2.7], [0.9, 2.5], [0.75, 1.55], [-0.95, 1.6]].forEach(([x, y], k) => spark(x, y, 0.9, 0.17, k));
  if (S.id === 'thousand') { burst(1004, 0, 0.6, 0.5, 1.1); if (f > 1004) [[-0.5, 2.1], [0.55, 2.0]].forEach(([x, y], k) => spark(x, y, 0.5, 0.15, k)); }
  if (S.id === 'line') [[-0.8, 2.35], [0.85, 2.2], [0.2, 1.5]].forEach(([x, y], k) => spark(x, y, 0.4, 0.16, k));
  if (S.id === 'wallet') { burst(1148, 0, 0.6, 0.7, 1.2); [[-0.8, 2.3], [0.85, 2.1]].forEach(([x, y], k) => spark(x, y, 0.8, 0.17, k)); }
  if (S.id === 'notpaper') { burst(1187, 0.4, -0.2, 1.2, 0.9); }
  if (S.id === 'end' && f > 1212) [[-0.9, 3.0], [0.95, 2.9], [0.1, 3.3]].forEach(([x, y], k) => spark(x, y, 0.8, 0.17, k));
  return out; };
