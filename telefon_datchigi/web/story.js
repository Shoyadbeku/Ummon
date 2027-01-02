// "Telefon datchigi": why there is a tiny infrared sensor above the phone screen. Voice 32.87 s, 987 frames.
// Word starts (frames, 30 fps): smartfon 0, ekranining 50, ko'zga 100, mitti 141, infraqizil 157, yashirib 187, ko'pchilik 220, kamera 274, kuzatuv 303,
// yopishtirgich 356, lekin 407, qo'ng'iroq 437, foydali 474, qulog'ingizga 530, datchik 577, sezadi 629, ekranni 649, o'chirib 682, agar 709, yuzingiz 752, qo'ng'iroqni 853, ovozni 893, tasodifan 934, boshqa 949
export const FPS = 30, TOTAL = 987;
export const SHOTS = [
  { id: 'hook', a: 0, b: 49, set: 'lab' }, { id: 'team', a: 50, b: 99, set: 'lab' }, { id: 'tiny', a: 100, b: 156, set: 'lab' }, { id: 'ir', a: 157, b: 186, set: 'macro' }, { id: 'hide', a: 187, b: 219, set: 'lab' },
  { id: 'crowd', a: 220, b: 262, set: 'plaza' }, { id: 'cam', a: 263, b: 302, set: 'macro' }, { id: 'spy', a: 303, b: 330, set: 'spy' }, { id: 'tape1', a: 331, b: 355, set: 'plaza' }, { id: 'tape2', a: 356, b: 406, set: 'macro' },
  { id: 'ring', a: 407, b: 461, set: 'home' }, { id: 'useful', a: 462, b: 529, set: 'macro' }, { id: 'toear', a: 530, b: 576, set: 'home' }, { id: 'sense', a: 577, b: 648, set: 'macro' }, { id: 'off', a: 649, b: 708, set: 'macro' },
  { id: 'gone', a: 709, b: 751, set: 'macro' }, { id: 'cheek', a: 752, b: 832, set: 'macro' }, { id: 'gran', a: 833, b: 861, set: 'gran' }, { id: 'hang', a: 862, b: 878, set: 'macro' }, { id: 'dead', a: 879, b: 892, set: 'gran' },
  { id: 'mute', a: 893, b: 923, set: 'home' }, { id: 'dial', a: 924, b: 952, set: 'macro' }, { id: 'boss', a: 953, b: 986, set: 'boss' } ];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const back = (t, s = 1.7) => { t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1; };
const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
const ramp = (f, a, b) => clamp((f - a) / (b - a));

const BASE = { az: 118, el: 56, sky: '#dfe6ff', ground: '#a88a8a', hemi: 1.75, sun: '#fff0d2', sunI: 1.75, skyTop: '#3f80d4', skyHor: '#c3daf2', sat: 1.22, vig: 0.42, bloom: 0.5, ao: 0.5, rim: 0.12, fog: '#eaf4ff', fogNear: 60, fogFar: 260, shadowExt: 7 };
export const lightFor = (S, f) => ({ ...BASE, az: 62, ...(S.set === 'plaza' ? { shadowExt: 11, sun: '#ffe2b0', fog: '#ffd9b0' } : {}), ...(S.set === 'lab' ? { shadowExt: 8 } : {}),
  ...(S.set === 'spy' ? { sky: '#8fa4ff', ground: '#4a3a90', hemi: 1.7, sunI: 1.3, sun: '#c8d8ff', vig: 0.55 } : {}), ...(S.set === 'boss' ? { sky: '#a8b0ff', ground: '#6a4aa0', hemi: 1.3, sunI: 0.95, sun: '#ffc890', vig: 0.6, ...(f > 966 ? { gain: '#ffe2da' } : {}) } : {}),
  ...(S.id === 'ir' ? { sky: '#c8b0ff', hemi: 1.5, bloom: 0.9, vig: 0.6 } : {}), ...(S.id === 'gone' ? { gain: '#ffe6e0', vig: 0.6 } : {}), ...(S.set === 'home' ? { sun: '#ffe6c0' } : {}) });
export const worldAt = () => ({});

// ---------- motion shared by actors and props ----------
export const hookY = (f) => 6.06 + 0.42 * Math.exp(-f / 7) * Math.cos(f * 0.42) + 0.02 * Math.sin(f * 0.2);
export const hookX = (f) => 0.06 + 0.10 * Math.sin(f * 0.14) * Math.min(1, f / 10);
export const liftY = (f) => lerp(0.42, 2.9, smooth(ramp(f, 50, 92)));
const EH = [781, 796, 809, 820];
export const earAt = (f) => { let k = 0; for (const t of EH) { const d = Math.abs(f - t); k = Math.max(k, d < 7 ? 1 - Math.pow(d / 7, 1.5) : 0); } const q = ramp(f, 742, 774); return [lerp(2.1, lerp(1.0, 0.5, k), smooth(q)), lerp(2.0, 1.2 + 0.22 * Math.sin(f * 0.21), smooth(q)), lerp(0.95, 0.42, k)]; };

