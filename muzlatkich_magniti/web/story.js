// "Muzlatkich magniti": why fridge doors have magnets instead of iron locks. 45.36 s, 1361 frames.
export const FPS = 30, TOTAL = 1361;
export const SHOTS = [
  { id: 'open', a: 0, b: 52, set: 'fac' }, { id: 'lock', a: 53, b: 104, set: 'fac' }, { id: 'rip', a: 105, b: 143, set: 'fac' }, { id: 'magnet', a: 144, b: 195, set: 'fac' }, { id: 'order', a: 196, b: 236, set: 'fac' }, { id: 'eng', a: 237, b: 299, set: 'fac' },
  { id: 'slam', a: 300, b: 374, set: 'fac' }, { id: 'cold', a: 375, b: 438, set: 'ice' }, { id: 'push', a: 439, b: 529, set: 'fac' }, { id: 'meter', a: 530, b: 585, set: 'meter' }, { id: 'laugh', a: 586, b: 628, set: 'fac' },
  { id: 'night', a: 629, b: 701, set: 'yard' }, { id: 'years', a: 702, b: 763, set: 'yard' }, { id: 'parents', a: 764, b: 810, set: 'yard' }, { id: 'hide', a: 811, b: 866, set: 'yard' }, { id: 'enter', a: 867, b: 915, set: 'yard' }, { id: 'click', a: 916, b: 945, set: 'yard' }, { id: 'trap', a: 946, b: 1020, set: 'box' },
  { id: 'magdoor', a: 1021, b: 1074, set: 'kit' }, { id: 'snap', a: 1075, b: 1120, set: 'kit' }, { id: 'hand', a: 1121, b: 1188, set: 'box' }, { id: 'burst', a: 1189, b: 1230, set: 'kit' }, { id: 'stage', a: 1231, b: 1278, set: 'stage' }, { id: 'hill', a: 1279, b: 1318, set: 'hill' }, { id: 'end', a: 1319, b: 1360, set: 'hill' } ];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const easeOut = (t) => 1 - Math.pow(1 - clamp(t), 3);
const back = (t, s = 1.7) => { t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1; };
const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
const ramp = (f, a, b) => clamp((f - a) / (b - a));
const rng = (s) => () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };



