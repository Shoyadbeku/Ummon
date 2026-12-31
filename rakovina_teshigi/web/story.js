// "Rakovina teshigi": why a sink has a small hole near its rim. 35.41 s, 1063 frames
import { DRAW } from './mahluq.js';
import { along, OVER, DRAIN, hw } from './hammom.js';
export const FPS = 30, TOTAL = 1063;
const Sh = (id, a, b, set) => ({ id, a, b, set });
export const SHOTS = [ Sh('open', 0, 48, 'zavod'), Sh('tepa', 49, 100, 'zavod'), Sh('suv', 101, 153, 'zavod'), Sh('buyruq', 154, 208, 'zavod'), Sh('oila', 209, 244, 'hammom'), Sh('mora', 245, 280, 'ichi'), Sh('kir', 281, 323, 'ichi'), Sh('boshliq', 324, 370, 'hammom'),
  Sh('yillar', 371, 408, 'hammom'), Sh('shubha', 409, 453, 'hammom'), Sh('lekin', 454, 484, 'sahna'), Sh('vazifa', 485, 557, 'sahna'), Sh('jomrak', 558, 628, 'hammom'), Sh('toshish', 629, 670, 'hammom'), Sh('bosqin', 671, 711, 'uy'), Sh('qutqar', 712, 764, 'kesim'),
  Sh('tola', 765, 831, 'hammom'), Sh('tiqin', 832, 861, 'hammom'), Sh('havo', 862, 937, 'kesim'), Sh('ravon', 938, 1001, 'kesim'), Sh('tez', 1002, 1039, 'hammom'), Sh('final', 1040, 1062, 'zavod') ];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const easeOut = (t) => 1 - Math.pow(1 - clamp(t), 3);
const back = (t, s = 1.7) => { t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1; };
const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
const ramp = (f, a, b) => clamp((f - a) / (b - a));
const rng = (s) => () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };



const BASE = { az: 118, el: 56, sky: '#dfe6ff', ground: '#a88a8a', hemi: 1.75, sun: '#fff0d2', sunI: 1.75, fog: '#eaf4ff', fogNear: 30, fogFar: 120, skyTop: '#3f80d4', skyHor: '#c3daf2', sat: 1.22, vig: 0.42, shadowExt: 6, bloom: 0.5, ao: 0.5, rim: 0.12 };
const nightAt = (f) => f >= 371 && f < 409 && Math.floor((f - 371) / 5) % 2 === 1;
export const lightFor = (S, f) => ({ ...BASE, az: 66, ...(S.set === 'zavod' ? { sun: '#ffe9c0' } : {}), ...(S.set === 'sahna' ? { sky: '#c9b4ff', hemi: 1.35, sunI: 2.0, vig: 0.6, bloom: 0.8 } : {}), ...(S.set === 'ichi' ? { az: 90, el: 30, sunI: 1.3, hemi: 1.5, vig: 0.7, shadowExt: 4 } : {}), ...(S.set === 'kesim' ? { az: 60, el: 48, shadowExt: 5, ao: 0.35, vig: 0.35 } : {}), ...(S.set === 'uy' ? { shadowExt: 5 } : {}),
  ...(nightAt(f) ? { sky: '#8f9cf0', hemi: 1.0, sunI: 0.8, gain: '#cfd8ff', vig: 0.6 } : {}), ...(S.id === 'shubha' ? { hemi: 1.45, sunI: 1.5, vig: 0.6 } : {}) });

