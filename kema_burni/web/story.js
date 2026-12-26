// "Kema burni": why big ships carry a round bulb under water. 37.76 s, 1133 frames. Word starts (frames) are in work/words.json
export const FPS = 30, TOTAL = 1133;
const D_ = [['open', 0, 58, 'dock'], ['cut', 59, 111, 'dock'], ['bulb', 112, 192, 'dock'], ['demand', 193, 219, 'dock'], ['laughA', 220, 263, 'dock'], ['shape', 264, 291, 'dock'], ['laughB', 292, 321, 'dock'],
  ['sharp', 322, 366, 'sea'], ['knife', 367, 402, 'sea'], ['model', 403, 465, 'pier'], ['slow', 466, 525, 'sea'], ['launch', 526, 594, 'sea'], ['wow', 595, 640, 'sea'],
  ['under', 641, 695, 'cut'], ['wave1', 696, 777, 'cut'], ['wave2', 778, 841, 'cut'], ['cancel', 842, 892, 'cut'], ['gauge', 893, 969, 'bridge'], ['fleet', 970, 1021, 'sea'], ['speed', 1022, 1062, 'sea'], ['money', 1063, 1102, 'sea'], ['end', 1103, 1132, 'dock']];
export const SHOTS = D_.map(([id, a, b, set]) => ({ id, a, b, set }));
const BX = { dock: 0, sea: 400, pier: 600, cut: 800, bridge: 1000 };
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const back = (t, s = 1.7) => { t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1; };
const lerp = (a, b, t) => a + (b - a) * t, lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
const ramp = (f, a, b) => clamp((f - a) / (b - a));

// ---------- object timing (words: kesip 92, bahaybat 137, yopishtirib 181, to'mtoq shish 434, so'ndirib 871, pasaydi 959) ----------
export const bladeZ = (f) => (f < 92 ? lerp(4.4, 0.3, Math.pow(ramp(f, 59, 91), 0.8)) : lerp(0.3, 4.5, smooth(ramp(f, 93, 108))));
export const tipState = (f) => { const t = clamp((f - 92) / 13), s = clamp((f - 92) / 9), a = t * t * 1.5, d = f - 105, b = d >= 0 && d < 7 ? 0.16 * Math.sin(d / 7 * Math.PI) : 0; return { pos: [2.6 * s, -0.8 * Math.min(1, t * 1.6) + 1.35 * t * t + b, 0.6 * t], rot: [a - b * 0.4, 0, 0] }; };
export const bulbPos = (f) => { const dn = 1 - Math.pow(1 - ramp(f, 114, 162), 2.2), y = lerp(15, 2.75, dn), sw = Math.sin((f - 120) * 0.14) * (1 - ramp(f, 140, 176)), k = Math.pow(ramp(f, 172, 181), 2), d = f - 181; const q = d >= 0 && d < 12 ? 0.13 * Math.cos(d * 0.9) * (1 - d / 12) : 0;
  return { p: [lerp(21.6, 18.1, k), lerp(y, 2.55, k), 1.5 * sw], r: 0.10 * sw, q }; };
export const waves = (f) => { const g1 = back(ramp(f, 712, 742), 1.4), g2 = back(ramp(f, 794, 820), 1.5), hit = smooth(ramp(f, 850, 870)), die = 1 - ramp(f, 870, 875), bob = 0.1 * Math.sin(f * 0.3), charge = f < 850 ? -0.5 * smooth(ramp(f, 842, 850)) : -0.5 * (1 - hit);
  const a1 = f < 712 ? 0 : (2.0 * g1 + bob) * die, a2 = f < 794 ? 0 : (2.5 * g2 - bob) * die, x1 = lerp(23.6 + 0.5 * ramp(f, 778, 800), 22.4, hit) - (f >= 842 ? charge : 0), x2 = lerp(18.6, 20.8, hit) + (f >= 842 ? charge : 0);
  const swellU = f < 696 ? 0.9 : 0.9 * (1 - ramp(f, 700, 720)); const sp = f >= 871 ? 1.3 * Math.exp(-(f - 871) / 5) : 0;
  return { a1, a2, x1, x2, rip: f < 871 ? 1 : 1 - 0.75 * ramp(f, 871, 884), y0: (x) => swellU * Math.exp(-((x - 23) ** 2) / 5) + sp * Math.cos((x - 21.6) * 1.5 - (f - 871) * 0.5) * Math.exp(-((x - 21.6) ** 2) / 30) }; };
