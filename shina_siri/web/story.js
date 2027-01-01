// "Shina siri": the hidden wear bars in tyre grooves. 31.22 s, 937 frames. Word starts (frames) come from transcribe.py
import { hookZ, carAt, groundY, BZ, BUMP, wearD, pressOpen } from './shina.js';
export const FPS = 30, TOTAL = 937;
export const SHOTS = [
  { id: 'hook', a: 0, b: 43, set: 'fac' }, { id: 'dive', a: 44, b: 129, set: 'groove' }, { id: 'bumps', a: 130, b: 160, set: 'groove' }, { id: 'order', a: 161, b: 203, set: 'fac' },
  { id: 'ignore', a: 204, b: 264, set: 'gas' }, { id: 'mold', a: 265, b: 329, set: 'fac' }, { id: 'laugh', a: 330, b: 397, set: 'gas' }, { id: 'macro', a: 398, b: 449, set: 'stage' }, { id: 'gauge', a: 450, b: 514, set: 'groove' },
  { id: 'wear', a: 515, b: 585, set: 'road' }, { id: 'flush', a: 586, b: 636, set: 'groove' }, { id: 'rain', a: 637, b: 681, set: 'road' }, { id: 'snow', a: 682, b: 752, set: 'road' },
  { id: 'notool', a: 753, b: 811, set: 'home' }, { id: 'look', a: 812, b: 847, set: 'home' }, { id: 'swap', a: 848, b: 881, set: 'home' }, { id: 'end', a: 882, b: 936, set: 'home' } ];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const easeOut = (t) => 1 - Math.pow(1 - clamp(t), 3);
const back = (t, s = 1.7) => { t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1; };
const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
const ramp = (f, a, b) => clamp((f - a) / (b - a));
const rng = (s) => () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };



const BASE = { az: 62, el: 52, sky: '#e6ecff', ground: '#9a8ab0', hemi: 1.7, sun: '#fff0d2', sunI: 1.9, fog: '#cfe8ff', fogNear: 60, fogFar: 260,
  skyTop: '#2f86e8', skyHor: '#c8ecff', sat: 1.24, vig: 0.36, shadowExt: 9, bloom: 0.4, ao: 0.5, rim: 0.14 };
const ANG = (f) => 0.9 + (f - 515) / 70 * Math.PI * 4;
const dayAt = (f) => smooth(0.5 + Math.sin(ANG(f)) * 1.1);
const hexMix = (a, b, t) => { const A = parseInt(a.slice(1), 16), B = parseInt(b.slice(1), 16), c = (s) => Math.round(lerp(A >> s & 255, B >> s & 255, t)).toString(16).padStart(2, '0'); return '#' + c(16) + c(8) + c(0); };
export const lightFor = (S, f) => { const L = { ...BASE };
  if (S.set === 'fac') Object.assign(L, { fogNear: 24, fogFar: 90, fog: '#ffe2d0', sky: '#fff0f4' });
  if (S.set === 'groove') Object.assign(L, { shadowExt: 11, hemi: 1.95, sunI: 2.1, az: 74, el: 62, fogNear: 30, fogFar: 120, skyTop: '#1f8fe8', skyHor: '#a8ecff', ao: 0.62 });
  if (S.id === 'gauge') Object.assign(L, { vig: 0.5 });
  if (S.set === 'stage') Object.assign(L, { sky: '#c4b8ff', ground: '#5a3aa0', hemi: 1.5, sun: '#ffe0a8', sunI: 2.3, vig: 0.55, bloom: 0.7, rim: 0.3, el: 46, az: 70 });
  if (S.id === 'wear') { const d = dayAt(f); Object.assign(L, { skyTop: hexMix('#1b1f6a', '#2f86e8', d), skyHor: hexMix('#5a4bb8', '#c8ecff', d), sky: hexMix('#8f9aff', '#e6ecff', d), hemi: lerp(1.3, 1.75, d), sunI: lerp(0.9, 1.9, d), sun: hexMix('#b8c4ff', '#fff0d2', d), fog: hexMix('#4a46a0', '#cfe8ff', d) }); }
  if (S.id === 'rain') { const z = [[668, 1], [672, 0.7]].some(([k]) => f >= k && f < k + 2); Object.assign(L, { skyTop: '#3a4480', skyHor: '#7f93c4', sky: z ? '#ffffff' : '#b8c6ff', hemi: z ? 2.6 : 1.5, sunI: 1.1, sun: '#d8e6ff', fog: '#7888b8', fogNear: 20, fogFar: 130, vig: 0.5 }); }
  if (S.id === 'snow') Object.assign(L, { skyTop: '#6fb0e8', skyHor: '#e4f3ff', fog: '#e4f3ff', fogNear: 22, fogFar: 110, sky: '#e8f2ff', ground: '#b8c8e8', hemi: 1.75, sunI: 1.6 });
  return L; };