const CAMS = {
  hook: [ { f: 0, pos: [-0.1, 4.3, 2.75], look: [-0.1, 4.42, 0], fov: 50, roll: -6 }, { f: 9, pos: [-0.08, 4.3, 2.9], look: [-0.08, 4.4, 0], fov: 50, roll: -2 }, { f: 49, pos: [1.1, 2.5, 8.6], look: [0, 3.0, -0.8], fov: 52, roll: 2 } ],
  team: [ { f: 50, pos: [0.9, 1.0, 5.6], look: [0.05, 1.5, -0.5], fov: 52, roll: 4 }, { f: 92, pos: [0.0, 3.9, 4.6], look: [-0.25, 4.1, -0.6], fov: 50, roll: -2 }, { f: 99, pos: [-0.05, 4.0, 4.3], look: [-0.2, 4.2, -0.6], fov: 48, roll: -2 } ],
  tiny: [ { f: 100, pos: [-0.3, 1.75, 9.3], look: [0.0, 1.5, 5], fov: 47, roll: -3 }, { f: 126, pos: [0.1, 1.7, 9.0], look: [0.05, 1.48, 5], fov: 46, roll: 1 }, { f: 156, pos: [0.25, 1.62, 8.5], look: [0.15, 1.5, 5.4], fov: 43, roll: 2 } ],
  ir: [ { f: 157, pos: [700.5, 1.9, 4.4], look: [700.0, 1.55, 0], fov: 46, roll: 7 }, { f: 186, pos: [700.05, 1.6, 3.2], look: [700.0, 1.55, 0], fov: 46, roll: -2 } ],
  hide: [ { f: 187, pos: [-0.15, 4.15, 4.3], look: [-0.35, 4.15, -0.5], fov: 48, roll: -3 }, { f: 205, pos: [-0.2, 4.25, 3.9], look: [-0.38, 4.2, -0.5], fov: 48, roll: 0 }, { f: 219, pos: [-0.45, 4.3, 3.4], look: [-0.5, 4.22, -0.5], fov: 48, roll: 2 } ],
  crowd: [ { f: 220, pos: [101.0, 1.3, 8.6], look: [100.1, 1.4, 1.5], fov: 50, roll: 4 }, { f: 262, pos: [99.7, 1.45, 7.3], look: [100, 1.45, 1.5], fov: 50, roll: -3 } ],
  cam: [ { f: 263, pos: [700.3, 1.5, 5.0], look: [700, 1.65, 0], fov: 50, roll: -3 }, { f: 302, pos: [699.7, 1.5, 4.7], look: [700, 1.72, 0], fov: 50, roll: 4 } ],
  spy: [ { f: 303, pos: [300.4, 1.7, 5.7], look: [300, 1.9, -1], fov: 50, roll: 3 }, { f: 330, pos: [299.85, 1.75, 4.9], look: [300, 1.85, -1], fov: 50, roll: -2 } ],
  tape1: [ { f: 331, pos: [99.8, 1.35, 7.4], look: [100.1, 1.25, 2], fov: 47, roll: -3 }, { f: 355, pos: [100.4, 1.45, 7.0], look: [100.1, 1.28, 2], fov: 46, roll: 3 } ],
  tape2: [ { f: 356, pos: [700.5, 2.4, 3.9], look: [700.05, 2.55, 0], fov: 46, roll: 4 }, { f: 393, pos: [700.0, 2.6, 3.4], look: [700.0, 2.72, 0], fov: 48, roll: -1 }, { f: 406, pos: [699.9, 2.62, 3.5], look: [700.0, 2.78, 0], fov: 50, roll: -3 } ],
  ring: [ { f: 407, pos: [399.6, 1.6, 5.9], look: [400.1, 1.25, 1], fov: 48, roll: -3 }, { f: 436, pos: [399.95, 1.5, 5.6], look: [400.1, 1.25, 1], fov: 47, roll: 1 }, { f: 461, pos: [400.3, 1.45, 5.7], look: [400.1, 1.3, 1], fov: 49, roll: 3 } ],
  useful: [ { f: 462, pos: [699.6, 1.1, 4.8], look: [700, 1.6, 0], fov: 52, roll: -5 }, { f: 486, pos: [700, 1.2, 4.7], look: [700, 1.25, 0], fov: 48, roll: 2 }, { f: 529, pos: [700.3, 1.35, 4.3], look: [700, 1.3, 0], fov: 46, roll: -2 } ],
  toear: [ { f: 530, pos: [399.5, 1.35, 5.6], look: [400, 1.3, 2], fov: 46, roll: -3 }, { f: 576, pos: [400.35, 1.6, 4.6], look: [400.05, 1.5, 2], fov: 42, roll: 2 } ],
  sense: [ { f: 577, pos: [699.9, 1.7, 5.9], look: [700.06, 1.75, 0.2], fov: 46, roll: -3 }, { f: 612, pos: [700.05, 1.85, 5.5], look: [700.08, 1.85, 0.2], fov: 46, roll: 1 }, { f: 648, pos: [700.2, 1.95, 5.1], look: [700.07, 1.95, 0.2], fov: 46, roll: 3 } ],
  off: [ { f: 649, pos: [699.6, 1.5, 6.2], look: [699.95, 1.55, 0], fov: 46, roll: 3 }, { f: 680, pos: [699.95, 1.6, 5.9], look: [699.95, 1.5, 0], fov: 46, roll: -1 }, { f: 708, pos: [700.15, 1.6, 6.0], look: [700.05, 1.5, 0], fov: 46, roll: 2 } ],
  gone: [ { f: 709, pos: [700.2, 2.3, 4.9], look: [699.98, 2.2, 0], fov: 48, roll: -3 }, { f: 751, pos: [699.9, 2.1, 5.1], look: [699.93, 2.0, 0], fov: 46, roll: 3 } ],
  cheek: [ { f: 752, pos: [700.2, 1.5, 5.9], look: [700, 1.5, 0], fov: 48, roll: 4 }, { f: 778, pos: [700, 1.5, 5.3], look: [700, 1.45, 0], fov: 47, roll: 0 }, { f: 832, pos: [699.85, 1.4, 4.9], look: [700, 1.3, 0], fov: 46, roll: -3 } ],
  gran: [ { f: 833, pos: [500.5, 1.5, 4.4], look: [500.1, 1.35, 0], fov: 48, roll: 3 }, { f: 861, pos: [499.9, 1.5, 3.9], look: [500.1, 1.4, 0], fov: 47, roll: -2 } ],
  hang: [ { f: 862, pos: [700.3, 1.0, 3.3], look: [700.05, 0.75, 0], fov: 50, roll: -5 }, { f: 878, pos: [700.0, 1.2, 3.9], look: [700.0, 1.1, 0], fov: 50, roll: 3 } ],
  dead: [ { f: 879, pos: [500.0, 1.6, 3.2], look: [500.05, 1.5, 0], fov: 46, roll: -3 }, { f: 892, pos: [500.1, 1.6, 2.9], look: [500.05, 1.55, 0], fov: 44, roll: 2 } ],
  mute: [ { f: 893, pos: [399.6, 1.5, 6.4], look: [400.05, 1.55, 2], fov: 46, roll: -3 }, { f: 923, pos: [400.3, 1.6, 5.9], look: [400.05, 1.6, 2], fov: 46, roll: 3 } ],
  dial: [ { f: 924, pos: [700.4, 1.8, 5.4], look: [699.9, 1.45, 0], fov: 46, roll: 4 }, { f: 952, pos: [699.9, 1.6, 4.7], look: [699.9, 1.4, 0], fov: 46, roll: -2 } ],
  boss: [ { f: 953, pos: [600.6, 1.7, 4.6], look: [600, 1.55, -0.6], fov: 48, roll: 3 }, { f: 966, pos: [600.2, 1.7, 4.0], look: [600, 1.7, -0.6], fov: 48, roll: 0 }, { f: 986, pos: [600, 1.8, 2.7], look: [600, 1.95, -0.6], fov: 48, roll: -3 } ] };