export const needle = (f) => { const t = ramp(f, 926, 950); return f < 926 ? 370 + 5 * Math.sin(f * 0.8) : lerp(372, 172, back(t, 1.1)); };
export const toyBall = (f) => { const t = ramp(f, 420, 449), T = [0.67, 0.91, 1.24]; const k = t < 1 ? smooth(t) : 1, d = f - 449; return { p: [lerp(0.98, T[0], k), lerp(1.9, T[1], k) + 0.25 * Math.sin(k * Math.PI), lerp(0.6, T[2], k)], q: d >= 0 && d < 10 ? 0.22 * Math.cos(d) * (1 - d / 10) : 0, t: d >= 0 && d < 14 ? 1 : 0 }; };
export const seaState = (f, S) => { const o = { ship: true, sharp: false, amp: 0.4, foam: 0.7, spray: 0, swell: 1, sc: f * 0.4 }, t = { sharp: { sharp: true, amp: 1.35, foam: 1, spray: 7.5, sc: f * 0.45 }, knife: { ship: false, amp: 1.5, foam: 1, spray: 8, sc: f * 0.5 }, slow: { amp: 0.12, foam: 0.35, mound: 1.7, sc: f * 0.03 }, launch: { amp: 1.2, foam: 1, spray: 6.5, sc: f * 0.42 }, wow: { sc: f * 0.35 }, fleet: { amp: 0.4, foam: 0.75, sc: f * 0.42 }, speed: { amp: 0.4, foam: 0.75, spray: 2.5, sc: f * 0.65 }, money: { sc: f * 0.5 } }[S.id]; return { ...o, ...t }; };

const BASE = { az: 48, el: 50, sky: '#e4eaff', ground: '#a88a8a', hemi: 1.75, sun: '#fff0d2', sunI: 1.8, fog: '#cfeaff', fogNear: 90, fogFar: 620, skyTop: '#2f86e6', skyHor: '#cdeeff', sat: 1.2, vig: 0.4, shadowExt: 22, bloom: 0.4, ao: 0.45, rim: 0.12 };
export const lightFor = (S, f) => ({ ...BASE, ...(S.set === 'dock' ? { shadowExt: 17 } : {}), ...(S.id === 'fleet' ? { shadowExt: 48 } : {}), ...(S.set === 'pier' ? { az: 62, shadowExt: 9 } : {}), ...(S.set === 'bridge' ? { az: 70, el: 42, shadowExt: 6, vig: 0.5, sunI: 1.5, ...(f < 944 ? { gain: '#ffe9e2' } : {}) } : {}),
  ...(S.set === 'cut' ? { az: 66, shadowExt: 20, el: 55 } : {}), ...(S.id === 'under' ? { fog: '#2a9fe2', fogNear: 12, fogFar: 55, skyTop: '#1a86d8', skyHor: '#2a9fe2', sky: '#d0f2ff', ground: '#6aa0e0', hemi: 2.5, sunI: 1.7, sun: '#e8faff', el: 34, az: 30, gain: '#f0faff', vig: 0.55 } : {}), ...(S.id === 'demand' ? { vig: 0.6 } : {}) });
