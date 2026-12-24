// "Banka gumbazi": why the bottom of a drinks can is domed inwards. 43.22 s voice, 1297 frames. Word starts (frames) are in ../words.json
export const FPS = 30, TOTAL = 1297;
export const SHOTS = [
  { id: 'hook', a: 0, b: 41, set: 'factory' }, { id: 'line', a: 42, b: 99, set: 'factory' }, { id: 'yank', a: 100, b: 133, set: 'factory' }, { id: 'press', a: 134, b: 208, set: 'factory' }, { id: 'demand', a: 209, b: 252, set: 'factory' },
  { id: 'stall', a: 253, b: 298, set: 'street' }, { id: 'laugh', a: 299, b: 345, set: 'street', flip: 1 }, { id: 'fill', a: 346, b: 418, set: 'factory' }, { id: 'cheat', a: 419, b: 456, set: 'street' }, { id: 'bend', a: 457, b: 526, set: 'street' },
  { id: 'no', a: 527, b: 583, set: 'lab' }, { id: 'phys', a: 584, b: 628, set: 'lab' }, { id: 'gas', a: 629, b: 666, set: 'inside' }, { id: 'pres', a: 667, b: 716, set: 'inside' }, { id: 'flat', a: 717, b: 786, set: 'lab' }, { id: 'swell', a: 787, b: 835, set: 'lab' }, { id: 'burst', a: 836, b: 906, set: 'lab' },
  { id: 'dome', a: 907, b: 970, set: 'cut' }, { id: 'bridge', a: 971, b: 1045, set: 'bridge' }, { id: 'spread', a: 1046, b: 1146, set: 'cut' }, { id: 'paper', a: 1147, b: 1215, set: 'lab' }, { id: 'eleph', a: 1216, b: 1296, set: 'street', flip: 1 } ];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const easeOut = (t) => 1 - Math.pow(1 - clamp(t), 3);
const back = (t, s = 1.7) => { t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1; };
const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
const ramp = (f, a, b) => clamp((f - a) / (b - a));
const rng = (s) => () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };


const BASE = { az: 112, el: 54, sky: '#e4e8ff', ground: '#a88a8a', hemi: 1.7, sun: '#fff0d2', sunI: 1.75, fog: '#ffe3c8', fogNear: 30, fogFar: 120, skyTop: '#2f86e8', skyHor: '#bfe6ff', sat: 1.2, vig: 0.4, shadowExt: 8, bloom: 0.45, ao: 0.5, rim: 0.12 };
export const lightFor = (S, f) => ({ ...BASE, ...(S.flip ? { az: -68 } : {}),
  ...(S.set === 'street' || S.set === 'bridge' ? { fogNear: 60, fogFar: 260, fog: '#cfe8ff', shadowExt: S.set === 'bridge' ? 14 : 10, sunI: 1.95 } : {}),
  ...(S.id === 'fill' ? { sky: '#a99af0', hemi: 1.15, sunI: 1.1, vig: 0.7, gain: '#eee4ff' } : {}), ...(S.id === 'swell' ? { gain: '#ffeee4', vig: 0.5 } : {}), ...(S.id === 'burst' ? { gain: f < 875 ? '#ffd9cc' : '#ffffff', vig: 0.55 } : {}),
  ...(S.set === 'inside' ? { fogNear: 200, fogFar: 400, vig: S.id === 'pres' ? 0.75 : 0.5, bloom: 0.2, gain: S.id === 'pres' ? '#ffd8c8' : '#ffffff' } : {}), ...(S.set === 'cut' ? { fogNear: 200, fogFar: 400, shadowExt: 6, vig: 0.5 } : {}) });