const KICKS = [{ f: 6, a: 0.015 }, { f: 203, a: 0.02 }, { f: 268, a: 0.03 }, { f: 288, a: 0.02 }, { f: 362, a: 0.03 }, { f: 372, a: 0.03 }, { f: 383, a: 0.03 }, { f: 393, a: 0.04 }, { f: 437, a: 0.02 }, { f: 485, a: 0.04 }, { f: 680, a: 0.03 }, { f: 722, a: 0.03 }, ...EH.map((f) => ({ f, a: 0.025 })), { f: 869, a: 0.05 }, { f: 897, a: 0.02 }, { f: 945, a: 0.03 }, { f: 967, a: 0.04 }];
const keyed = (K, f) => {
  if (f <= K[0].f) return { ...K[0] };
  if (f >= K[K.length - 1].f) return { ...K[K.length - 1] };
  for (let i = 0; i < K.length - 1; i++) if (f >= K[i].f && f <= K[i + 1].f) {
    const t = smooth((f - K[i].f) / (K[i + 1].f - K[i].f)), a = K[i], b = K[i + 1];
    return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll || 0, b.roll || 0, t) };
  }
};
export const camAt = (f) => { const S = shotAt(f), c = keyed(CAMS[S.id], f);
  c.pos = [c.pos[0] + 0.012 * Math.sin(f * 0.13), c.pos[1] + 0.010 * Math.sin(f * 0.17 + 1), c.pos[2]]; c.look = [...c.look];
  for (const k of KICKS) { const d = f - k.f; if (k.f >= S.a && d >= 0 && d < 8) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 8); c.look[1] += s * 2; c.roll += s * 22; } }
  c.flash = Math.max(0, ...SHOTS.slice(1).map((s) => (f >= s.a && f < s.a + 2 ? 0.07 * (1 - (f - s.a) / 2) : 0)), ...[288, 296].map((t) => (f >= t && f < t + 3 ? 0.3 * (1 - (f - t) / 3) : 0)));
  const X = Math.round(c.look[0] / 100) * 100; c.shadowAt = [X, S.set === 'lab' ? 1 : 0, S.id === 'tiny' ? 5 : 0]; return c; };