export const worldAt = (f) => ({});
const CAMS = {
  open: [{ f: 0, pos: [23.6, 1.25, 2.3], look: [18.5, 2.9, 0.7], fov: 60, roll: -7 }, { f: 14, pos: [24.6, 1.3, 2.4], look: [18.4, 3.2, 0.5], fov: 60, roll: -4 }, { f: 58, pos: [36.5, 1.5, 4.2], look: [18, 5.3, 0.2], fov: 58, roll: 2 }],
  cut: [{ f: 59, pos: [32, 3.6, 10.5], look: [16, 3.5, 4.6], fov: 59, roll: -3 }, { f: 92, pos: [30.5, 3.2, 9.0], look: [16.4, 3.2, 4.1], fov: 59, roll: 1 }, { f: 111, pos: [31.5, 3.8, 9.6], look: [17.4, 2.7, 2.9], fov: 58, roll: 2 }],
  bulb: [{ f: 112, pos: [31, 1.4, 6.5], look: [19, 6.4, 0], fov: 60, roll: 4 }, { f: 160, pos: [32.5, 2.2, 7.5], look: [19, 3.9, 0], fov: 54, roll: -1 }, { f: 192, pos: [30.5, 2.0, 7.4], look: [18.6, 3.4, 0], fov: 52, roll: 2 }],
  demand: [{ f: 193, pos: [28.7, 1.75, 1.6], look: [24.2, 1.6, 0.1], fov: 48, roll: -5 }, { f: 219, pos: [28.0, 1.7, 0.9], look: [24.2, 1.65, 0.1], fov: 44, roll: 3 }],
  laughA: [{ f: 220, pos: [32.0, 1.5, -1.6], look: [22, 2.3, 0], fov: 56, roll: 4 }, { f: 263, pos: [30.8, 1.9, 0.9], look: [22, 2.3, 0], fov: 55, roll: -2 }],
  shape: [{ f: 264, pos: [37, 3.4, 0], look: [18, 4.5, 0], fov: 50, roll: -4 }, { f: 291, pos: [32.6, 3.0, 0], look: [18, 4.0, 0], fov: 53, roll: 3 }],
  laughB: [{ f: 292, pos: [30.2, 1.3, 1.2], look: [24, 1.7, 0], fov: 53, roll: 6 }, { f: 321, pos: [29.7, 1.7, -0.6], look: [24, 1.65, 0], fov: 54, roll: -5 }],
  sharp: [{ f: 322, pos: [43, 11, 14], look: [16, 1.8, 0], fov: 48, roll: -3 }, { f: 366, pos: [34, 3.4, 9.5], look: [18, 3.4, 0], fov: 54, roll: 3 }],
  knife: [{ f: 367, pos: [36, 4.0, 13], look: [15.5, 6.6, 0], fov: 50, roll: 4 }, { f: 402, pos: [33.5, 8.2, 17], look: [15, 5.0, 0], fov: 52, roll: -2 }],
  model: [{ f: 403, pos: [-0.7, 2.0, 5.3], look: [0, 1.25, 0.8], fov: 46, roll: -3 }, { f: 434, pos: [0.4, 1.95, 4.6], look: [0.08, 1.25, 0.8], fov: 46, roll: 1 }, { f: 465, pos: [0.2, 2.05, 4.9], look: [0.03, 1.25, 0.8], fov: 46, roll: 3 }],
  slow: [{ f: 466, pos: [36, 3.4, 15], look: [20.3, 3.6, 2], fov: 50, roll: 3 }, { f: 525, pos: [34.5, 2.8, 17], look: [21.6, 3.3, 2], fov: 50, roll: -2 }],
  launch: [{ f: 526, pos: [60, 3.0, 17], look: [14, 7.0, 0], fov: 44, roll: -3 }, { f: 594, pos: [37, 5.2, 9], look: [16.5, 5.0, 0], fov: 56, roll: 3 }],
  wow: [{ f: 595, pos: [27.6, 7.5, 1.6], look: [20, 6.0, 0], fov: 48, roll: 5 }, { f: 640, pos: [26.6, 7.3, 0.4], look: [20, 6.0, 0], fov: 51, roll: -3 }],
  under: [{ f: 641, pos: [31, -5.4, 5.8], look: [19.5, -2.0, 0.4], fov: 58, roll: -5 }, { f: 695, pos: [27.6, -3.6, 5.4], look: [19.5, -2.3, 0.6], fov: 54, roll: 2 }],
  wave1: [{ f: 696, pos: [25.5, -1.2, 19], look: [20.6, -1.2, 0], fov: 42, roll: 3 }, { f: 735, pos: [23.6, 0.9, 25], look: [21.8, 0.5, 0], fov: 42, roll: 0 }, { f: 777, pos: [22.6, 2.0, 27.5], look: [21.8, 0.9, 0], fov: 41, roll: -1 }],
  wave2: [{ f: 778, pos: [19.8, 1.6, 27], look: [20.8, 0.8, 0], fov: 41, roll: -3 }, { f: 841, pos: [21, 1.6, 27.5], look: [20.7, 0.8, 0], fov: 44, roll: 2 }],
  cancel: [{ f: 842, pos: [20.9, 1.4, 28], look: [20.7, 0.7, 0], fov: 43, roll: 0 }, { f: 870, pos: [21.6, 1.2, 25], look: [21.5, 0.6, 0], fov: 38, roll: -2 }, { f: 892, pos: [21.4, 2.0, 28], look: [21.2, 1.0, 0], fov: 42, roll: 1 }],
  gauge: [{ f: 893, pos: [0.6, 1.6, 4.8], look: [0, 1.9, -1], fov: 57, roll: 4 }, { f: 926, pos: [0.2, 1.75, 4.5], look: [0, 1.95, -1], fov: 56, roll: 0 }, { f: 969, pos: [-0.4, 1.7, 4.7], look: [0, 1.95, -1], fov: 57, roll: -3 }],
  fleet: [{ f: 970, pos: [46, 6, 21], look: [6, 3, 0], fov: 54, roll: -4 }, { f: 1021, pos: [44, 25, 25], look: [-8, 0, -1], fov: 54, roll: 2 }],
  speed: [{ f: 1022, pos: [35, 2.4, 18], look: [18.5, 3.2, 3], fov: 52, roll: 5 }, { f: 1062, pos: [32.5, 3.2, 18.5], look: [19, 3.2, 3], fov: 50, roll: -3 }],
  money: [{ f: 1063, pos: [-6.5, 14.2, 3.6], look: [-16.6, 15.4, 0], fov: 50, roll: -4 }, { f: 1102, pos: [-4.8, 14.0, 2.0], look: [-16.6, 16.2, 0], fov: 54, roll: 3 }],
  end: [{ f: 1103, pos: [33.6, 2.0, 1.6], look: [22, 3.0, 0], fov: 53, roll: 4 }, { f: 1132, pos: [30.8, 1.8, 0.3], look: [22, 2.65, 0], fov: 52, roll: -3 }] };
