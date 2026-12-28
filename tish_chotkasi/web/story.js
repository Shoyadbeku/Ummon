// "Tish cho'tkasi": why the engineer dyed a few bristles with a colour that fades. 36.84 s, 1106 frames. Word starts (frames): tish_chotkasi/words.json
export const FPS = 30, TOTAL = 1106;
export const SETX = { factory: 0, office: 100, shop: 200, care: 300, bath: 400, macro: 500, time: 600, mouth: 700, spy: 800 };
export const SHOTS = [
  { id: 'open', a: 0, b: 43, set: 'factory' }, { id: 'paint', a: 44, b: 112, set: 'factory' }, { id: 'fade', a: 113, b: 177, set: 'time' }, { id: 'order', a: 178, b: 217, set: 'factory' },
  { id: 'scare', a: 218, b: 295, set: 'office' }, { id: 'pick', a: 296, b: 391, set: 'shop' }, { id: 'trash', a: 392, b: 418, set: 'shop' }, { id: 'nobuy', a: 419, b: 455, set: 'shop' }, { id: 'laugh', a: 456, b: 495, set: 'office' },
  { id: 'but', a: 496, b: 540, set: 'office' }, { id: 'care', a: 541, b: 607, set: 'care' }, { id: 'brush', a: 608, b: 657, set: 'bath' }, { id: 'year', a: 658, b: 728, set: 'bath' }, { id: 'three', a: 729, b: 782, set: 'time' },
  { id: 'germs', a: 783, b: 823, set: 'macro' }, { id: 'mouth', a: 824, b: 867, set: 'mouth' }, { id: 'blue', a: 868, b: 950, set: 'bath' }, { id: 'swap', a: 951, b: 1019, set: 'bath' }, { id: 'timer', a: 1020, b: 1105, set: 'spy' } ];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const easeOut = (t) => 1 - Math.pow(1 - clamp(t), 3);
const back = (t, s = 1.7) => { t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1; };
const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
const ramp = (f, a, b) => clamp((f - a) / (b - a));
const rng = (s) => () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };


const BASE = { az: 62, el: 56, sky: '#dfe6ff', ground: '#a88a8a', hemi: 1.75, sun: '#fff0d2', sunI: 1.75, fog: '#eaf4ff', fogNear: 22, fogFar: 90, skyTop: '#3f80d4', skyHor: '#c3daf2', sat: 1.22, vig: 0.42, shadowExt: 7, bloom: 0.5, ao: 0.5, rim: 0.12 };
const LIT = { office: { fog: '#ffe6d6' }, shop: { fog: '#fff4d0' }, care: { sunI: 2.0, vig: 0.34, bloom: 0.6 }, bath: { fog: '#eafff8', shadowExt: 5 }, macro: { sky: '#c8fff0', ground: '#6a7a4a', hemi: 1.6, sunI: 1.8, fog: '#5fcab8', fogNear: 9, fogFar: 26 }, time: { sunI: 1.9, fog: '#ffd0a0', gain: '#fff8ee' }, mouth: { sky: '#ffd8d8', ground: '#a04060', hemi: 1.7, sunI: 1.8, vig: 0.55 }, spy: { sky: '#aab4ff', ground: '#4a3aa0', hemi: 1.45, sunI: 1.9, fogNear: 100, fogFar: 300, vig: 0.55, bloom: 0.9 } };
export const lightFor = (S, f) => ({ ...BASE, ...LIT[S.set], ...(S.id === 'but' ? { sky: '#8a86d8', hemi: 1.0, sunI: 1.5, vig: 0.85, el: 74 } : {}), ...(S.id === 'blue' ? { shadowExt: 2.2 } : {}), ...(S.id === 'swap' || S.id === 'blue' ? { gain: '#fffaf0' } : {}) });
// camera keys are local to the set (SETX is added in camAt)
const CAMS = {
  open: [ { f: 0, pos: [0.15, 1.3, 4.35], look: [0.12, 2.05, 2.4], fov: 64, roll: -8 }, { f: 13, pos: [0.2, 1.7, 5.4], look: [0.0, 1.95, 1.0], fov: 52, roll: 3 }, { f: 43, pos: [-0.25, 1.6, 6.3], look: [0.0, 1.9, 1.0], fov: 50, roll: -1 } ],
  paint: [ { f: 44, pos: [0.9, 2.2, 3.9], look: [0, 1.35, 0.4], fov: 50, roll: 4 }, { f: 88, pos: [0.2, 1.9, 3.7], look: [0, 1.45, 0.4], fov: 46, roll: -1 }, { f: 112, pos: [-0.2, 1.75, 3.0], look: [0.05, 1.6, -0.4], fov: 44, roll: -3 } ],
  fade: [ { f: 113, pos: [0.7, 1.8, 6.6], look: [0, 2.7, 0], fov: 52, roll: 3 }, { f: 140, pos: [0.2, 2.6, 6.2], look: [0, 2.75, 0], fov: 48, roll: 0 }, { f: 177, pos: [-0.5, 3.0, 3.4], look: [0.05, 3.0, 0], fov: 46, roll: -3 } ],
  order: [ { f: 178, pos: [0.6, 1.1, 6.5], look: [0, 1.55, 0.6], fov: 50, roll: -4 }, { f: 217, pos: [-0.2, 1.3, 6.1], look: [0, 1.5, 0.6], fov: 50, roll: 2 } ],
  scare: [ { f: 218, pos: [-0.6, 1.7, 4.9], look: [0, 1.45, 0], fov: 50, roll: 3 }, { f: 252, pos: [0.1, 1.6, 4.4], look: [0, 1.5, 0], fov: 50, roll: 0 }, { f: 264, pos: [0.2, 1.4, 5.8], look: [0, 1.7, 0], fov: 54, roll: -4 }, { f: 295, pos: [-0.3, 1.5, 5.9], look: [0, 1.7, 0], fov: 54, roll: 3 } ],
  pick: [ { f: 296, pos: [0.8, 1.5, 5.4], look: [0, 1.35, 1.0], fov: 50, roll: 4 }, { f: 345, pos: [0, 1.6, 4.7], look: [-0.05, 1.5, 1.0], fov: 46, roll: 0 }, { f: 391, pos: [-0.3, 1.55, 4.2], look: [-0.05, 1.5, 1.0], fov: 46, roll: -3 } ],
  trash: [ { f: 392, pos: [0.6, 1.1, 5.7], look: [0, 1.15, 2.0], fov: 52, roll: -4 }, { f: 418, pos: [0.2, 1.4, 5.4], look: [-0.02, 1.1, 2.0], fov: 52, roll: 2 } ],
  nobuy: [ { f: 419, pos: [-0.6, 1.4, 6.6], look: [0, 1.35, 0.8], fov: 52, roll: 3 }, { f: 455, pos: [0.4, 1.6, 5.8], look: [0, 1.4, 0.8], fov: 52, roll: -2 } ],
  laugh: [ { f: 456, pos: [0.8, 0.9, 6.3], look: [0, 1.4, 1.6], fov: 52, roll: -6 }, { f: 495, pos: [-0.6, 1.1, 6.1], look: [0, 1.4, 1.6], fov: 52, roll: 6 } ],
  but: [ { f: 496, pos: [0, 1.5, 6.4], look: [0, 1.5, 2.2], fov: 46, roll: 0 }, { f: 540, pos: [0.1, 1.5, 4.7], look: [0, 1.45, 2.2], fov: 42, roll: -2 } ],
  care: [ { f: 541, pos: [0.7, 1.3, 6.2], look: [0, 1.9, 0], fov: 50, roll: 4 }, { f: 607, pos: [-0.4, 1.7, 8.2], look: [0, 2.2, 0], fov: 50, roll: -2 } ],
  brush: [ { f: 608, pos: [0.7, 1.6, 4.3], look: [0, 1.5, 0.4], fov: 46, roll: 4 }, { f: 657, pos: [-0.15, 1.65, 3.8], look: [0, 1.55, 0.4], fov: 44, roll: -1 } ],
  year: [ { f: 658, pos: [-0.2, 1.7, 4.3], look: [0, 1.75, 0.2], fov: 50, roll: -2 }, { f: 728, pos: [0.2, 1.7, 3.6], look: [0, 1.7, 0.2], fov: 50, roll: 2 } ],
  three: [ { f: 729, pos: [-0.5, 2.5, 5.4], look: [-0.05, 2.75, 0], fov: 48, roll: -3 }, { f: 752, pos: [0, 2.7, 6.3], look: [0, 2.85, 0], fov: 50, roll: 1 }, { f: 774, pos: [0.3, 2.7, 5.2], look: [0, 2.8, 0], fov: 48, roll: 1 }, { f: 782, pos: [0, 3.08, 1.7], look: [0, 3.1, 0], fov: 50, roll: 0 } ],
  germs: [ { f: 783, pos: [0, 2.2, 7.4], look: [0, 1.7, -1], fov: 54, roll: -4 }, { f: 823, pos: [0.3, 1.2, 5.3], look: [0, 1.4, -1], fov: 54, roll: 3 } ],
  mouth: [ { f: 824, pos: [-0.8, 2.3, 7.2], look: [0.1, 1.9, 0], fov: 50, roll: 4 }, { f: 867, pos: [0.4, 1.9, 5.8], look: [0.05, 1.7, 0], fov: 50, roll: -3 } ],
  blue: [ { f: 868, pos: [0.95, 1.55, 3.6], look: [0.45, 1.55, 1.0], fov: 40, roll: 3 }, { f: 900, pos: [0.72, 1.74, 2.85], look: [0.8, 1.7, 1.75], fov: 38, roll: 0 }, { f: 950, pos: [0.8, 1.76, 2.66], look: [0.82, 1.71, 1.75], fov: 37, roll: -2 } ],
  swap: [ { f: 951, pos: [-0.5, 1.65, 4.7], look: [-0.25, 1.4, 0.6], fov: 48, roll: -3 }, { f: 986, pos: [-0.1, 1.7, 4.4], look: [-0.18, 1.42, 0.6], fov: 48, roll: 1 }, { f: 1019, pos: [0.35, 1.7, 3.9], look: [0.08, 1.6, 0.6], fov: 47, roll: 2 } ],
  timer: [ { f: 1020, pos: [0.9, 1.7, 3.6], look: [0.3, 2.7, 0], fov: 50, roll: 4 }, { f: 1044, pos: [0.3, 1.8, 6.2], look: [0, 1.8, 0], fov: 50, roll: 0 }, { f: 1105, pos: [-0.1, 1.8, 5.4], look: [0, 1.85, 0], fov: 50, roll: -2 } ] };