export const worldAt = (f) => ({ day: dayAt(f), ang: ANG(f) });
const CAMS = {
  hook: [ { f: 0, pos: [0.9, 0.75, 6.2], look: [0.05, 2.35, 0], fov: 56, roll: -7 }, { f: 17, pos: [0.5, 1.2, 7.0], look: [0, 2.35, 0], fov: 53, roll: 2 }, { f: 32, pos: [0.3, 2.2, 6.9], look: [0, 2.45, 0.6], fov: 50, roll: 0 }, { f: 43, pos: [0, 5.4, 5.6], look: [0, 3.4, 0.9], fov: 48, roll: 3 } ],
  dive: [ { f: 44, pos: [0.4, 10.5, 6.5], look: [0, 1.5, -0.5], fov: 58, roll: 7 }, { f: 66, pos: [0.5, 1.7, 5.4], look: [0, 1.5, 0], fov: 56, roll: 0 }, { f: 94, pos: [-0.45, 0.55, 4.6], look: [0, 2.3, -0.6], fov: 62, roll: -4 }, { f: 129, pos: [0.35, 1.9, 4.3], look: [0, 0.85, -0.2], fov: 54, roll: 2 } ],
  bumps: [ { f: 130, pos: [-0.5, 3.7, 4.9], look: [0, 0.3, -2.0], fov: 54, roll: -3 }, { f: 160, pos: [0.2, 3.3, 4.3], look: [0, 0.3, -2.2], fov: 52, roll: 3 } ],
  order: [ { f: 161, pos: [-0.7, 1.0, 6.4], look: [0.05, 1.55, 0], fov: 52, roll: -4 }, { f: 203, pos: [0.5, 1.5, 5.7], look: [0.05, 1.5, 0], fov: 52, roll: 2 } ],
  ignore: [ { f: 204, pos: [0.1, 0.5, 4.2], look: [-0.5, 0.75, 0.5], fov: 50, roll: 5 }, { f: 228, pos: [0.45, 1.15, 5.4], look: [0.05, 1.2, 0], fov: 51, roll: 0 }, { f: 264, pos: [-0.1, 1.3, 5.1], look: [0.15, 1.3, 0], fov: 50, roll: -3 } ],
  mold: [ { f: 265, pos: [0.8, 1.4, 6.2], look: [0.1, 1.95, -1], fov: 52, roll: 4 }, { f: 300, pos: [0.1, 1.6, 5.3], look: [0.05, 1.75, -1], fov: 52, roll: -1 }, { f: 329, pos: [-0.2, 1.6, 5.0], look: [0.05, 1.7, -1], fov: 50, roll: -3 } ],
  laugh: [ { f: 330, pos: [0.5, 1.1, 4.4], look: [0.15, 1.45, 0.4], fov: 50, roll: -5 }, { f: 364, pos: [0.0, 1.3, 4.7], look: [0.15, 1.35, 0.4], fov: 50, roll: 2 }, { f: 397, pos: [0.3, 0.95, 4.1], look: [0.22, 1.5, 0.4], fov: 54, roll: 5 } ],
  macro: [ { f: 398, pos: [0.5, 1.6, 6.6], look: [-0.1, 1.6, 0], fov: 50, roll: 5 }, { f: 424, pos: [0.25, 1.95, 4.6], look: [0.08, 1.8, 0], fov: 44, roll: 0 }, { f: 449, pos: [0.04, 2.05, 2.75], look: [0, 1.85, 0], fov: 36, roll: -4 } ],
  gauge: [ { f: 450, pos: [0.3, 1.5, 4.4], look: [0, 1.1, -1.4], fov: 52, roll: 4 }, { f: 472, pos: [0.1, 1.45, 3.7], look: [0, 1.05, -1.6], fov: 52, roll: -1 }, { f: 486, pos: [0, 1.7, 4.0], look: [0, 1.75, -1.6], fov: 54, roll: 0 }, { f: 514, pos: [-0.2, 1.7, 3.5], look: [0, 1.85, -1.6], fov: 52, roll: -3 } ],
  wear: [ { f: 515, pos: [1.5, 1.0, 6.0], look: [0.1, 1.5, 0], fov: 50, roll: 4 }, { f: 545, pos: [1.45, 0.75, 4.6], look: [0.55, 1.0, 1], fov: 50, roll: -2 }, { f: 585, pos: [1.15, 0.85, 3.9], look: [0.82, 0.75, 1.1], fov: 46, roll: -4 } ],
  flush: [ { f: 586, pos: [0.9, 2.9, 5.8], look: [0, 1.4, -1.4], fov: 54, roll: -4 }, { f: 612, pos: [0.3, 2.3, 4.2], look: [0, 0.95, -1.5], fov: 54, roll: 0 }, { f: 636, pos: [-0.2, 2.1, 3.7], look: [0, 0.7, -1.6], fov: 50, roll: 3 } ],
  rain: [ { f: 637, pos: [-0.8, 1.0, 6.2], look: [0.1, 1.45, 0], fov: 50, roll: -5 }, { f: 681, pos: [0.6, 1.3, 5.0], look: [0.05, 1.5, 0], fov: 50, roll: 5 } ],
  snow: [ { f: 682, pos: [0.8, 1.7, 8.2], look: [0, 1.2, -3], fov: 46, roll: 4 }, { f: 726, pos: [0.1, 1.5, 7.6], look: [0, 1.3, 0], fov: 46, roll: -2 }, { f: 752, pos: [-0.2, 1.7, 6.0], look: [-0.1, 1.45, 0], fov: 46, roll: 2 } ],
  notool: [ { f: 753, pos: [-0.2, 1.1, 5.4], look: [0.3, 1.25, 0.4], fov: 50, roll: -4 }, { f: 790, pos: [0.4, 1.35, 4.9], look: [0.3, 1.35, 0.4], fov: 49, roll: 1 }, { f: 811, pos: [0.6, 1.25, 4.6], look: [0.35, 1.45, 0.4], fov: 49, roll: 3 } ],
  look: [ { f: 812, pos: [0.5, 1.6, 4.3], look: [0.35, 1.5, 0.5], fov: 44, roll: 3 }, { f: 825, pos: [0.4, 1.5, 4.0], look: [0.25, 1.35, 0.5], fov: 44, roll: 1 }, { f: 840, pos: [-0.1, 1.15, 3.3], look: [-0.43, 0.6, 0.8], fov: 40, roll: -3 }, { f: 847, pos: [-0.15, 1.0, 2.9], look: [-0.43, 0.62, 0.8], fov: 38, roll: -4 } ],
  swap: [ { f: 848, pos: [0.5, 0.9, 4.6], look: [-0.1, 0.9, 0.6], fov: 48, roll: 4 }, { f: 881, pos: [0.2, 1.1, 4.5], look: [-0.05, 1.05, 0.6], fov: 48, roll: -2 } ],
  end: [ { f: 882, pos: [-0.4, 1.2, 5.6], look: [0.05, 2.0, 0], fov: 53, roll: -4 }, { f: 912, pos: [0.2, 1.4, 5.7], look: [0.15, 2.1, 0], fov: 53, roll: 1 }, { f: 936, pos: [0.3, 1.45, 5.1], look: [0.15, 2.05, 0], fov: 55, roll: 3 } ] };