const mixC = (a, b, t) => '#' + [1, 3, 5].map((i) => Math.round(lerp(parseInt(a.slice(i, i + 2), 16), parseInt(b.slice(i, i + 2), 16), t)).toString(16).padStart(2, '0')).join('');
const BASE = { az: 62, el: 52, sky: '#e6ecff', ground: '#b08a86', hemi: 1.7, sun: '#fff0d2', sunI: 1.8, fog: '#d8ecff', fogNear: 24, fogFar: 90, skyTop: '#3f8fe8', skyHor: '#cfeaff', sat: 1.22, vig: 0.42, shadowExt: 7, bloom: 0.4, ao: 0.5, rim: 0.14 };
const DAY = { ...BASE, ground: '#9ab070', fogNear: 40, fogFar: 160 }, NIGHT = { ...BASE, sky: '#7f8cf0', ground: '#3a3a78', hemi: 1.05, sun: '#a9bcff', sunI: 1.1, fog: '#2a2f6e', fogNear: 10, fogFar: 60, skyTop: '#10143c', skyHor: '#3d4596', vig: 0.6, az: 40, el: 48 };
const mixL = (a, b, t) => { const o = { ...a }; for (const k in a) o[k] = typeof a[k] === 'string' ? mixC(a[k], b[k], t) : lerp(a[k], b[k], t); return o; };
const dayT = (f) => 0.5 - 0.5 * Math.cos((f - 702) / 20.7 * 6.283);
export const lightFor = (S, f) => {
  if (S.set === 'yard') { if (S.id === 'years') return mixL(NIGHT, DAY, dayT(f)); if (S.id === 'night' || S.id === 'parents') { const k = S.id === 'night' ? Math.max(0, 1 - Math.abs(f - 630) / 3, 0.8 * (1 - Math.abs(f - 668) / 4)) : 0; return k > 0 ? mixL(NIGHT, { ...NIGHT, hemi: 2.4, sky: '#dfe6ff', skyHor: '#a8b4ff', skyTop: '#6a78d8' }, k) : NIGHT; } return S.id === 'click' ? { ...DAY, vig: 0.65, gain: '#e6ecff' } : DAY; }
  if (S.set === 'box') return S.id === 'trap' ? { ...BASE, sky: '#5f74d8', ground: '#2a2f70', hemi: 1.0, sun: '#8fa4ff', sunI: 0.5, az: 90, el: 25, vig: 0.75, fogNear: 50, fogFar: 200 } : { ...BASE, sky: mixC('#a8b0ea', '#fff0d0', ramp(f, 1150, 1186)), ground: '#7a6a80', hemi: lerp(1.25, 1.9, ramp(f, 1150, 1186)), sunI: 0.9, az: 60, el: 25, vig: 0.5 };
  if (S.set === 'ice') return { ...BASE, sky: '#e6f4ff', ground: '#9ac4ea', sun: '#ffffff', sunI: 1.3, vig: 0.4 };
  if (S.set === 'meter') return { ...BASE, sky: '#e4d4ff', ground: '#8a5a9a', shadowExt: 5, vig: 0.5 };
  if (S.set === 'hill') return { ...DAY, shadowExt: 10, fogFar: 200, az: 75 };
  if (S.set === 'stage') return { ...BASE, fogNear: 60, fogFar: 200, sky: '#fff4dc', ground: '#5aa0b0', bloom: 0.7 };
  return { ...BASE, ...(S.id === 'magnet' ? { vig: 0.6, gain: '#fff4de' } : {}), ...(S.id === 'laugh' ? { gain: '#fff0dc' } : {}) }; };
