// "Pitsa stolchasi": the woman who saved every pizza with a doll-size table. 38.56 s, 1157 frames. Word starts are in QOLLANMA.md
import { OX, chefX } from './pizza.js';
export const FPS = 30, TOTAL = 1157;
export const SHOTS = [
  { id: 'hook', a: 0, b: 33, set: 'house' }, { id: 'lab', a: 34, b: 61, set: 'lab' }, { id: 'her', a: 62, b: 97, set: 'kit' }, { id: 'mid', a: 98, b: 128, set: 'kit' }, { id: 'doll', a: 129, b: 203, set: 'doll' },
  { id: 'stick', a: 204, b: 256, set: 'kit' }, { id: 'laugh', a: 257, b: 331, set: 'kit' }, { id: 'each', a: 332, b: 411, set: 'line' }, { id: 'cost', a: 412, b: 465, set: 'cost' }, { id: 'mock', a: 466, b: 524, set: 'street' },
  { id: 'stack', a: 525, b: 598, set: 'street', flip: 1 }, { id: 'steam', a: 599, b: 668, set: 'boxi' }, { id: 'sag', a: 669, b: 770, set: 'boxi' }, { id: 'door', a: 771, b: 799, set: 'hall' }, { id: 'open', a: 800, b: 872, set: 'hall' },
  { id: 'hero', a: 873, b: 947, set: 'stage' }, { id: 'lift', a: 948, b: 995, set: 'boxi' }, { id: 'world', a: 996, b: 1056, set: 'globe' }, { id: 'many', a: 1057, b: 1117, set: 'belt' }, { id: 'end', a: 1118, b: 1156, set: 'house' } ];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const easeOut = (t) => 1 - Math.pow(1 - clamp(t), 3);
const back = (t, s = 1.7) => { t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1; };
const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
const ramp = (f, a, b) => clamp((f - a) / (b - a));
const rng = (s) => () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };



const BASE = { az: 118, el: 56, sky: '#dfe6ff', ground: '#a88a8a', hemi: 1.75, sun: '#fff0d2', sunI: 1.75, fog: '#eaf4ff', fogNear: 22, fogFar: 90,
  skyTop: '#3f9be8', skyHor: '#c9ecff', sat: 1.24, vig: 0.42, shadowExt: 8, bloom: 0.4, ao: 0.5, rim: 0.12 };
const LSET = { kit: { sun: '#ffe6bd', gain: '#fff8ea' }, line: { sun: '#ffe6bd', gain: '#fff8ea', shadowExt: 9 }, boxi: { az: 75, el: 32, hemi: 1.9, sunI: 1.7, shadowExt: 12, fogNear: 60, fogFar: 200, ao: 0.35 }, stage: { az: 80, el: 48, vig: 0.5, bloom: 0.6 }, doll: { shadowExt: 6, fogNear: 60, fogFar: 200 },
  globe: { sky: '#ffe9d0', ground: '#c98a70', el: 38, az: 65, fogNear: 100, fogFar: 300 }, belt: { fog: '#ffd9a8', fogNear: 9, fogFar: 38, skyTop: '#ffb35a', skyHor: '#ffd9a8', shadowExt: 14, az: 100 }, street: { fogNear: 40, fogFar: 160, shadowExt: 9, az: 62, el: 50 } };
