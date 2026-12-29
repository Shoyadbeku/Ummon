// "Ruletka ilmog'i": why the hook on a tape measure is loose. 41.05 s, 1232 frames. Word starts are in ../words.json
import { smith } from './motion.js';
export const FPS = 30, TOTAL = 1232;
export const SHOTS = [
  { id: 'hook', a: 0, b: 45, set: 'fac' }, { id: 'zavod', a: 46, b: 96, set: 'fac' }, { id: 'ilmoq', a: 97, b: 166, set: 'macro' }, { id: 'liqil', a: 167, b: 238, set: 'macro' }, { id: 'buyur', a: 239, b: 281, set: 'fac' },
  { id: 'dukon', a: 282, b: 336, set: 'shop' }, { id: 'tekshir', a: 337, b: 379, set: 'shop' }, { id: 'sifat', a: 380, b: 445, set: 'shop' }, { id: 'kul', a: 446, b: 479, set: 'shop' },
  { id: 'bolga', a: 480, b: 541, set: 'bench' }, { id: 'mahkam', a: 542, b: 589, set: 'macro' }, { id: 'nuqson', a: 590, b: 657, set: 'blue' }, { id: 'hisob', a: 658, b: 730, set: 'blue' },
  { id: 'tashqi', a: 731, b: 785, set: 'yard' }, { id: 'choz', a: 786, b: 856, set: 'macro' }, { id: 'chiqar', a: 857, b: 899, set: 'macro' }, { id: 'devor', a: 900, b: 963, set: 'room' }, { id: 'ichki', a: 964, b: 1014, set: 'macro' }, { id: 'togri', a: 1015, b: 1059, set: 'macro' },
  { id: 'qotgan', a: 1060, b: 1116, set: 'macro' }, { id: 'xato', a: 1117, b: 1173, set: 'room' }, { id: 'qulash', a: 1174, b: 1231, set: 'yard' } ];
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
  skyTop: '#3f80d4', skyHor: '#c3daf2', sat: 1.22, vig: 0.42, shadowExt: 7, bloom: 0.45, ao: 0.5, rim: 0.12 };
export const lightFor = (S, f) => ({ ...BASE, ...(S.set === 'macro' ? { az: 70, el: 54, vig: 0.34, hemi: 1.7, fogNear: 100, fogFar: 300 } : {}), ...(S.set === 'yard' ? { az: 75, el: 50, sunI: 2.0, skyTop: '#2f8ff0', skyHor: '#cfeeff', fog: '#d5eeff', fogNear: 40, fogFar: 160, vig: 0.3 } : {}),
  ...(S.set === 'bench' ? { sun: '#ffdca0', gain: '#fff2dc', vig: 0.55 } : {}), ...(S.id === 'nuqson' ? { fogNear: 100, fogFar: 300, vig: 0.5, bloom: 0.7 } : {}), ...(S.set === 'fac' || S.set === 'room' ? { az: 72 } : {}), ...(S.id === 'qotgan' ? { sky: '#c4dcff', gain: '#e8f4ff' } : {}) });