export const worldAt = () => ({});
const CAMS = {
  hook: [ { f: 0, pos: [-0.35, 1.0, 5.0], look: [-0.12, 1.32, 0], fov: 52, roll: -9 }, { f: 9, pos: [-0.2, 1.1, 4.7], look: [-0.06, 1.22, 0], fov: 52, roll: -4 }, { f: 41, pos: [0.25, 1.35, 4.0], look: [0.08, 1.16, 0], fov: 51, roll: 3 } ],
  line: [ { f: 42, pos: [0.9, 2.55, 5.0], look: [0, 1.6, 0.9], fov: 48, roll: 4 }, { f: 78, pos: [0.1, 2.9, 4.4], look: [0, 1.65, 1.0], fov: 47, roll: 0 }, { f: 99, pos: [-0.2, 3.1, 4.0], look: [0.05, 1.6, 1.05], fov: 47, roll: -3 } ],
  yank: [ { f: 100, pos: [-0.3, 1.9, 4.5], look: [-0.12, 1.45, 0.5], fov: 50, roll: -3 }, { f: 133, pos: [0.05, 2.15, 4.9], look: [-0.08, 1.65, 0.5], fov: 53, roll: 4 } ],
  press: [ { f: 134, pos: [0.7, 1.9, 5.8], look: [0.0, 1.75, 0.5], fov: 51, roll: 3 }, { f: 166, pos: [0.25, 2.3, 5.0], look: [0.03, 1.75, 0.5], fov: 51, roll: -1 }, { f: 208, pos: [0.1, 3.7, 3.5], look: [-0.06, 1.8, 0.6], fov: 50, roll: -3 } ],
  demand: [ { f: 209, pos: [0.6, 1.2, 4.9], look: [0, 1.6, 0], fov: 54, roll: 4 }, { f: 252, pos: [-0.2, 1.4, 4.4], look: [0, 1.6, 0], fov: 54, roll: -2 } ],
  stall: [ { f: 253, pos: [0.9, 1.35, 5.4], look: [0, 1.75, -0.6], fov: 54, roll: -3 }, { f: 298, pos: [-0.2, 1.45, 4.5], look: [0, 1.6, -0.6], fov: 53, roll: 2 } ],
  laugh: [ { f: 299, pos: [-1.0, 1.1, 0.7], look: [0, 1.35, 6], fov: 52, roll: 6 }, { f: 345, pos: [0.7, 1.4, 1.0], look: [0, 1.3, 6], fov: 52, roll: -5 } ],
  fill: [ { f: 346, pos: [-0.8, 1.4, 5.5], look: [-0.16, 1.7, 0.5], fov: 53, roll: -4 }, { f: 392, pos: [0.2, 1.5, 4.8], look: [-0.1, 1.65, 0.5], fov: 53, roll: 1 }, { f: 418, pos: [0.3, 1.45, 4.3], look: [-0.06, 1.6, 0.5], fov: 53, roll: 3 } ],
  cheat: [ { f: 419, pos: [-0.5, 1.2, 4.9], look: [0.05, 1.45, 0], fov: 50, roll: 4 }, { f: 456, pos: [0.3, 1.35, 4.4], look: [0.02, 1.45, 0], fov: 50, roll: -2 } ],
  bend: [ { f: 457, pos: [0.5, 1.25, 5.6], look: [0.05, 1.32, 1.4], fov: 50, roll: -3 }, { f: 496, pos: [-0.3, 1.45, 5.3], look: [0.05, 1.42, 1.4], fov: 50, roll: 2 }, { f: 526, pos: [-0.15, 1.6, 5.6], look: [0.0, 1.62, 1.2], fov: 52, roll: 0 } ],
  no: [ { f: 527, pos: [0.6, 1.4, 5.4], look: [0, 1.7, 0], fov: 53, roll: -4 }, { f: 553, pos: [0.1, 1.45, 5.1], look: [0, 1.8, 0], fov: 53, roll: 0 }, { f: 583, pos: [-0.2, 1.5, 4.7], look: [0, 1.75, 0], fov: 53, roll: 3 } ],
  phys: [ { f: 584, pos: [-0.9, 1.35, 4.8], look: [-0.1, 1.65, 0], fov: 52, roll: 3 }, { f: 628, pos: [0.4, 1.5, 4.5], look: [0, 1.7, 0], fov: 53, roll: -2 } ],
  gas: [ { f: 629, pos: [0.4, 4.2, 2.6], look: [0, 2.3, -0.5], fov: 60, roll: -9 }, { f: 666, pos: [-0.2, 1.7, 2.85], look: [0, 1.6, -0.6], fov: 55, roll: 3 } ],
  pres: [ { f: 667, pos: [0.3, 1.55, 3.3], look: [0, 1.85, -1], fov: 61, roll: 4 }, { f: 716, pos: [-0.1, 1.7, 2.85], look: [0, 1.9, -1], fov: 62, roll: -4 } ],
  flat: [ { f: 717, pos: [-0.5, 1.45, 4.6], look: [0, 1.5, 0.5], fov: 52, roll: 4 }, { f: 760, pos: [0.15, 1.5, 4.2], look: [0.02, 1.5, 0.6], fov: 51, roll: -1 }, { f: 786, pos: [0.3, 1.65, 4.4], look: [0, 1.42, 0.5], fov: 51, roll: -2 } ],
  swell: [ { f: 787, pos: [0.4, 1.65, 4.9], look: [0.05, 1.45, 0.5], fov: 51, roll: -2 }, { f: 835, pos: [-0.2, 1.6, 4.5], look: [0.08, 1.5, 0.5], fov: 51, roll: 4 } ],
  burst: [ { f: 836, pos: [-0.3, 1.6, 4.7], look: [0.07, 1.5, 0.5], fov: 51, roll: -4 }, { f: 873, pos: [0.2, 1.65, 4.4], look: [0.07, 1.52, 0.5], fov: 51, roll: 5 }, { f: 906, pos: [0.0, 1.65, 5.0], look: [0, 1.5, 0.5], fov: 53, roll: -1 } ],
  dome: [ { f: 907, pos: [0.4, 1.5, 6.2], look: [0, 1.85, 0], fov: 50, roll: -4 }, { f: 936, pos: [0.1, 1.55, 6.3], look: [0, 1.8, 0], fov: 50, roll: 0 }, { f: 970, pos: [-0.15, 1.15, 5.9], look: [0, 1.4, 0], fov: 48, roll: 2 } ],
  bridge: [ { f: 971, pos: [2.0, 0.9, 9.0], look: [0, 2.6, 0], fov: 50, roll: -4 }, { f: 1045, pos: [-0.6, 1.5, 7.9], look: [0, 2.4, 0], fov: 50, roll: 1 } ],
  spread: [ { f: 1046, pos: [0.3, 1.5, 5.8], look: [0, 1.6, 0], fov: 50, roll: 3 }, { f: 1086, pos: [0.05, 1.25, 5.7], look: [0, 1.3, 0], fov: 48, roll: 0 }, { f: 1146, pos: [-0.2, 1.4, 6.1], look: [0, 1.45, 0], fov: 50, roll: -2 } ],
  paper: [ { f: 1147, pos: [-0.5, 1.35, 4.5], look: [-0.05, 1.55, 0.5], fov: 50, roll: -3 }, { f: 1186, pos: [0.1, 1.4, 4.0], look: [-0.05, 1.5, 0.5], fov: 50, roll: 1 }, { f: 1215, pos: [0.25, 1.4, 3.9], look: [-0.05, 1.45, 0.5], fov: 50, roll: 2 } ],
  eleph: [ { f: 1216, pos: [0.5, 1.2, 0.2], look: [0, 1.4, 6], fov: 52, roll: 4 }, { f: 1238, pos: [0.2, 1.1, -0.4], look: [0, 2.2, 6], fov: 52, roll: 0 }, { f: 1296, pos: [-0.35, 1.35, -0.8], look: [0, 2.05, 6], fov: 51, roll: -2 } ] };
