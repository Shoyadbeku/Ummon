// "Oq choyshab": why hotels switched to white sheets. 39.68 s, 1191 frames. Word starts (frames) come from transcribe.py
export const FPS = 30, TOTAL = 1191;
export const SHOTS = [
  { id: 'hook', a: 0, b: 64, set: 'ext' }, { id: 'cut', a: 65, b: 115, set: 'cut' }, { id: 'throw', a: 116, b: 166, set: 'ext' }, { id: 'drop', a: 167, b: 219, set: 'room' }, { id: 'order', a: 220, b: 244, set: 'room' },
  { id: 'staff', a: 245, b: 297, set: 'wash' }, { id: 'panic', a: 298, b: 333, set: 'wash' }, { id: 'hidden', a: 334, b: 409, set: 'roof' }, { id: 'white', a: 410, b: 447, set: 'room' }, { id: 'drip', a: 448, b: 497, set: 'macro' },
  { id: 'stain', a: 498, b: 525, set: 'macro' }, { id: 'cost', a: 526, b: 578, set: 'wash' }, { id: 'smug', a: 579, b: 620, set: 'roof' }, { id: 'city', a: 621, b: 700, set: 'city' }, { id: 'door', a: 701, b: 763, set: 'room' },
  { id: 'mind', a: 764, b: 829, set: 'mind' }, { id: 'luxe', a: 830, b: 867, set: 'room' }, { id: 'sort', a: 868, b: 921, set: 'wash' }, { id: 'nosort', a: 922, b: 975, set: 'wash' }, { id: 'load', a: 976, b: 1040, set: 'wash' },
  { id: 'spin', a: 1041, b: 1096, set: 'wash' }, { id: 'millions', a: 1097, b: 1152, set: 'money' }, { id: 'end', a: 1153, b: 1190, set: 'money' } ];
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

const LIT = {
  ext: { fogNear: 60, fogFar: 260, fog: '#cfe4ff', shadowExt: 13, az: 70, sunI: 1.9, skyTop: '#2f86ea', skyHor: '#cfeaff' }, cut: { hemi: 2.5, sky: '#ffffff', ground: '#d8b8a8',  fogNear: 60, fogFar: 260, fog: '#cfe4ff', shadowExt: 9, az: 75, el: 40, skyTop: '#2f86ea', skyHor: '#cfeaff' },
  room: { sun: '#ffe6c0', az: 62, el: 58, shadowExt: 6 }, wash: { az: 64, el: 60, shadowExt: 7, sun: '#fff4e0' }, roof: { fogNear: 30, fogFar: 140, fog: '#d8ecff', az: 60, el: 48, sunI: 1.9, shadowExt: 6, skyTop: '#3a94f0', skyHor: '#d8f0ff' },
  macro: { fogNear: 60, fogFar: 200, az: 130, el: 52, shadowExt: 6, ao: 0.3, hemi: 1.55, sunI: 1.5 }, city: { fogNear: 26, fogFar: 90, fog: '#cfe8ff', az: 55, el: 44, shadowExt: 13, sunI: 1.9, skyTop: '#3a94f0', skyHor: '#d8f0ff' },
  mind: { fogNear: 60, fogFar: 200, az: 70, bloom: 0.8 }, money: { sun: '#ffe6a8', az: 66, el: 55, shadowExt: 7, bloom: 0.7 } };
export const lightFor = (S, f) => ({ ...BASE, fog: '#eaf4ff', fogNear: 22, fogFar: 90, ...LIT[S.set],
  ...(S.id === 'panic' ? { sky: '#ffb0b8', gain: '#ffdcdc', vig: 0.7 } : {}), ...(S.id === 'smug' ? { skyTop: '#6a3fd0', skyHor: '#ffb878', sun: '#ffe2c0', sky: '#efe4ff', fog: '#ffc8a0', fogNear: 14, fogFar: 60, vig: 0.55 } : {}),
  ...(S.id === 'luxe' ? { sun: '#ffe6bc', gain: '#fffaf0', bloom: 0.9, vig: 0.55 } : {}), ...(S.id === 'stain' ? { vig: 0.6 } : {}) });