const FOCUS = { open: [0, 1.6, 1.0], paint: [0, 1.2, 0.5], fade: [0, 2, 0], order: [0, 1, 0.8], scare: [0, 1.2, 0.3], pick: [0, 1.4, 1.0], trash: [0, 1, 2.0], nobuy: [0, 1.2, 1], laugh: [0, 1.4, 1.8], but: [0, 1.4, 2.2], care: [0, 1.6, 0.5], brush: [0, 1.4, 0.5], year: [0, 1.4, 0.5], three: [0, 2.6, 0], germs: [0, 1, 0.6], mouth: [0, 1, 0.5], blue: [0.8, 1.6, 1.75], swap: [0, 1.3, 0.7], timer: [0, 1.7, 0.4] };
const KICKS = [{ f: 14, a: 0.05 }, { f: 66, a: 0.02 }, { f: 116, a: 0.025 }, { f: 128, a: 0.025 }, { f: 140, a: 0.025 }, { f: 254, a: 0.05 }, { f: 412, a: 0.03 }, { f: 550, a: 0.03 }, { f: 742, a: 0.02 }, { f: 749, a: 0.02 }, { f: 756, a: 0.02 }, { f: 783, a: 0.03 }, { f: 984, a: 0.025 }, { f: 1056, a: 0.04 }, { f: 1076, a: 0.02 }];
const keyed = (K, f) => {
  if (f <= K[0].f) return { ...K[0] };
  if (f >= K[K.length - 1].f) return { ...K[K.length - 1] };
  for (let i = 0; i < K.length - 1; i++) if (f >= K[i].f && f <= K[i + 1].f) {
    const t = smooth((f - K[i].f) / (K[i + 1].f - K[i].f)), a = K[i], b = K[i + 1];
    return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll || 0, b.roll || 0, t) };
  }
};
export const camAt = (f) => { const S = shotAt(f), X = SETX[S.set], c = keyed(CAMS[S.id], f);
  c.pos = [c.pos[0] + X + 0.012 * Math.sin(f * 0.13), c.pos[1] + 0.010 * Math.sin(f * 0.17 + 1), c.pos[2]]; c.look = [c.look[0] + X, c.look[1], c.look[2]]; c.roll = c.roll || 0;
  if (S.id === 'year') { const q = (f - 658) % 15; if (q < 4 && f < 718) { c.fov -= 2.5 * (1 - q / 4); c.roll += 1.5 * (1 - q / 4); } }
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 8) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 8); c.look = [c.look[0], c.look[1] + s * 2, c.look[2]]; c.roll += s * 22; } }
  c.flash = Math.max(0, ...SHOTS.slice(1).map((s) => (f >= s.a && f < s.a + 2 ? 0.07 * (1 - (f - s.a) / 2) : 0))); const F = FOCUS[S.id]; c.F = [F[0] + X, F[1], F[2]]; c.shadowAt = [c.F[0], 0, F[2]]; return c; };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f); return { focus: dist(C.pos, C.F), cinf: { blue: 14, paint: 10, open: 8, pick: 12 }[S.id] ?? (['care', 'time', 'mouth', 'spy'].includes(S.set) ? 4 : 9), near: 0.12 }; };