const FZ = { hook: 0.5, team: 0.6, tiny: 5.4, ir: 0, hide: 0, crowd: 2, spy: 0, tape1: 2.4, ring: 1.5, toear: 2, gran: 0.4, dead: 0.4, mute: 2, boss: -0.6 };
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f); return { focus: Math.max(0.5, C.pos[2] - (FZ[S.id] ?? 0)), cinf: S.set === 'macro' ? 0 : S.set === 'plaza' ? 7 : 10, near: 0.1 }; };
export const CAST = {
  temur: { outfit: 'lab', shirt: '#22b8a8', tie: '#ff5a4a', hairStyle: 'spiky', hair: '#e9edf5', glasses: 'goggles' },
  zara: { outfit: 'smock', top: '#ff6fa8', pants: '#3a3f7a', hairStyle: 'bun', hair: '#e0502e', glasses: 'round' },
  kamol: { outfit: 'smock', top: '#58c84a', pants: '#3a3f7a', hat: 'hardhat', hatCol: '#ff8a1f' },
  sardor: { outfit: 'hoodie', top: '#ff6a2a', hairStyle: 'curly', hair: '#2a1c34', print: '#ffe45c' },
  dono: { outfit: 'dress', top: '#e0427a', hairStyle: 'pigtails', hair: '#f0a52e' },
  ali: { outfit: 'tee', top: '#2fb8d8', pants: '#3a3f7a', hat: 'beanie', hatCol: '#8a5cf0' },
  bobo: { outfit: 'suit', top: '#4f8a5a', hairStyle: 'bald', hair: '#eceae4', beard: '#f2f0ea' },
  nargiz: { outfit: 'school', top: '#fff2b8', pants: '#7a4fe0', hairStyle: 'pigtails', hair: '#3a2018', backpack: '#ff5a4a' },
  buvi: { outfit: 'dress', top: '#7a5cd8', hairStyle: 'bun', hair: '#eceaf2', glasses: 'round' },
  boshliq: { outfit: 'pajama', top: '#4f7fe0', hat: 'nightcap', moustache: '#4a3028' },
  agentA: { outfit: 'suit', top: '#22243a', tie: '#14141c', hat: 'fedora', hatCol: '#2a2c44', band: '#ff2f45', glasses: 'aviator' },
  agentB: { outfit: 'trench', top: '#8a6ad0', hat: 'bowler', hatCol: '#3a2a5a', glasses: 'aviator' },
  datchik: { outfit: 'hero', hat: 'sensor', shoes: '#ff2f45' } };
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