export const worldAt = (f) => ({ });
const CAMS = {
  hook: [ { f: 0, pos: [99.8, 1.35, 8.55], look: [100.05, 1.3, 6], fov: 48, roll: -7 }, { f: 16, pos: [99.9, 1.3, 8.6], look: [100, 1.4, 6], fov: 46, roll: -2 }, { f: 64, pos: [100.4, 1.5, 15.5], look: [100, 4.2, 0], fov: 60, roll: 2 } ],
  cut: [ { f: 65, pos: [200.1, 3.1, 3.2], look: [200.1, 2.75, -0.8], fov: 50, roll: 4 }, { f: 82, pos: [200, 3.4, 5.0], look: [200, 3.2, -0.8], fov: 54, roll: 0 }, { f: 115, pos: [199.6, 4.4, 11.6], look: [200, 4.3, -0.8], fov: 52, roll: -2 } ],
  throw: [ { f: 116, pos: [100.9, 1.0, 9.6], look: [100, 4.3, 0], fov: 60, roll: -5 }, { f: 166, pos: [99.7, 1.3, 11.4], look: [100, 3.9, 0], fov: 60, roll: 3 } ],
  drop: [ { f: 167, pos: [-0.8, 1.7, 5.6], look: [0.1, 1.15, 0], fov: 50, roll: -4 }, { f: 190, pos: [-0.15, 1.8, 6.0], look: [-0.05, 1.3, 0], fov: 50, roll: 0 }, { f: 219, pos: [-0.05, 1.85, 5.9], look: [0, 1.0, 0], fov: 50, roll: 1 } ],
  order: [ { f: 220, pos: [0.25, 1.35, 4.9], look: [0, 1.35, 1.6], fov: 50, roll: 4 }, { f: 244, pos: [-0.1, 1.4, 4.3], look: [0, 1.38, 1.6], fov: 50, roll: -2 } ],
  staff: [ { f: 245, pos: [300.5, 1.2, 7.3], look: [300, 1.3, 0.6], fov: 50, roll: 3 }, { f: 297, pos: [299.9, 1.4, 7.0], look: [300, 1.5, 0.6], fov: 51, roll: -2 } ],
  panic: [ { f: 298, pos: [300, 1.2, 4.9], look: [300, 1.35, 1.6], fov: 54, roll: -6 }, { f: 333, pos: [300.1, 1.4, 4.1], look: [300, 1.42, 1.6], fov: 52, roll: 5 } ],
  hidden: [ { f: 334, pos: [399.4, 1.5, 5.6], look: [400, 1.45, 0], fov: 46, roll: -3 }, { f: 366, pos: [399.95, 1.55, 4.3], look: [400, 1.5, 0], fov: 46, roll: 0 }, { f: 409, pos: [400.4, 1.45, 4.7], look: [400.05, 1.4, 0], fov: 46, roll: 2 } ],
  white: [ { f: 410, pos: [0.6, 1.6, 5.4], look: [0.1, 1.1, 0.4], fov: 48, roll: 3 }, { f: 447, pos: [0, 1.45, 4.3], look: [-0.15, 1.15, 0.4], fov: 46, roll: -1 } ],
  drip: [ { f: 448, pos: [500.2, 2.6, 6.6], look: [499.9, 2.5, 0], fov: 47, roll: -4 }, { f: 469, pos: [499.6, 2.3, 5.6], look: [499.75, 2.1, 0], fov: 47, roll: 0 }, { f: 484, pos: [499.9, 1.5, 4.7], look: [499.95, 0.6, 0], fov: 50, roll: 2 }, { f: 497, pos: [500, 1.9, 4.8], look: [500, 0.35, 0], fov: 52, roll: 1 } ],
  stain: [ { f: 498, pos: [500.3, 2.6, 4.9], look: [500, 0.85, -0.6], fov: 52, roll: 5 }, { f: 525, pos: [499.9, 2.7, 4.9], look: [500, 0.85, -0.6], fov: 52, roll: -2 } ],
  cost: [ { f: 526, pos: [299.8, 1.5, 6.9], look: [300, 1.5, 0], fov: 52, roll: -4 }, { f: 578, pos: [300.15, 1.6, 6.6], look: [300, 1.5, 0], fov: 52, roll: 2 } ],
  smug: [ { f: 579, pos: [399.6, 0.9, 4.2], look: [400.05, 1.35, 0], fov: 48, roll: 5 }, { f: 620, pos: [400.2, 1.1, 3.1], look: [400.02, 1.42, 0], fov: 46, roll: -2 } ],
  city: [ { f: 621, pos: [600, 2.6, 5.4], look: [600, 1.2, 0], fov: 50, roll: 4 }, { f: 652, pos: [600.6, 5.2, 9.0], look: [600, 0.9, 0], fov: 52, roll: 0 }, { f: 700, pos: [598.6, 8.2, 12.4], look: [600, 0.4, -0.6], fov: 54, roll: -4 } ],
  door: [ { f: 701, pos: [0.1, 1.5, 7.2], look: [0, 1.15, 0], fov: 52, roll: -3 }, { f: 763, pos: [0, 1.75, 6.3], look: [0, 1.15, 0], fov: 50, roll: 1 } ],
  mind: [ { f: 764, pos: [700.4, 1.4, 5.2], look: [700, 1.75, 0], fov: 52, roll: 4 }, { f: 829, pos: [699.8, 1.7, 5.9], look: [700, 1.95, 0], fov: 52, roll: -2 } ],
  luxe: [ { f: 830, pos: [-0.6, 1.5, 5.6], look: [0, 1.25, 0.4], fov: 50, roll: -3 }, { f: 867, pos: [0.3, 1.5, 4.7], look: [0, 1.25, 0.4], fov: 50, roll: 1 } ],
  sort: [ { f: 868, pos: [299.5, 1.9, 6.4], look: [300, 1.05, 1], fov: 52, roll: -3 }, { f: 921, pos: [300.4, 1.8, 5.8], look: [300, 1.05, 1], fov: 52, roll: 2 } ],
  nosort: [ { f: 922, pos: [300.4, 1.4, 6.2], look: [300, 1.25, 1], fov: 52, roll: 4 }, { f: 975, pos: [299.8, 1.3, 5.3], look: [300, 1.3, 1], fov: 52, roll: -2 } ],
  load: [ { f: 976, pos: [299.4, 1.4, 6.6], look: [300, 1.6, -0.8], fov: 52, roll: -4 }, { f: 1030, pos: [300.1, 1.5, 5.8], look: [300, 1.5, -0.8], fov: 52, roll: 2 }, { f: 1040, pos: [300.1, 1.5, 5.6], look: [300, 1.5, -0.8], fov: 50, roll: 0 } ],
  spin: [ { f: 1041, pos: [300.1, 1.6, 5.9], look: [300, 2.35, -0.8], fov: 58, roll: 3 }, { f: 1070, pos: [300.05, 1.9, 5.8], look: [300, 2.35, -0.8], fov: 58, roll: 0 }, { f: 1096, pos: [299.7, 1.6, 6.4], look: [300, 1.85, -0.8], fov: 54, roll: -3 } ],
  millions: [ { f: 1097, pos: [800.4, 1.5, 5.8], look: [800, 1.5, 0], fov: 52, roll: 5 }, { f: 1152, pos: [799.8, 1.7, 5.7], look: [800, 1.75, 0], fov: 53, roll: -3 } ],
  end: [ { f: 1153, pos: [799.7, 1.5, 6.2], look: [800, 1.95, 0], fov: 52, roll: -4 }, { f: 1172, pos: [800, 1.6, 5.6], look: [800, 1.95, 0], fov: 52, roll: 1 }, { f: 1190, pos: [800.05, 1.6, 5.0], look: [800, 1.8, 0], fov: 50, roll: -1 } ] };