const DRY = null;
export const worldAt = (f) => { const S = shotAt(f), W = {}, u = (f - S.a) / (S.b - S.a);
  switch (S.id) {
    case 'open': W.sink = { hole: 0, lvl: DRY }; W.drill = { pos: [0.5, 1.62 + 0.01 * Math.sin(f * 2.1), -0.55], rot: [0.05, Math.PI - 0.28 + 0.2 * ramp(f, 0, 48), 0.04 * Math.sin(f * 1.7)], s: 0.95 }; W.chips = f < 34 ? { a: -13, b: 34, at: [0.32, 1.58, 0.35], s: 0.55 } : null; break;
    case 'tepa': W.sink = { hole: 0, lvl: DRY, mark: back(ramp(f, 72, 82)) }; break;
    case 'suv': W.sink = { hole: 0, lvl: lerp(-0.34, -0.215, smooth(ramp(f, 101, 128))), tap: f < 134, mark: 1, duck: true }; break;
    case 'buyruq': { const o = ramp(f, 168, 173), r = ramp(f, 186, 194); W.sink = { hole: o > 0 ? back(o) : 0, lvl: DRY, mark: f < 169 ? 1 : 0 }; W.drill = { pos: [0, 1.15 + (f < 186 ? 0.01 * Math.sin(f * 2.3) : 0), lerp(lerp(-1.72, -1.2, smooth(ramp(f, 154, 172))), -2.0, smooth(r))], rot: [0, Math.PI, 0], s: 1 }; W.chips = f > 166 && f < 192 ? { a: 167, b: 186 + 6, at: [0, 1.14, -0.42], s: 0.9 } : null; break; }
    case 'oila': case 'boshliq': case 'yillar': case 'shubha': W.sink = { lvl: DRY }; W.night = nightAt(f); break;
    case 'lekin': case 'vazifa': W.sink = { lvl: DRY }; break;
    case 'jomrak': W.sink = { lvl: lerp(-0.4, -0.2, ramp(f, 574, 628)), tap: f < 572 ? 0 : Math.min(1, (f - 571) / 4), plug: 0 }; if (f < 574) W.sink.lvl = null; break;
    case 'toshish': W.sink = { hole: 0, lvl: 0.03, tap: true, duck: true }; W.flood = ramp(f, 622, 664); break;
    case 'bosqin': { const l = lerp(0.55, 1.05, smooth(u)); W.sea = l; W.sofa = { pos: [0.08 * Math.sin(f * 0.1), l + 0.02 + 0.05 * Math.sin(f * 0.22), 0.4], ry: 0.12 * Math.sin(f * 0.07), rz: 0.07 * Math.sin(f * 0.19) }; break; }
    case 'qutqar': { const y = lerp(2.42, 2.665, smooth(ramp(f, 712, 726))), o = ramp(f, 724, 738); W.cut = { y, tap: true, over: o, drain: [0.33, f < 736 ? 0.62 : lerp(0.62, 1, ramp(f, 736, 746))], plug: 0 }; break; }
    case 'tola': W.sink = { lvl: -0.2, plug: 0, duck: true }; break;
    case 'tiqin': { const p = f < 838 ? 0 : 1.15 * smooth(ramp(f, 838, 850)); W.sink = { lvl: lerp(-0.2, -0.23, ramp(f, 840, 861)), plug: p, duck: true, swirl: 0.5 * ramp(f, 844, 858), spin: (f - 844) * 0.06 + 0.3, duckR: 0.3 }; break; }
    case 'havo': W.cut = { y: lerp(2.56, 2.44, u), drain: [0, lerp(0.7, 1, ramp(f, 862, 872))], air: 1, vor: 0.5 }; break;
    case 'ravon': W.cut = { y: lerp(2.44, 2.2, u), drain: [0, 1], air: 1, vor: 0.9 }; break;
    case 'tez': W.sink = { lvl: lerp(-0.2, -0.36, Math.pow(u, 1.2)), swirl: 1.1, spin: (f - 1002) * 0.27 + 0.9, duck: true, duckR: lerp(0.3, 0.15, u) }; break;
    case 'final': W.sink = { lvl: DRY }; break;
  }
  return W; };