export const worldAt = (f) => ({});
const K = (f, pos, look, fov, roll = 0) => ({ f, pos, look, fov, roll });
const at = (x, ks) => ks.map((k) => ({ ...k, pos: [k.pos[0] + x, k.pos[1], k.pos[2]], look: [k.look[0] + x, k.look[1], k.look[2]] }));
const CAMS = {
  open: [K(0, [0.2, 1.25, 4.4], [-0.3, 1.25, 0.3], 47, -8), K(14, [0.05, 1.3, 4.9], [-0.3, 1.2, 0.3], 48, -3), K(52, [-0.4, 1.45, 5.2], [-0.27, 1.2, 0.3], 48, 2)],
  lock: [K(53, [1.15, 1.6, 2.4], [0.42, 1.25, 0.1], 42, 5), K(104, [0.2, 1.15, 1.9], [0.48, 1.27, 0.1], 42, -4)],
  rip: [K(105, [-0.1, 1.2, 5.1], [0.42, 1.25, 0.3], 49, 3), K(143, [0.3, 1.35, 5.5], [0.42, 1.25, 0.3], 49, -3)],
  magnet: [K(144, [0.5, 1.6, 4.6], [0.12, 1.5, 1.4], 42, 4), K(195, [0.05, 1.65, 3.9], [0.15, 1.6, 1.4], 42, -2)],
  order: [K(196, [0.7, 1.35, 5.7], [0.14, 1.2, 0.4], 50, -4), K(236, [1.1, 1.5, 5.7], [0.12, 1.2, 0.4], 50, 2)],
  eng: [K(237, [0.5, 1.35, 5.9], [0, 1.2, 0.8], 50, 4), K(299, [-0.2, 1.45, 5.2], [0, 1.25, 0.8], 50, -2)],
  slam: [K(300, [-0.5, 1.35, 5.7], [0.18, 1.15, 0.2], 50, -3), K(374, [0.6, 1.35, 5.3], [0.36, 1.2, 0.2], 50, 2)],
  cold: at(100, [K(375, [0.4, 1.4, 3.6], [0.05, 1.2, 0], 50, 5), K(438, [-0.2, 1.7, 4.9], [0.08, 1.35, 0], 50, -2)]),
  push: [K(439, [0.8, 1.3, 5.6], [0.33, 1.15, 0.2], 49, 3), K(500, [0.5, 1.35, 5.4], [0.34, 1.15, 0.2], 49, 0), K(529, [0.2, 1.5, 6.1], [0.2, 1.0, 0.5], 51, -4)],
  meter: at(300, [K(530, [0.7, 1.9, 2.9], [0.1, 1.85, -0.8], 50, -5), K(552, [0.1, 1.75, 4.4], [-0.05, 1.6, -0.6], 50, -2), K(585, [-0.2, 1.6, 4.8], [-0.05, 1.55, -0.6], 50, 3)]),
  laugh: [K(586, [0.4, 1.35, 5.8], [0, 1.2, 1.0], 48, -4), K(628, [-0.2, 1.45, 5.3], [0, 1.3, 1.0], 48, 3)],
  night: at(400, [K(629, [-0.7, 1.0, 6.4], [0.1, 1.7, -0.6], 52, -4), K(701, [0.25, 1.25, 3.6], [0.1, 1.2, -0.6], 48, 2)]),
  years: at(400, [K(702, [0.4, 1.3, 4.9], [0, 1.8, -0.6], 54, 2), K(763, [-0.3, 1.4, 5.7], [0, 1.95, -0.6], 54, -2)]),
  parents: at(400, [K(764, [0.6, 0.8, 5.4], [0.05, 1.15, 0.6], 48, 3), K(810, [0.35, 0.75, 4.4], [0.1, 1.05, 0.6], 48, -2)]),
  hide: at(400, [K(811, [-1.2, 1.2, 5.0], [-1.0, 1.05, 0], 52, -4), K(866, [-0.5, 1.3, 4.8], [-0.45, 1.05, 0], 52, 2)]),
  enter: at(400, [K(867, [-0.6, 1.1, 4.2], [-0.12, 1.0, -0.4], 48, 3), K(915, [0.2, 1.2, 3.7], [0.0, 1.1, -0.4], 48, -2)]),
  click: at(400, [K(916, [1.05, 1.45, 1.6], [0.42, 1.12, -0.5], 42, 5), K(945, [0.55, 1.2, 1.15], [0.45, 1.14, -0.5], 42, -3)]),
  trap: at(200, [K(946, [0.25, 1.25, 2.5], [0, 1.0, -0.2], 46, -5), K(1020, [-0.1, 0.95, 1.95], [0, 0.88, -0.2], 46, 4)]),
  magdoor: at(500, [K(1021, [0.7, 1.35, 5.7], [0.18, 1.2, 0], 50, 4), K(1074, [0.3, 1.4, 5.1], [0.36, 1.2, 0], 50, -2)]),
  snap: at(500, [K(1075, [1.2, 1.6, 1.75], [0.42, 1.25, -0.4], 44, -5), K(1120, [0.45, 1.3, 1.95], [0.4, 1.25, -0.4], 44, 3)]),
  hand: at(200, [K(1121, [-0.25, 1.15, 2.6], [0, 0.95, -0.2], 46, 4), K(1160, [0, 1.05, 2.2], [0.02, 0.92, -0.2], 46, 0), K(1188, [0.1, 1.0, 1.9], [0.08, 0.92, -0.2], 46, -4)]),
  burst: at(500, [K(1189, [0.3, 1.0, 4.9], [0.0, 1.1, 0], 48, -6), K(1212, [-0.1, 1.3, 5.9], [0.0, 1.2, 0], 50, 0), K(1230, [-0.2, 1.35, 6.2], [0.0, 1.2, 0], 50, 2)]),
  stage: at(600, [K(1231, [0.6, 1.5, 3.4], [0, 1.5, 0], 50, 6), K(1278, [-0.4, 1.7, 5.0], [0, 1.6, 0], 50, -4)]),
  hill: at(700, [K(1279, [0.6, 1.4, 4.2], [0, 1.5, -2], 54, -4), K(1318, [-0.4, 4.4, 7.0], [0, 1.9, -4], 54, 2)]),
  end: at(700, [K(1319, [0.4, 1.2, 7.2], [0, 1.35, 2], 50, 4), K(1360, [-0.1, 1.35, 6.5], [0, 1.4, 2], 50, -2)]) };