const FOCUS = { open: [18.6, 2, 0.8], cut: [17, 2, 2], bulb: [19, 3, 0], demand: [24.3, 1.5, 0], laughA: [24, 1.5, 0], shape: [20, 3, 0], laughB: [24.4, 1.4, 0], sharp: [20, 2, 0], knife: [18, 2, 0], model: [0, 1.3, 1.2], slow: [21, 2, 2], launch: [20, 3, 0], wow: [20.6, 5.5, 0], under: [20, -2.4, 0], wave1: [21, 0, 3], wave2: [21, 0, 3], cancel: [21, 0, 3], gauge: [0, 1.6, 0], fleet: [0, 0, 0], speed: [18, 1, 3], money: [-15.5, 14.5, 0], end: [23, 1.8, 0] };
const KICKS = [{ f: 92, a: 0.05 }, { f: 105, a: 0.16 }, { f: 181, a: 0.16 }, { f: 206, a: 0.03 }, { f: 449, a: 0.03 }, { f: 871, a: 0.14 }, { f: 1063, a: 0.08 }];
const keyed = (K, f) => { if (f <= K[0].f) return { ...K[0] }; if (f >= K[K.length - 1].f) return { ...K[K.length - 1] }; const i = K.findIndex((k, j) => j < K.length - 1 && f >= k.f && f <= K[j + 1].f), a = K[i], b = K[i + 1], u = (f - a.f) / (b.f - a.f), t = 0.35 * u + 0.65 * u * u * (3 - 2 * u); return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll, b.roll, t) }; };
export const camAt = (f) => { const S = shotAt(f), c = keyed(CAMS[S.id], f), X = BX[S.set]; c.pos = [c.pos[0] + X, c.pos[1] + 0.02 * Math.sin(f * 0.17 + 1), c.pos[2] + 0.02 * Math.sin(f * 0.13)]; c.look = [c.look[0] + X, c.look[1], c.look[2]];
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 9) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 9); c.look = [c.look[0], c.look[1] + s * 2, c.look[2]]; c.roll += s * 9; } }
  c.flash = Math.max(f >= 871 && f < 877 ? 0.05 * (1 - (f - 871) / 6) : 0, ...SHOTS.slice(1).map((s) => (f >= s.a && f < s.a + 2 ? 0.02 * (1 - (f - s.a) / 2) : 0)));
  const F = FOCUS[S.id]; c.F = [F[0] + X, F[1], F[2]]; c.shadowAt = [F[0] + X, S.set === 'sea' ? 0 : 0, F[2]]; return c; };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f); return { focus: dist(C.pos, C.F), cinf: ['demand', 'laughB', 'model', 'gauge', 'wow'].includes(S.id) ? 9 : S.set === 'dock' ? 5 : 0, near: 0.1 }; };