export const worldAt = (f) => ({ });
const OX = { fac: 0, macro: 100, shop: 200, bench: 300, blue: 400, yard: 500, room: 600 };
// [frame, pos, look, fov, roll] in set-local coordinates
const CAMS = {
  hook: [[0, [0.10, 1.66, 4.0], [0.0, 1.16, 0], 57, -7], [24, [-0.06, 1.68, 4.25], [0, 1.18, 0], 55, 3], [45, [0.12, 1.55, 3.9], [0, 1.3, 0], 48, 0]],
  zavod: [[46, [-1.1, 1.75, 4.6], [-0.3, 1.45, -1], 52, 3], [96, [0.7, 1.6, 4.1], [0.05, 1.4, -1], 50, -2]],
  ilmoq: [[97, [1.5, 2.1, 3.1], [-0.1, 1.2, 0], 44, 4], [122, [0.9, 2.4, 5.2], [-0.05, 1.45, 0], 48, 0], [166, [0.3, 2.1, 5.7], [0.1, 1.5, 0], 48, -2]],
  liqil: [[167, [0.9, 2.1, 4.3], [0.0, 1.45, 0], 46, -4], [238, [0.1, 2.3, 4.9], [0.05, 1.45, 0], 46, 2]],
  buyur: [[239, [-0.5, 1.3, 4.5], [0, 1.35, 0], 50, -3], [281, [0.35, 1.45, 3.9], [0, 1.4, 0], 49, 2]],
  dukon: [[282, [0.7, 1.9, 5.8], [0, 1.35, -0.2], 50, 4], [336, [-0.2, 1.7, 5.0], [0, 1.3, -0.2], 50, -1]],
  tekshir: [[337, [0.4, 1.8, 3.4], [0.02, 1.32, 0], 48, -3], [379, [0.05, 1.65, 2.9], [0.02, 1.32, 0], 48, 2]],
  sifat: [[380, [0.35, 1.55, 4.7], [0.05, 1.3, 0.4], 46, 3], [445, [0.0, 1.5, 4.1], [0.05, 1.3, 0.4], 46, -2]],
  kul: [[446, [-0.2, 1.35, 4.2], [0, 1.45, 0], 52, -4], [479, [0.2, 1.5, 4.5], [0, 1.45, 0], 52, 3]],
  bolga: [[480, [0.7, 1.75, 4.2], [0.05, 1.32, 0], 48, 4], [541, [0.05, 1.65, 3.6], [0.08, 1.28, 0], 48, -2]],
  mahkam: [[542, [0.8, 2.3, 4.6], [0.1, 1.55, 0], 48, -3], [589, [0.2, 2.3, 5.4], [0.15, 1.6, 0], 49, 2]],
  nuqson: [[590, [-0.7, 1.5, 4.9], [0.05, 1.42, 0], 48, -3], [657, [0.35, 1.55, 4.8], [0.1, 1.45, 0], 48, 2]],
  hisob: [[658, [-0.6, 1.6, 4.6], [-0.1, 1.95, -1], 53, 3], [730, [0.2, 1.8, 4.2], [-0.05, 1.95, -1], 54, -1]],
  tashqi: [[731, [0.9, 1.6, 4.6], [0.0, 1.25, 0], 48, 3], [785, [0.45, 1.6, 4.1], [0.05, 1.22, 0], 47, -2]],
  choz: [[786, [1.4, 2.1, 4.8], [0.25, 1.3, 0], 46, 3], [856, [0.6, 2.0, 5.1], [0.25, 1.3, 0], 46, -1]],
  chiqar: [[857, [0.35, 1.9, 5.0], [0.15, 1.35, 0], 46, 0], [899, [0.7, 2.0, 5.4], [0.25, 1.45, 0], 47, 3]],
  devor: [[900, [-0.8, 1.4, 4.5], [0.2, 1.25, 0], 49, -3], [963, [-0.35, 1.5, 4.4], [0.12, 1.25, 0], 47, 1]],
  ichki: [[964, [-1.3, 2.2, 4.7], [-0.05, 1.45, 0], 46, -3], [1014, [-0.5, 2.0, 4.7], [-0.05, 1.45, 0], 46, 1]],
  togri: [[1015, [-0.4, 1.9, 4.9], [-0.1, 1.55, 0], 47, 0], [1059, [-0.7, 2.1, 5.5], [-0.15, 1.6, 0], 48, -3]],
  qotgan: [[1060, [1.0, 2.2, 5.0], [0.1, 1.35, 0], 47, 4], [1116, [0.2, 2.2, 5.4], [0.2, 1.35, 0], 48, -2]],
  xato: [[1117, [0.6, 1.5, 4.9], [0, 1.55, -0.6], 53, -3], [1173, [-0.3, 1.7, 5.2], [0, 1.6, -0.6], 53, 3]],
  qulash: [[1174, [-0.8, 1.6, 7.4], [0, 1.75, -0.6], 48, 4], [1196, [0, 1.6, 7.2], [0, 1.7, -0.6], 48, 0], [1231, [0.3, 1.45, 6.0], [0, 1.35, 0], 48, -2]] };