export const lightFor = (S, f) => ({ ...BASE, ...(LSET[S.set] || {}), ...(S.flip ? { az: 110 } : {}), ...(S.id === 'open' && f > 816 ? { sat: lerp(1.24, 1.05, ramp(f, 830, 860)), vig: lerp(0.42, 0.75, ramp(f, 830, 860)) } : {}) });
export const worldAt = (f) => ({ });
const K = (f, pos, look, fov = 48, roll = 0) => ({ f, pos, look, fov, roll });
const CAMS = {
  hook: [K(0, [-0.12, 1.45, 1.75], [0, 0.95, -0.35], 52, -7), K(10, [0, 1.9, 2.2], [0, 0.98, -0.55], 50, 2), K(33, [0.1, 2.0, 2.5], [0, 1.0, -0.6], 49, -1)],
  lab: [K(34, [0.7, 1.5, 4.3], [0, 1.55, 0.2], 46, 4), K(61, [-0.25, 1.7, 3.8], [0, 1.65, 0.2], 46, -2)],
  her: [K(62, [0.7, 1.45, 4.6], [0, 1.45, 0.4], 46, 4), K(97, [-0.15, 1.8, 3.6], [0, 1.35, 0.5], 45, -1)],
  mid: [K(98, [0, 2.9, 2.5], [0, 1.05, 1.0], 44, -5), K(128, [0, 2.75, 1.35], [0, 1.05, 0.99], 38, 3)],
  doll: [K(129, [-0.8, 1.25, 4.3], [0, 1.0, 0.2], 46, -4), K(170, [0.1, 1.55, 4.7], [0, 1.45, 0], 50, 1), K(203, [0.1, 1.5, 4.9], [0, 2.15, 0], 53, 3)],
  stick: [K(204, [0.5, 1.95, 3.5], [0, 1.45, 0.7], 46, -4), K(222, [0.15, 1.8, 3.9], [0, 1.5, 0.4], 47, 0), K(256, [-0.3, 1.75, 4.2], [0, 1.52, 0.3], 47, 2)],
  laugh: [K(257, [-0.3, 1.7, 4.4], [0, 1.52, 0.3], 47, -2), K(286, [0, 1.75, 4.0], [0, 1.52, 0.3], 46, 0), K(331, [0.35, 1.6, 3.8], [0, 1.52, 0.3], 47, 4)],
  cost: [K(412, [-0.7, 1.65, 4.5], [0, 1.5, 0.3], 47, -4), K(426, [0.1, 1.7, 4.1], [0.05, 1.52, 0.3], 47, 0), K(465, [0.45, 1.8, 4.4], [0.05, 1.62, 0.3], 48, 3)],
  mock: [K(466, [0.3, 1.0, 4.3], [0, 1.35, 0.4], 48, 4), K(524, [-0.3, 1.5, 6.3], [0, 1.65, 0], 48, -2)],
  stack: [K(525, [3.3, 0.7, 4.8], [3.95, 1.2, 0.6], 49, -5), K(566, [3.8, 0.95, 5.5], [3.95, 1.35, 0.6], 48, 0), K(598, [4.3, 0.85, 5.5], [3.95, 1.4, 0.6], 48, 4)],
  steam: [K(599, [1.4, 1.7, 11.5], [0, 1.2, 0], 46, 4), K(622, [0.4, 1.3, 7.2], [0, 0.9, 0], 46, 1), K(668, [-0.2, 1.25, 6.3], [0, 0.82, 0], 46, -2)],
  sag: [K(669, [-0.4, 1.25, 6.9], [0, 0.85, 0], 45, -2), K(716, [0, 1.25, 6.2], [0, 0.75, 0], 44, 0), K(734, [0.4, 1.3, 4.9], [0, 0.55, 0.3], 46, 3), K(770, [-0.2, 1.25, 4.6], [0, 0.5, 0.3], 46, -2)],
  door: [K(771, [-0.6, 1.4, 4.4], [0.1, 1.3, 0], 46, -3), K(799, [0.0, 1.45, 3.9], [0.1, 1.28, 0], 45, 1)],
  open: [K(800, [0.5, 1.9, 3.7], [0, 0.95, 0.9], 46, 4), K(816, [0.15, 2.1, 3.5], [0, 0.98, 0.75], 47, 0), K(842, [0, 2.4, 3.3], [0, 1.0, 0.6], 48, -2), K(872, [-0.1, 2.25, 2.95], [0, 1.08, 0.5], 47, -4)],
  hero: [K(873, [-0.6, 1.52, 4.6], [0, 1.5, 0.3], 46, -5), K(900, [0, 1.35, 4.3], [-0.05, 1.45, 0.3], 45, 0), K(947, [0.4, 1.5, 4.5], [-0.1, 1.5, 0.3], 45, 3)],
  lift: [K(948, [1.0, 1.3, 9.5], [0, 1.4, 0], 46, 4), K(995, [-0.3, 1.3, 6.5], [0, 0.9, 0], 46, -2)],
  world: [K(996, [-0.9, 1.0, 5.2], [0, 1.8, 0], 50, -6), K(1056, [0.3, 2.5, 7.6], [0, 1.95, 0], 46, 3)],
  many: [K(1057, [-0.6, 1.2, 4.4], [0, 0.3, -1.5], 54, 4), K(1117, [0.2, 3.5, 5.6], [0, 0.4, -5], 54, -2)],
  end: [K(1118, [-0.3, 1.95, 2.7], [0, 0.98, -0.5], 49, 3), K(1134, [0, 2.2, 2.6], [0, 1.02, -0.6], 49, 0), K(1156, [0, 2.1, 2.0], [0, 0.92, -0.45], 48, -2)] };