const FOCUS = { magnet: [0, 1.5, 1.4], eng: [0, 1, 0.8], laugh: [0, 1, 1.1], lock: [0.45, 1.2, 0.2], cold: [100, 1, 0.3], meter: [300, 1.5, -0.4], stage: [600, 1.5, 0], hill: [700, 1, -2], end: [700, 1, 2] };
const F0 = { fac: [0, 1, 0.3], yard: [400, 1, 0], box: [200, 1, -0.1], kit: [500, 1, 0], ice: [100, 1, 0], hill: [700, 1, 0] };
const KICKS = [{ f: 68, a: 0.03 }, { f: 88, a: 0.03 }, { f: 124, a: 0.05 }, { f: 262, a: 0.02 }, { f: 359, a: 0.05 }, { f: 506, a: 0.03 }, { f: 630, a: 0.02 }, { f: 915, a: 0.03 }, { f: 936, a: 0.03 }, { f: 962, a: 0.015 }, { f: 978, a: 0.015 }, { f: 994, a: 0.015 }, { f: 1064, a: 0.03 }, { f: 1084, a: 0.02 }, { f: 1190, a: 0.04 }];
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
  c.flash = Math.max(0, ...SHOTS.slice(1).map((s) => (f >= s.a && f < s.a + 2 ? 0.07 * (1 - (f - s.a) / 2) : 0)));
  const F = FOCUS[S.id] || F0[S.set]; c.F = F; c.shadowAt = [F[0], 0, F[2]]; return c; };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f); return { focus: dist(C.pos, C.F), cinf: ['fac', 'kit'].includes(S.set) ? 12 : S.set === 'meter' ? 4 : 0, near: 0.12 }; };