for (const s of SHOTS) CAMS[s.id] = CAMS[s.id].map(([f, p, l, fov, roll]) => ({ f, pos: [p[0] + OX[s.set], p[1], p[2]], look: [l[0] + OX[s.set], l[1], l[2]], fov, roll }));
const KICKS = [[4, 0.03], [36, 0.03], [144, 0.03], [517, 0.03], [534, 0.03], [548, 0.05], [563, 0.05], [577, 0.05], [811, 0.02], [872, 0.02], [993, 0.03], [1036, 0.02], [1088, 0.03], [1131, 0.02], [1145, 0.03], [1211, 0.06]].map(([f, a]) => ({ f, a }));
const keyed = (K, f) => {
  if (f <= K[0].f) return { ...K[0] };
  if (f >= K[K.length - 1].f) return { ...K[K.length - 1] };
  for (let i = 0; i < K.length - 1; i++) if (f >= K[i].f && f <= K[i + 1].f) {
    const t = smooth((f - K[i].f) / (K[i + 1].f - K[i].f)), a = K[i], b = K[i + 1];
    return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll || 0, b.roll || 0, t) };
  }
};


export const camAt = (f) => { const S = shotAt(f), c = keyed(CAMS[S.id], f), O = OX[S.set];
  c.pos = [c.pos[0] + 0.012 * Math.sin(f * 0.13), c.pos[1] + 0.010 * Math.sin(f * 0.17 + 1), c.pos[2]]; c.roll = c.roll || 0;
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 8) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 8); c.look = [c.look[0], c.look[1] + s * 2, c.look[2]]; c.roll += s * 22; } }
  c.flash = Math.max(0, ...SHOTS.slice(1).map((s) => (f >= s.a && f < s.a + 2 ? 0.07 * (1 - (f - s.a) / 2) : 0)));
  const F = [O + (S.set === 'macro' ? 0.1 : 0), 1.2, S.id === 'hisob' ? -1 : S.id === 'qulash' ? -0.4 : 0.2]; c.F = F; c.shadowAt = [O, 0, S.id === 'qulash' ? -0.5 : 0]; return c; };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f); return { focus: dist(C.pos, C.F), cinf: { yard: 4, macro: 0, blue: 0 }[S.set] ?? 9, near: 0.05 }; };