const CAST = {
  muh: { outfit: 'engineer', hat: 'hardhat', hatCol: '#f8f8f4', hair: '#d8662a', goatee: '#d8662a', glasses: 'round' },
  denA: { outfit: 'sailor', top: '#2f62c9', hat: 'sailor', goatee: '#2b1d18' }, denB: { outfit: 'sailor', top: '#e2362c', hat: 'sailor', hatTilt: 9, moustache: '#3a2a22' }, denC: { outfit: 'sailor', top: '#2f62c9', hat: 'sailor', hatTilt: -12 },
  ishA: { outfit: 'overalls', top: '#ffd23f', pants: '#ff7a1a', hat: 'hardhat', hatCol: '#ffc62e' }, ishB: { outfit: 'overalls', top: '#7fd8ff', pants: '#4a4fb8', hat: 'hardhat', hatCol: '#ff5a3c', moustache: '#2b1d18' },
  kap: { outfit: 'captain', hat: 'captain', beard: '#f4f2ee', hair: '#f4f2ee' }, dive: { outfit: 'sailor', top: '#e2362c', glasses: 'goggles', hairStyle: 'spiky', hair: '#f0b030' } };
const blinkAt = (f, seed) => ((f + seed * 13) % (38 + (seed * 17) % 31) < 4 ? 1 : 0);
const CS = 1.25, talk = (f, a, b) => (f >= a && f <= b && Math.floor(f / 3) % 2 ? 1 : 0);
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