const CAST = {
  muh: { outfit: 'lab', shirt: '#ffcf4a', hat: 'hardhat', hatCol: '#ffb01f', glasses: 'round', goatee: '#7a4a2a' },
  ish1: { outfit: 'overalls', top: '#ffffff', pants: '#18b8a8', hat: 'beanie', hatCol: '#ff5a4d' }, ish2: { outfit: 'overalls', top: '#ffffff', pants: '#18b8a8', hairStyle: 'curly', hair: '#c9622a' },
  mk1: { outfit: 'suit', top: '#ff5a3d', tie: '#2a2f8a', hairStyle: 'spiky', hair: '#2b2430' }, mk2: { outfit: 'dress', top: '#e0399a', hairStyle: 'curly', hair: '#ffcf4a' }, mk3: { outfit: 'suit', top: '#2f6fe8', tie: '#ffd23f', hairStyle: 'bald', hair: '#7a4a2a', moustache: '#7a4a2a' },
  xar1: { outfit: 'dress', top: '#18b8a8', hairStyle: 'bun', hair: '#a0401f' }, xar2: { outfit: 'tee', top: '#ff7a4a', pants: '#3a4a8a', hat: 'flatcap', hatCol: '#5a6a9a' }, xar3: { outfit: 'hoodie', top: '#8fd43a', hairStyle: 'pigtails', hair: '#2b211c', print: '#ffffff' }, xar4: { outfit: 'overalls', top: '#ff5a8a', pants: '#4a6ab8', hat: 'straw' },
  odam: { outfit: 'pajama', top: '#8a7cf8', print: '#ffe14a', hairStyle: 'spiky', hair: '#7a4526' },
  josus: { outfit: 'lab', shirt: '#ffcf4a', hat: 'fedora', hatCol: '#3a3560', band: '#ff5a4d', glasses: 'aviator', goatee: '#7a4a2a' },
};
CAST.odam1 = { ...CAST.odam, goatee: '#7a4526' }; CAST.odam2 = { ...CAST.odam, beard: '#8a5230' }; CAST.odam3 = { ...CAST.odam, beard: '#b9a898', moustache: '#b9a898', hair: '#a08a7a' };
const blinkAt = (f, seed) => (f > 9 && (f + seed * 13) % (38 + (seed * 17) % 31) < 4 ? 1 : 0);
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
  const S = shotAt(f), X = SETX[S.set], out = [];
  const A = (who, opts, pos, extra = {}) => { const { tb, ...o0 } = opts, o = { blink: blinkAt(f, who.length * 7), ...o0 }, cy = extra.cy ?? 975;
    out.push({ key: who + JSON.stringify(o) + JSON.stringify(tb || 0) + cy + (extra.pk || ''), draw: (p) => { const g = p.g; g.save(); g.translate(300, cy); g.scale(extra.cs || CS, extra.cs || CS); globalThis.TB = tb; T.rick(g, CAST[who], o); if (extra.post) extra.post(g); g.restore(); }, x: pos[0] + X, y: pos[1], z: pos[2], ground: extra.g0 ?? 0, ...extra }); };
  const bob = (k = 0) => Math.abs(Math.sin(f * 0.4 + k)), osc = (w, k = 0) => r1(0.5 + 0.5 * Math.sin(f * w + k));
  switch (S.id) {
    case 'open': A('muh', { expr: f < 14 ? 'hungry' : 'proud', L: f < 14 ? 'up' : 'hip', R: 'point', headTilt: tilt(f, 6, 0.28) }, [-0.6, f < 14 ? 0.12 * bob() : 0, 1.4]); break;
    case 'paint': A('muh', { expr: f < 88 ? 'grin' : 'sly', L: f < 88 ? { a: 'point', b: 'wave', t: osc(0.4) } : 'hip', R: f < 88 ? 'hip' : { a: 'holdUp', b: 'wave', t: osc(0.3) }, look: f < 88 ? 0.2 : 0, headTilt: tilt(f, 6, 0.24) }, [0.12, 0.28, -0.75], { g0: 0 }); break;
    case 'fade': A('muh', { expr: f < 146 ? 'smile' : 'wink', L: 'hip', R: { a: 'up', b: 'wave', t: osc(0.35) }, look: 0.7, headTilt: tilt(f, 6, 0.24) }, [-0.74, 0, 1.75]); break;
    case 'order': { A('muh', { expr: 'hungry', talk: talk(f, 187, 216), L: { a: 'point', b: 'wave', t: osc(0.5) }, R: { a: 'point', b: 'up', t: osc(0.6) }, headTilt: tilt(f, 6, 0.4) }, [0.0, 0.42, 0.2], { g0: 0.4 });
      [['ish1', -0.8], ['ish2', 0.8]].forEach(([w, x], k) => { A(w, { expr: k ? 'grin' : 'beam', ...(k ? { L: 'hold', R: { a: 'up', b: 'wave', t: osc(0.5) } } : { L: { a: 'up', b: 'wave', t: osc(0.5, 1) }, R: 'hold' }), [k ? 'propL' : 'propR']: 'can', headTilt: tilt(f, 5, 0.35, k * 2) }, [x, 0.07 * bob(k), 1.7]); }); break; }
    case 'scare': { const j = f >= 254, t = f - 254, jy = j ? 0.42 * Math.abs(Math.sin(t * 0.21)) * Math.exp(-t / 60) : 0;
      A('mk1', { expr: j ? 'panic' : f < 238 ? 'think' : 'shock', ...(j ? flap(f) : { L: 'hip', R: 'chin' }), look: 0.7, headTilt: tilt(f, j ? 9 : 4, j ? 0.7 : 0.2) }, [-0.9, jy, -0.25], { g0: 0 }); A('mk3', { expr: j ? 'panic' : 'think', ...(j ? flap(f, 1) : { L: 'chin', R: 'hip' }), headTilt: tilt(f, j ? 9 : 4, j ? 0.65 : 0.2, 1) }, [-0.02, (j ? 0.4 * Math.abs(Math.sin(t * 0.21 + 0.8)) : 0) + 0.12, -0.5], { g0: 0 }); A('mk2', { expr: j ? 'pain' : f < 240 ? 'neutral' : 'shock', ...(j ? flap(f, 1) : { L: 'chin', R: 'hip' }), look: -0.7, headTilt: tilt(f, j ? 9 : 4, j ? 0.75 : 0.22, 2) }, [0.92, jy * 1.1, -0.25], { g0: 0 }); break; }
    case 'pick': { const fd = q2(ramp(f, 318, 344)); A('xar1', { expr: f < 322 ? 'smile' : f < 372 ? 'shock' : 'stern', L: f < 372 ? 'chin' : 'hip', R: 'thumb', propR: 'tbrush', tb: { c: '#ff5aa8', f: fd, w: 0 }, look: f < 372 ? 0.8 : 0.2, headTilt: f < 372 ? tilt(f, 5, 0.22) : r1(8 * Math.sin(f * 0.5)) }, [-0.42, 0, 1.2]); A('xar2', { expr: f < 335 ? 'neutral' : f < 380 ? 'shock' : 'bored', L: f < 335 ? 'hang' : 'point', R: 'hip', look: -0.8, headTilt: tilt(f, 5, 0.25, 2) }, [0.72, 0, 0.3]); break; }
    case 'trash': A('xar1', { expr: 'angry', L: 'hip', R: f < 398 ? 'thumb' : f < 406 ? 'point' : 'hang', propR: f < 400 ? 'tbrush' : null, tb: { c: '#ff7a1f', f: 0.8, w: 0 }, look: 0.7, headTilt: tilt(f, 5, 0.4) }, [-0.62, 0, 2.1]); break;
    case 'nobuy': { [['xar3', -0.95, 2.4], ['xar2', 1.0, 2.3], ['xar4', -1.05, 1.1], ['xar1', 1.1, 1.0]].forEach(([w, x, z], k) => { const t = ramp(f, 428 + k * 4, 455 + k * 4), s = x < 0 ? -1 : 1; A(w, { expr: k % 2 ? 'stern' : 'bored', ...(t > 0 ? run(f, s, k) : {}), ...(s < 0 ? { L: 'hang', R: { a: 'wave', b: 'holdUp', t: osc(0.8, k) } } : { R: 'hang', L: { a: 'wave', b: 'holdUp', t: osc(0.8, k) } }), headTilt: r1(9 * Math.sin(f * 0.6 + k)) }, [x + s * 0.75 * t, 0.03 * bob(k), z]); });
      A('mk1', { expr: 'sad', L: { a: 'wave', b: 'point', t: osc(0.4) }, R: { a: 'wave', b: 'point', t: osc(0.4, 2) }, headTilt: tilt(f, 6, 0.3) }, [0, 0.34, -0.75], { g0: 0 }); break; }
    case 'laugh': { A('muh', { expr: f < 470 ? 'nervous' : 'stern', L: 'hold', R: 'thumb', propR: 'tbrush', tb: { c: '#ff7a1f', f: 0.5, w: 0 }, headTilt: tilt(f, 3, 0.2) }, [0, 0, 1.2]);
      A('mk1', { expr: 'laugh', ...mo('Laughing', (f - 456) * 1.3, { amp: 1.2 }), R: 'point', headTilt: tilt(f, 9, 0.5) }, [-0.92, 0.06 * bob(), 1.9]); A('mk2', { expr: 'laugh', L: 'point', R: 'mouth', headTilt: tilt(f, 9, 0.55, 1) }, [0.95, 0.06 * bob(1), 1.9]); A('mk3', { expr: 'laugh', L: 'hold', R: 'hold', squash: r1(0.4 * Math.sin(f * 0.7)) / 10, headTilt: tilt(f, 8, 0.6, 2) }, [-0.62, 0.05 * bob(2), 0.3]); A('ish2', { expr: 'laugh', L: 'up', R: 'hold', headTilt: tilt(f, 8, 0.5, 3) }, [0.66, 0.05 * bob(3), 0.2]); break; }
    case 'but': A('muh', { expr: f < 523 ? 'stern' : 'smile', L: f < 523 ? 'hip' : { a: 'hip', b: 'hold', t: r1(ramp(f, 523, 530)) }, R: 'thumb', propR: 'tbrush', tb: { c: '#ff7a1f', f: 0.5, w: 0 }, headTilt: r1(lerp(-4, 4, smooth(ramp(f, 496, 540)))) }, [0, 0, 2.2]); break;
    case 'care': { A('muh', { expr: 'proud', L: { a: 'wave', b: 'up', t: osc(0.35) }, R: 'point', headTilt: tilt(f, 6, 0.25) }, [-1.3, 0, 1.0]); if (f > 560) [['xar1', 1.25, 0.9, 0], ['xar4', -0.62, 2.0, 5], ['xar3', 0.72, 2.1, 10]].forEach(([w, x, z, d], k) => { const t = back(ramp(f, 560 + d, 572 + d)); if (t <= 0) return; A(w, { expr: k % 2 ? 'laugh' : 'proud', ...mo('Standing_Cheering', (f - 560) * 1.4 + k * 30), headTilt: tilt(f, 6, 0.35, k) }, [x, (t - 1) * 1.6 + 0.14 * bob(k), z], { g0: 0 }); }); break; }
    case 'brush': { const w = 7 * Math.sin(f * 1.1); A('odam', { expr: 'bliss', L: 'hip', R: { a: 'holdUp', b: 'holdUp', t: 0 }, tb: { c: '#ff7a1f', f: 0, w: 0 }, over: ['tbmouth', r1(w), 34, 1], look: 0, headTilt: tilt(f, 5, 0.3) }, [0, 0.12, 0.65], { g0: 0 }); break; }
    case 'year': { const k = Math.min(3, Math.floor((f - 658) / 15)), w = 7 * Math.sin(f * 1.3); A(['odam', 'odam1', 'odam2', 'odam3'][k], { expr: ['bliss', 'neutral', 'bored', 'sleepy'][k], L: 'hip', R: 'holdUp', tb: { c: '#ff7a1f', f: [0.2, 0.5, 0.9, 1][k], w: [0.25, 0.5, 0.8, 1][k] }, over: ['tbmouth', r1(w), 34, 1], headTilt: tilt(f, 5, 0.32) }, [0, 0.12, 0.65], { g0: 0 }); break; }
    case 'three': A('odam', { expr: f < 742 ? 'think' : 'shock', L: f < 742 ? 'chin' : { a: 'wave', b: 'up', t: osc(0.5) }, R: 'hip', look: 0.7, headTilt: tilt(f, 6, 0.25) }, [-1.0, 0.3 + (f > 742 ? 0.1 * bob() : 0), 1.1], { g0: 0 }); break;
    case 'germs': break;
    case 'mouth': break;
    case 'blue': { const t = smooth(ramp(f, 872, 892)); A('odam', { expr: f < 905 ? 'think' : 'shock', L: 'hang', R: f < 905 ? 'chin' : 'mouth', look: r1(lerp(0, 0.9, t)), headTilt: r1(lerp(0, 8, t) + 2 * Math.sin(f * 0.2)) }, [0.4, 0.12, 0.6], { g0: 0 }); break; }
    case 'swap': { const n = f >= 990; A('odam', { expr: f < 968 ? 'shock' : n ? 'hungry' : 'proud', L: f < 968 ? 'thumb' : f < 976 ? 'wave' : n ? 'up' : 'point', propL: f < 972 ? 'tbrush' : null, tb: { c: '#ff7a1f', f: 0.55, w: 0.9, d: -1 }, R: n ? 'point' : 'hip', look: f < 988 ? -0.8 : 0.8, headTilt: tilt(f, 6, 0.3) }, [-0.3, n ? 0.12 + 0.07 * bob() : 0.12, 0.6], { g0: 0 }); break; }
    case 'timer': { const e = f >= 1078; A('josus', { expr: e ? 'smirk' : 'smirk', L: e ? 'thumb' : 'mouth', R: f < 1044 ? 'hip' : { a: 'point', b: 'wave', t: osc(0.25) }, look: 0.3, headTilt: tilt(f, 5, 0.22) }, [-0.86, 0, 0.9]); break; }
  }
  return out; };