const Z = (x) => x, HM = 100, KS = 300, UY = 400, IC = 500, SA = 600;
const K = (f, pos, look, fov, roll = 0) => ({ f, pos, look, fov, roll });
const CAMS = {
  open: [ K(0, [0.1, 1.72, 1.75], [0.2, 1.68, -0.8], 46, -8), K(12, [0.08, 1.8, 1.95], [0.18, 1.64, -0.8], 47, -4), K(48, [0.35, 2.15, 3.4], [0, 1.35, -0.8], 50, 2) ],
  tepa: [ K(49, [0.7, 0.75, 2.9], [0, 0.95, 0], 44, 5), K(68, [0.15, 2.3, 2.4], [0, 1.3, -0.5], 48, -1), K(100, [0.02, 2.2, 1.95], [0.02, 1.3, -0.5], 50, -2) ],
  suv: [ K(101, [-0.5, 2.2, 1.7], [0.02, 1.25, -0.5], 48, 4), K(153, [0.3, 2.05, 1.65], [0.02, 1.24, -0.5], 48, -3) ],
  buyruq: [ K(154, [-0.35, 2.1, 2.7], [0, 1.4, -0.7], 50, -4), K(176, [0.05, 1.95, 2.0], [0, 1.36, -0.6], 50, 2), K(208, [0.15, 2.0, 1.95], [0.04, 1.38, -0.6], 51, 0) ],
  oila: [ K(209, [HM - 0.5, 2.2, 3.4], [HM, 1.3, -0.8], 50, -4), K(244, [HM + 0.15, 2.1, 2.6], [HM, 1.35, -0.8], 50, 2) ],
  mora: [ K(245, [IC, 0.05, -4.2], [IC, 0.05, 0], 50, 6), K(280, [IC + 0.1, 0.1, -2.7], [IC, 0.05, 0.5], 52, -3) ],
  kir: [ K(281, [IC + 0.1, 0.1, -3.2], [IC, -0.05, 0], 50, -4), K(323, [IC - 0.12, 0.2, -3.6], [IC, -0.05, 0], 50, 5) ],
  boshliq: [ K(324, [HM + 0.6, 2.05, 2.9], [HM, 1.42, -0.8], 50, 3), K(370, [HM - 0.3, 2.1, 2.5], [HM, 1.42, -0.8], 50, -2) ],
  yillar: [ K(371, [HM - 0.2, 2.1, 3.3], [HM, 1.5, -0.8], 50, -2), K(408, [HM + 0.15, 2.0, 2.6], [HM, 1.48, -0.8], 50, 2) ],
  shubha: [ K(409, [HM + 0.35, 1.8, 1.8], [HM + 0.05, 1.5, -1.0], 54, 4), K(453, [HM + 0.0, 1.75, 1.4], [HM + 0.06, 1.5, -1.0], 55, -4) ],
  lekin: [ K(454, [SA, 2.2, 1.3], [SA, 1.56, -0.5], 42, -5), K(466, [SA + 0.05, 2.3, 1.9], [SA, 1.6, -0.5], 44, 2), K(484, [SA + 0.1, 2.35, 2.5], [SA, 1.65, -0.5], 48, 0) ],
  vazifa: [ K(485, [SA + 0.4, 2.1, 4.6], [SA, 1.55, 0], 52, 4), K(557, [SA - 0.3, 2.3, 5.0], [SA, 1.6, 0], 52, -3) ],
  jomrak: [ K(558, [HM + 0.5, 2.2, 2.6], [HM - 0.05, 1.4, -0.7], 50, 3), K(596, [HM + 0.15, 2.15, 2.4], [HM, 1.38, -0.7], 50, 0), K(628, [HM - 0.1, 2.1, 1.9], [HM - 0.1, 1.35, -0.7], 52, -3) ],
  toshish: [ K(629, [HM - 0.4, 2.1, 3.0], [HM, 1.2, -0.4], 52, -4), K(670, [HM + 0.35, 2.05, 3.9], [HM, 1.05, -0.3], 54, 4) ],
  bosqin: [ K(671, [UY - 0.4, 2.5, 5.0], [UY, 1.4, 0], 52, 5), K(711, [UY + 0.3, 2.4, 4.5], [UY, 1.65, 0], 52, -4) ],
  qutqar: [ K(712, [KS + 0.3, 3.3, 3.9], [KS + 0.3, 2.85, 0], 48, 2), K(728, [KS + 0.6, 2.9, 3.6], [KS + 0.45, 2.55, 0], 50, 0), K(764, [KS + 0.5, 1.9, 5.0], [KS + 0.25, 1.85, 0], 50, -2) ],
  tola: [ K(765, [HM + 0.3, 2.9, 1.9], [HM, 1.15, -0.2], 48, 5), K(831, [HM - 0.3, 2.15, 2.2], [HM, 1.38, -0.6], 50, -2) ],
  tiqin: [ K(832, [HM - 0.2, 2.35, 1.7], [HM, 1.3, -0.4], 52, -4), K(861, [HM + 0.15, 2.3, 2.3], [HM, 1.5, -0.6], 54, 3) ],
  havo: [ K(862, [KS - 0.1, 3.5, 4.2], [KS + 0.25, 3.0, 0], 50, -4), K(900, [KS + 0.55, 2.8, 3.4], [KS + 0.55, 2.65, 0], 50, 0), K(937, [KS + 0.4, 2.0, 3.6], [KS + 0.35, 2.05, 0], 50, 2) ],
  ravon: [ K(938, [KS + 0.1, 2.1, 4.0], [KS + 0.1, 2.0, 0], 50, 2), K(1001, [KS + 0.6, 0.9, 3.7], [KS + 0.45, 0.95, 0], 50, -3) ],
  tez: [ K(1002, [HM + 0.15, 2.95, 1.55], [HM, 1.32, -0.45], 54, -9), K(1039, [HM - 0.15, 2.7, 1.75], [HM, 1.38, -0.5], 52, 6) ],
  final: [ K(1040, [-0.25, 2.1, 2.3], [0, 1.42, -0.8], 50, -4), K(1062, [0.05, 2.0, 1.75], [0, 1.42, -0.8], 48, 2) ] };