const FOCUS = { hook: [0.2, 1, 0.4], line: [0, 1.4, 1.2], yank: [0.2, 1.5, 0.8], press: [0.3, 1.8, 0.8], demand: [0, 1.4, 0.5], stall: [0, 1.4, 0], laugh: [0, 1.3, 5.6], fill: [0.1, 1.4, 0.8], cheat: [0, 1.4, 0.6], bend: [0, 1.4, 1.9], no: [0, 1.4, 0.6], phys: [0, 1.4, 0.6], gas: [0, 1.4, 0], pres: [0, 1.4, -0.4], flat: [0.1, 1.4, 0.9], swell: [0.1, 1.4, 0.8], burst: [0.1, 1.4, 0.8], dome: [0, 1.6, 0.5], bridge: [0, 2, 0.8], spread: [0, 1, 0.2], paper: [0.1, 1.4, 0.8], eleph: [0, 1.8, 6] };
const XO = { factory: 0, street: 100, lab: 200, inside: 300, bridge: 400, cut: 500 };
const KICKS = [{ f: 9, a: 0.07 }, { f: 109, a: 0.03 }, { f: 157, a: 0.05 }, { f: 218, a: 0.02 }, { f: 235, a: 0.03 }, { f: 397, a: 0.02 }, { f: 491, a: 0.03 }, { f: 553, a: 0.05 }, { f: 700, a: 0.025 }, { f: 708, a: 0.025 }, { f: 777, a: 0.015 }, { f: 875, a: 0.08 }, { f: 938, a: 0.02 }, { f: 1062, a: 0.03 }, { f: 1187, a: 0.02 }, { f: 1238, a: 0.08 }];
const keyed = (K, f) => {
  if (f <= K[0].f) return { ...K[0] };
  if (f >= K[K.length - 1].f) return { ...K[K.length - 1] };
  for (let i = 0; i < K.length - 1; i++) if (f >= K[i].f && f <= K[i + 1].f) {
    const t = smooth((f - K[i].f) / (K[i + 1].f - K[i].f)), a = K[i], b = K[i + 1];
    return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll || 0, b.roll || 0, t) };
  }
};


export const camAt = (f) => { const S = shotAt(f), c = keyed(CAMS[S.id], f), xo = XO[S.set]; c.pos = [c.pos[0] + xo + 0.012 * Math.sin(f * 0.13), c.pos[1] + 0.010 * Math.sin(f * 0.17 + 1), c.pos[2]]; c.look = [c.look[0] + xo, c.look[1], c.look[2]]; c.roll = c.roll || 0;
  if (S.id === 'pres') { const u = ramp(f, 680, 712); c.look[1] += 0.012 * u * Math.sin(f * 2.1); c.roll += 0.5 * u * Math.sin(f * 1.7); } if (S.id === 'burst' && f < 875) { const u = ramp(f, 836, 874); c.look[0] += 0.016 * u * Math.sin(f * 2.3); }
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 9) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 9); c.look = [c.look[0], c.look[1] + s * 1.6, c.look[2]]; c.roll += s * 20; } }
  c.flash = Math.max(f >= 875 && f < 880 ? 0.75 * (1 - (f - 875) / 5) : 0, f >= 9 && f < 12 ? 0.3 * (1 - (f - 9) / 3) : 0, ...SHOTS.slice(1).map((s) => (f >= s.a && f < s.a + 2 ? 0.07 * (1 - (f - s.a) / 2) : 0)));
  const F = FOCUS[S.id]; c.F = [F[0] + xo, F[1], F[2]]; c.shadowAt = [c.F[0], 0, F[2]]; return c; };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f); return { focus: dist(C.pos, C.F), cinf: ['bridge', 'inside', 'cut'].includes(S.set) ? 0 : 10, near: 0.1 }; };