const q2 = (x) => Math.round(x * 100) / 100;
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
export const fxAt = (f, T) => { const S = shotAt(f), X = SETX[S.set], out = [];
  const puff = (a, x, z, s = 1, n = 16, y = 0) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('puff' + t, (p) => { p.g.translate(150, 560); p.g.scale(1.4, 1.4); T.fxPuff(p, t); }, [x + X, y, z], s)); };
  const burst = (a, x, y, z, s, n = 10) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('b' + t, (p) => { p.g.translate(50, 450); T.fxBurst(p, t, '#ffe45c', 12, 60, 240); }, [x + X, y, z], s)); };
  const bubble = (a, b, x, y, z, s, prop, k = 2.6) => { if (f < a || f > b) return; const t = q2(back(ramp(f, a, a + 9))), w = q2(0.04 * Math.sin(f * 0.2)); out.push(FX('bub' + prop + t + w, (p) => { const g = p.g; g.translate(300, 500); g.scale(t, t); g.lineWidth = 9; g.strokeStyle = '#2b1f1c'; g.fillStyle = '#ffffff'; const c = [[-130, 10, 95], [-60, -90, 105], [70, -95, 110], [140, 0, 95], [60, 85, 105], [-60, 90, 100]]; for (const pass of [0, 1]) for (const [cx, cy, r] of c) { g.beginPath(); g.arc(cx, cy, pass ? r - 5 : r, 0, 7); g.fill(); if (!pass) g.stroke(); } g.beginPath(); g.ellipse(0, 0, 150, 110, 0, 0, 7); g.fill(); for (const [cx, cy, r] of [[-40, 235, 27], [-15, 295, 17]]) { g.beginPath(); g.arc(cx, cy, r, 0, 7); g.fill(); g.stroke(); } g.rotate(w); T.drawProp(g, prop, 0, 25, k); }, [x + X, y, z], s)); };
  if (S.id === 'open') { puff(14, 0.0, 2.0, 0.9); puff(15, 0.95, 2.0, 0.8); }
  if (S.id === 'trash') { puff(412, 0.55, 2.7, 0.7); }
  if (S.id === 'care') puff(541, 0, 1.2, 1.6, 18);
  if (S.id === 'swap') { burst(984, -0.88, 0.3, 1.3, 0.7); burst(991, 0.41, 1.3, 1.0, 1.0); }
  if (S.id === 'timer') burst(1056, 0.35, 0.3, -0.5, 2.3);
  return out; };