const FOC = { open: [0, 1.6, -0.6], mora: [IC, 0, 0.6], kir: [IC, -0.2, -0.6], shubha: [HM, 1.5, -1.1], lekin: [SA, 1.6, -0.4], vazifa: [SA, 1.6, 0.2], bosqin: [UY, 1.4, 0.6] }, DEF = { zavod: [0, 1.4, -0.7], hammom: [HM, 1.4, -0.7], kesim: [KS, 2, 0], sahna: [SA, 1.6, 0], uy: [UY, 1.4, 0.5], ichi: [IC, 0, 0] };
const KICKS = [{ f: 1, a: 0.03 }, { f: 170, a: 0.04 }, { f: 289, a: 0.02 }, { f: 468, a: 0.03 }, { f: 490, a: 0.03 }, { f: 516, a: 0.03 }, { f: 634, a: 0.02 }, { f: 672, a: 0.04 }, { f: 842, a: 0.03 }];
const keyed = (K, f) => {
  if (f <= K[0].f) return { ...K[0] };
  if (f >= K[K.length - 1].f) return { ...K[K.length - 1] };
  for (let i = 0; i < K.length - 1; i++) if (f >= K[i].f && f <= K[i + 1].f) {
    const t = smooth((f - K[i].f) / (K[i + 1].f - K[i].f)), a = K[i], b = K[i + 1];
    return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll || 0, b.roll || 0, t) };
  }
};



export const camAt = (f) => { const S = shotAt(f), c = keyed(CAMS[S.id], f);
  c.pos = [c.pos[0] + 0.012 * Math.sin(f * 0.13), c.pos[1] + 0.010 * Math.sin(f * 0.17 + 1), c.pos[2]]; c.roll = c.roll || 0;
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 8) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 8); c.look = [c.look[0], c.look[1] + s, c.look[2]]; c.roll += s * 22; } }
  c.flash = Math.max(0, ...SHOTS.slice(1).map((s) => (f >= s.a && f < s.a + 2 ? 0.07 * (1 - (f - s.a) / 2) : 0)));
  const F = FOC[S.id] || DEF[S.set]; c.F = F; c.shadowAt = [F[0], 0, F[2]]; return c; };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f); return { focus: dist(C.pos, C.F), cinf: ['kesim', 'ichi', 'uy'].includes(S.set) || ['tez', 'tola'].includes(S.id) ? 0 : 10, near: 0.05 }; };