const HH = 'hardhat';
const CAST = {
  muh: { outfit: 'lab', shirt: '#ff8a1f', hat: HH, hatCol: '#ffd21f', glasses: 'round', moustache: '#6a4a32' },
  ish1: { outfit: 'overalls', top: '#ffd9a0', pants: '#2f6fe0', hat: HH, hatCol: '#ff5a2a' }, ish2: { outfit: 'vest', top: '#7a4fd0', hat: HH, hatCol: '#3fbf5a', goatee: '#2b1d18' }, ish3: { outfit: 'overalls', top: '#b8f0d0', pants: '#8a3fb0', hat: HH, hatCol: '#21b7c9' },
  usta: { outfit: 'overalls', top: '#f0382e', pants: '#3a4a7a', hat: 'flatcap', hatCol: '#7a8a4a', moustache: '#8a4a1f' }, usta2: { outfit: 'apron', top: '#21a77a', hairStyle: 'bald', hair: '#e0a060', goatee: '#c0602a' },
  xar1: { outfit: 'dress', top: '#ff5fa0', hairStyle: 'pigtails', hair: '#e8a02a' }, xar2: { outfit: 'hoodie', top: '#ff8a1f', hairStyle: 'spiky', hair: '#3a2fa0' }, xar3: { outfit: 'suit', top: '#8a5ad0', tie: '#9af05a', hairStyle: 'curly', hair: '#3a2018' },
  sot: { outfit: 'apron', top: '#ffcf2e', hairStyle: 'bun', hair: '#b83a2a' }, siz: { outfit: 'tee', top: '#21b7c9', pants: '#3a3f7a', hat: 'beanie', hatCol: '#f0382e' },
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

export const actorsAt = (f, T) => {
  const S = shotAt(f), out = [], O = OX[S.set];
  const A = (who, opts, pos, extra = {}) => { const o = { blink: blinkAt(f, who.length * 7 + who.charCodeAt(who.length - 1)), ...opts }, cy = extra.cy ?? 975;
    out.push({ key: who + JSON.stringify(o) + cy + (extra.pk || ''), draw: (p) => { const g = p.g; g.save(); g.translate(300, cy); g.scale(extra.cs || CS, extra.cs || CS); T.rick(g, CAST[who], o); g.restore(); }, ground: extra.g0 ?? 0, ...extra, x: pos[0] + O, y: pos[1], z: pos[2] }); };
  const bob = (k = 0) => Math.abs(Math.sin(f * 0.4 + k)), osc = (w, k = 0) => r1(0.5 + 0.5 * Math.sin(f * w + k));
  switch (S.id) {
    case 'hook': { const z = f >= 36; A('muh', { expr: f < 26 ? 'panic' : z ? 'grin' : 'shock', L: f < 26 ? { a: 'hold', b: 'holdUp', t: osc(1.1) } : 'hold', R: 'hold', headTilt: r1(f < 26 ? 9 * Math.sin(f * 0.9) : z ? 7 * Math.exp(-(f - 36) / 5) : -6), squash: z && f < 42 ? 0.06 : 0 }, [0, 0, -0.05 - (z ? 0.1 * Math.exp(-(f - 36) / 4) : 0)]);
      A('ish1', { expr: f < 26 ? 'shock' : 'laugh', ...(f < 26 ? { L: 'up', R: 'wave' } : flap(f)), headTilt: tilt(f, 6, 0.4) }, [-1.12, 0.05 * bob(), -0.35]); A('ish3', { expr: f < 26 ? 'nervous' : 'smile', ...flap(f, 1), headTilt: tilt(f, 6, 0.35, 2) }, [1.12, 0.05 * bob(1), -0.35]); break; }
    case 'zavod': { const t = smooth(ramp(f, 40, 78)); A('muh', { expr: f < 78 ? 'smile' : 'think', ...(t < 1 ? mo('Walking', f * 1.7) : {}), L: t < 1 ? 'hang' : 'chin', R: 'holdUp', propR: 'clipboard', look: tilt(f, 0.7, 0.15), headTilt: tilt(f, 5, 0.2) }, [lerp(-1.6, 0.3, t), 0.03 * bob(), 0.6]);
      A('ish1', { expr: 'smile', L: { a: 'hold', b: 'holdUp', t: osc(0.35) }, R: { a: 'hold', b: 'holdUp', t: osc(0.35, 2) }, headTilt: tilt(f, 5, 0.3) }, [-0.62, 0, -2.2]); A('ish2', { expr: 'grin', L: { a: 'hold', b: 'holdUp', t: osc(0.4, 1) }, R: { a: 'hold', b: 'holdUp', t: osc(0.4, 3) }, headTilt: tilt(f, 5, 0.27, 1) }, [1.05, 0, -2.2]); break; }
    case 'ilmoq': { A('ish3', { expr: f < 144 ? 'think' : 'shock', L: 'hip', R: f < 144 ? { a: 'up', b: 'wave', t: osc(0.4) } : 'wave', headTilt: tilt(f, 5, 0.25) }, [0.95, 0, -1.15]); if (f > 146) { const t = back(ramp(f, 148, 160), 1.2); A('muh', { expr: 'stern', L: 'up', R: 'wave', talk: talk(f, 158, 166), headTilt: tilt(f, 7, 0.6) }, [lerp(2.4, 0.86, t), 0, 0.75]); } break; }
    case 'liqil': { const q = Math.max(-0.8, Math.min(0.8, 1.5 * Math.sin((f - 167) * 0.36))); A('muh', { expr: 'sly', R: 'point', L: f < 200 ? 'hip' : { a: 'hip', b: 'wave', t: osc(0.36) }, look: 0.7, headTilt: r1(6 * q) }, [-0.86 + 0.04 * q, 0.5, -1.25], { g0: 0 }); break; }
    case 'buyur': A('ish1', { expr: 'shock', L: f < 262 ? 'hang' : 'wave', R: 'chin', look: 0.8, headTilt: tilt(f, 6, 0.3) }, [-0.88, 0, -0.25]); A('ish2', { expr: f < 262 ? 'nervous' : 'shock', ...mo('Shrugging', (f - 239) * 1.2), look: -0.8, headTilt: tilt(f, 6, 0.3, 2) }, [0.9, 0, -0.3]);
      A('muh', { expr: 'stern', L: 'hip', R: { a: 'point', b: 'up', t: f < 256 ? osc(0.5) : r1(ramp(f, 256, 260)) }, propL: null, talk: talk(f, 240, 278), headTilt: tilt(f, 5, 0.45) }, [0, 0, 0.55]); break;
    case 'dukon': { const t = smooth(ramp(f, 282, 306)); A('sot', { expr: 'grin', L: { a: 'hip', b: 'wave', t: osc(0.3) }, R: 'point', look: tilt(f, 0.8, 0.15), headTilt: tilt(f, 5, 0.2) }, [-0.05, 0.12, -0.85], { g0: 0 });
      A('usta', { expr: 'think', ...(t < 1 ? mo('Walking', f * 1.7) : {}), R: t < 1 ? 'hang' : 'chin', L: 'hip', look: 0.8, headTilt: tilt(f, 5, 0.22) }, [lerp(-2.3, -0.84, t), 0, 0.62]); A('xar1', { expr: f < 316 ? 'smile' : 'think', ...(t < 1 ? mo('Walking', f * 1.7 + 12) : {}), L: t < 1 ? 'hang' : 'point', R: 'hip', look: -0.8, headTilt: tilt(f, 5, 0.24, 1) }, [lerp(2.4, 0.86, t), 0, 0.62]); A('xar2', { expr: 'hungry', L: 'hang', R: 'hang', look: -0.4 }, [0.85, 0, -0.95]); break; }
    case 'tekshir': A('usta', { expr: f < 356 ? 'think' : 'shock', L: 'hold', R: 'thumb', propR: 'lens', look: 0.6, headTilt: r1(7 + 3 * Math.sin(f * 0.25)) }, [-0.2, 0, -0.62]); A('xar3', { expr: f < 356 ? 'think' : 'stern', L: 'hip', R: 'chin', look: -0.7, headTilt: tilt(f, 6, 0.26) }, [0.62, 0, -0.75]); break;
    case 'sifat': A('usta', { expr: f < 412 ? 'stern' : 'sly', L: 'hold', R: { a: 'point', b: 'holdUp', t: osc(0.45) }, look: 0.7, talk: talk(f, 382, 436), headTilt: tilt(f, 7, 0.3) }, [-0.42, 0, 0.72]); A('xar1', { expr: f < 412 ? 'shock' : 'sad', L: 'point', R: f < 412 ? 'chin' : 'wave', look: -0.8, headTilt: tilt(f, 7, 0.28, 1) }, [0.62, 0, 0.66]); break;
    case 'kul': [['xar2', -1.02, -0.85], ['sot', 0.0, -0.95], ['xar3', 1.0, -0.85], ['usta', -0.72, 0.72], ['xar1', 0.76, 0.72]].forEach(([w, x, z], k) => A(w, { expr: k === 1 ? 'shock' : 'laugh', ...(k === 1 ? { L: 'wave', R: 'wave' } : k === 3 ? { R: 'point', L: 'hold' } : k === 4 ? { L: 'point', R: 'hold' } : flap(f, k)), headTilt: tilt(f, 9, 0.55, k) }, [x, 0.07 * bob(k), z])); break;
    case 'bolga': { const K = smith(f), CP = camAt(f).pos.map((v, i) => (i ? v : v - (Math.abs(v) > 100 ? O : 0))), z0 = -0.72, u = (CP[2] - z0) / (CP[2] - K.z), px = 0.00225 * CS;
      const hx = (CP[0] + (K.x - CP[0]) * u - 0.02) / px - 58, hy = -(CP[1] + (K.y - CP[1]) * u) / px + 428, rd = Math.round, arm = { mo: [[rd(hx * 0.5 + 14), rd(hy * 0.5 + 46)], [rd(hx * 0.5 - 14), rd(hy * 0.5 - 46)]], front: true };
      const hit = [517, 534].some((h) => f >= h && f < h + 5); A('usta2', { expr: hit ? 'pain' : f < 500 ? 'think' : 'stern', R: arm, L: f < 500 ? 'chin' : 'holdUp', look: 0.4, headTilt: hit ? 8 : tilt(f, 5, 0.3), squash: hit ? 0.05 : 0 }, [0.02, hit ? 0.05 : 0, -0.72]);
      A('xar2', { expr: hit ? 'shock' : 'smile', L: 'hip', R: hit ? 'wave' : 'point', look: -0.6, headTilt: tilt(f, 6, 0.3, 1) }, [1.32, 0, -1.2]); break; }
    case 'mahkam': { const h = [548, 563, 577].filter((k) => k <= f).pop(), a = h ? f - h : 99, j = a < 10 ? Math.sin(a / 10 * Math.PI) : 0; A('usta2', { expr: a < 10 ? 'pain' : 'angry', L: 'up', R: a < 10 ? 'wave' : 'up', headTilt: r1(8 * Math.sin(f * 0.7)) }, [0.98, 0.35 * j, -1.0]); A('usta', { expr: a < 10 ? 'shock' : 'nervous', L: 'wave', R: 'up', headTilt: tilt(f, 6, 0.5) }, [-0.85, 0.3 * j, -1.55]); break; }
    case 'nuqson': { const t = back(ramp(f, 590, 604), 1.1); A('muh', { expr: f < 631 ? 'proud' : f < 645 ? 'stern' : 'wink', L: f < 628 ? 'hip' : { a: 'wave', b: 'holdUp', t: osc(0.75) }, R: 'point', talk: talk(f, 606, 640), look: f < 625 ? 0.6 : 0, headTilt: f < 628 ? tilt(f, 5, 0.25) : r1(9 * Math.sin(f * 0.4)) }, [lerp(-2.4, -0.6, t), 0, 0.35]); break; }
    case 'hisob': A('muh', { expr: f < 700 ? 'proud' : 'beam', L: 'hip', R: { a: 'point', b: 'up', t: osc(0.22) }, propR: 'pointer', talk: talk(f, 662, 716), look: 0.5, headTilt: tilt(f, 5, 0.22) }, [-0.72, 0, 0.3]); break;
    case 'tashqi': { const e = smooth(ramp(f, 742, 762)); A('siz', { expr: f < 762 ? 'smile' : 'beam', L: 'hold', R: f < 762 ? 'point' : { a: 'point', b: 'thumb', t: osc(0.3) }, look: 0.7, headTilt: tilt(f, 5, 0.24) }, [lerp(0.12, -0.36, e), 0, -0.55]); break; }
    case 'choz': A('siz', { expr: f < 803 ? 'think' : 'shock', L: f < 803 ? 'chin' : 'point', R: f < 803 ? 'hip' : 'wave', look: -0.7, headTilt: tilt(f, 6, 0.28) }, [1.12, 0, -1.05]); if (f > 822) { const t = back(ramp(f, 824, 836), 1.1); A('muh', { expr: 'smile', L: 'hip', R: 'point', look: 0.6, headTilt: tilt(f, 5, 0.25), talk: talk(f, 830, 856) }, [-0.75, lerp(-0.8, 0.55, t), -1.2], { g0: 0 }); } break;
    case 'chiqar': A('siz', { expr: f < 870 ? 'think' : 'laugh', ...(f < 870 ? { L: 'point', R: 'hip' } : flap(f)), look: -0.5, headTilt: tilt(f, 7, 0.35) }, [1.05, f < 870 ? 0 : 0.1 * bob(), -1.15]); A('muh', { expr: 'proud', L: 'hip', R: f < 870 ? 'point' : 'thumb', look: 0.4, headTilt: tilt(f, 5, 0.25) }, [-0.75, 0.55, -1.2], { g0: 0 }); break;
    case 'devor': { const e = smooth(ramp(f, 916, 934)); A('siz', { expr: f < 916 ? 'think' : f < 940 ? 'stern' : 'smile', L: 'hip', R: 'point', look: 0.7, headTilt: r1(4 + 3 * Math.sin(f * 0.25)), ...(f > 916 && f < 940 ? { mo: { root: [0, 0], lean: 7, legs: null } } : {}) }, [-0.46 - 0.12 * e, 0, 0.1]); break; }
    case 'ichki': A('siz', { expr: f < 980 ? 'think' : 'shock', L: 'hip', R: f < 980 ? 'chin' : 'point', look: 0.7, headTilt: tilt(f, 6, 0.28) }, [-0.72, 0.3, -1.1], { g0: 0 }); break;
    case 'togri': A('siz', { expr: f < 1036 ? 'hungry' : 'laugh', ...(f < 1036 ? { L: 'hip', R: 'point' } : flap(f)), headTilt: tilt(f, 6, 0.35) }, [-1.05, 0.3 + (f < 1036 ? 0 : 0.09 * bob()), -1.25], { g0: 0 }); break;
    case 'qotgan': { const pull = f > 1090; A('siz', { expr: f < 1080 ? 'shock' : pull ? 'pain' : 'nervous', L: pull ? 'point' : 'wave', R: pull ? 'holdUp' : 'wave', look: -0.6, headTilt: tilt(f, 6, pull ? 1.1 : 0.4) }, [1.12 + (pull ? 0.03 * Math.sin(f * 1.3) : 0), 0, -0.2], { roll: pull ? -0.12 : 0 }); break; }
    case 'xato': A('siz', { expr: f < 1140 ? 'shock' : f < 1158 ? 'panic' : 'dizzy', ...(f < 1130 ? { L: 'hold', R: 'holdUp', propR: 'minitape' } : flap(f)), look: tilt(f, 1, 0.4), headTilt: tilt(f, 9, 0.5) }, [-0.5, 0.04 * bob(), 0.35]); if (f >= 1158) { globalThis.SPIN = -f * 0.35; out[out.length - 1].key += f; } break;
    case 'qulash': { const c = f >= 1200; A('siz', { expr: f < 1190 ? 'nervous' : c && f < 1214 ? 'panic' : 'sad', ...(f < 1190 ? { L: 'hold', R: 'holdUp', propR: 'minitape' } : f < 1214 ? flap(f) : { L: 'hang', R: 'holdUp', propR: 'minitape' }), headTilt: f < 1214 ? tilt(f, 7, 0.5) : r1(-6 + 2 * Math.sin(f * 0.2)) }, [-0.62, c && f < 1214 ? 0.16 * bob() : 0, 2.0]);
      A('muh', { expr: f < 1200 ? 'stern' : f < 1214 ? 'shock' : 'sly', L: f < 1200 ? 'hip' : f < 1214 ? 'up' : 'point', R: f < 1200 ? 'chin' : f < 1214 ? 'wave' : 'hip', look: f < 1214 ? 0 : -0.7, headTilt: tilt(f, 6, 0.35) }, [0.66, c && f < 1214 ? 0.12 * bob(1) : 0, 1.9]); break; }
  }
  return out; };
const q2 = (x) => Math.round(x * 100) / 100;
export const fxAt = (f, T) => { const S = shotAt(f), out = [], O = OX[S.set];
  const FX = (key, draw, pos, s, extra = {}) => out.push({ key, draw, x: pos[0] + O, y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
  const puff = (a, x, y, z, s = 1, n = 16) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); FX('puff' + t, (p) => { p.g.translate(150, 560); p.g.scale(1.4, 1.4); T.fxPuff(p, t); }, [x, y, z], s); };
  const burst = (a, x, y, z, s, n = 10) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); FX('b' + t, (p) => { p.g.translate(50, 450); T.fxBurst(p, t, '#ffe45c', 12, 60, 240); }, [x, y, z], s); };
  if (S.id === 'hook') burst(36, 0, 0.45, 0.9, 0.7);
  if (S.id === 'ilmoq') { burst(144, -0.45, 0.75, 1.0, 1.0); puff(144, -0.9, 0.7, 0.9, 0.8); puff(145, 0.2, 0.7, 0.9, 0.8); }
  if (S.id === 'tekshir') burst(356, 0.36, 0.78, 0.3, 0.4);
  if (S.id === 'bolga') for (const h of [517, 534]) burst(h, 0.5, 0.62, 0.3, 0.6);
  if (S.id === 'mahkam') for (const h of [548, 563, 577]) { burst(h, -0.35, 0.85, 1.0, 1.0); puff(h, 0.3, 0.6, 1.0, 0.8); }
  if (S.id === 'nuqson') burst(604, 0.55, 0.9, 0.7, 0.8);
  if (S.id === 'chiqar') burst(871, 0.4, 0.2, 1.0, 0.9);
  if (S.id === 'ichki') burst(993, 0.2, 0.55, 1.1, 0.8);
  if (S.id === 'qotgan') burst(1088, -0.2, 0.2, 1.3, 0.8);
  if (S.id === 'xato') { burst(1145, 0.35, 2.0, -1.5, 0.8); puff(1160, -0.5, 0.1, -1.6, 0.9); puff(1168, -0.6, 0.1, -1.6, 0.8); }
  if (S.id === 'qulash') { for (let i = 0; i < 7; i++) puff(1207 + (i * 3) % 7, -2.4 + i * 0.8, -0.1, 1.0 + (i % 2) * 0.4, 1.7, 22); }
  return out; };