const FOCUS = { hook: [100, 1.4, 6], cut: [200, 3, -0.4], throw: [100, 1.2, 4], drop: [0, 0.8, 1], order: [0, 1.3, 1.6], staff: [300, 1, 1.4], panic: [300, 1.3, 1.6], hidden: [400, 1.4, 0], white: [0, 1, 1], drip: [500, 1, 0], stain: [500, 0.4, -0.4], cost: [300, 1.2, 1.2], smug: [400, 1.3, 0], city: [600, 0, 0], door: [0, 1, 1.5], mind: [700, 1.6, 0], luxe: [0, 1, 1], sort: [300, 1, 1.4], nosort: [300, 1, 1.4], load: [300, 1.3, -0.5], spin: [300, 1.5, -0.5], millions: [800, 1.3, 0.6], end: [800, 1.3, 0.8] };
const KICKS = [{ f: 2, a: 0.03 }, { f: 118, a: 0.03 }, { f: 207, a: 0.03 }, { f: 229, a: 0.02 }, { f: 298, a: 0.03 }, { f: 312, a: 0.03 }, { f: 484, a: 0.05 }, { f: 636, a: 0.03 }, { f: 736, a: 0.015 }, { f: 930, a: 0.02 }, { f: 937, a: 0.02 }, { f: 944, a: 0.02 }, { f: 951, a: 0.02 }, { f: 1042, a: 0.035 }, { f: 1117, a: 0.03 }, { f: 1153, a: 0.02 }];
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
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 8) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 8); c.look = [c.look[0], c.look[1] + s * 2, c.look[2]]; c.roll += s * 22; } }
  c.flash = Math.max(0, ...SHOTS.slice(1).map((s) => (f >= s.a && f < s.a + 2 ? 0.07 * (1 - (f - s.a) / 2) : 0)));
  const F = FOCUS[S.id]; c.F = F; c.shadowAt = S.id === 'throw' ? [100, 2, 3] : S.id === 'cut' ? [200, 4, 0] : S.id === 'hook' ? [100, 2, 4] : [F[0], 0, F[2]]; return c; };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f); return { focus: dist(C.pos, C.F), cinf: { hook: f < 24 ? 8 * (1 - f / 24) : 0, throw: 0, cut: 0, city: 0, mind: 0 }[S.id] ?? 8, near: 0.12 }; };