const CAST = {
  muhandis: { outfit: 'lab', tie: '#e0359a', shirt: '#ffe38a', hat: 'hardhat', hatCol: '#ffcf1f', glasses: 'round', moustache: '#c8622a' },
  usta: { outfit: 'overalls', top: '#ffb347', pants: '#2f8f5a', hat: 'beanie', hatCol: '#e2482e', beard: '#4a3326' },
  ota: { outfit: 'tee', top: '#ff7a3d', pants: '#38508f', hairStyle: 'hair', hair: '#2b1d18' }, ota1: { outfit: 'tee', top: '#ff7a3d', pants: '#38508f', hairStyle: 'hair', hair: '#5a4a44', moustache: '#5a4a44', goatee: '#5a4a44' },
  ota2: { outfit: 'tee', top: '#ff7a3d', pants: '#38508f', hairStyle: 'hair', hair: '#a7a2a0', beard: '#b5b0ac', glasses: 'round' }, ota3: { outfit: 'tee', top: '#ff7a3d', pants: '#38508f', hairStyle: 'bald', hair: '#f2f0ea', beard: '#f7f5f0', glasses: 'round' },
  ona: { outfit: 'hoodie', top: '#28a9c9', hairStyle: 'bun', hair: '#b0481e' }, buvi: { outfit: 'trench', top: '#8f5fd0', hairStyle: 'curly', hair: '#dcd8e2', glasses: 'round' }, bola: { kid: true, outfit: 'school', top: '#ffe04a', pants: '#3f6fd8', hairStyle: 'spiky', hair: '#3a2418' },
  sardor: { outfit: 'hoodie', top: '#e0404f', hairStyle: 'curly', hair: '#1f1a2a' } };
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
const bez = (f) => (Math.floor(f / 2) % 2);
export const actorsAt = (f, T) => {
  const S = shotAt(f), out = [];
  const A = (who, opts, pos, extra = {}) => { const o = { blink: blinkAt(f, who.length * 7), ...opts }, cy = extra.cy ?? 975;
    out.push({ key: who + JSON.stringify(o) + cy + (extra.pk || ''), draw: (p) => { const g = p.g; g.save(); g.translate(300, cy); g.scale(extra.cs || CS, extra.cs || CS); T.rick(g, CAST[who], o); g.restore(); }, x: pos[0], y: pos[1], z: pos[2], ground: extra.g0 ?? 0, ...extra }); };
  const bob = (k = 0) => Math.abs(Math.sin(f * 0.4 + k)), osc = (w, k = 0) => r1(0.5 + 0.5 * Math.sin(f * w + k));
  const kid = (o, x, z = -1.05, y = 0.42) => A('bola', o, [x, y, z], { g0: 0 });
  switch (S.id) {
    case 'open': A('muhandis', { expr: f < 30 ? 'grin' : 'proud', L: 'hold', R: 'hold', look: tilt(f, 0.5, 0.2), headTilt: r1(4 * Math.sin(f * 0.3) + 0.8 * (bez(f) ? 1 : -1)) }, [-0.02, 0.2 + 0.01 * bez(f), -1.12]); break;
    case 'tepa': A('muhandis', { expr: f < 78 ? 'sly' : 'grin', L: f < 72 ? 'hip' : 'hold', R: 'holdUp', propR: 'plan', look: -0.3, headTilt: tilt(f, 5, 0.22) }, [0.42, 0.06, -1.25]); A('usta', { expr: f < 78 ? 'think' : 'shock', L: 'chin', R: 'hang', look: 0.6, headTilt: tilt(f, 5, 0.2, 2) }, [-0.36, 0.04, -1.35]); break;
    case 'suv': A('muhandis', { expr: f < 126 ? 'sly' : 'wink', L: 'hip', R: 'thumb', headTilt: tilt(f, 5, 0.22), look: tilt(f, 0.8, 0.15) }, [0.22, 0.06, -1.25]); break;
    case 'buyruq': A('muhandis', { expr: f < 172 ? 'stern' : 'proud', L: f < 172 ? 'point' : 'up', R: f < 172 ? 'hip' : 'thumb', talk: f < 172 ? talk(f, 156, 170) : 0, headTilt: tilt(f, 5, 0.3) }, [0.5, 0.06, -1.4]); A('usta', { expr: f < 170 ? 'pain' : f < 192 ? 'shock' : 'beam', L: f < 192 ? 'hang' : 'up', R: f < 192 ? 'hold' : 'wave', headTilt: r1(tilt(f, 4, 0.25) + (f < 186 ? (bez(f) ? 1.5 : -1.5) : 0)) }, [-0.4, f < 192 ? 0.02 : 0.08 * bob(), -1.6]); break;
    case 'oila': { const e = f < 228 ? 'think' : 'bored'; A('ona', { expr: e, L: 'hip', R: 'chin', look: -0.5, headTilt: tilt(f, 5, 0.2) }, [HM + 0.62, 0.05, -1.3]); A('ota', { expr: 'think', R: 'point', L: 'hang', look: 0.5, headTilt: tilt(f, 5, 0.2, 1) }, [HM - 0.5, 0.05, -1.3]); kid({ expr: 'shock', L: 'hold', R: 'hold', headTilt: tilt(f, 7, 0.24) }, HM + 0.07); break; }
    case 'mora': { const p = (k) => smooth(ramp(f, 247 + k * 5, 257 + k * 5)); const H = 1.62; [['ota', -0.6, 0.05, 0.95, 'think', 0.4], ['ona', 0.62, 0.12, 1.2, f < 268 ? 'stern' : 'think', -0.4], ['bola', 0.02, -0.12, 0.7, 'shock', 0]].forEach(([w, x, y, z, e, l], k) => { const s = w === 'bola' ? 1.35 : 1.5, hh = w === 'bola' ? 1.18 : 1.53; A(w, { expr: e, L: 'hang', R: 'hang', look: r1(l + tilt(f, 0.4, 0.16, k)), headTilt: tilt(f, 7, 0.2, k * 2) }, [IC - x, y - hh * s - (1 - p(k)) * 2.2, z], { s, blob: false, shadow: false }); }); break; }
    case 'kir': { [['ona', 0.5, 0.2, 1.2], ['ota', -0.55, 0.12, 1.0]].forEach(([w, x, y, z], k) => A(w, { expr: f < 296 ? 'shock' : 'pain', L: 'mouth', R: 'mouth', headTilt: tilt(f, 8, 0.35, k * 2) }, [IC - x * (1 + 0.15 * smooth(ramp(f, 292, 306))), y - 1.53 * 1.5, z + 0.8 * smooth(ramp(f, 292, 310))], { s: 1.5, blob: false, shadow: false })); break; }
    case 'boshliq': A('ota', { expr: 'bored', ...mo('Shrugging', (f - 324) * 1.2), look: 0.3, headTilt: tilt(f, 7, 0.2) }, [HM - 0.38, 0.05, -1.25]); A('buvi', { expr: f < 346 ? 'think' : 'stern', L: 'chin', R: 'hip', look: -0.4, headTilt: tilt(f, 5, 0.18, 1) }, [HM + 0.58, 0.0, -1.3]); break;
    case 'yillar': { const k = Math.min(3, Math.floor((f - 371) / 9.6)); A(['ota', 'ota1', 'ota2', 'ota3'][k], { expr: k < 3 ? 'think' : 'stern', L: k % 2 ? 'hip' : 'chin', R: k % 2 ? 'chin' : 'hip', look: r1([-0.4, 0.4, -0.3, 0][k]), headTilt: tilt(f, 6, 0.3) }, [HM + 0.0, 0.05, -1.15]); break; }
    case 'shubha': A('ota3', { expr: 'sly', L: 'hip', R: 'chin', look: tilt(f, 1, 0.13), headTilt: tilt(f, 6, 0.16) }, [HM - 0.3, 0.0, -1.15]); A('buvi', { expr: 'sly', L: 'wave', propL: 'magnifier', R: 'hip', look: -0.6, headTilt: tilt(f, 6, 0.18, 1.5) }, [HM + 0.42, -0.02, -1.2]); break;
    case 'vazifa': if (f > 500) A('muhandis', { expr: 'laugh', ...flap(f), headTilt: tilt(f, 6, 0.3) }, [SA + 0.02, 0.95 + 0.1 * bob(), -1.4], { g0: 0 }); break;
    case 'jomrak': { const w = ramp(f, 594, 626); A('sardor', { expr: f < 572 ? 'sleepy' : f < 584 ? 'smile' : 'beam', ...(w > 0 ? { ...mo('Walking', f * 1.6, { noR: true }) } : { L: f < 578 ? 'point' : 'hip' }), R: f < 580 ? 'hang' : 'holdUp', propR: f < 580 ? null : 'phone', look: f < 580 ? -0.6 : 0.8, headTilt: tilt(f, 5, 0.22) }, [HM + lerp(-0.15, 2.3, w * w), 0.04, -1.2]); break; }
    case 'toshish': { const w = smooth(ramp(f, 632, 650)); A('sardor', { expr: 'panic', ...(w < 1 ? run(f, -1) : {}), ...flap(f), headTilt: tilt(f, 9, 0.6) }, [HM + lerp(2.4, 0.35, w), 0.05 + 0.06 * bob(), -1.2]); break; }
    case 'bosqin': { const p = worldAt(f).sofa.pos, r = worldAt(f).sofa.rz; [['ota', -0.72, 'panic'], ['bola', 0, 'laugh'], ['ona', 0.72, 'shock']].forEach(([w, x, e], k) => A(w, { pose: 'sit', expr: e, ...(k === 0 ? { L: 'hang', R: 'holdUp', propR: 'oar' } : k === 1 ? { L: 'up', R: 'up' } : { L: 'wave', R: 'up' }), headTilt: r1(tilt(f, 8, 0.4, k)) }, [UY + p[0] + x, p[1] + 0.44 + x * r - 0.5, p[2] + 0.32 + (k === 1 ? 0.12 : 0)], { cy: SEAT, blob: false })); break; }
    case 'tola': A('sardor', { expr: f < 800 ? 'smile' : 'beam', L: 'hip', R: f < 800 ? 'chin' : { a: 'wave', b: 'up', t: osc(0.4) }, look: -0.2, headTilt: tilt(f, 5, 0.2) }, [HM + 0.1, 0.05, -1.2]); break;
    case 'tiqin': { const u = smooth(ramp(f, 838, 850)); A('sardor', { expr: f < 840 ? 'pain' : 'grin', L: 'hip', R: { a: 'hold', b: 'up', t: r1(u) }, headTilt: r1(tilt(f, 5, 0.3) + 6 * u) }, [HM - 0.2, 0.05, -1.1]); break; }
    case 'tez': A('sardor', { expr: 'laugh', ...flap(f), headTilt: tilt(f, 7, 0.4) }, [HM + 0.45, 0.05 + 0.1 * bob(), -1.2]); kid({ expr: 'laugh', ...flap(f, 1), headTilt: tilt(f, 7, 0.4, 2) }, HM - 0.45, -1.1, 0.45 + 0.1 * bob(1)); break;
    case 'final': A('muhandis', { expr: f < 1046 ? 'grin' : 'wink', L: 'hip', R: 'thumb', headTilt: tilt(f, 6, 0.25) }, [0.0, 0.08, -1.15]); break;
  }
  return out; };