const PH = { propR: 'sphone' };
export const actorsAt = (f, T) => {
  const S = shotAt(f), out = [];
  const A = (who, opts, pos, extra = {}) => { const o = { blink: blinkAt(f, who.length * 7), ...opts }, cy = extra.cy ?? 975;
    out.push({ key: who + JSON.stringify(o) + cy + (extra.pk || ''), draw: (p) => { const g = p.g; g.save(); g.translate(300, cy); g.scale(extra.cs || CS, extra.cs || CS); if (extra.pre) extra.pre(g); T.rick(g, CAST[who], o); if (extra.post) extra.post(g); g.restore(); }, x: pos[0], y: pos[1], z: pos[2], ground: extra.g0 ?? 0, ...extra }); };
  const hero = (opts, pos, extra = {}) => { const w = r1(Math.sin(f * 0.35)); A('datchik', opts, pos, { cs: 1.12, pk: 'cape' + w, pre: (g) => T.cape(g, w), ...extra }); };
  const bob = (k = 0) => Math.abs(Math.sin(f * 0.4 + k)), osc = (w, k = 0) => r1(0.5 + 0.5 * Math.sin(f * w + k));
  switch (S.id) {
    case 'hook': A('temur', { expr: f < 10 ? 'grin' : f < 30 ? 'sly' : 'proud', L: { a: 'wave', b: 'push', t: osc(0.3) }, R: { a: 'push', b: 'point', t: osc(0.22) }, propR: 'sensor', headTilt: tilt(f, 6, 0.25) }, [hookX(f), hookY(f), 0.5], { cs: 1, s: 1.25, roll: Math.PI + 0.07 * Math.sin(f * 0.16), blob: false });
      A('zara', { expr: 'shock', ...flap(f), look: -0.5, headTilt: -8 + tilt(f, 4, 0.3) }, [0.95, 0.02 * bob(), 1.3]); A('kamol', { expr: 'panic', ...flap(f, 1), look: 0.6, headTilt: 8 + tilt(f, 4, 0.3, 1) }, [-0.95, 0.02 * bob(1), 1.2]); break;
    case 'team': A('zara', { expr: f < 70 ? 'grin' : 'beam', L: { a: 'hip', b: 'hold', t: osc(0.12) }, R: { a: 'push', b: 'up', t: osc(0.3) }, look: 0.8, headTilt: tilt(f, 5, 0.22) }, [-0.72, liftY(f), 0.62], { g0: liftY(f) }); A('kamol', { expr: 'smile', L: 'hip', R: { a: 'up', b: 'wave', t: osc(0.35) }, look: -0.7, headTilt: -7 + tilt(f, 4, 0.3) }, [0.95, 0, 1.3]); break;
    case 'tiny': { const s = f > 132; A('temur', { expr: f < 128 ? 'think' : 'shock', R: { a: 'holdUp', b: 'push', t: r1(smooth(ramp(f, 124, 138))) }, L: 'hip', look: s ? 0.7 : 0, headTilt: tilt(f, 5, 0.2) }, [-0.45, 0, 4.55]); A('zara', { expr: f < 138 ? 'nervous' : 'hungry', L: { a: 'point', b: 'hold', t: osc(0.2) }, R: 'chin', look: -0.8, headTilt: -6 + tilt(f, 4, 0.24) }, [0.75, 0, 4.5]); break; }
    case 'hide': A('temur', { expr: f < 204 ? 'grin' : f < 211 ? 'sly' : 'wink', R: f < 202 ? { a: 'up', b: 'push', t: r1(smooth(ramp(f, 188, 199))) } : f < 210 ? 'push' : 'mouth', L: 'hip', look: f < 210 ? 0.8 : 0, headTilt: tilt(f, 6, 0.26) }, [-0.85, 2.93, 0.35], { g0: 2.93 }); break;
    case 'crowd': [['sardor', 0, 2.6, 'shock'], ['dono', -0.95, 1.9, 'panic'], ['ali', 0.98, 1.8, 'nervous'], ['bobo', -1.6, 0.2, 'stern'], ['nargiz', 1.65, 0.0, 'hungry']].forEach(([w, x, z, e], k) => A(w, { expr: f < 230 + k * 2 ? 'think' : e, ...PH, R: { a: 'holdUp', b: 'hold', t: 0 }, L: f < 236 + k * 3 ? 'hip' : { a: 'push', b: 'wave', t: osc(0.5, k) }, look: f < 236 ? 0.6 : tilt(f, 1, 0.3, k), headTilt: tilt(f, 6, 0.3, k) }, [100 + x, 0.07 * bob(k) * ramp(f, 232, 240), z])); break;
    case 'cam': A('sardor', { expr: f < 272 ? 'shock' : 'panic', ...(f < 284 ? flap(f) : { L: 'mouth', R: 'mouth' }), look: 0.9, headTilt: f > 284 ? 8 + tilt(f, 4, 0.9) : tilt(f, 6, 0.4) }, [699.42, 0, 0.9]); break;
    case 'spy': A('agentA', { expr: 'sly', L: { a: 'hip', b: 'hold', t: osc(0.15) }, R: 'holdUp', propR: 'binoculars', look: tilt(f, 1, 0.16), headTilt: tilt(f, 5, 0.18) }, [299.48, 0, 1.0]); A('agentB', { expr: 'smirk', L: 'point', R: { a: 'chin', b: 'thumb', t: osc(0.12) }, talk: talk(f, 305, 328), headTilt: tilt(f, 5, 0.2, 2) }, [300.55, 0, 0.9]); break;
    case 'tape1': A('sardor', { expr: f < 343 ? 'angry' : 'stern', L: 'hold', R: { a: 'hold', b: 'point', t: r1(smooth(ramp(f, 333, 352))) }, headTilt: tilt(f, 7, 0.3) }, [100.5, 0.03 * bob(), 2.4]); A('dono', { expr: 'nervous', R: 'holdUp', propR: 'sphone', L: { a: 'up', b: 'wave', t: osc(0.5) }, headTilt: tilt(f, 6, 0.35, 1) }, [101.35, 0, 0.6]); A('ali', { expr: 'angry', R: 'holdUp', propR: 'taperoll', L: 'hip', headTilt: tilt(f, 6, 0.3, 2) }, [99.35, 0, 0.4]); break;
    case 'tape2': { const u = back(ramp(f, 366, 376)); A('sardor', { expr: f < 393 ? 'stern' : 'proud', L: 'up', R: 'up', look: f < 393 ? tilt(f, 1, 0.3) : 0, headTilt: tilt(f, 7, 0.3) }, [700.0, lerp(0.35, 1.72, u), -0.55], { blob: false }); break; }
    case 'ring': { const r = f >= 437; A('sardor', r ? { expr: f < 446 ? 'shock' : 'grin', ...(f < 446 ? flap(f) : { L: 'hip', R: 'point' }), headTilt: tilt(f, 7, 0.5), look: -0.5 } : { expr: f < 420 ? 'sly' : 'think', L: 'hip', R: f < 420 ? 'thumb' : 'chin', look: -0.6, headTilt: tilt(f, 5, 0.16) }, [400.72, r && f < 447 ? 0.28 * Math.sin((f - 437) / 10 * Math.PI) : 0, 0.55]); break; }
    case 'useful': { const t = ramp(f, 464, 485), y = f < 485 ? lerp(1.7, 0, t * t) + 0.9 * Math.sin(Math.PI * t) : 0, s = f < 485 ? lerp(0.25, 1, smooth(t)) : 1, sq = f >= 485 && f < 493 ? r1(1.6 * Math.exp(-(f - 485) / 2.5)) / 10 : 0;
      hero({ expr: f < 485 ? 'angry' : f < 506 ? 'proud' : 'grin', L: f < 485 ? 'up' : 'hip', R: f < 485 ? 'up' : f < 506 ? 'hip' : { a: 'thumb', b: 'up', t: osc(0.25) }, squash: sq, headTilt: tilt(f, 5, 0.22) }, [700, y, lerp(-0.8, 0.9, t)], { s, roll: f < 485 ? (1 - t) * 1.5 : 0, g0: 0 }); break; }
    case 'toear': { const t = r1(smooth(ramp(f, 540, 556))), e = t > 0.5; A('sardor', { expr: f < 556 ? 'smile' : 'beam', R: { a: 'holdUp', b: 'ear', t }, propR: e ? 'sphoneEar' : 'sphone', L: { a: 'hip', b: 'wave', t: f > 556 ? osc(0.22) : 0 }, talk: talk(f, 560, 576), headTilt: r1(8 * t) + tilt(f, 3, 0.2) }, [400, 0, 2]); break; }
    case 'sense': { const t = smooth(ramp(f, 577, 640)); A('sardor', { expr: f < 629 ? 'smile' : 'beam', L: 'hip', R: { a: 'push', b: 'up', t: osc(0.1) }, look: 0.9, talk: talk(f, 600, 628), headTilt: r1(3 + 5 * t) }, [lerp(699.05, 699.28, t), -0.2, 0.55], { s: 1.2, blob: false });
      hero({ expr: f < 629 ? 'think' : 'grin', L: f < 629 ? 'point' : 'up', R: f < 629 ? 'hip' : 'up', look: -0.8, headTilt: tilt(f, 6, 0.25) }, [700 + lerp(0.8, 0.62, t), 2.84 + (f > 629 ? 0.06 * bob() : 0), 0], { s: 0.4, blob: false }); break; }
    case 'off': { const p = ramp(f, 668, 680); hero({ expr: f < 668 ? 'grin' : f < 680 ? 'pain' : 'proud', R: f < 668 ? 'push' : f < 681 ? 'hold' : 'thumb', L: f < 681 ? 'hip' : 'up', look: 0.6, squash: r1(1.0 * Math.sin(Math.PI * p)) / 10, headTilt: tilt(f, 5, 0.24) }, [699.15, 0, 0.5], { s: 0.86 });
      if (f > 684) { const t = back(ramp(f, 685, 696)); A('sardor', { expr: 'bliss', R: 'ear', propR: 'sphoneEar', L: 'hip', talk: talk(f, 690, 708), headTilt: 8 + tilt(f, 3, 0.25) }, [lerp(701.9, 700.66, t), 0, 1.0], { s: 0.9 }); } break; }
    case 'gone': { if (f < 722) hero({ expr: f < 716 ? 'sad' : 'shock', L: 'hang', R: { a: 'wave', b: 'up', t: osc(0.5) }, headTilt: tilt(f, 7, 0.4) }, [700.25, 3.08, 0], { s: 0.5 * (f < 718 ? 1 : 1 + 0.2 * (f - 718)), blob: false });
      A('sardor', { expr: f < 724 ? 'think' : 'shock', ...(f < 724 ? { L: 'hip', R: 'chin' } : flap(f)), look: 0.8, headTilt: tilt(f, 6, 0.4) }, [699.45, 0.25, 0.8], { blob: false }); break; }
    case 'cheek': { let k = 0; for (const t of EH) { const d = Math.abs(f - t - 3); k = Math.max(k, d < 7 ? 1 - d / 7 : 0); } const q = smooth(ramp(f, 742, 774)); A('sardor', { expr: f < 776 ? 'grin' : k > 0.4 ? 'pain' : 'laugh', L: 'hip', R: 'hang', talk: f < 778 ? talk(f, 754, 778) : 0, squash: r1(k * 0.6) / 10, headTilt: r1(10 + 8 * k) }, [lerp(698.2, lerp(699.1, 699.42, k), q), -0.55, 0.55], { s: 1.2, blob: false }); break; }
    case 'gran': case 'dead': { const d = S.id === 'dead'; A('buvi', { expr: d ? 'shock' : f < 846 ? 'laugh' : 'smile', R: 'ear', propR: 'receiver', L: d ? 'up' : { a: 'push', b: 'wave', t: osc(0.3) }, talk: d ? 0 : talk(f, 846, 861), look: d ? 0.9 : 0, headTilt: 6 + tilt(f, d ? 2 : 5, d ? 0.9 : 0.3) }, [500, d ? 0.05 : 0.03 * bob(), 0.45]); break; }
    case 'mute': { const m = f >= 899; A('sardor', { expr: m ? 'panic' : 'grin', zip: m ? 1 : 0, talk: m ? 0 : talk(f, 893, 899), ...(m ? { L: { a: 'up', b: 'wave', t: osc(0.9) }, R: 'ear' } : { L: 'push', R: 'ear' }), propR: 'sphoneEar', headTilt: 6 + tilt(f, m ? 7 : 3, m ? 0.8 : 0.3) }, [399.72, 0, 2]); break; }
    case 'dial': A('sardor', { expr: f < 945 ? 'dizzy' : 'panic', ...flap(f), headTilt: tilt(f, 8, 0.5) }, [699.25, 0, 1.0], { s: 0.72 }); globalThis.SPIN = -f * 0.35; if (f < 945) out[out.length - 1].key += f; break;
    case 'boss': { const w = f >= 966; const up = back(ramp(f, 962, 971)); A('boshliq', { expr: !w ? 'sleepy' : f < 972 ? 'shock' : 'angry', R: 'ear', propR: 'sphoneEar', L: w ? { a: 'up', b: 'wave', t: osc(0.9) } : 'hang', talk: f > 973 ? talk(f, 973, 984) : 0, headTilt: w ? tilt(f, 8, 0.8) : 12, look: 0 }, [600, lerp(-0.12, 0.42, up) + (f > 971 ? 0.06 * bob() : 0), -0.25], { blob: false }); break; }
  }
  return out; };