const OX = { fac: 0, groove: 100, gas: 200, home: 300, road: 400, stage: 500 };
const FOCUS = { hook: [0, 1.5, 1.2], dive: [0, 1, 0.5], bumps: [0, 0.5, -1.7], order: [0, 1.4, 1.4], ignore: [0.1, 1, 0.7], mold: [0, 1.6, 0], laugh: [0.2, 1.4, 0.9], macro: [0, 1.7, 1.3], gauge: [0, 1, -1.2], wear: [0.9, 0.6, 1.3], flush: [0, 0.8, -1.6], rain: [0, 1, 1], snow: [0, 1, 1], notool: [0.5, 1.3, 0.8], look: [0.1, 1, 0.9], swap: [-0.3, 0.7, 1], end: [0, 1.4, 1.1] };
const KICKS = [{ f: 15, a: 0.03 }, { f: 60, a: 0.035 }, { f: 138, a: 0.02 }, { f: 145, a: 0.02 }, { f: 152, a: 0.02 }, { f: 190, a: 0.02 }, { f: 285, a: 0.03 }, { f: 303, a: 0.02 }, { f: 476, a: 0.035 }, { f: 619, a: 0.035 }, { f: 668, a: 0.03 }, { f: 729, a: 0.05 }, { f: 790, a: 0.02 }, { f: 869, a: 0.03 }, { f: 912, a: 0.025 }];
const keyed = (K, f) => {
  if (f <= K[0].f) return { ...K[0] };
  if (f >= K[K.length - 1].f) return { ...K[K.length - 1] };
  for (let i = 0; i < K.length - 1; i++) if (f >= K[i].f && f <= K[i + 1].f) {
    const t = smooth((f - K[i].f) / (K[i + 1].f - K[i].f)), a = K[i], b = K[i + 1];
    return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll || 0, b.roll || 0, t) };
  }
};