const CAST = {
  boss: { outfit: 'suit', top: '#6a2fb0', tie: '#ffc62e', shirt: '#fff3df', hairStyle: 'quiff', hair: '#e4e8f2', moustache: '#8a8fa4' },
  maid: { outfit: 'maid', hat: 'maidcap', hairStyle: 'bun', hair: '#5a2a1a' }, bell: { outfit: 'bellhop', hat: 'pillbox', hair: '#2a1f24' },
  chief: { outfit: 'apron', top: '#1fa8a0', pants: '#2a4a8a', hat: 'bandana', hatCol: '#ff8a1f', moustache: '#2b1d18' }, chiefW: { outfit: 'apron', top: '#ffb02e', pants: '#7a3fa0', hairStyle: 'curly', hair: '#c4452a', glasses: 'round' },
  guest: { outfit: 'hawaii', top: '#ff9430', hat: 'straw' }, lady: { outfit: 'dress', top: '#19a89a', hairStyle: 'long', hair: '#f0c04a' }, robe: { outfit: 'robe', hairStyle: 'hair', hair: '#7a4a24' },
  g1: { outfit: 'hoodie', top: '#3f8bf0', hairStyle: 'spiky', hair: '#e07a2a' }, g2: { outfit: 'dress', top: '#e0406a', hairStyle: 'pigtails', hair: '#2a1f24' }, g3: { outfit: 'tee', top: '#ffd23f', hairStyle: 'bald', hair: '#c9a07a', beard: '#8a5a34' } };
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
  const S = shotAt(f), out = [];
  const A = (who, opts, pos, extra = {}) => { const o = { blink: blinkAt(f, who.length * 7 + (extra.sd || 0)), ...opts }, cy = extra.cy ?? 975;
    out.push({ key: who + JSON.stringify(o) + cy + (extra.pk || ''), draw: (p) => { const g = p.g; g.save(); g.translate(300, cy); g.scale(extra.cs || CS, extra.cs || CS); T.rick(g, CAST[who], o); if (extra.post) extra.post(g); g.restore(); }, x: pos[0], y: pos[1], z: pos[2], ground: extra.g0 ?? 0, ...extra }); };
  const bob = (k = 0) => Math.abs(Math.sin(f * 0.4 + k)), osc = (w, k = 0) => r1(0.5 + 0.5 * Math.sin(f * w + k));
  switch (S.id) {
    case 'hook': A('boss', { expr: f < 22 ? 'grin' : f < 44 ? 'sly' : 'proud', L: f < 26 ? 'hip' : { a: 'wave', b: 'up', t: osc(0.35) }, R: f < 14 ? { a: 'point', b: 'up', t: r1(Math.min(1, f / 12)) } : { a: 'wave', b: 'up', t: osc(0.35, 2) }, headTilt: tilt(f, 6, 0.28), talk: 0 }, [100, 0.02, 6.0]); break;
    case 'cut': { [0, 1, 2, 3].forEach((j) => [0, 1, 2].forEach((i) => { const w = ['g1', 'g2', 'g3', 'lady', 'guest', 'maid'][(i * 2 + j * 3 + 1) % 6]; if ((i + j) % 2 && !(i === 1 && j === 1)) return; if (i === 1 && j === 1) return; A(w, { expr: ['smile', 'beam', 'bliss'][(i + j) % 3], ...mo(['Happy', 'Talking', 'Happy_Idle'][(i + j) % 3], f + i * 17 + j * 9), headTilt: tilt(f, 6, 0.2, i + j) }, [200 + (i - 1) * 2.15 - 0.5, 0.21 + j * 1.85, -0.2], { s: 0.6, g0: 0.21 + j * 1.85, sd: i + j }); }));
      A('boss', { expr: f < 90 ? 'stern' : 'angry', L: 'hip', R: { a: 'point', b: 'wave', t: osc(0.4) }, look: 0.6, headTilt: tilt(f, 6, 0.3) }, [199.55, 2.06, -0.15], { s: 0.66, g0: 2.06 }); break; }
    case 'throw': A('boss', { expr: 'laugh', ...flap(f), headTilt: tilt(f, 7, 0.4) }, [100, 0.12 * bob(), 6.3]); A('maid', { expr: 'shock', L: 'mouth', R: 'wave', headTilt: tilt(f, 6, 0.3) }, [98.75, 0, 5.0]); A('bell', { expr: 'panic', ...flap(f, 1), headTilt: tilt(f, 6, 0.33, 1) }, [101.25, 0, 5.0]); break;
    case 'drop': A('boss', { expr: f < 190 ? 'stern' : f < 208 ? 'sly' : 'proud', L: 'hip', R: f < 178 ? 'point' : f < 206 ? 'up' : 'thumb', look: 0.6, headTilt: tilt(f, 5, 0.25) }, [-0.82, 0, 2.1]); break;
    case 'order': A('boss', { expr: 'stern', L: 'hip', R: { a: 'point', b: 'up', t: osc(0.6) }, talk: talk(f, 220, 243), headTilt: r1(7 * Math.sin(f * 0.4)) }, [0.05, 0, 1.9]); A('maid', { expr: 'nervous', L: 'hang', R: 'mouth' }, [-0.95, 0, 0.75]); A('bell', { expr: 'nervous', L: 'mouth', R: 'hang' }, [0.98, 0, 0.75]); break;
    case 'staff': [['maid', -1.0, 1.4], ['chief', -0.36, 2.1], ['chiefW', 0.4, 2.1], ['bell', 1.02, 1.4]].forEach(([w, x, z], k) => { const t = f > 268 + k * 5; A(w, { expr: t ? 'shock' : 'think', L: t ? 'mouth' : 'hang', R: t ? 'wave' : 'hip', look: t ? 0 : tilt(f, 1, 0.15, k), headTilt: tilt(f, 6, t ? 0.4 : 0.2, k) }, [300 + x, t ? 0.03 * bob(k) : 0, z]); }); break;
    case 'panic': A('chief', { expr: 'panic', L: { a: 'mouth', b: 'up', t: osc(0.9) }, R: { a: 'up', b: 'mouth', t: osc(0.9) }, headTilt: tilt(f, 9, 0.8) }, [299.72, 0.05 * bob(), 2.1]); A('chiefW', { expr: 'pain', ...flap(f), headTilt: tilt(f, 9, 0.7, 1) }, [300.5, 0.05 * bob(1), 1.6]); { const t = ((f - 298) % 24) / 24, s = Math.floor((f - 298) / 24) % 2 ? -1 : 1; A('maid', { expr: 'panic', ...run(f, s), L: 'up', R: 'up' }, [300 + s * lerp(-2.2, 2.2, t), 0.1 * bob(), 0.7]); } break;
    case 'hidden': A('maid', { expr: f < 371 ? 'smile' : f < 390 ? 'think' : 'beam', R: f < 390 ? { a: 'point', b: 'holdUp', t: osc(0.14) } : 'thumb', propR: f < 390 ? 'lens' : null, L: 'hip', look: 0.7, headTilt: tilt(f, 6, 0.18) }, [399.5, 0, 0.95]); break;
    case 'white': { const w = f > 430; A('guest', { expr: w ? 'nervous' : 'smile', R: w ? { a: 'holdUp', b: 'thumb', t: osc(0.9) } : 'holdUp', propR: 'mug', L: w ? 'wave' : 'hip', headTilt: tilt(f, w ? 9 : 5, w ? 0.6 : 0.22) }, [-0.32, 0, 1.75], { roll: w ? 0.05 * Math.sin(f * 0.5) : 0 }); break; }
    case 'stain': [['maid', -0.95, -1.45, 'shock'], ['chief', 0.0, -1.75, 'panic'], ['guest', 0.95, -1.45, 'nervous']].forEach(([w, x, z, e], k) => A(w, { expr: e, L: k === 1 ? 'up' : 'mouth', R: k === 1 ? 'up' : 'wave', headTilt: tilt(f, 8, 0.6, k) }, [500 + x, 0.06 * bob(k) + 0.02, z], { g0: 0.02 })); break;
    case 'cost': A('chief', { expr: f < 548 ? 'pain' : 'angry', L: { a: 'wave', b: 'up', t: osc(0.5) }, R: 'point', talk: talk(f, 548, 576), headTilt: tilt(f, 8, 0.4) }, [299.18, 0, 1.9]); A('chiefW', { expr: 'sad', L: 'hip', R: { a: 'wave', b: 'up', t: osc(0.45) }, talk: talk(f + 3, 552, 577), headTilt: tilt(f, 7, 0.36, 2) }, [300.86, 0, 1.9]); break;
    case 'smug': A('boss', { expr: f < 600 ? 'sly' : 'wink', L: 'hip', R: f < 600 ? 'chin' : 'thumb', headTilt: tilt(f, 5, 0.2) }, [400, 0, 0.2]); break;
    case 'door': { const t = smooth(ramp(f, 701, 730)); [['guest', -1], ['lady', 1]].forEach(([w, s], k) => A(w, { expr: f < 737 ? 'smile' : k ? 'beam' : 'hungry', ...(t < 1 ? mo('Walking', f * 1.6 + k * 11) : f < 737 ? {} : { L: { a: 'wave', b: 'up', t: osc(0.35, k) }, R: { a: 'up', b: 'wave', t: osc(0.35, k) } }), look: -s * 0.8, headTilt: r1(-s * 4 + 4 * Math.sin(f * 0.25)) }, [s * lerp(2.0, 0.84, t), t < 1 ? 0 : 0.05 * bob(k), lerp(3.4, 1.5, t)])); break; }
    case 'mind': A('guest', { expr: f < 789 ? 'beam' : 'bliss', L: { a: 'mouth', b: 'wave', t: osc(0.2) }, R: { a: 'wave', b: 'mouth', t: osc(0.2) }, headTilt: tilt(f, 6, 0.2) }, [700, -0.55 + 0.04 * Math.sin(f * 0.2), 1.1], { blob: false }); break;
    case 'luxe': A('robe', { pose: 'sit', expr: f < 850 ? 'proud' : 'bliss', L: 'hip', R: { a: 'thumb', b: 'wave', t: osc(0.3) }, over: ['crown', 0, -76, 1], headTilt: tilt(f, 5, 0.22) }, [-0.12, 0.16 + 0.03 * bob(), 1.32], { cy: SEAT, blob: false }); A('maid', { expr: 'smile', L: 'hold', R: 'hold', headTilt: tilt(f, 4, 0.2) }, [-1.12, 0, 0.5]); A('bell', { expr: 'beam', L: 'hold', R: 'wave', headTilt: tilt(f, 4, 0.22, 1) }, [1.12, 0, 0.5]); break;
    case 'sort': A('chief', { expr: f < 900 ? 'think' : 'dizzy', L: { a: 'point', b: 'holdUp', t: osc(0.4) }, R: { a: 'holdUp', b: 'point', t: osc(0.4) }, look: tilt(f, 1, 0.3), headTilt: tilt(f, 8, 0.35) }, [299.4, 0, 0.7]); A('chiefW', { expr: f < 900 ? 'nervous' : 'pain', ...flap(f), headTilt: tilt(f, 8, 0.4, 1) }, [300.65, 0, 0.7]); globalThis.SPIN = -f * 0.35; if (f >= 900) out[0].key += f; break;
    case 'nosort': A('chief', { expr: f < 930 ? 'shock' : 'laugh', ...(f < 930 ? { L: 'wave', R: 'wave' } : { ...mo('Joyful_Jump', (f - 930) * 1.2), ...flap(f) }), headTilt: tilt(f, 7, 0.4) }, [299.45, 0, 1.0]); A('chiefW', { expr: f < 934 ? 'shock' : 'beam', ...(f < 934 ? { L: 'wave', R: 'wave' } : { ...mo('Cheering', (f - 934) * 1.3) }), headTilt: tilt(f, 7, 0.42, 1) }, [300.58, 0, 1.0]); break;
    case 'load': [['maid', -1.12, 1.1], ['bell', 1.12, 1.1]].forEach(([w, x, z], k) => A(w, { expr: k ? 'beam' : 'laugh', L: { a: 'hang', b: 'up', t: osc(0.7, k * 3) }, R: { a: 'hang', b: 'up', t: osc(0.7, k * 3) }, headTilt: tilt(f, 7, 0.45, k) }, [300 + x, 0.04 * bob(k), z])); break;
    case 'spin': if (f >= 1041) [['chief', -1.05, 1.0], ['chiefW', 1.05, 1.0]].forEach(([w, x, z], k) => A(w, { expr: f < 1060 ? 'hungry' : k ? 'beam' : 'proud', ...(f < 1060 ? { L: k ? 'hip' : 'mouth', R: k ? 'mouth' : 'point' } : flap(f, k)), headTilt: tilt(f, 6, 0.4, k) }, [300 + x, f > 1060 ? 0.07 * bob(k) : 0, z])); break;
    case 'millions': { const j = Math.abs(Math.sin((f - 1097) * 0.19)); A('boss', { expr: f < 1141 ? 'laugh' : 'beam', L: j > 0.5 ? 'up' : 'wave', R: j > 0.5 ? 'up' : 'wave', propL: 'dollars', propR: 'dollars', headTilt: tilt(f, 7, 0.3) }, [800, 0.68 + 0.55 * j, 0.5], { blob: true, g0: 0.68 }); break; }
    case 'end': A('boss', { pose: 'sit', expr: f < 1168 ? 'proud' : 'wink', L: f < 1168 ? 'up' : 'holdUp', R: f < 1168 ? 'up' : 'thumb', propL: f < 1168 ? null : 'dollars', headTilt: tilt(f, 5, 0.25) }, [800, 0.17, 1.28], { cy: SEAT, blob: false }); break;
  }
  return out; };