const CAST = {
  rais: { outfit: 'suit', top: '#6a2fa0', tie: '#ffcf30', hairStyle: 'bald', hair: '#8a5230', moustache: '#8a5230' },
  mA: { outfit: 'lab', shirt: '#ffcf30', hat: 'hardhat', hatCol: '#ffc81e', glasses: 'round' }, mB: { outfit: 'lab', shirt: '#ff8fb0', hat: 'hardhat', hatCol: '#ffffff', hairStyle: 'long', hair: '#7a3d20' }, mC: { outfit: 'overalls', top: '#ff9a3a', pants: '#2f6fb0', hat: 'hardhat', hatCol: '#ff6a3a', goatee: '#2b1d18' },
  ota: { outfit: 'trench', top: '#8a6a48', shirt: '#dfe8f2', hairStyle: 'hair', hair: '#2a211e' }, ona: { outfit: 'dress', top: '#c2405f', hairStyle: 'bun', hair: '#5a2f1c' },
  tim: { kid: true, outfit: 'tee', top: '#ffc22e', pants: '#2f6fd0', hairStyle: 'spiky', hair: '#e0702a' }, nora: { kid: true, outfit: 'dress', top: '#ff6f9c', hairStyle: 'pigtails', hair: '#6a3a1e' }, sam: { kid: true, outfit: 'overalls', top: '#eaf4ff', pants: '#35a35a', hairStyle: 'curly', hair: '#3a261c' }, lia: { kid: true, outfit: 'hoodie', top: '#28b5c8', hairStyle: 'long', hair: '#f0b84a' },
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


const KS = 0.8;
export const actorsAt = (f, T) => {
  const S = shotAt(f), out = [];
  const A = (who, opts, pos, extra = {}) => { const o = { blink: blinkAt(f, who.length * 7 + who.charCodeAt(0)), ...opts }, cy = extra.cy ?? 975;
    out.push({ key: who + JSON.stringify(o) + (extra.pk || ''), draw: (p) => { const g = p.g; g.save(); g.translate(300, cy); g.scale(CS, CS); T.rick(g, CAST[who], o); if (extra.post) extra.post(g); g.restore(); }, x: pos[0], y: pos[1], z: pos[2], ground: extra.g0 ?? 0, ...(CAST[who].kid ? { s: KS } : {}), ...extra }); };
  const bob = (k = 0, w = 0.4) => Math.abs(Math.sin(f * w + k)), osc = (w, k = 0) => r1(0.5 + 0.5 * Math.sin(f * w + k));
  const two = (a, b, w, k = 0) => ({ a, b, t: osc(w, k) });
  const NT = '#8f98d8';
  switch (S.id) {
    case 'open': A('rais', { expr: f < 24 ? 'shock' : 'stern', L: f < 24 ? 'wave' : 'hip', R: f < 24 ? 'up' : 'holdUp', propR: 'crowbar', look: 0.9, headTilt: tilt(f, 5, 0.5) }, [-0.98, 0, 0.7]); break;
    case 'rip': { const pull = f < 124; A('rais', { expr: pull ? 'pain' : 'laugh', ...(pull ? { L: 'holdUp', R: 'hang', propL: 'crowbar' } : { L: 'wave', propL: 'crowbar', R: 'up' }), look: pull ? -0.9 : -0.3, headTilt: r1(pull ? 9 + 4 * Math.sin(f * 1.4) : -8), squash: pull ? r1(0.4 * Math.sin(f * 1.6)) / 10 : 0 }, [pull ? 1.12 + 0.03 * Math.sin(f * 1.6) : lerp(1.12, 1.22, ramp(f, 124, 130)), pull ? 0 : 0.18 * Math.sin(Math.min(1, ramp(f, 124, 136)) * Math.PI), 0.75], { roll: pull ? -0.14 : -0.05 }); break; }
    case 'magnet': A('rais', { expr: f < 176 ? 'proud' : 'sly', L: 'hip', R: two('holdUp', 'wave', 0.18), propR: 'magnet', look: 0.8, headTilt: tilt(f, 5, 0.2), talk: 0 }, [0, 0, 1.4], { pk: 'g' }); break;
    case 'order': A('rais', { expr: 'stern', L: two('point', 'wave', 0.45), R: 'hip', look: -0.8, talk: talk(f, 198, 232), headTilt: tilt(f, 6, 0.35) }, [1.02, 0, 1.0]); break;
    case 'eng': { const j = f >= 262; [['mA', -0.74, 0.6], ['mC', 0.74, 0.55], ['mB', 0, 1.1]].forEach(([w, x, z], k) => A(w, { expr: f < 258 + k * 4 ? 'think' : k === 1 ? 'nervous' : 'shock', ...(f < 258 + k * 4 ? { L: 'hip', R: 'chin' } : k === 0 ? { L: 'wave', R: 'wave' } : k === 1 ? { ...mo('Shrugging', (f - 262) * 1.1) } : { L: 'up', R: 'up' }), look: f < 258 ? tilt(f, 1, 0.25, k) : 0, headTilt: tilt(f, 6, 0.3, k * 2) }, [x, j ? 0.16 * Math.max(0, Math.sin((f - 258 - k * 4) / 9 * Math.PI)) * (f < 268 + k * 4 ? 1 : 0) : 0, z])); break; }
    case 'slam': A('mC', { expr: f < 359 ? 'stern' : 'proud', ...(f < 359 ? { L: f > 330 ? 'point' : 'wave', R: 'hip' } : { L: 'thumb', R: 'hip' }), look: -0.8, headTilt: tilt(f, 5, 0.25) }, [1.08, 0, 0.95]); break;
    case 'push': { const t = smooth(ramp(f, 428, 474)), hit = f >= 506; A('mA', { expr: hit ? 'shock' : f < 474 ? 'smile' : 'sly', ...(t < 1 ? run(f, -1) : {}), ...(hit ? { L: 'up', R: 'up' } : f > 480 ? { L: f > 494 ? 'point' : two('wave', 'point', 0.4), R: 'hip' } : {}), look: -0.8, headTilt: tilt(f, 6, hit ? 0.7 : 0.25) }, [lerp(2.4, 1.05, t), hit ? 0.2 * Math.sin(ramp(f, 506, 516) * Math.PI) : 0, 0.95]); break; }
    case 'meter': A('mB', { expr: f < 556 ? 'panic' : 'dizzy', ...flap(f), look: 0.8, headTilt: tilt(f, 8, 0.55) }, [299.25, 0.07 * bob(0, 0.6), 0.45]); if (f >= 556) { globalThis.SPIN = -f * 0.35; out[out.length - 1].key += f; } break;
    case 'laugh': { A('rais', { expr: f < 604 ? 'stern' : 'smugsmile', L: 'cross', R: 'hip', look: tilt(f, 1, 0.2), headTilt: tilt(f, 3, 0.2) }, [0, 0, 1.2]); [['mA', -0.8, 0.9, 'R'], ['mB', 0.8, 0.9, 'L'], ['mC', -0.38, -0.2, 'R']].forEach(([w, x, z, h], k) => A(w, { expr: 'laugh', [h]: 'point', [h === 'R' ? 'L' : 'R']: k === 1 ? 'mouth' : 'up', headTilt: r1(8 * Math.sin(f * 0.6 + k * 2)), squash: r1(0.35 * Math.sin(f * 0.9 + k)) / 10 }, [x, 0.06 * bob(k, 0.45), z])); break; }
    case 'parents': [['ona', -0.62, 0.35, 'sad'], ['ota', 0.72, 0.1, 'nervous']].forEach(([w, x, z, e], k) => A(w, { expr: Math.floor((f - 764) / 12) % 2 === k ? e : 'panic', [k ? 'R' : 'L']: 'mouth', [k ? 'L' : 'R']: two('holdUp', 'point', 0.11, k * 2), ['prop' + (k ? 'L' : 'R')]: null, look: tilt(f, 1, 0.13, k * 2), headTilt: tilt(f, 6, 0.16, k) }, [400 + x, 0, z], { tint: '#a9b0ea' })); break;
    case 'hide': { const eyes = (g) => { for (const s of [-1, 1]) { T.arm(g, [s * 54, -293], [s * 118, -330], [s * 36, -412]); T.drawProp(g, 'palm', s * 36, -408, 0.85); } };
      A('sam', { expr: 'beam', ...{ L: { mo: [[4, 4], [2, 2]] }, R: { mo: [[4, 4], [2, 2]] } }, headTilt: tilt(f, 5, 0.3) }, [398.95, 0.02 * bob(), 1.75], { pk: 'e', post: eyes });
      [['tim', 0, 1], ['nora', 9, 0.4], ['lia', 4, -0.5]].forEach(([w, d, z], k) => { const t = ramp(f, 811 + d, 862 + d); A(w, { expr: k === 1 ? 'laugh' : 'beam', ...run(f * 1.25, 1, k), ...(k === 1 ? flap(f, k) : {}), headTilt: tilt(f, 6, 0.5, k) }, [lerp(399.0, 401.3, t) - k * 0.12, 0.08 * bob(k, 0.5), 0.35 + z * 0.5], {}); }); break; }
    case 'enter': { const t = smooth(ramp(f, 860, 893)), in_ = f > 884; if (f < 916) A('tim', { expr: in_ ? 'smugsmile' : 'beam', ...(t < 1 ? run(f, 1) : { L: 'mouth', R: 'hang' }), look: in_ ? -0.5 : 0.6, headTilt: tilt(f, 5, 0.4) }, [lerp(398.75, 400.02, Math.min(1, t * 1.25)), (t > 0.72 ? 0.2 : 0.2 * smooth(ramp(t, 0.5, 0.72))) + 0.04 * bob() * (1 - t), lerp(0.75, -0.95, smooth(ramp(t, 0.42, 1)))], { g0: t > 0.72 ? 0.2 : 0, s: 0.78 }); break; }
    case 'trap': { const ph = (f - 946) % 16, p = Math.max(0, 1 - Math.abs(ph - 4) / 4), z = 0.1 * p; A('tim', { expr: f < 966 ? 'shock' : f < 990 ? 'panic' : 'nervous', L: { mo: [[4, 4], [2, 2]] }, R: { mo: [[4, 4], [2, 2]] }, headTilt: tilt(f, 5, 0.35), look: f > 990 ? tilt(f, 1, 0.2) : 0 }, [200, 0, -0.25 + z], { tint: '#a4b0f4', pk: 'p' + Math.round(p * 6), post: (g) => { for (const s of [-1, 1]) { const d = Math.round(p * 6) / 6, hx = s * (134 - 4 * d), hy = -285 - 34 * d; T.arm(g, [s * 54, -293], [s * 128, -215], [hx, hy]); T.drawProp(g, 'palm', hx, hy, 1.1 + 0.45 * d); } } }); break; }
    case 'magdoor': A('rais', { expr: f < 1064 ? 'smile' : 'proud', ...(f < 1064 ? { L: 'point', R: 'hip' } : { L: 'thumb', R: 'hip' }), look: -0.8, talk: talk(f, 1024, 1060), headTilt: tilt(f, 5, 0.25) }, [501.02, 0, 0.7]); break;
    case 'hand': { const u = smooth(ramp(f, 1138, 1156)), h = smooth(ramp(f, 1170, 1184)), q = Math.round(u * 8) / 8, w = Math.round(h * 8) / 8; A('tim', { expr: f < 1150 ? 'smile' : f < 1174 ? 'grin' : 'laugh', L: 'hip', R: { mo: [[4, 4], [2, 2]] }, look: f < 1170 ? 0.7 : 0, headTilt: tilt(f, 5, 0.25) }, [200 - 0.02, 0, -0.25], { tint: mixC('#c8d0ff', '#ffffff', ramp(f, 1150, 1186)), pk: 'h' + q + w, post: (g) => { const hx = 74 + 34 * q + 6 * w, hy = -140 - 200 * q - 10 * w; T.arm(g, [54, -293], [126 + 10 * q, -200 - 60 * q], [hx, hy]); T.drawProp(g, 'palm', hx, hy, 1.05 + 0.75 * w); } }); break; }
    case 'burst': { const t = ramp(f, 1190, 1208), y = 0.95 * Math.sin(t * Math.PI); A('tim', { expr: 'laugh', L: 'up', R: 'up', headTilt: tilt(f, 7, 0.5) }, [500 - 0.02, t < 1 ? 0.2 * (1 - t) + y * 0.7 : 0.14 * bob(0, 0.42), lerp(-0.8, 2.0, easeOut(t))]);
      A('ona', { expr: 'laugh', ...flap(f, 0), headTilt: tilt(f, 5, 0.35) }, [499.22, 0.08 * bob(1), 1.75]); A('ota', { expr: 'beam', ...mo('Standing_Clap', f * 1.3), headTilt: tilt(f, 5, 0.35, 1) }, [500.8, 0.06 * bob(2), 1.35]); break; }
    case 'hill': [['tim', -0.6, 0.9, 0], ['nora', 0.75, 1.0, 3], ['sam', -1.5, -1.0, 6], ['lia', 1.6, -1.2, 8]].forEach(([w, x, z, d], k) => { const t = ramp(f, 1283 + d, 1297 + d); A(w, { expr: k % 2 ? 'laugh' : 'beam', ...flap(f, k), headTilt: tilt(f, 7, 0.45, k) }, [700 + x, 0.5 * Math.sin(t * Math.PI) + (t >= 1 ? 0.16 * bob(k, 0.4) : 0), z + (1 - t) * -1.2], { s: KS * Math.max(0.05, Math.min(1, t * 2)) }); }); break;
    case 'end': { A('rais', { expr: f < 1338 ? 'proud' : 'bliss', L: 'up', R: two('wave', 'up', 0.4), propR: 'magnet', headTilt: tilt(f, 5, 0.3) }, [700, 0.06 * bob(), 2.0]);
      [['mA', -0.8, 1.2], ['mB', 0.8, 1.2]].forEach(([w, x, z], k) => A(w, { expr: 'laugh', ...mo('Standing_Clap', f * 1.4 + k * 9), headTilt: tilt(f, 6, 0.4, k) }, [700 + x, 0.08 * bob(k), z]));
      [['tim', -0.55, 2.7, 0], ['nora', 0.55, 2.7, 1.5]].forEach(([w, x, z, k]) => A(w, { expr: 'laugh', ...flap(f, k > 1 ? 1 : 0), headTilt: tilt(f, 7, 0.45, k) }, [700 + x, 0.2 * bob(k, 0.42), z])); break; }
  }
  return out; };
const q2 = (x) => Math.round(x * 100) / 100;
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
export const fxAt = (f, T) => { const S = shotAt(f), out = [];
  const puff = (a, x, z, s = 1, n = 16, y = 0) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('puff' + t, (p) => { p.g.translate(150, 560); p.g.scale(1.4, 1.4); T.fxPuff(p, t); }, [x, y, z], s)); };
  const burst = (a, x, y, z, s, n = 10) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('b' + t, (p) => { const g = p.g; g.translate(300, 700); g.lineJoin = 'round'; for (let i = 0; i < 12; i++) { const a = i * 0.5236 + 0.2, L = (i % 2 ? 190 : 265) * (0.55 + 0.45 * t), q = 60 + 150 * t * t, w = 0.13 * (1 - t); if (q >= L) continue; g.beginPath(); g.moveTo(Math.cos(a) * L, Math.sin(a) * L); g.lineTo(Math.cos(a - w) * q, Math.sin(a - w) * q); g.lineTo(Math.cos(a + w) * q, Math.sin(a + w) * q); g.closePath(); g.lineWidth = 7; g.strokeStyle = '#2b1f1c'; g.stroke(); g.fillStyle = i % 2 ? '#ffffff' : '#ffe45c'; g.fill(); } }, [x, y, z], s)); };

  if (S.id === 'open') for (const t of [0, 13, 26, 39]) puff(t, 0.62 - (t % 2) * 1.2, 0.35, 0.7, 13, 0.2 + (t % 3) * 0.5);
  if (S.id === 'lock') for (const t of [68, 88]) burst(t, 0.42, 0.95, 0.75, 0.75, 10);
  if (S.id === 'rip') { burst(124, 0.3, 0.75, 0.5, 1.3, 11); puff(124, 0.45, 0.5, 1.0, 16, 0.6); }
  if (S.id === 'slam') { burst(359, 0.42, 0.85, 0.5, 1.1, 10); puff(359, 0.6, 0.5, 0.8, 16, 0.2); }
  if (S.id === 'push') { burst(506, -0.1, 0.75, 0.8, 1.2, 9); puff(515, 0.3, 1.4, 1.1); puff(521, -0.6, 1.7, 1.0); }
  if (S.id === 'click') burst(936, 400.5, 0.82, -0.25, 0.7, 9);
  if (S.id === 'hide') for (let i = 0; i < 8; i++) puff(815 + i * 6, lerp(399.2, 401.8, i / 8), 0.8 - (i % 3) * 0.5, 0.55);
  if (S.id === 'magdoor') burst(1064, 500.42, 0.85, 0.1, 0.9, 10);
  if (S.id === 'snap') burst(1084, 500.44, 0.92, 0.05, 0.6, 9);
  if (S.id === 'burst') { puff(1190, 499.6, 0.6, 1.0); puff(1191, 500.5, 0.6, 1.0); }
  return out; };