const FOCUS = { hook: [0, 0.8, 0], lab: [0, 1.3, 0.2], her: [0, 1.2, 0.6], mid: [0, 1.1, 1], doll: [0, 1, 0.3], stick: [0, 1.2, 0.6], laugh: [0, 1.4, 0], cost: [0, 1.3, 0.5], mock: [0, 1.3, 0.7], stack: [3.7, 1.2, 0.6], steam: [0, 0.7, 1.5], sag: [0, 0.5, 1], door: [0, 1.2, 0], open: [0, 0.8, 1.0], hero: [0, 1.4, 0.4], lift: [0, 0.8, 1], world: [0, 1.9, 1], many: [0, 0, -1], end: [0, 0.8, 0] };
const KICKS = [{ f: 8, a: 0.02 }, { f: 48, a: 0.015 }, { f: 213, a: 0.035 }, { f: 290, a: 0.02 }, { f: 426, a: 0.03 }, ...Array.from({ length: 10 }, (_, i) => ({ f: 533 + i * 5, a: 0.012 })), { f: 716, a: 0.03 }, { f: 762, a: 0.02 }, { f: 822, a: 0.03 }, { f: 885, a: 0.03 }, { f: 954, a: 0.05 }, { f: 966, a: 0.05 }, { f: 978, a: 0.05 }, { f: 1126, a: 0.02 }];
const keyed = (K, f) => {
  if (f <= K[0].f) return { ...K[0] };
  if (f >= K[K.length - 1].f) return { ...K[K.length - 1] };
  for (let i = 0; i < K.length - 1; i++) if (f >= K[i].f && f <= K[i + 1].f) {
    const t = smooth((f - K[i].f) / (K[i + 1].f - K[i].f)), a = K[i], b = K[i + 1];
    return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll || 0, b.roll || 0, t) };
  }
};



export const camAt = (f) => { const S = shotAt(f), ox = OX[S.set]; let c, F;
  if (S.id === 'each') { const x = chefX(f - 3) * 0.6 + chefX(f + 2) * 0.4, u = ramp(f, 332, 411); c = { pos: [x + lerp(1.0, 0.2, u), lerp(1.95, 1.7, u), lerp(4.4, 4.0, u)], look: [x + 0.25, 1.45, 0.3], fov: 47, roll: lerp(4, -3, u) }; F = [x, 1.1, 0.4]; }
  else { c = keyed(CAMS[S.id], f); F = FOCUS[S.id]; }
  c.pos = [c.pos[0] + ox + 0.012 * Math.sin(f * 0.13), c.pos[1] + 0.010 * Math.sin(f * 0.17 + 1), c.pos[2]]; c.look = [c.look[0] + ox, c.look[1], c.look[2]]; F = [F[0] + ox, F[1], F[2]]; c.roll = c.roll || 0;
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 8) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 8); c.look = [c.look[0], c.look[1] + s * 2, c.look[2]]; c.roll += s * 22; } }
  c.flash = Math.max(0, ...SHOTS.slice(1).map((s) => (f >= s.a && f < s.a + 2 ? 0.07 * (1 - (f - s.a) / 2) : 0)));
  c.F = F; c.shadowAt = [F[0], 0, F[2]]; return c; };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f); return { focus: dist(C.pos, C.F), cinf: ['globe', 'belt'].includes(S.set) || S.id === 'mid' ? 0 : ['street', 'boxi'].includes(S.set) ? 5 : 11, near: 0.12 }; };