const q2 = (x) => Math.round(x * 100) / 100;
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
export const fxAt = (f, T) => { const S = shotAt(f), out = [];
  const puff = (a, x, z, s = 1, n = 16, y = 0) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('puff' + t, (p) => { p.g.translate(150, 560); p.g.scale(1.4, 1.4); T.fxPuff(p, t); }, [x, y, z], s)); };
  const burst = (a, x, y, z, s, n = 10) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('b' + t, (p) => { p.g.translate(50, 450); T.fxBurst(p, t, '#ffe45c', 12, 60, 240); }, [x, y, z], s)); };
  const bubble = (a, b, x, y, z, s, prop, k = 2.6) => { if (f < a || f > b) return; const t = q2(back(ramp(f, a, a + 9))), w = q2(0.04 * Math.sin(f * 0.2)); out.push(FX('bub' + prop + t + w, (p) => { const g = p.g; g.translate(300, 500); g.scale(t, t); g.lineWidth = 9; g.strokeStyle = '#2b1f1c'; g.fillStyle = '#ffffff'; const c = [[-130, 10, 95], [-60, -90, 105], [70, -95, 110], [140, 0, 95], [60, 85, 105], [-60, 90, 100]]; for (const pass of [0, 1]) for (const [cx, cy, r] of c) { g.beginPath(); g.arc(cx, cy, pass ? r - 5 : r, 0, 7); g.fill(); if (!pass) g.stroke(); } g.beginPath(); g.ellipse(0, 0, 150, 110, 0, 0, 7); g.fill(); for (const [cx, cy, r] of [[-40, 235, 27], [-15, 295, 17]]) { g.beginPath(); g.arc(cx, cy, r, 0, 7); g.fill(); g.stroke(); } g.rotate(w); T.drawProp(g, prop, 0, 25, k); }, [x, y, z], s)); };

  if (S.id === 'hook') { puff(28, 95.4, 0.4, 2.6); puff(34, 104.6, 0.4, 2.6); }
  if (S.id === 'throw') for (let i = 0; i < 4; i++) burst(117 + i * 9, 100 + [-1.6, 0.6, 1.6, -0.5][i], [3.2, 5, 3.2, 6.6][i], 0.6, 1.2);
  if (S.id === 'drop') { puff(207, -0.95, 1.4, 1.1); puff(207, 1.5, 1.4, 1.1); puff(209, 0.3, 1.6, 0.9); }
  if (S.id === 'hidden') { burst(390, 400.55, 1.2, 0.4, 0.8); }
  if (S.id === 'nosort') [0, 1, 2, 3].forEach((i) => { puff(930 + i * 7, 300 + [-1.05, -0.35, 0.35, 1.05][i], 2.1, 0.9); burst(930 + i * 7, 300 + [-1.05, -0.35, 0.35, 1.05][i], 0.3, 2.2, 0.8); });
  if (S.id === 'spin') { puff(1056, 300.7, -0.6, 0.8, 18, 2.9); }
  if (S.id === 'end') { burst(1170, 800.7, 1.3, 1.1, 0.9); }
  return out; };