const q2 = (x) => Math.round(x * 100) / 100;
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
export const fxAt = (f, T) => { const S = shotAt(f), out = [];
  const puff = (a, x, y, z, s = 1, n = 16) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('puff' + t, (p) => { p.g.translate(150, 560); p.g.scale(1.4, 1.4); T.fxPuff(p, t); }, [x, y, z], s)); };
  const burst = (a, x, y, z, s, n = 10, c = '#ffe45c') => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('b' + c + t, (p) => { p.g.translate(50, 450); T.fxBurst(p, t, c, 12, 60, 240); }, [x, y, z], s)); };
  const draw = (k, x, y, z, s, fn, extra) => out.push(FX(k, (p) => { const g = p.g; g.translate(300, 500); fn(g); }, [x, y, z], s, extra)); // x,y = sprite centre is y + 1.07*s
  const ink = (g, c, w = 11) => { g.fillStyle = c; g.fill(); g.lineWidth = w; g.strokeStyle = '#2b1f1c'; g.lineJoin = g.lineCap = 'round'; g.stroke(); };
  const mark = (kind, a, b, x, y, z, s) => { if (f < a || f > b) return; const t = q2(back(ramp(f, a, a + 7))), w = q2(0.12 * Math.sin(f * 0.5)); draw(kind + t + w, x, y - 1.07 * s, z, s, (g) => { g.rotate(w); g.scale(t, t); 
    if (kind === 'eye') { g.beginPath(); g.moveTo(-170, 0); g.quadraticCurveTo(0, -150, 170, 0); g.quadraticCurveTo(0, 150, -170, 0); ink(g, '#fff', 16); g.beginPath(); g.arc(0, 0, 62, 0, 7); ink(g, '#ff2f45', 14); g.beginPath(); g.arc(0, 0, 26, 0, 7); g.fillStyle = '#17131c'; g.fill(); }
    if (kind === 'bolt') { g.beginPath(); for (const [i, j] of [[30, -170], [-90, 30], [-10, 30], [-40, 170], [90, -40], [10, -40]]) g.lineTo(i, j); g.closePath(); ink(g, '#ffe45c', 14); }
    if (kind === 'heart') { g.beginPath(); g.moveTo(0, 110); g.bezierCurveTo(-190, -20, -110, -160, 0, -60); g.bezierCurveTo(110, -160, 190, -20, 0, 110); ink(g, '#ff4f78', 14); }
    if (kind === 'anger') { for (let i = 0; i < 4; i++) { g.save(); g.rotate(i * Math.PI / 2); g.beginPath(); g.moveTo(25, -120); g.quadraticCurveTo(25, -25, 120, -25); g.lineWidth = 46; g.strokeStyle = '#2b1f1c'; g.lineCap = 'round'; g.stroke(); g.lineWidth = 26; g.strokeStyle = '#ff2f35'; g.stroke(); g.restore(); } } }); };
  const note = (i, a, x, y, z, s, c, dx) => { const t = (f - a) / 26; if (t <= 0 || t >= 1) return; const u = q2(t); draw('n' + i + u, x + dx * t, y + 0.9 * t - 1.07 * s, z, s, (g) => { g.globalAlpha = Math.min(1, 4 * (1 - u)); g.rotate(0.3 * Math.sin(u * 9 + i)); g.lineWidth = 34; g.strokeStyle = '#2b1f1c'; g.lineCap = 'round'; const P = () => { g.beginPath(); g.moveTo(40, 90); g.lineTo(40, -110); g.quadraticCurveTo(110, -90, 110, -20); g.stroke(); }; P(); g.lineWidth = 16; g.strokeStyle = c; P(); g.beginPath(); g.ellipse(0, 100, 56, 40, -0.35, 0, 7); ink(g, c, 12); }); };
  const steam = (x, y, z, s, dir) => { for (let i = 0; i < 3; i++) { const t = q2(((f + i * 5) % 15) / 15); draw('st' + i + t + dir, x + dir * 0.45 * t, y + 0.15 * t - 1.07 * s, z, s * (0.5 + t), (g) => { g.globalAlpha = 1 - t; for (const [a, b, r] of [[-50, 10, 60], [40, 0, 70], [0, -50, 60]]) { g.beginPath(); g.arc(a, b, r, 0, 7); ink(g, '#ffffff', 9); } }); } };
  if (S.id === 'hook') burst(1, -0.35, 2.7, 0.1, 0.5, 9, '#ff5a5a');
  if (S.id === 'hide') { burst(203, 0.44, 4.0, -0.75, 0.5, 10); mark('bolt', 191, 199, 0.75, 4.85, -0.6, 0.55); }
  if (S.id === 'crowd') { mark('eye', 246, 262, 100.55, 2.5, 2.5, 0.6); mark('eye', 250, 262, 99.3, 2.5, 1.8, 0.5); }
  if (S.id === 'cam') { puff(267, 700.45, 1.0, 0.3, 1.0); burst(267, 700.45, 1.2, 0.2, 1.2); }
  if (S.id === 'tape2') for (const [t, x, y] of [[362, 700.25, 2.95], [372, 700.3, 2.85], [383, 700.1, 2.85], [393, 700, 2.7]]) burst(t, x, y - 0.62, 0.45, 0.95, 8);
  if (S.id === 'ring') { ['#ff5a7a', '#ffe45c', '#7a5cf0', '#3fd07a', '#ff9430'].forEach((c, i) => note(i, 438 + i * 5, 400 + (i % 2 ? 0.25 : -0.25), 1.5, 1.7, 0.34, c, i % 2 ? 0.3 : -0.4)); }
  if (S.id === 'useful') { burst(485, 700, -0.9, 1.0, 1.1, 10, '#ffffff'); puff(485, 699.6, -0.9, 1.2, 1); puff(485, 700.4, -0.9, 1.2, 1); mark('heart', 510, 529, 700.62, 2.1, 1.0, 0.45); }
  if (S.id === 'sense') { mark('bolt', 629, 648, 699.55, 2.95, 0.5, 0.5); }
  if (S.id === 'off') { mark('heart', 694, 708, 700.25, 2.15, 1.1, 0.4); puff(680, 699.5, 0.2, 0.9, 0.7); }
  if (S.id === 'gone') { burst(721, 700.25, 2.4, 0.2, 1.1); puff(721, 700.25, 2.4, 0.3, 1.3, 20); }
  if (S.id === 'cheek') EH.forEach((t, i) => burst(t, [699.65, 700.4, 700, 700.4][i], 0.55, 0.5, 0.7, 9));
  if (S.id === 'gran') { mark('heart', 838, 861, 499.45, 1.95, 0.5, 0.42); }
  if (S.id === 'hang') burst(869, 700, -0.55, 0.6, 1.6, 10, '#ffe45c');
  if (S.id === 'mute') { burst(900, 400.5, 1.5, 2.5, 1.0, 9, '#ffffff'); }
  if (S.id === 'dial') burst(945, 700, 0.3, 1.1, 1.2, 8);
  if (S.id === 'boss' && f >= 970) { mark('anger', 970, 986, 600.42, 2.6, 0, 0.42); steam(600.36, 2.1, -0.1, 0.36, 1); steam(599.64, 2.1, -0.1, 0.36, -1); }
  return out; };