export const actorsAt = (f, T) => {
  const S = shotAt(f), out = [], X = BX[S.set];
  const A = (who, opts, pos, extra = {}) => { const o = { blink: blinkAt(f, who.length * 7 + who.charCodeAt(who.length - 1)), ...opts }, cy = extra.cy ?? 975;
    out.push({ key: who + JSON.stringify(o) + cy + (extra.pk || ''), draw: (p) => { const g = p.g; g.save(); g.translate(300, cy); g.scale(extra.cs || CS, extra.cs || CS); T.rick(g, CAST[who], o); if (extra.post) extra.post(g); g.restore(); }, ground: extra.g0 ?? 0, ...extra, x: pos[0] + X, y: pos[1], z: pos[2] }); };
  const bob = (k = 0) => Math.abs(Math.sin(f * 0.4 + k)), osc = (w, k = 0) => r1(0.5 + 0.5 * Math.sin(f * w + k)), W = (k = 0, w = 0.4) => ({ a: 'wave', b: 'up', t: osc(w, k) });
  const nose = (g) => { g.beginPath(); g.arc(0, -552, 27, 0, 7); g.fillStyle = '#ff3427'; g.fill(); g.lineWidth = 7; g.strokeStyle = '#2b1f1c'; g.stroke(); g.beginPath(); g.ellipse(-8, -561, 8, 5, -0.5, 0, 7); g.fillStyle = '#ffd9cf'; g.fill(); };
  switch (S.id) {
    case 'open': A('muh', { expr: f < 30 ? 'sly' : 'grin', L: 'hip', R: { a: 'holdUp', b: 'hold', t: r1(0.25 + 0.1 * Math.sin(f * 0.6)) }, propR: 'chainsaw', headTilt: tilt(f, 4, 0.25) }, [18.9, 0, 1.5], { cs: 0.92, s: 1.42, pk: f }); break;
    case 'cut': { const z = bladeZ(f) * 0.94; A('muh', { expr: f < 92 ? 'grin' : 'laugh', L: W(0, 0.5), R: f < 92 ? 'point' : W(2, 0.5), headTilt: tilt(f, 6, 0.5) }, [14.55, 2.08 + 0.05 * bob(1), bladeZ(f) + 4.5], { g0: 2.05 });
      const t = smooth(ramp(f, 92, 106)); A('ishA', { expr: f < 92 ? 'shock' : 'panic', ...(f < 92 ? { L: 'mouth', R: 'wave' } : run(f, 1)), headTilt: tilt(f, 6, 0.3) }, [24.6 + 1.6 * t, 0, 1.7 - 1.7 * t]); break; }
    case 'bulb': { A('muh', { expr: f < 137 ? 'grin' : f < 181 ? 'sly' : 'proud', L: f < 136 ? { a: 'up', b: 'wave', t: osc(0.35) } : W(0, 0.35), R: f < 136 ? { a: 'point', b: 'holdUp', t: osc(0.35) } : f < 181 ? W(1.5, 0.35) : 'thumb', headTilt: tilt(f, 6, 0.2) }, [25.4, 0, 3.0]); A('ishB', { expr: f < 181 ? 'shock' : 'panic', ...(f < 181 ? { L: 'wave', R: 'hang' } : flap(f)), headTilt: tilt(f, 6, 0.24) }, [24.6, 0.06 * bob() * (f > 181), -2.4]); break; }
    case 'demand': A('muh', { expr: 'stern', L: 'holdUp', propL: 'plan', R: f < 206 ? { a: 'holdUp', b: 'up', t: osc(0.6) } : 'point', talk: talk(f, 193, 212), headTilt: tilt(f, 6, 0.4) }, [24.6, 0, 0.55]); A('ishA', { expr: 'nervous', L: 'hang', R: 'mouth', headTilt: tilt(f, 5, 0.3) }, [23.2, 0, -1.25]); break;
    case 'laughA': [['denA', 24.9, 1.45, 0], ['ishA', 24.6, -1.5, 1], ['denB', 23.6, 2.7, 2], ['ishB', 23.4, -2.8, 3], ['denC', 24.0, 0.05, 4]].forEach(([w, x, z, k]) => { const h = f > 240 + k * 3, t = smooth(ramp(f, 214 + k * 2, 234 + k * 2)); A(w, { expr: h ? 'laugh' : 'shock', ...(t < 1 ? run(f, 0, k) : h ? (k % 2 ? { L: 'hold', R: W(k, 0.5) } : { L: 'hold', R: 'point' }) : { L: 'mouth', R: 'point' }), headTilt: tilt(f, 7, 0.45, k), squash: h ? r1(0.4 * Math.sin(f * 0.9 + k)) / 12 : 0 }, [x, 0.05 * bob(k), z * (1 + 0.9 * (1 - t))]); }); break;
    case 'shape': A('denC', { expr: 'laugh', L: 'hold', R: 'point', headTilt: tilt(f, 8, 0.5) }, [25.4, 0.04 * bob(), 1.75]); A('ishB', { expr: 'laugh', R: 'hold', L: 'point', headTilt: tilt(f, 8, 0.5, 2) }, [25.4, 0.04 * bob(1), -1.75]); break;
    case 'laughB': A('denB', { expr: 'laugh', L: 'hip', R: 'point', headTilt: tilt(f, 9, 0.5) }, [24.2, 0.05 * bob(), 1.02]); A('denA', { expr: 'beam', L: W(0, 0.5), R: W(2, 0.5), headTilt: 0 }, [24.7, 0.14 * bob(2), -0.05], { pk: 'nose', post: nose }); A('ishA', { expr: 'laugh', L: 'hold', R: 'hold', headTilt: tilt(f, 9, 0.55, 1), squash: r1(0.5 * Math.sin(f * 0.9)) / 10 }, [24.2, 0, -1.08]); break;
    case 'sharp': A('denA', { expr: 'proud', L: 'hip', R: f > 340 ? 'point' : W(0, 0.3), headTilt: tilt(f, 5, 0.25) }, [21.2, 4.5, 0], { s: 1.35, blob: false }); break;
    case 'knife': break;
    case 'model': A('denB', { expr: f < 434 ? 'think' : 'sly', L: f < 452 ? 'hip' : W(0, 0.4), R: 'hang', talk: talk(f, 403, 462), headTilt: tilt(f, 6, 0.28) }, [-0.62, 0, 0.15], { s: 1.18 }); A('ishB', { expr: f < 449 ? 'smugsmile' : 'laugh', L: f < 449 ? { a: 'up', b: 'hold', t: r1(ramp(f, 420, 449)) } : W(1, 0.45), R: 'hip', headTilt: tilt(f, 6, 0.3, 2) }, [0.72, 0, 0.15], { s: 1.18 }); break;
    case 'slow': A('denA', { expr: f < 490 ? 'bored' : 'pain', L: f < 490 ? 'chin' : W(0, 0.3), R: 'hang', talk: talk(f, 476, 520), headTilt: tilt(f, 7, 0.16) }, [21.3, 4.5, 0.2], { s: 1.35, blob: false }); A('ishA', { expr: 'sleepy', L: 'hang', R: 'hip', headTilt: tilt(f, 9, 0.1, 1) }, [18.8, 4.5, 1.8], { s: 1.35, blob: false }); break;
    case 'launch': A('muh', { expr: 'laugh', L: W(0, 0.4), R: W(2, 0.4), headTilt: tilt(f, 6, 0.3) }, [21.2, 4.5 + 0.12 * bob(), 0], { s: 1.35, blob: false }); A('kap', { expr: 'smile', L: 'hip', R: W(1, 0.3) }, [18.4, 4.5, 1.9], { s: 1.35, blob: false }); break;
    case 'wow': A('kap', { expr: 'hungry', L: 'mouth', R: 'point', headTilt: tilt(f, 7, 0.45) }, [20.2, 4.5, 1.25], { g0: 4.5, s: 1.3 }); A('denA', { expr: 'shock', L: W(0, 0.7), R: W(2, 0.7), headTilt: tilt(f, 9, 0.5, 1) }, [20.6, 4.5 + 0.09 * bob(), -0.05], { g0: 4.5, s: 1.3 }); A('ishB', { expr: f < 617 ? 'shock' : 'panic', L: 'point', R: 'mouth', headTilt: tilt(f, 7, 0.5, 2) }, [20.2, 4.5, -1.35], { g0: 4.5, s: 1.3 }); break;
    case 'under': A('dive', { expr: f < 674 ? 'shock' : 'hungry', ...mo('Walking', f * 1.6, { arms: false }), L: W(0, 0.25), R: 'point', headTilt: tilt(f, 7, 0.2) }, [22.6, -6.7 + 0.15 * Math.sin(f * 0.12), 2.5], { s: 1.05, roll: 0.3 + 0.08 * Math.sin(f * 0.1), blob: false, pk: 'sn', post: (g) => { g.lineCap = 'round'; for (const [w, c] of [[24, '#2b1f1c'], [13, '#ff8a1f']]) { g.lineWidth = w; g.strokeStyle = c; g.beginPath(); g.moveTo(34, -500); g.quadraticCurveTo(140, -470, 132, -580); g.lineTo(128, -690); g.stroke(); } } }); break;
    case 'wave1': case 'wave2': case 'cancel': { const n = f >= 871; A('muh', { expr: S.id === 'wave1' ? 'smile' : n ? 'laugh' : f < 794 ? 'think' : f < 850 ? 'sly' : 'grin', L: n ? W(0, 0.45) : 'hip', R: n ? W(2, 0.45) : 'point', headTilt: tilt(f, 5, 0.25) }, [20.2, 4.5 + (n ? 0.2 * bob() : 0), 0.8], { s: 1.7, blob: false }); A('denA', { expr: S.id === 'wave1' ? 'shock' : n ? 'laugh' : f < 794 ? 'think' : 'panic', ...(n ? { L: W(1, 0.45), R: W(3, 0.45) } : f >= 794 ? flap(f) : { L: 'hang', R: 'mouth' }), headTilt: tilt(f, 6, 0.3, 1) }, [17.6, 4.5 + (n ? 0.2 * bob(1) : 0), 1.6], { s: 1.7, blob: false }); break; }
    case 'gauge': { const ok = f >= 944; A('kap', { expr: ok ? 'laugh' : f < 926 ? 'nervous' : 'hungry', L: ok ? W(0, 0.45) : 'hip', R: ok ? W(2, 0.45) : 'point', headTilt: tilt(f, 6, 0.3) }, [-0.95, ok ? 0.12 * bob() : 0, -0.1]); A('muh', { expr: ok ? 'proud' : f < 926 ? 'think' : 'grin', L: ok ? W(1, 0.45) : 'point', R: ok ? 'thumb' : 'chin', headTilt: tilt(f, 6, 0.28, 2) }, [0.98, 0, -0.1]); break; }
    case 'fleet': case 'speed': A('muh', { expr: 'laugh', L: W(0, 0.4), R: W(2, 0.4), headTilt: tilt(f, 6, 0.3) }, [21.2, 4.5 + 0.1 * bob(), 0], { s: 1.35, blob: false }); A('denB', { expr: 'beam', L: W(1, 0.4), R: 'hip', headTilt: tilt(f, 6, 0.3, 2) }, [18.6, 4.5, 1.8], { s: 1.35, blob: false }); break;
    case 'money': A('kap', { expr: 'laugh', L: W(0, 0.5), R: W(2, 0.5), headTilt: tilt(f, 8, 0.4) }, [-14.95, 13.25 + 0.18 * bob(), 1.35], { g0: 13.25 }); A('muh', { expr: 'proud', L: W(1, 0.5), R: W(3, 0.5), headTilt: tilt(f, 8, 0.4, 2) }, [-14.95, 13.25 + 0.18 * bob(1.5), -1.15], { g0: 13.25 }); break;
    case 'end': A('muh', { expr: f < 1116 ? 'bliss' : 'wink', L: f < 1116 ? 'point' : 'hip', R: f < 1116 ? 'point' : 'thumb', headTilt: tilt(f, 7, 0.25) }, [25.0, 0, 0]); [['denA', 24.0, -1.75], ['kap', 24.0, 1.75]].forEach(([w, x, z], k) => A(w, { expr: 'laugh', L: W(k, 0.5), R: W(k + 2, 0.5), headTilt: tilt(f, 7, 0.4, k) }, [x, 0.16 * bob(k), z])); break;
  }
  return out; };