const CAST = {
  ayol: { outfit: 'dress', top: '#ffb21f', hairStyle: 'wavy', hair: '#b04a24' },
  oshpaz: { outfit: 'apron', top: '#e2362c', hat: 'chef', moustache: '#2b1d18' },
  xoja: { outfit: 'suit', top: '#6a35b8', tie: '#ffcf30', hairStyle: 'bald', hair: '#b9b2c4', moustache: '#8a8494' },
  sherik: { outfit: 'suit', top: '#1f7a6a', tie: '#ff6f9c', hat: 'bowler', hatCol: '#3a2a4a', goatee: '#5a3018' },
  kuryer: { outfit: 'hoodie', top: '#ff7a1f', hat: 'moto', hatCol: '#e2362c' },
  buvi: { outfit: 'dress', top: '#8a5fd6', hairStyle: 'bun', hair: '#d9d6e0', glasses: 'round' },
  nabira: { outfit: 'tee', top: '#ff5f7a', pants: '#3a5ac0', hairStyle: 'spiky', hair: '#ffb52a' },
  dada: { outfit: 'hoodie', top: '#3f8bf0', hat: 'beanie', hatCol: '#2f9e6a', goatee: '#3a2418' },
  qiz: { outfit: 'school', top: '#8fe06a', pants: '#e0458a', hairStyle: 'pigtails', hair: '#2a1d28' },
  yigit: { outfit: 'tee', top: '#20b5c8', pants: '#5a3a8a', hairStyle: 'curly', hair: '#5a2a1a' },
  amaki: { outfit: 'vest', top: '#e0457a', hat: 'flatcap', hatCol: '#8a6a3a', moustache: '#4a3020' },
  qogA: { outfit: 'dress', top: '#ff5f9a', hairStyle: 'wavy', hair: '#ffd23f', bow: '#4fb4ff' }, qogB: { outfit: 'dress', top: '#4fb4ff', hairStyle: 'pigtails', hair: '#e0762a' },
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


const tears = (f) => (g) => { for (const s of [-1, 1]) for (let i = 0; i < 2; i++) { const u = ((f * 0.05 + i * 0.5 + (s > 0 ? 0.25 : 0)) % 1), x = s * 38, y = -540 + u * 90; g.beginPath(); g.moveTo(x, y - 20); g.quadraticCurveTo(x + 15, y + 6, x, y + 13); g.quadraticCurveTo(x - 15, y + 6, x, y - 20); g.fillStyle = '#7cd0ff'; g.fill(); g.lineWidth = 4; g.strokeStyle = '#2b1f1c'; g.stroke(); } };
export const actorsAt = (f, T) => {
  const S = shotAt(f), out = [], ox = OX[S.set];
  const A = (who, opts, pos, extra = {}) => { const o = { blink: blinkAt(f, who.length * 7), ...opts }, cy = extra.cy ?? 975;
    out.push({ key: who + JSON.stringify(o) + cy + (extra.pk || ''), draw: (p) => { const g = p.g; g.save(); g.translate(300, cy); g.scale(extra.cs || CS, extra.cs || CS); T.rick(g, CAST[who], o); if (extra.post) extra.post(g); g.restore(); }, x: pos[0] + ox, y: pos[1], z: pos[2], ground: extra.g0 ?? 0, ...extra }); };
  const bob = (k = 0, w = 0.4) => Math.abs(Math.sin(f * w + k)), osc = (w, k = 0) => r1(0.5 + 0.5 * Math.sin(f * w + k));
  const ha = (k) => ({ expr: 'laugh', squash: r1(0.4 * Math.sin(f * 0.85 + k)) / 10, headTilt: tilt(f, 9, 0.42, k) });
  switch (S.id) {
    case 'hook': A('nabira', { blink: 0, expr: 'shock', L: 'mouth', R: 'wave', headTilt: tilt(f, 6, 0.5) }, [-0.42, 0.04 * bob(), -1.5]); A('buvi', { expr: f < 8 ? 'shock' : 'panic', L: 'wave', R: 'up', headTilt: tilt(f, 7, 0.45, 2) }, [0.42, 0, -1.55]); break;
    case 'lab': A('ayol', { expr: f < 47 ? 'think' : 'beam', L: f < 47 ? 'hip' : 'up', R: f < 47 ? 'chin' : 'holdUp', propR: f < 47 ? null : 'pencil', look: f < 47 ? tilt(f, 1, 0.3) : 0, headTilt: tilt(f, 6, 0.3) }, [-0.3, f > 47 ? 0.06 * bob(0, 0.5) : 0, 0.05]); break;
    case 'her': A('ayol', { expr: f < 80 ? 'hungry' : 'smirk', L: { a: 'hold', b: 'point', t: osc(0.25) }, R: { a: 'wave', b: 'up', t: osc(0.35) }, headTilt: tilt(f, 6, 0.26) }, [0, 0, -0.05]); break;
    case 'mid': break;
    case 'doll': { const up = f > 178; A('qogA', { pose: 'sit', expr: up ? 'shock' : 'smile', L: up ? 'wave' : 'hip', R: up ? 'up' : { a: 'holdUp', b: 'mouth', t: osc(0.16) }, propR: up ? null : 'coffee', headTilt: tilt(f, up ? 8 : 4, up ? 0.5 : 0.2) }, [-0.86, 0.56 - 0.034, 0.25], { cy: 760, s: 0.72, y: 0.56 - 0.24 * 2.25 * 0.72 + 0.03, blob: false });
      A('qogB', { pose: 'sit', expr: up ? 'panic' : 'bliss', R: up ? 'wave' : 'hip', L: up ? 'up' : { a: 'holdUp', b: 'mouth', t: osc(0.16, 2) }, propL: up ? null : 'coffee', headTilt: tilt(f, up ? 8 : 4, up ? 0.5 : 0.2, 2) }, [0.86, 0.5, 0.25], { cy: 760, s: 0.72, y: 0.56 - 0.24 * 2.25 * 0.72 + 0.03, blob: false });
      const h = smooth(ramp(f, 136, 160)); A('ayol', { expr: up ? 'beam' : 'sly', L: 'hang', R: 'hang', look: tilt(f, 1, 0.12), headTilt: tilt(f, 5, 0.14) }, [0.42, lerp(-3.6, -0.95, h), -2.9], { s: 2.5, blob: false, shadow: false }); break; }
    case 'stick': A('ayol', { expr: f < 213 ? 'smirk' : 'beam', ...(f < 213 ? { L: 'hip', R: 'up' } : { ...mo('Talking', f - 213), L: 'hip' }), talk: talk(f, 228, 252), headTilt: tilt(f, 5, 0.28) }, [0, 0, 0.0]); A('oshpaz', { expr: f < 213 ? 'think' : 'shock', L: f < 213 ? 'chin' : 'wave', R: 'hip', headTilt: tilt(f, 5, 0.25, 1) }, [-0.82, 0, -0.55]); A('xoja', { expr: f < 213 ? 'stern' : 'shock', L: 'hip', R: f < 213 ? 'chin' : 'wave', headTilt: tilt(f, 5, 0.25, 2) }, [0.82, 0, -0.55]); break;
    case 'laugh': { const L = f >= 288; [['xoja', -0.72, -0.25], ['sherik', 0.74, -0.25], ['oshpaz', 0, 0.0]].forEach(([w, x, z], k) => A(w, L ? { ...ha(k * 1.7), ...(k === 0 ? { L: 'wave', R: 'hold' } : k === 1 ? { R: 'point', L: 'hold' } : { L: 'point', R: { a: 'mouth', b: 'up', t: osc(0.3) } }) } : { expr: f < 278 ? 'shock' : 'pain', L: 'hip', R: 'chin', headTilt: r1((f - 257) * 0.25 * (k - 1)) + (f >= 278 ? tilt(f, 3, 1.4, k) : 0) }, [x, L ? 0.05 * bob(k, 0.42) : 0, z], { roll: L ? 0.05 * Math.sin(f * 0.21 + k * 2) : 0 })); break; }
    case 'each': { const x = chefX(f), mv = Math.abs(chefX(f + 1) - chefX(f - 1)); A('oshpaz', { expr: f < 360 ? 'nervous' : f < 388 ? 'panic' : 'dizzy', ...(mv > 0.03 ? run(f, 1) : {}), L: Math.floor(f / 4) % 2 ? 'hold' : 'point', R: Math.floor(f / 4) % 2 ? 'holdUp' : 'hold', propR: 'tripod', headTilt: tilt(f, 7, 0.5) }, [x, 0.06 * bob(0, 0.39), -0.05]); if (f >= 388) { globalThis.SPIN = -f * 0.35; out[0].key += f; } break; }
    case 'cost': A('xoja', { expr: f < 426 ? 'think' : 'panic', L: f < 426 ? 'hip' : { a: 'up', b: 'wave', t: osc(0.7) }, R: f < 426 ? 'chin' : { a: 'wave', b: 'up', t: osc(0.7, 1) }, look: 0.5, headTilt: tilt(f, 7, f < 426 ? 0.2 : 0.55) }, [-0.12, f < 426 ? 0 : 0.07 * bob(0, 0.5), -0.05]); break;
    case 'mock': { A('xoja', { expr: f < 495 ? 'nervous' : 'sad', L: 'hold', R: 'hold', look: tilt(f, 1, 0.35), headTilt: 0 }, [0, 0, 0.8], { s: 0.92 }); [['qiz', -0.92, 0.55], ['yigit', 0.95, 0.5], ['amaki', -1.5, -0.2], ['kuryer', 1.5, -0.25], ['buvi', -0.52, -0.55], ['nabira', 0.55, -0.55]].forEach(([w, x, z], k) => A(w, { ...ha(k * 1.3), ...(x < 0 ? { R: 'point', L: k % 3 ? 'hold' : 'up' } : { L: 'point', R: k % 3 ? 'hold' : 'up' }) }, [x, 0.07 * bob(k, 0.45), z])); break; }
    case 'stack': { const g = f > 566; A('kuryer', { expr: g ? 'panic' : f < 545 ? 'smile' : 'nervous', L: g ? 'up' : 'hip', R: g ? { a: 'up', b: 'point', t: osc(0.5) } : { a: 'point', b: 'wave', t: osc(0.3) }, look: 0.8, headTilt: tilt(f, 6, 0.35) }, [2.98, g ? 0.03 * bob(0, 0.6) : 0, 0.75]); break; }
    case 'door': A('kuryer', { expr: 'beam', L: 'point', R: 'hip', headTilt: tilt(f, 5, 0.3) }, [0.72, 0, -0.6]); A('dada', { expr: 'hungry', L: 'wave', R: { a: 'holdUp', b: 'point', t: osc(0.25) }, headTilt: tilt(f, 6, 0.35) }, [-0.5, 0.05 * bob(0, 0.45), 0.1]); break;
    case 'open': { const e = f < 814 ? 'hungry' : f < 838 ? 'shock' : 'sad'; A('dada', { expr: e, L: f < 814 ? 'hold' : f < 838 ? 'up' : 'hang', R: f < 814 ? 'hold' : f < 838 ? 'wave' : 'hang', headTilt: f < 838 ? tilt(f, 5, 0.4) : tilt(f, 9, 0.12) }, [0, f < 814 ? 0 : f < 838 ? 0.12 : 0.1, -0.35], f >= 840 ? { post: tears(f), pk: 't' + f } : {}); break; }
    case 'hero': A('ayol', { expr: f < 900 ? 'proud' : 'beam', L: { a: 'up', b: 'wave', t: osc(0.3) }, R: { a: 'point', b: 'holdUp', t: osc(0.18) }, look: 0.7, headTilt: tilt(f, 5, 0.25) }, [-0.82, 0.32 + (f > 928 ? 0.06 * bob(0, 0.35) : 0), -0.15], { g0: 0.32 }); break;
    case 'end': { const j = f > 1127; [['nabira', -0.62, -1.75], ['buvi', 0.62, -1.75]].forEach(([w, x, z], k) => A(w, { expr: j ? 'laugh' : 'hungry', ...(j ? flap(f, k) : { L: 'hold', R: 'hold' }), headTilt: tilt(f, 6, 0.4, k) }, [x, j ? 0.1 * bob(k, 0.42) : 0, z])); A('ayol', { expr: j ? 'wink' : 'smile', L: 'hip', R: j ? 'thumb' : 'chin', headTilt: tilt(f, 5, 0.25) }, [0, 0.16, -1.45]); break; }
  }
  return out; };
const q2 = (x) => Math.round(x * 100) / 100;
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
export const fxAt = (f, T) => { const S = shotAt(f), out = [], ox = OX[S.set];
  const puff = (a, x, z, s = 1, n = 16, y = 0) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('puff' + t, (p) => { p.g.translate(150, 560); p.g.scale(1.4, 1.4); T.fxPuff(p, t); }, [x + ox, y, z], s)); };
  const burst = (a, x, y, z, s, n = 10) => { if (f <= a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('b' + t, (p) => { p.g.translate(50, 450); T.fxBurst(p, t, '#ffe45c', 12, 60, 240); }, [x + ox, y, z], s)); };
  if (S.id === 'stick') burst(212, 0, 0.45, 1.25, 0.7, 9);
  if (S.id === 'each') for (let i = 0; i < 9; i++) burst(chefStep0 + i * 8, i, 0.6, 1.15, 0.45, 7);
  if (S.id === 'lab') burst(47, -0.3, 1.55, 0.1, 0.75, 9);
  if (S.id === 'cost') burst(426, 0.42, 0.72, 1.55, 0.8, 10);
  if (S.id === 'stack') for (let i = 0; i < 10; i++) if (i % 2 === 0) puff(533 + i * 5, 3.77, 0.95, 0.5, 9, 0.8 + i * 0.106);
  return out; };
const chefStep0 = 344;