const q2 = (x) => Math.round(x * 100) / 100;
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
export const fxAt = (f, T) => { const S = shotAt(f), out = [];
  /** creature centred at (x,y,z); h = height in metres */
  const M = (kind, mood, x, y, z, h, a = 0, rot = 0, c) => { if (h < 0.01) return; const s = h / 0.56; out.push(FX([kind, mood, q2(a), q2(rot), c].join(), (p) => { const g = p.g; g.translate(300, 500); g.rotate(rot); DRAW[kind](g, mood, a, c); }, [x, y - 1.069 * s, z], s)); };
  const burst = (a, x, y, z, s, n = 10) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('b' + t, (p) => { p.g.translate(50, 250); T.fxBurst(p, t, '#ffe45c', 12, 60, 240); }, [x, y - 1.069 * s, z], s)); };
  const puff = (a, x, y, z, s = 1, n = 14) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('puff' + t, (p) => { p.g.translate(90, 260); p.g.scale(1.4, 1.4); T.fxPuff(p, t); }, [x, y - 1.069 * s, z], s)); };
  const w = q2(Math.sin(f * 0.5)), w2 = q2(Math.sin(f * 0.5 + 2));
  switch (S.id) {
    case 'suv': for (let k = 0; k < 3; k++) { const t = ((f - 108 + k * 9) % 26) / 26; if (f < 112 + k * 5) continue; const h = 4 * t * (1 - t); M('tomchi', k === 1 ? 'sad' : h > 0.5 ? 'happy' : 'sad', -0.2 + k * 0.2, 1.02 + h * 0.13, -0.18 + (k === 1 ? 0.05 : 0), 0.2, k % 2 ? w : w2); } break;
    case 'buyruq': burst(169, 0, 1.16, -0.3, 0.7); break;
    case 'kir': [[0, -0.45, -0.9, '#8fbf3a', 'sly', 0.62], [-0.5, -0.42, -1.3, '#c98a3c', 'happy', 0.5], [0.52, -0.42, -1.2, '#b06fd0', 'happy', 0.52], [-0.28, -0.5, -0.35, '#c98a3c', 'sly', 0.42], [0.32, -0.5, -0.3, '#8fbf3a', 'happy', 0.42]].forEach(([x, y, z, c, m, h], k) => { const t = back(ramp(f, 283 + k * 4, 292 + k * 4)); if (f >= 283 + k * 4) M('mikrob', m, IC + x, y - (1 - t) * 0.4 + 0.05 * Math.abs(Math.sin(f * 0.35 + k)), z, h * Math.max(0.05, t), k % 2 ? w : w2, 0, c); }); break;
    case 'yillar': for (const k of [381, 390, 400]) puff(k, HM, 1.6, -0.95, 1.1, 8); break;
    case 'lekin': burst(462, SA, 1.63, -0.1, 1.15, 14); break;
    case 'vazifa': { [['tomchi', -0.55, 489], ['havo', 0.5, 514]].forEach(([n, x, a], k) => { if (f < a) return; const t = back(ramp(f, a, a + 10)); M(n, 'happy', SA + x, 1.0 + 0.1 * Math.abs(Math.sin(f * 0.25 + k)), 1.2, 0.85 * t, w); burst(a, SA + x, 1.05, 1.15, 1.4, 11); }); break; }
    case 'qutqar': for (let k = 0; k < 5; k++) { const t = (f - 727 - k * 9) / 38; if (t < 0) { const x = 0.7 - k * 0.24; M('tomchi', f < 724 ? 'sad' : 'happy', KS + x, 2.7 + 0.03 * Math.sin(f * 0.4 + k) + 0.25 * ramp(f, 712, 726) * 0, 0.32, 0.34, k % 2 ? w : w2); continue; } if (t > 1.6) continue; const [x, y] = t < 1 ? along(OVER, t) : along(DRAIN, (t - 1) * 1.0); M('tomchi', 'happy', KS + x, y, 0.32, 0.32, 1, q2(0.35 * Math.sin(t * 14))); } break;
    case 'havo': case 'ravon': for (let k = 0; k < 9; k++) { const t = (f - 866 - k * 13) / 44; if (t < 0 || t > 2) continue; const PA = [[-0.7 + (k % 3) * 0.35, 3.95], [0.1, 3.3], ...OVER]; const [x, y] = t < 1 ? along(PA, t) : along([[0, 1.36], [0, 0.95], [0.02, 0.6], [0.14, 0.38], [0.36, 0.3], [0.58, 0.38], [0.7, 0.6], [0.8, 0.84], [1.05, 0.95], [2.6, 0.95]], t - 1); const h = t < 0.4 ? lerp(0.5, 0.33, t / 0.4) : 0.31; M('havo', 'happy', KS + x, y, 0.34, h, w, q2(0.2 * Math.sin(t * 9 + k))); }
      if (S.id === 'ravon') for (let k = 0; k < 6; k++) { const t = (f - 936 - k * 11) / 40; if (t < 0 || t > 1) continue; const [x, y] = along([[0, 2.1], [0, 1.7], ...DRAIN], t); M('tomchi', 'happy', KS + x, y, 0.36, 0.33, 1, q2(0.4 * Math.sin(t * 12))); } break;
    
    case 'final': M('tomchi', 'happy', -0.29, 1.2 + 0.05 * Math.abs(Math.sin(f * 0.4)), -0.1, 0.3, w); M('havo', 'happy', 0.29, 1.2 + 0.05 * Math.abs(Math.sin(f * 0.4 + 1)), -0.1, 0.26, w2); break;
  }
  return out; };