const q2 = (x) => Math.round(x * 100) / 100;
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
export const fxAt = (f, T) => { const S = shotAt(f), out = [], X = BX[S.set];
  const burst = (a, x, y, z, s, n = 10, c = '#ffe45c') => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('b' + c + t, (p) => { p.g.translate(50, 250); T.fxBurst(p, t, c, 12, 60, 240); }, [x + X, y - 1.07 * s, z], s)); };
  const face = (expr, x, y, z, s, look, rot, id) => out.push(FX('wf' + expr + look + rot + s, (p) => { p.g.translate(300, 500); p.g.rotate(rot); p.g.scale(2, 2); T.waveFace(p.g, expr, look); }, [x + X, y - 1.07 * s, z], s, { flat: true }));
  burst(181, 16.2, 3.6, 2.9, 3.6); burst(105, 21.5, 0.8, 3, 2.4, 7); burst(449, 0.72, 0.95, 1.6, 0.4); if (S.id === 'end') burst(1116, 24.6, 2.0, 1.2, 0.6);
  if (S.set === 'cut' && S.id !== 'under') { const w = waves(f), wob = q2(0.05 * Math.sin(f * 0.3)); if (w.a1 > 0.4) face(f < 778 ? 'grin' : f < 850 ? 'sly' : 'chomp', w.x1, w.a1 * 0.22, 6.95, q2(1.15 * w.a1), f < 778 ? 0 : -0.7, wob, 1); if (w.a2 > 0.4) face(f < 850 ? 'angry' : 'panic', w.x2, w.a2 * 0.22, 6.595, q2(1.05 * w.a2), 0.7, -wob, 2);
    if (f >= 871 && f < 885) { const t = q2((f - 871) / 14), k = q2(0.45 + 0.6 * (1 - Math.pow(1 - t, 3))), al = q2(Math.min(1, (1 - t) * 2.5)); out.push(FX('pow' + t, (p) => { const g = p.g; g.globalAlpha = al; g.translate(300, 500); g.rotate(t * 0.3); for (const [R, c] of [[285, '#ffd23f'], [185, '#ffffff']]) { g.beginPath(); for (let i = 0; i < 24; i++) { const a = i / 24 * 6.2832, q = R * k * (i % 2 ? 0.62 : i % 4 ? 0.86 : 1); g.lineTo(Math.cos(a) * q, Math.sin(a) * q); } g.closePath(); g.fillStyle = c; g.fill(); g.lineWidth = 11; g.lineJoin = 'round'; g.strokeStyle = '#1b2340'; g.stroke(); } g.globalAlpha = 1; }, [21.6 + X, 0.8 - 1.07 * 4.2, 7.1], 4.2)); } }
  return out; };