const ENG = { outfit: 'jumpsuit', top: '#13a89e', hat: 'hardhat', hatCol: '#ffc21e', moustache: '#c4501e', glasses: 'round' };
const CAST = { eng: ENG, diver: { ...ENG }, boss: { outfit: 'suit', top: '#6a2fb0', shirt: '#ffeaa8', tie: '#4fd07a', hat: 'tophat', goatee: '#2a1d2a' },
  vendor: { outfit: 'vendor', hat: 'straw', moustache: '#4a2a1a' }, rain: { outfit: 'raincoat', top: '#ffcf1f', hat: 'beanie', hatCol: '#2f7ff0' }, gul: { outfit: 'dress', top: '#8a4fe0', hairStyle: 'long', hair: '#f0a030' },
  tim: { outfit: 'striped', top: '#2456c8', hairStyle: 'curly', hair: '#c4401e' }, zoya: { outfit: 'dress', top: '#ff7a1f', hairStyle: 'bun', hair: '#3a2250' }, oqsoqol: { outfit: 'trench', top: '#4f9a5a', hat: 'bowler', hatCol: '#5a3a2a', beard: '#f4f1ea' }, kid: { outfit: 'striped', top: '#1fae5f', pants: '#3a4ab0', hairStyle: 'spiky', hair: '#2a1d1a', kid: true },
  lab: { outfit: 'lab', shirt: '#ffb0d0', hairStyle: 'pigtails', hair: '#b0305a', glasses: 'goggles' }, w1: { outfit: 'jumpsuit', top: '#f07a2a', hat: 'cap', hatCol: '#2f7ff0' }, w2: { outfit: 'jumpsuit', top: '#f07a2a', hat: 'hardhat', hatCol: '#e8efff' },
  rA: { outfit: 'toga', sash: '#c4282e', hairStyle: 'hair', hair: '#5a3420', laurel: true }, rB: { outfit: 'toga', sash: '#2456c8', hairStyle: 'curly', hair: '#2a1d1a' }, rC: { outfit: 'toga', sash: '#e0a020', hairStyle: 'bald', hair: '#c8c0b8', beard: '#f4f1ea' } };
const blinkAt = (f, seed) => ((f + seed * 13) % (38 + (seed * 17) % 31) < 4 ? 1 : 0), CS = 1.25, talk = (f, a, b) => (f >= a && f <= b && Math.floor(f / 3) % 2 ? 1 : 0);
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