export const camAt = (f) => { const S = shotAt(f), c = keyed(CAMS[S.id], f), X = OX[S.set];
  c.pos = [c.pos[0] + X + 0.012 * Math.sin(f * 0.13), c.pos[1] + 0.010 * Math.sin(f * 0.17 + 1), c.pos[2]]; c.look = [c.look[0] + X, c.look[1], c.look[2]]; c.roll = c.roll || 0;
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 8 && k.f >= S.a && k.f <= S.b) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 8); c.look = [c.look[0], c.look[1] + s * 2, c.look[2]]; c.roll += s * 22; } }
  c.flash = Math.max(0, ...SHOTS.slice(1).map((s) => (f >= s.a && f < s.a + 2 ? 0.07 * (1 - (f - s.a) / 2) : 0)), f >= 668 && f < 670 ? 0.3 : f >= 672 && f < 674 ? 0.18 : 0);
  const F = FOCUS[S.id]; c.F = [F[0] + X, F[1], F[2]]; c.shadowAt = [c.F[0], 0, F[2]]; return c; };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f); return { focus: dist(C.pos, C.F), cinf: { fac: 9, gas: 9, home: 8, road: 4, stage: 3, groove: 0 }[S.set], near: 0.1 }; };
const CAST = {
  eng: { outfit: 'lab', shirt: '#ffd25a', tie: '#e2362c', hat: 'hardhat', hatCol: '#ffc62e', moustache: '#c2561e', glasses: 'round' },
  w1: { outfit: 'overalls', top: '#ffe9c4', pants: '#1fa8a0', hat: 'beanie', hatCol: '#ff7a2e' }, w2: { outfit: 'overalls', top: '#ffe9c4', pants: '#1fa8a0', hairStyle: 'curly', hair: '#8a3a1a' },
  hero: { outfit: 'racer', top: '#1fb8d8', hairStyle: 'quiff', hair: '#e8742a' },
  taxi: { outfit: 'vest', top: '#e8a31f', hat: 'flatcap', hatCol: '#5b3fb0', goatee: '#3a2a22' },
  rose: { outfit: 'dress', top: '#ff5a8a', hairStyle: 'bun', hair: '#b5302a' },
  cow: { outfit: 'puffer', top: '#4fc25a', hat: 'straw', moustache: '#4a3020' },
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
const SITY = (h) => h - (975 - SEAT) / 1000 * 2.25 - 0.056 + 0.11;
export const actorsAt = (f, T) => {
  const S = shotAt(f), out = [], X = OX[S.set];
  const A = (who, opts, pos, extra = {}) => { const o = { blink: f < 20 ? 0 : blinkAt(f, who.length * 7 + who.charCodeAt(0)), ...opts }, cy = extra.cy ?? 975;
    out.push({ key: who + JSON.stringify(o) + cy + (extra.pk || ''), draw: (p) => { const g = p.g; g.save(); g.translate(300, cy); g.scale(extra.cs || CS, extra.cs || CS); T.rick(g, CAST[who], o); if (extra.post) extra.post(g); g.restore(); }, x: pos[0] + X, y: pos[1], z: pos[2], ground: extra.g0 ?? 0, ...extra }); };
  const bob = (k = 0) => Math.abs(Math.sin(f * 0.4 + k)), osc = (w, k = 0) => r1(0.5 + 0.5 * Math.sin(f * w + k));
  const sit = (who, opts, pos, extra = {}) => A(who, { pose: 'sit', ...opts }, [pos[0], SITY(pos[1]), pos[2]], { cy: SEAT, blob: false, ...extra });
  switch (S.id) {
    case 'hook': { const z = hookZ(f), j = ramp(f, 31, 43), jy = j > 0 ? 2.0 * j - 2.2 * j * j : 0, roll = f < 17;
      A('eng', { expr: roll ? 'panic' : f < 30 ? 'grin' : 'beam', ...(roll ? { ...run(f, 0), ...flap(f) } : f < 31 ? { L: 'hip', R: 'up' } : { L: 'up', R: 'up' }), headTilt: tilt(f, roll ? 10 : 4, 0.5) }, [0.06 * Math.sin(f * 0.5) * (roll ? 1 : 0), 2.97 + jy, z + 0.02], { g0: 3.0, roll: r1(roll ? 9 * Math.sin(f * 0.45) : 0) / 57.3 });
      [['w1', -1.5, -0.6], ['w2', 1.45, -0.9]].forEach(([w, x, zz], k) => A(w, { expr: roll ? 'shock' : 'laugh', ...(roll ? { L: 'wave', R: 'wave' } : flap(f, k)), headTilt: tilt(f, 6, 0.4, k) }, [x + (k ? 1 : -1) * 0.25 * ramp(f, 4, 14), 0.1 * bob(k), zz])); break; }
    case 'dive': { const t = ramp(f, 44, 60), land = f >= 60, y = land ? 0 : 5.6 * (1 - t * t); const sq = land && f < 68 ? r1(20 * Math.exp(-(f - 60) * 0.45) * Math.cos((f - 60) * 1.1)) / 100 : 0;
      A('eng', { expr: f < 60 ? 'panic' : f < 68 ? 'pain' : f < 100 ? 'shock' : 'sly', ...(f < 60 ? flap(f) : f < 68 ? { L: 'wave', R: 'wave' } : f < 84 ? { L: 'hip', R: 'hang' } : f < 100 ? { L: 'hip', R: 'up' } : { L: 'hip', R: { a: 'hang', b: 'point', t: osc(0.4) } }), squash: sq, look: f < 70 ? 0 : f < 84 ? -0.9 : f < 100 ? 0.9 : tilt(f, 0.5, 0.2), headTilt: f < 68 ? 0 : f < 84 ? -9 : f < 100 ? 9 : tilt(f, 5, 0.25) }, [0, y, 0.6], { g0: 0 }); break; }
    case 'bumps': A('eng', { expr: 'proud', L: Math.floor((f - 130) / 7) % 2 ? 'wave' : 'up', R: Math.floor((f - 130) / 7) % 2 ? 'up' : 'wave', headTilt: tilt(f, 7, 0.45) }, [0.72, 0.07 * bob(), 1.0], { cs: 0.84 }); break;
    case 'order': { A('eng', { expr: f < 188 ? 'stern' : 'proud', L: 'hip', R: f < 186 ? { a: 'point', b: 'holdUp', t: osc(0.5) } : 'point', talk: talk(f, 162, 200), headTilt: tilt(f, 6, 0.4) }, [-0.62, 0.42, 1.5], { g0: 0.42 });
      ['w1', 'w2', 'w1'].forEach((w, k) => { const t = ramp(f, 166 + k * 11, 204 + k * 11); if (t <= 0 || t >= 1) return; A(w, { expr: k % 2 ? 'nervous' : 'grin', ...run(f, 0.6, k), L: 'up', R: 'up' }, [lerp(-1.9, 1.9, t), 0.05 * bob(k), 0.1 + 0.25 * k], { pk: 'bar', post: (g) => T.drawProp(g, 'bar', 0, -690, 1.3) }); }); break; }
    case 'ignore': { const see = f < 244;
      A('hero', { expr: see ? 'think' : 'bored', ...(see ? { L: 'point', R: 'chin' } : mo('Shrugging', (f - 244) * 1.5)), look: see ? -0.9 : 0.6, headTilt: see ? -8 : tilt(f, 5, 0.2) }, [0.28, 0, 0.55]);
      A('rose', { expr: f < 232 ? 'neutral' : 'bored', L: f < 240 ? 'hip' : { a: 'wave', b: 'holdUp', t: osc(0.5) }, R: 'holdUp', propR: 'phone', look: f < 226 ? -0.7 : 0.8, headTilt: tilt(f, 4, 0.18, 1) }, [1.12, 0, 0.1]);
      const t = ramp(f, 222, 262); A('cow', { expr: 'sleepy', ...mo('Walking', f * 1.5), look: 0.8, headTilt: 4 }, [lerp(-1.5, 1.9, t), 0, -1.0]); break; }
    case 'mold': { const o = pressOpen(f); A('cow', { expr: f < 300 ? 'think' : 'sly', L: 'hip', R: f < 296 ? 'chin' : { a: 'point', b: 'holdUp', t: osc(0.3) }, talk: talk(f, 300, 328), look: 0.8, headTilt: tilt(f, 5, 0.3) }, [-0.84, 0, 0.9]); if (f > 292) { const t = smooth(ramp(f, 292, 306)); A('taxi', { expr: 'smirk', ...(t < 1 ? run(f, -0.5) : {}), L: 'point', R: 'hip', look: -0.8, headTilt: tilt(f, 5, 0.25, 2) }, [lerp(2.4, 0.98, t), 0, 0.9]); } break; }
    case 'laugh': { A('taxi', { expr: 'laugh', ...mo('Laughing', (f - 330) * 1.6, { noR: true }), R: f < 372 ? 'holdUp' : { a: 'wave', b: 'up', t: osc(0.5) }, propR: 'flake', headTilt: tilt(f, 9, 0.5) }, [-0.3, 0.05 * bob(), 1.1]);
      A('cow', { expr: f < 352 ? 'grin' : 'laugh', L: 'point', R: 'hold', headTilt: tilt(f, 10, 0.55, 1) }, [0.78, 0.06 * bob(1), 1.0]); A('rose', { expr: 'laugh', L: 'mouth', R: { a: 'hang', b: 'wave', t: osc(0.4) }, headTilt: tilt(f, 7, 0.5, 2) }, [0.2, 0.05 * bob(2), 0.1]); A('hero', { expr: 'laugh', ...flap(f), headTilt: tilt(f, 8, 0.5, 3) }, [1.35, 0.05 * bob(3), -0.5]); break; }
    case 'macro': A('eng', { expr: f < 420 ? 'sly' : 'smirk', L: 'hip', R: 'point', look: 0.9, talk: talk(f, 400, 424), headTilt: tilt(f, 5, 0.25) }, [-0.98, 0, 1.5]); break;
    case 'gauge': { const h = f < 473, sh = f < 464; const k = ramp(f, 450, 464);
      A('eng', { expr: h ? 'sly' : f < 484 ? 'shock' : 'proud', ...(sh ? mo('Walking', f * 1.1, { arms: false }) : {}), L: h ? 'mouth' : 'hip', R: h ? 'point' : { a: 'point', b: 'wave', t: osc(0.35) }, look: 0.8, headTilt: tilt(f, 5, 0.25) }, [lerp(-0.5, -0.7, k), 0, lerp(0.9, -0.5, k)], { cs: 1.0 }); break; }
    case 'wear': sit('hero', { expr: f < 540 ? 'smile' : f < 566 ? 'bliss' : 'sleepy', L: 'hold', R: 'hold', look: tilt(f, 0.6, 0.15), headTilt: tilt(f, 7, 0.3) }, [0, 1.0, -0.08]); break;
    case 'flush': A('eng', { expr: f < 612 ? 'shock' : f < 626 ? 'think' : 'nervous', L: f < 612 ? 'wave' : 'hip', R: f < 612 ? 'wave' : f < 622 ? 'up' : 'point', look: f < 612 ? tilt(f, 1, 0.4) : 0.3, headTilt: tilt(f, 6, 0.3) }, [-0.72, 0, -0.5], { cs: 1.0 }); break;
    case 'rain': sit('hero', { expr: 'panic', L: f % 8 < 4 ? 'hold' : 'wave', R: 'hold', look: tilt(f, 1, 0.4), headTilt: tilt(f, 12, 0.35) }, [carAt(f)[0], 1.0, -0.08]); break;
    case 'snow': { const [x, z] = carAt(f), hit = f >= 729; sit('hero', { expr: hit ? 'dizzy' : 'panic', ...(hit ? { L: 'hang', R: 'hold' } : flap(f)), headTilt: hit ? tilt(f, 12, 0.25) : tilt(f, 12, 0.6) }, [x, 1.0, z - 0.05]); break; }
    case 'notool': { const c = f < 788; A('hero', { expr: c ? (f < 772 ? 'nervous' : 'pain') : f < 798 ? 'grin' : 'proud', ...(c ? { L: 'hold', R: 'hold' } : f < 796 ? { L: 'up', R: 'up' } : mo('Shrugging', 18 + (f - 796) * 0.9)), look: tilt(f, 0.6, 0.3), headTilt: tilt(f, c ? 8 : 5, c ? 0.5 : 0.25) }, [0.55, c ? 0.02 * bob() : 0, 0.75]); break; }
    case 'look': { const d = f >= 818; A('hero', { expr: f < 818 ? 'smile' : f < 834 ? 'think' : 'shock', L: d ? 'point' : 'hip', R: 'hip', look: d ? -1 : 0, headTilt: d ? -13 : 2 }, [0.48, 0, 0.55]); break; }
    case 'swap': A('hero', { expr: f < 866 ? 'grin' : 'laugh', ...(f < 866 ? { L: 'point', R: 'up' } : flap(f)), headTilt: tilt(f, 7, 0.4) }, [0.62, f < 869 ? 0 : 0.14 * bob(), 0.3]); break;
    case 'end': { A('hero', { expr: f < 912 ? 'hungry' : 'beam', L: 'hip', R: f < 912 ? 'point' : 'thumb', look: f < 908 ? -0.6 : 0, headTilt: tilt(f, 6, 0.28) }, [0.98, f >= 912 ? 0.1 * bob() : 0, 0.7]); A('eng', { expr: f < 916 ? 'sly' : 'wink', L: f < 912 ? 'up' : 'thumb', R: 'hip', talk: talk(f, 884, 926), headTilt: tilt(f, 6, 0.25, 1) }, [0.15, 0, 1.05]); break; }
  }
  return out; };
const q2 = (x) => Math.round(x * 100) / 100;
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
export const fxAt = (f, T) => { const S = shotAt(f), out = [], X = OX[S.set];
  const puff = (a, x, z, s = 1, n = 16, y = 0) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('puff' + t, (p) => { p.g.translate(150, 560); p.g.scale(1.4, 1.4); T.fxPuff(p, t); }, [x + X, y, z], s)); };
  const burst = (a, x, y, z, s, n = 10) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('b' + t, (p) => { p.g.translate(50, 450); T.fxBurst(p, t, '#ffe45c', 12, 60, 240); }, [x + X, y - 0.62 * s, z], s)); };
  const shred = (a, x, y, z, k) => { const d = f - a; if (d < 0 || d > 20) return; out.push(FX('sh' + (k % 3) + Math.floor(d / 2), (p) => { const g = p.g; g.translate(300, 500); g.rotate(d * 0.35 + k); g.fillStyle = '#565d85'; g.strokeStyle = '#1c1420'; g.lineWidth = 12; g.beginPath(); g.moveTo(-60, -20); g.quadraticCurveTo(0, -60, 64, -14); g.lineTo(54, 22); g.quadraticCurveTo(0, -20, -54, 24); g.closePath(); g.fill(); g.stroke(); }, [x + X + (k % 2 ? 0.04 : 0.012) * d, y + 0.05 * d - 0.0042 * d * d - 0.5, z + 0.03 * d], 0.5)); };
  if (S.id === 'hook') { for (let i = 0; i < 8; i++) puff(i * 3 - 4, (i % 2 ? 0.9 : -0.9), hookZ(i * 3 - 4) - 0.2, 0.9); burst(15, 0, 0.5, 2.3, 0.9); puff(15, -0.9, 2.2, 1.1); puff(15, 0.9, 2.2, 1.1); }
  if (S.id === 'dive') { puff(60, -0.6, 1.1, 1.1); puff(60, 0.6, 1.1, 1.1); burst(60, 0, 0.3, 1.0, 0.7); }
  if (S.id === 'bumps') BZ.forEach((z, k) => { const a = [136, 143, 150][k] + 3; puff(a, -0.8, z + 0.6, 0.8, 14, groundY(z)); puff(a, 0.7, z + 0.6, 0.8, 14, groundY(z)); });
  if (S.id === 'order') for (let i = 0; i < 6; i++) puff(168 + i * 6, lerp(-1.4, 1.2, i / 5), 0.3, 0.6);
  if (S.id === 'mold') { for (let i = 0; i < 6; i++) puff(283 + i * 3, (i % 2 ? 1 : -1) * (0.5 + i * 0.13), 0.2, 1.1, 18, 0.5 + (i % 3) * 0.6); }
  if (S.id === 'gauge') { burst(475, 0, 1.5, -1.1, 1.3); puff(474, -0.6, -1.1, 0.9); puff(474, 0.7, -1.1, 0.9); }
  if (S.id === 'wear') for (let i = 0; i < 12; i++) shred(528 + i * 3.6 | 0, 0.94 + (i % 3 - 1) * 0.18, 0.75, 1.75, i);
  if (S.id === 'flush') { burst(619, 0, 0.75, -1.3, 1.0); for (let i = 0; i < 5; i++) { puff(589 + i * 5, -1.7, -0.6 - i * 0.5, 0.9); puff(591 + i * 5, 1.7, -0.3 - i * 0.5, 0.9); } }
  if (S.id === 'rain') for (let i = 0; i < 20; i++) { const a = 636 + i * 2.4 | 0, s = i % 2 ? 1 : -1, n = 11; if (f < a || f >= a + n) continue; const t = q2((f - a) / n); out.push(FX('spl' + t, (p) => { p.g.translate(300, 860); p.g.scale(1.5, 1.5); T.fxSplash(p, t); }, [X + carAt(a)[0] + s * (1.0 + 0.3 * t), 0, 1.7], 0.5)); }
  if (S.id === 'snow') { for (let i = 0; i < 11; i++) { const c = carAt(686 + i * 4); puff(686 + i * 4, c[0] + (i % 2 ? 0.8 : -0.8), c[1] + 0.5, 1.0); } [-1.3, -0.5, 0.4, 1.3].forEach((x, k) => puff(729 + (k % 2), x, 2.7, 1.6, 20, 0.3)); burst(729, 0, 1.0, 2.7, 1.2); }
  if (S.id === 'notool') { burst(789, 0.55, 1.4, 1.2, 0.9); }
  if (S.id === 'look') burst(838, -0.22, 0.62, 1.55, 0.55, 12);
  if (S.id === 'swap') { puff(852, -0.4, 1.3, 0.8); burst(869, -0.25, 0.6, 1.5, 0.9); puff(869, -0.8, 1.6, 0.8); puff(869, 0, 1.6, 0.8); }
  if (S.id === 'end') { burst(912, 0.25, 3.3, -0.6, 1.5, 12); }
  return out; };