const run = (f, dir, k = 0) => { const w = mo('Walking', f * 2.0 + k * 9, { amp: 1.6 }); w.mo.lean = 9 * dir; return w; };
const tilt = (f, a, w, k = 0) => r1(a * Math.sin(f * w + k)), flap = (f, k = 0) => ((Math.floor(f / 3) + k) % 2 ? { L: 'up', R: 'wave' } : { L: 'wave', R: 'up' });
export const actorsAt = (f, T) => {
  const S = shotAt(f), out = [], xo = XO[S.set];
  const A = (who, opts, pos, extra = {}) => { const o = { blink: blinkAt(f, who.length * 7 + who.charCodeAt(0)), ...opts }, cy = extra.cy ?? 975;
    out.push({ key: who + JSON.stringify(o) + cy + (extra.pk || ''), draw: (p) => { const g = p.g; g.save(); g.translate(300, cy); g.scale(extra.cs || CS, extra.cs || CS); T.rick(g, CAST[who], o); if (extra.post) extra.post(g); g.restore(); }, x: pos[0] + xo, y: pos[1], z: pos[2], ground: extra.g0 ?? 0, ...extra }); };
  const bob = (k = 0) => Math.abs(Math.sin(f * 0.4 + k)), osc = (w, k = 0) => r1(0.5 + 0.5 * Math.sin(f * w + k));
  switch (S.id) {
    case 'hook': { const t = ramp(f, 1, 9); A('eng', { expr: f < 9 ? 'chomp' : f < 16 ? 'pain' : 'proud', L: f < 16 ? 'hang' : 'hip', R: f < 16 ? { a: 'up', b: 'point', t: r1(t) } : { a: 'point', b: 'hold', t: 0.3 }, headTilt: f < 9 ? r1(lerp(-12, 9, t)) : tilt(f, 5, 0.5), look: 0.9 }, [-0.72, 0, 0.35], { roll: f < 9 ? lerp(0.14, -0.12, t) : -0.03 });
      A('w1', { expr: f < 10 ? 'nervous' : 'shock', ...(f < 10 ? { L: 'hang', R: 'mouth' } : { L: 'up', R: 'up' }), look: -0.8 }, [-0.05, 0.12 * (f > 9 ? bob() : 0), -1.3]); break; }
    case 'line': A('eng', { expr: f < 70 ? 'think' : f < 86 ? 'shock' : 'stern', L: f < 86 ? 'hip' : { a: 'point', b: 'wave', t: osc(0.5) }, R: 'holdUp', propR: 'lens', look: tilt(f, 1, 0.18), headTilt: tilt(f, 6, 0.2) }, [0.02, 0.72, 0.25]); break;
    case 'yank': { const p = f < 109; A('eng', { expr: p ? 'pain' : 'laugh', L: p ? 'hold' : 'up', R: p ? { a: 'point', b: 'thumb', t: osc(1.3) } : 'up', look: 0.8, headTilt: p ? tilt(f, 9, 1.1) : -8 }, [-0.78, p ? 0 : 0.1 * bob(), 0.75], { roll: p ? 0.1 + 0.03 * Math.sin(f * 1.6) : 0.14 }); break; }
    case 'press': { const s = f < 156; A('eng', { expr: s ? 'think' : f < 172 ? 'shock' : 'bliss', L: 'hip', R: s ? 'point' : f < 172 ? 'wave' : { a: 'thumb', b: 'point', t: osc(0.3) }, look: 0.9, headTilt: tilt(f, 6, 0.24) }, [-0.7, 0, 1.25]); break; }
    case 'demand': { const st = [218, 235].some((k) => f >= k && f < k + 5); A('eng', { expr: 'angry', L: { a: 'hip', b: 'up', t: st ? 1 : 0.2 }, R: { a: 'point', b: 'up', t: st ? 0.6 : 0 }, talk: talk(f, 210, 246), look: 0.8, headTilt: r1(8 * Math.sin(f * 0.55)) }, [-0.72, st ? 0.07 : 0, 0.95]); A('boss', { expr: f < 232 ? 'shock' : 'nervous', ...(f < 232 ? { L: 'wave', R: 'mouth' } : mo('Shrugging', (f - 232) * 1.3)), look: -0.9, headTilt: tilt(f, 6, 0.3, 1) }, [0.74, 0, 0.7]); A('w1', { expr: 'shock', L: 'chin', R: 'hang', look: -0.7 }, [1.75, 0, -0.6]); break; }
    case 'stall': A('vendor', { expr: f < 276 ? 'smile' : 'think', L: 'hip', R: 'holdUp', propR: f < 276 ? 'soda' : 'bottom', talk: talk(f, 276, 296), headTilt: tilt(f, 6, 0.25) }, [0.02, 0.12, -1.45]); A('rain', { expr: f < 274 ? 'hungry' : 'think', L: f < 274 ? 'wave' : 'chin', R: 'point', look: 0.8, headTilt: tilt(f, 6, 0.3) }, [lerp(-1.5, -0.98, smooth(ramp(f, 250, 268))), 0.03 * bob(), 0.25]); A('gul', { expr: f < 280 ? 'smile' : 'shock', L: 'holdUp', R: 'hip', propL: 'soda', look: -0.8, headTilt: tilt(f, 6, 0.28, 2) }, [lerp(1.5, 0.98, smooth(ramp(f, 254, 272))), 0.03 * bob(1), 0.3]); break;
    case 'laugh': A('eng', { expr: f < 322 ? 'nervous' : 'sad', L: 'hang', R: f < 322 ? 'holdUp' : 'hold', propR: 'bottom', look: tilt(f, 1, 0.3), headTilt: tilt(f, 6, 0.2) }, [0, 0, 5.4], { s: 0.96 }); [['vendor', 1.0, 6.2, 'L'], ['rain', -1.02, 6.0, 'R'], ['gul', 0.62, 7.2, 'L'], ['tim', -0.55, 7.3, 'R'], ['zoya', 1.75, 7.0, 'L'], ['oqsoqol', -1.75, 7.0, 'R']].forEach(([w, x, z], k) => A(w, { expr: 'laugh', ...mo('Laughing', f * 1.3 + k * 23, { arms: false }), L: x < 0 ? 'point' : { a: 'hip', b: 'mouth', t: osc(0.3, k) }, R: x < 0 ? { a: 'hip', b: 'mouth', t: osc(0.3, k) } : 'point', headTilt: r1(9 * Math.sin(f * 0.55 + k)) }, [x, 0.07 * bob(k), z])); break;
    case 'fill': A('boss', { expr: f < 398 ? 'sly' : 'laugh', L: f < 398 ? { a: 'hip', b: 'chin', t: osc(0.15) } : 'mouth', R: f < 386 ? 'thumb' : f < 400 ? { a: 'point', b: 'up', t: osc(0.8) } : 'point', look: 0.8, headTilt: tilt(f, 7, 0.25) }, [-0.72, 0, 0.95]); break;
    case 'cheat': A('rain', { expr: f < 436 ? 'think' : 'shock', L: 'hip', R: f < 436 ? { a: 'up', b: 'mouth', t: 0.4 } : 'holdUp', propR: f < 436 ? 'sodaTip' : 'soda', headTilt: f < 436 ? -12 : tilt(f, 8, 0.4), look: 0.8 }, [-0.66, 0, 0.75]); A('boss', { expr: 'laugh', L: 'holdUp', R: { a: 'up', b: 'wave', t: osc(0.5) }, propL: 'bag', headTilt: tilt(f, 8, 0.45), ...{} }, [0.72, 0.06 * bob(), 0.05]); break;
    case 'bend': A('zoya', { expr: f < 492 ? 'think' : 'shock', L: 'chin', R: 'point', look: 0.9, headTilt: tilt(f, 5, 0.22) }, [-1.12, 0, 0.75]); A('oqsoqol', { expr: f < 492 ? 'stern' : 'angry', R: f < 505 ? 'chin' : { a: 'wave', b: 'up', t: osc(0.5) }, L: 'point', look: -0.9, headTilt: tilt(f, 5, 0.24, 1) }, [1.16, 0, 0.75]); break;
    case 'no': A('eng', { expr: f < 550 ? 'stern' : f < 566 ? 'angry' : 'proud', L: f < 566 ? { a: 'wave', b: 'holdUp', t: osc(0.75) } : 'hip', R: f < 566 ? { a: 'wave', b: 'holdUp', t: osc(0.75, 3.1) } : 'point', headTilt: r1(9 * Math.sin(f * 0.42)), talk: talk(f, 528, 576) }, [f < 566 ? 0.0 : lerp(0, -0.35, smooth(ramp(f, 566, 574))), 0, 1.0]); break;
    case 'phys': A('eng', { expr: f < 600 ? 'smile' : 'laugh', L: 'hip', R: f < 600 ? 'chin' : 'up', headTilt: tilt(f, 6, 0.28), talk: talk(f, 586, 598) }, [-0.74, 0, -0.2]); A('lab', { expr: f < 602 ? 'think' : 'beam', L: 'point', R: f < 602 ? 'chin' : 'up', headTilt: tilt(f, 6, 0.3, 2), look: -0.6 }, [0.72, 0, -0.4]); break;
    case 'gas': case 'pres': { const pz = S.id === 'pres', u = pz ? ramp(f, 667, 712) : 0; A('diver', { expr: pz ? (f < 690 ? 'nervous' : 'pain') : 'shock', ...(pz ? { L: { a: 'point', b: 'up', t: osc(0.9) }, R: { a: 'point', b: 'up', t: osc(0.9, 1) } } : flap(Math.floor(f / 2))), ...(pz ? {} : mo('Walking', f * 1.4, { arms: false })), look: tilt(f, 1, 0.3), headTilt: tilt(f, 9, 0.22), squash: r1(10 * u * (0.9 + 0.35 * Math.sin(f * 0.7))) / -90 }, [0.05 + 0.1 * Math.sin(f * 0.12), (pz ? 0.02 : lerp(1.2, 0.25, smooth(ramp(f, 629, 662)))) + 0.06 * Math.sin(f * 0.2), -0.35], { roll: 0.14 * Math.sin(f * 0.15), s: pz ? 0.82 : 0.92, blob: pz, cs: 1.12, pk: 'dv', post: (g) => { g.lineWidth = 9; g.strokeStyle = '#2b1f1c'; g.fillStyle = 'rgba(210,245,255,.22)'; g.beginPath(); g.arc(0, -560, 158, 0, 7); g.fill(); g.stroke(); g.lineWidth = 9; g.strokeStyle = 'rgba(255,255,255,.9)'; g.beginPath(); g.arc(0, -560, 138, 3.5, 4.4); g.stroke(); } }); break; }
    case 'flat': A('eng', { expr: f < 752 ? 'think' : f < 776 ? 'stern' : 'nervous', L: 'hip', R: f < 746 ? 'chin' : f < 756 ? 'point' : f < 776 ? 'thumb' : 'wave', look: 0.9, headTilt: tilt(f, 6, 0.22) }, [-0.76, 0, 0.0]); A('lab', { expr: f < 756 ? 'smile' : 'think', L: 'point', R: 'hip', look: -0.9, headTilt: tilt(f, 6, 0.25, 2) }, [1.06, 0, -0.7]); break;
    case 'swell': A('eng', { expr: f < 806 ? 'shock' : 'panic', L: f < 806 ? 'mouth' : 'up', R: f < 806 ? 'wave' : 'up', look: 0.9, headTilt: tilt(f, 8, 0.45) }, [-0.82 - 0.1 * ramp(f, 800, 830), 0, -0.1]); A('lab', { expr: f < 812 ? 'shock' : 'panic', L: 'wave', R: f < 812 ? 'mouth' : 'up', look: -0.9, headTilt: tilt(f, 8, 0.42, 2) }, [1.1, 0, -0.4]); break;
    case 'burst': if (f < 875) { A('eng', { expr: 'panic', ...flap(f), look: 0.8, headTilt: tilt(f, 9, 0.6) }, [-0.95, 0.05 * bob(), -0.2]); A('lab', { expr: 'panic', ...flap(f, 1), look: -0.8, headTilt: tilt(f, 9, 0.6, 2) }, [1.12, 0.05 * bob(1), -0.4]); }
      else { const t = ramp(f, 875, 893), j = 1.1 * Math.sin(Math.PI * t), fm = f >= 893, foam = (sd) => (g) => { const n = sd ? 5 : 7; g.lineWidth = 7; g.strokeStyle = '#2b1f1c'; g.fillStyle = '#fffaf0'; for (const ps of [0, 1]) for (let i = 0; i < n; i++) { const x = -84 + i * 168 / (n - 1), y = -668 - 34 * Math.sin(i / (n - 1) * Math.PI) + (i % 2) * 9; g.beginPath(); g.arc(x, y, (ps ? 27 : 33) + (i % 3) * 5, 0, 7); g.fill(); if (!ps) g.stroke(); } };
        A('eng', { expr: fm ? 'dizzy' : 'shock', L: fm ? 'hang' : 'up', R: fm ? 'hang' : 'up', headTilt: tilt(f, 8, 0.3) }, [lerp(-0.7, -0.72, t), j, lerp(0.3, 1.3, t)], { roll: 0.75 * Math.sin(Math.PI * t) * (1 - t * 0.4), pk: 'fm', post: foam(0) }); A('lab', { expr: fm ? 'dizzy' : 'shock', L: fm ? 'hang' : 'up', R: fm ? 'hang' : 'up', headTilt: tilt(f, 8, 0.3, 2) }, [lerp(0.8, 0.76, t), j * 0.85, lerp(0, 1.2, t)], { roll: -0.75 * Math.sin(Math.PI * t) * (1 - t * 0.4), pk: 'fm', post: foam(1) }); globalThis.SPIN = -f * 0.35; if (fm) out.forEach((o) => { o.key += f; }); } break;
    case 'dome': A('eng', { expr: f < 938 ? 'smile' : 'laugh', L: 'hip', R: f < 938 ? 'point' : { a: 'point', b: 'up', t: osc(0.35) }, talk: talk(f, 908, 936), look: 0.9, headTilt: tilt(f, 6, 0.25) }, [-1.0, 0, 1.3], { s: 0.86 }); break;
    case 'bridge': { const ty = (x) => Math.abs(x) > 3.4 ? 2.7 : 2.75 + 0.25 * (1 - (x / 3.4) ** 2), cx = lerp(-1.3, 1.2, ramp(f, 965, 1050)); [['rA', cx + 1.35, 'pull'], ['rB', cx - 1.3, 'push'], ['rC', cx - 2.1, 'walk']].forEach(([w, x, m], k) => { const mv = mo('Walking', f * 1.1 + k * 13, { arms: false }); A(w, { expr: m === 'pull' ? 'pain' : m === 'push' ? 'chomp' : 'proud', ...mv, L: m === 'pull' ? 'hold' : m === 'walk' ? { a: 'wave', b: 'up', t: osc(0.3) } : 'hang', R: m === 'push' ? 'point' : m === 'pull' ? 'hang' : 'hip', look: 0.6, headTilt: tilt(f, 5, 0.35, k) }, [x, ty(x) + 0.02, 0.15], { s: 0.9, g0: ty(x) + 0.02, roll: m === 'walk' ? 0 : -0.1 }); }); break; }
    case 'spread': { const p = ramp(f, 1096, 1104); A('eng', { expr: f < 1072 ? 'shock' : f < 1096 ? 'think' : 'proud', L: p < 1 ? 'up' : 'point', R: p < 1 ? (f < 1072 ? 'up' : 'chin') : 'point', headTilt: tilt(f, 6, 0.25), look: f < 1096 ? 0.7 : 0 }, [-1.0, 0, 1.0], { s: 0.76 }); break; }
    case 'paper': { const h = f < 1184; A('eng', { expr: f < 1168 ? 'smile' : h ? 'shock' : 'laugh', L: 'hip', R: f < 1168 ? { a: 'holdUp', b: 'point', t: 0.6 } : h ? 'wave' : 'point', look: 0.9, headTilt: tilt(f, 6, 0.26), talk: talk(f, 1148, 1166) }, [-0.8, 0, 0.0]); break; }
    case 'eleph': { const d = f >= 1238, hp = f >= 1273; A('eng', { expr: f < 1238 ? 'sly' : hp ? 'wink' : 'proud', L: 'hip', R: f < 1238 ? 'point' : 'thumb', headTilt: tilt(f, 5, 0.25), look: hp ? 0 : 0.6 }, [1.02, 0, 4.75], { roll: 0.02 }); [['vendor', -1.7, 5.6], ['rain', -1.7, 6.5], ['gul', 1.75, 6.4], ['tim', -0.95, 7.6], ['kid', -0.55, 4.6], ['oqsoqol', 1.6, 7.7]].forEach(([w, x, z], k) => { if (w === 'kid') x = -0.98; A(w, { expr: !d ? 'think' : hp ? 'laugh' : 'shock', ...(hp ? flap(f, k) : d ? { L: 'up', R: 'mouth' } : { L: 'chin', R: 'hang' }), headTilt: tilt(f, 6, 0.35, k) }, [x, d && f < 1246 ? 0.35 * Math.sin((f - 1238) / 8 * Math.PI) : hp ? 0.1 * bob(k) : 0, z]); }); break; }
  }
  return out; };
const q2 = (x) => Math.round(x * 100) / 100;
export const fxAt = (f, T) => { const S = shotAt(f), out = [], xo = XO[S.set];
  const FX = (key, draw, pos, s, extra = {}) => out.push({ key, draw, x: pos[0] + xo, y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
  const puff = (a, x, y, z, s = 1, n = 16) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); FX('puff' + t, (p) => { p.g.translate(90, 600); p.g.scale(1.4, 1.4); T.fxPuff(p, t); }, [x, y - 0.2 * s, z], s); };
  const burst = (a, x, y, z, s, n = 10, c = '#ffe45c') => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); FX('b' + t + c, (p) => { p.g.translate(50, 250); T.fxBurst(p, t, c, 12, 120, 245); }, [x, y - 1.13 * s, z], s); };
  const bubble = (a, b, x, y, z, s, key, fn) => { if (f < a || f > b) return; const t = q2(back(ramp(f, a, a + 9))), w = q2(0.05 * Math.sin(f * 0.2)); FX('bub' + key + t + w, (p) => { const g = p.g; g.translate(300, 500); g.scale(t, t); g.lineWidth = 9; g.strokeStyle = '#2b1f1c'; g.fillStyle = '#ffffff'; const c = [[-130, 10, 95], [-60, -90, 105], [70, -95, 110], [140, 0, 95], [60, 85, 105], [-60, 90, 100]]; for (const ps of [0, 1]) for (const [cx, cy, r] of c) { g.beginPath(); g.arc(cx, cy, ps ? r - 5 : r, 0, 7); g.fill(); if (!ps) g.stroke(); } g.beginPath(); g.ellipse(0, 0, 150, 110, 0, 0, 7); g.fill(); for (const [cx, cy, r] of [[-40, 235, 27], [-75, 295, 17]]) { g.beginPath(); g.arc(cx, cy, r, 0, 7); g.fill(); g.stroke(); } g.rotate(w); fn(g); }, [x, y, z], s); };
  if (S.id === 'hook') { burst(9, 0.42, 1.0, 0.75, 1.5, 12); burst(11, 0.42, 1.0, 0.7, 1.05, 12, '#ffffff'); puff(10, -0.35, 0.1, 0.6, 1.1); puff(11, 0.95, 0.1, 0.6, 1.1); }
  if (S.id === 'line') burst(88, 0.0, 1.9, 1.4, 0.5, 11, '#ffffff');
  if (S.id === 'yank') burst(109, 0.32, 2.2, 0.7, 1.0, 11);
  if (S.id === 'press') { burst(157, 0.32, 2.2, 1.0, 0.9, 11); puff(157, -0.1, 1.9, 1.0, 0.8); puff(158, 0.75, 1.9, 1.0, 0.8); burst(192, 0.5, 2.5, 0.8, 0.45, 12, '#ffffff'); }
  if (S.id === 'demand') for (const k of [222, 239]) { puff(k, -0.9, 0, 1.05, 0.7); puff(k, -0.5, 0, 1.05, 0.7); }
  if (S.id === 'bend') { burst(490, 0.05, 1.36, 2.05, 0.8, 11); bubble(505, 526, -0.12, 1.72, 1.3, 0.85, 'boss', (g) => { g.translate(-40, 330); g.scale(0.62, 0.62); T.rick(g, CAST.boss, { expr: 'sly', L: 'hang', R: 'hang' }); }); }
  if (S.id === 'no') burst(553, 0.1, 2.05, 0.0, 1.3, 11, '#ffffff');
  if (S.id === 'flat') { burst(750, 0.0, 1.5, 1.6, 0.4, 9, '#ffffff'); puff(778, 0.0, 0.9, 1.1, 0.5); puff(778, 0.4, 0.9, 1.1, 0.5); }
  if (S.id === 'burst') { burst(875, 0.2, 1.5, 0.9, 2.2, 12, '#ff9d1f'); burst(876, 0.2, 1.5, 1.0, 1.4, 12); }
  if (S.id === 'dome') burst(938, 0, 0.75, 0.9, 0.9, 12, '#ffffff');
  if (S.id === 'paper') { burst(1186, 0.4, 1.5, 1.1, 0.95, 11); }
  if (S.id === 'eleph') { burst(1238, 0, 1.9, 4.9, 1.8, 12); puff(1238, -0.8, 0.3, 4.9, 1.2, 20); puff(1238, 0.8, 0.3, 4.9, 1.2, 20); puff(1240, 0, 0.3, 4.7, 1.0, 20); }
  return out; };
