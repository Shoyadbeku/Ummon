// "Folga siri": the two hidden cardboard tabs on a foil box. 32.29 s, 969 frames. Word starts (frames) come from transcribe.py
export const FPS = 30, TOTAL = 969;
export const SHOTS = [
  { id: 'open', a: 0, b: 26, set: 'kitchen' }, { id: 'film', a: 27, b: 75, set: 'kitchen' }, { id: 'engineer', a: 76, b: 117, set: 'lab' }, { id: 'sides', a: 118, b: 151, set: 'macro' }, { id: 'press', a: 152, b: 204, set: 'macro' },
  { id: 'locks', a: 205, b: 262, set: 'lab' }, { id: 'crowd', a: 263, b: 330, set: 'crowd' }, { id: 'ignore', a: 331, b: 372, set: 'kitchen' }, { id: 'confused', a: 373, b: 413, set: 'kitchen' }, { id: 'peek', a: 414, b: 455, set: 'inside' },
  { id: 'pull', a: 456, b: 507, set: 'kitchen' }, { id: 'eject', a: 508, b: 579, set: 'macro' }, { id: 'away', a: 580, b: 627, set: 'kitchen' }, { id: 'again', a: 628, b: 693, set: 'macro' }, { id: 'push2', a: 694, b: 754, set: 'macro' },
  { id: 'xray', a: 755, b: 802, set: 'macro' }, { id: 'lock', a: 803, b: 846, set: 'macro' }, { id: 'hand1', a: 847, b: 923, set: 'kitchen' }, { id: 'cut', a: 924, b: 968, set: 'kitchen' } ];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const easeOut = (t) => 1 - Math.pow(1 - clamp(t), 3);
const back = (t, s = 1.7) => { t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1; };
const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
const ramp = (f, a, b) => clamp((f - a) / (b - a));
const rng = (s) => () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };


const BASE = { az: 62, el: 56, sky: '#eee6ff', ground: '#a88a98', hemi: 1.75, sun: '#fff0d2', sunI: 1.75, fog: '#f4ecff', fogNear: 22, fogFar: 90, skyTop: '#3f80d4', skyHor: '#c3daf2', sat: 1.22, vig: 0.42, shadowExt: 7, bloom: 0.5, ao: 0.5, rim: 0.12 };
export const lightFor = (S, f) => ({ ...BASE, ...(S.set === 'lab' ? { gain: '#fff4e2', az: 120 } : {}), ...(S.set === 'macro' ? { az: 58, el: 52, shadowExt: 5 } : {}), ...(S.id === 'xray' ? { hemi: 1.9, vig: 0.55, az: 84, el: 46 } : {}), ...(S.id === 'peek' ? { sky: '#ffe2b8', hemi: 1.35, sunI: 0.9, az: 90, el: 30, vig: 0.75, shadowExt: 6 } : {}), ...(S.set === 'crowd' ? { az: 78, el: 50 } : {}) });
const CAMS = {
  open: [ { f: 0, pos: [0.25, 1.15, 4.35], look: [0.02, 1.5, 1.0], fov: 54, roll: -7 }, { f: 26, pos: [0.1, 1.3, 4.7], look: [0.02, 1.44, 1.0], fov: 56, roll: 3 } ],
  film: [ { f: 27, pos: [-0.35, 1.65, 3.9], look: [0.02, 1.4, 0.9], fov: 48, roll: 4 }, { f: 75, pos: [0.2, 1.5, 3.6], look: [0, 1.4, 0.9], fov: 48, roll: -2 } ],
  engineer: [ { f: 76, pos: [99.4, 1.3, 4.7], look: [100, 1.67, 0.6], fov: 52, roll: -4 }, { f: 117, pos: [100.3, 1.5, 3.9], look: [100, 1.57, 0.6], fov: 50, roll: 2 } ],
  sides: [ { f: 118, pos: [199.4, 1.0, 4.3], look: [200, 0.66, -0.2], fov: 58, roll: 5 }, { f: 151, pos: [200.5, 0.85, 4.1], look: [200, 0.66, -0.2], fov: 57, roll: -3 } ],
  press: [ { f: 152, pos: [202.1, 0.9, 1.75], look: [200.85, 0.32, 0], fov: 48, roll: -4 }, { f: 204, pos: [202.0, 0.62, 1.25], look: [200.82, 0.33, 0], fov: 42, roll: 2 } ],
  locks: [ { f: 205, pos: [100.5, 1.55, 4.3], look: [100, 1.55, 0.8], fov: 54, roll: 4 }, { f: 262, pos: [99.8, 1.45, 3.9], look: [100, 1.53, 0.8], fov: 53, roll: -2 } ],
  crowd: [ { f: 263, pos: [399.7, 1.6, 6.2], look: [400, 2.1, -0.6], fov: 54, roll: -3 }, { f: 296, pos: [400, 2.2, 7.0], look: [400, 2.75, -0.6], fov: 54, roll: 0 }, { f: 330, pos: [400.2, 2.1, 6.7], look: [400, 2.7, -0.6], fov: 54, roll: 2 } ],
  ignore: [ { f: 331, pos: [-0.5, 1.35, 3.7], look: [0.02, 1.43, 0.8], fov: 49, roll: 3 }, { f: 372, pos: [-0.1, 1.4, 3.3], look: [-0.02, 1.43, 0.8], fov: 49, roll: -2 } ],
  confused: [ { f: 373, pos: [0.4, 1.4, 3.6], look: [0, 1.5, 0.8], fov: 49, roll: -4 }, { f: 413, pos: [0.1, 1.35, 2.9], look: [0, 1.5, 0.8], fov: 48, roll: 2 } ],
  peek: [ { f: 414, pos: [300.1, 0.1, 5.2], look: [300, 0, 0], fov: 50, roll: 5 }, { f: 455, pos: [300, 0, 3.7], look: [300, -0.05, 0], fov: 48, roll: -3 } ],
  pull: [ { f: 456, pos: [-0.3, 1.5, 4.0], look: [0.02, 1.42, 0.9], fov: 53, roll: 3 }, { f: 507, pos: [0.2, 1.4, 3.7], look: [0.02, 1.42, 0.9], fov: 51, roll: -3 } ],
  eject: [ { f: 508, pos: [199.5, 0.95, 3.3], look: [200, 0.55, 0], fov: 49, roll: -3 }, { f: 552, pos: [199.7, 0.8, 2.9], look: [200, 0.57, 0], fov: 48, roll: 2 }, { f: 568, pos: [200.1, 0.75, 4.3], look: [200, 1.0, 0], fov: 59, roll: -5 }, { f: 579, pos: [200.1, 0.75, 4.5], look: [200, 1.05, 0], fov: 60, roll: -4 } ],
  away: [ { f: 580, pos: [0.35, 0.85, 5.1], look: [0, 0.8, 1.6], fov: 52, roll: 4 }, { f: 627, pos: [-0.1, 0.55, 5.6], look: [0, 0.72, 1.6], fov: 52, roll: -3 } ],
  again: [ { f: 628, pos: [198.3, 0.7, 1.9], look: [199.3, 0.38, 0], fov: 46, roll: -3 }, { f: 656, pos: [198.9, 0.75, 1.9], look: [199.45, 0.38, 0], fov: 46, roll: 0 }, { f: 674, pos: [201.2, 0.75, 1.95], look: [200.6, 0.38, 0], fov: 46, roll: 0 }, { f: 693, pos: [201.7, 0.7, 1.75], look: [200.7, 0.38, 0], fov: 45, roll: 3 } ],
  push2: [ { f: 694, pos: [200.4, 1.1, 4.5], look: [200, 0.66, -0.2], fov: 60, roll: 3 }, { f: 754, pos: [200, 0.85, 4.1], look: [200, 0.66, -0.2], fov: 58, roll: -1 } ],
  xray: [ { f: 755, pos: [200.1, 0.8, 1.5], look: [200.66, 0.23, 0], fov: 42, roll: -4 }, { f: 802, pos: [200.25, 0.62, 1.15], look: [200.68, 0.23, 0], fov: 42, roll: 2 } ],
  lock: [ { f: 803, pos: [199.7, 1.0, 3.9], look: [200, 0.9, 0], fov: 54, roll: 3 }, { f: 846, pos: [200.1, 0.95, 3.6], look: [200, 0.9, 0], fov: 54, roll: -2 } ],
  hand1: [ { f: 847, pos: [-0.55, 1.45, 2.95], look: [-0.14, 1.22, 0.8], fov: 46, roll: -4 }, { f: 888, pos: [-0.2, 1.45, 3.8], look: [0.05, 1.42, 0.9], fov: 52, roll: 1 }, { f: 923, pos: [0.15, 1.4, 3.55], look: [0.05, 1.42, 0.9], fov: 51, roll: 2 } ],
  cut: [ { f: 924, pos: [-0.45, 1.4, 3.1], look: [-0.05, 1.35, 0.9], fov: 51, roll: 3 }, { f: 942, pos: [0.0, 1.45, 3.7], look: [0.05, 1.45, 0.9], fov: 53, roll: 0 }, { f: 968, pos: [0.08, 1.4, 3.4], look: [0.05, 1.45, 0.9], fov: 52, roll: -2 } ] };
const FOCUS = { open: [0.1, 1.4, 2.6], film: [0, 1.1, 1.0], engineer: [100, 1.2, 0.8], sides: [200, 0.3, 0.1], press: [200.85, 0.25, 0.1], locks: [100, 1.1, 1], crowd: [400, 1, 0], ignore: [0, 1.2, 0.8], confused: [0, 1.2, 0.9], peek: [300, 0, 0], pull: [0, 1.2, 0.8], eject: [200, 0.3, 0.2], away: [0, 0.3, 3], again: [199.4, 0.3, 0], push2: [200, 0.3, 0], xray: [200.7, 0.2, 0], lock: [200, 0.5, 0.2], hand1: [0, 1.2, 0.8], cut: [0, 1.2, 0.8] };
const KICKS = [{ f: 2, a: 0.03 }, { f: 62, a: 0.03 }, { f: 172, a: 0.012 }, { f: 221, a: 0.03 }, { f: 226, a: 0.03 }, { f: 303, a: 0.03 }, { f: 556, a: 0.05 }, { f: 590, a: 0.04 }, { f: 736, a: 0.03 }, { f: 784, a: 0.01 }, { f: 828, a: 0.04 }, { f: 936, a: 0.03 }];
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
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 8 && shotAt(k.f) === S) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 8); c.look = [c.look[0], c.look[1] + s * 2, c.look[2]]; c.roll += s * 22; } }
  c.flash = Math.max(0, ...SHOTS.slice(1).map((s) => (f >= s.a && f < s.a + 2 ? 0.07 * (1 - (f - s.a) / 2) : 0)));
  const F = S.id === 'again' ? [f < 665 ? 199.3 : 200.7, 0.2, 0] : FOCUS[S.id]; c.F = F; c.shadowAt = [F[0], 0, Math.min(F[2], 2)]; return c; };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f); return { focus: dist(C.pos, C.F), cinf: { macro: 14, kitchen: 9, lab: 9, crowd: 4, inside: 3 }[S.set], near: S.id === 'open' ? 0.05 : 0.12 }; };
const CAST = {
  man: { outfit: 'apron', top: '#ff8a1f', hairStyle: 'curly', hair: '#6a3a20' }, woman: { outfit: 'dress', top: '#e0508a', hairStyle: 'bun', hair: '#a8452a' },
  inv: { outfit: 'lab', shirt: '#8dbbe4', tie: '#e2455a', hairStyle: 'curly', hair: '#dfe4ee', glasses: 'round', moustache: '#cfd5e2' },
  c0: { outfit: 'tee', top: '#35b5c9', hairStyle: 'hair', hair: '#e0b050' }, c1: { outfit: 'dress', top: '#8a6cf0', hairStyle: 'pigtails', hair: '#2b211c' }, c2: { outfit: 'hoodie', top: '#3fc25a', hat: 'beanie', hatCol: '#ff5a4d' }, c3: { outfit: 'suit', top: '#3a4566', tie: '#ff8a1f', hat: 'bowler' },
  c4: { outfit: 'apron', top: '#ff5a6e', hairStyle: 'pigtails', hair: '#d98a2b' }, c5: { outfit: 'vest', top: '#4fb4ff', hat: 'hardhat' }, c6: { outfit: 'trench', hairStyle: 'hair', hair: '#8a8f9c', glasses: 'round' }, c7: { outfit: 'dress', top: '#ffb02e', hairStyle: 'bun', hair: '#1f1a20' }, c8: { outfit: 'hoodie', top: '#ff6fa8', hairStyle: 'spiky', hair: '#3a2a8a' }, c9: { outfit: 'tee', top: '#ffffff', hat: 'flatcap' },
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


// world position of a card hand (rick coordinates -> metres) for sheets that are really held
const HP = { hold: [-36, -362], point: [-186, -446], holdUp: [-100, -430], up: [-100, -590], wave: [-128, -550], thumb: [-136, -446] };
const handAt = (x, z, pose, y = 0) => { const p = typeof pose === 'object' ? [0, 1].map((i) => lerp(HP[pose.a][i], HP[pose.b][i], pose.t)) : HP[pose]; return [x + p[0] * CS / 600 * 1.35, y + (1000 - (975 + p[1] * CS)) / 1000 * 2.25 - 0.056, z]; };
const PULLX = 0.36;
const pullArm = (f) => { const S = shotAt(f); if (S.id === 'pull') return { a: 'hold', b: 'point', t: r1(0.55 - 0.45 * Math.max(0, Math.sin((f - 456) * 0.42))) }; if (S.id === 'cut') return f < 936 ? { a: 'point', b: 'up', t: 0 } : { a: 'point', b: 'wave', t: r1(back(ramp(f, 936, 944))) }; const c = ((f - 847) % 38.5) / 38.5; return { a: 'point', b: 'hold', t: Math.round(70 * smooth(Math.sin(Math.PI * c))) / 100 }; };
export const worldAt = (f) => { const S = shotAt(f); return ['pull', 'hand1', 'cut'].includes(S.id) ? { hand: handAt(PULLX, 0.4 + 0.12, pullArm(f)) } : {}; };
export const actorsAt = (f, T) => {
  const S = shotAt(f), out = [];
  const A = (who, opts, pos, extra = {}) => { const o = { blink: blinkAt(f, who.length * 7 + who.charCodeAt(1)), ...opts }, cy = 975; out.push({ key: who + JSON.stringify(o) + (extra.pk || ''), draw: (p) => { const g = p.g; g.save(); g.translate(300, cy); g.scale(CS, CS); T.rick(g, CAST[who], o); g.restore(); }, x: pos[0], y: pos[1], z: pos[2], ground: extra.g0 ?? 0, ...extra }); };
  const cat = (pos, m, s = 0.55, flip = false) => { const ph = r1(f * 0.62); out.push({ key: 'cat' + ph + m, draw: (p) => { const g = p.g; g.save(); g.translate(300, 975); g.scale(1.35, 1.35); T.drawCat(g, ph, m); g.restore(); }, x: pos[0], y: pos[1], z: pos[2], s, flip, ground: 0 }); };
  const bob = (k = 0) => Math.abs(Math.sin(f * 0.4 + k)), osc = (w, k = 0) => r1(0.5 + 0.5 * Math.sin(f * w + k));
  switch (S.id) {
    case 'open': A('man', { expr: f < 14 ? 'shock' : 'panic', L: 'up', R: { a: 'wave', b: 'up', t: osc(0.6) }, headTilt: tilt(f, 7, 0.4) }, [0.5, 0, 0.4]); cat([-0.56 + f * 0.006, 0.92 + 0.2 * Math.abs(Math.sin(f * 0.23)), 1.42], 'run', 0.42, true); break;
    case 'film': A('woman', { expr: f < 62 ? 'smile' : 'shock', L: f < 62 ? 'hold' : 'wave', R: { a: 'holdUp', b: 'hold', t: r1(smooth(ramp(f, 27, 47))) }, look: f < 62 ? 0.4 : -0.2, headTilt: tilt(f, 5, 0.2) }, [0.1, 0, 0.4]); break;
    case 'engineer': A('inv', { expr: f < 98 ? 'think' : 'proud', ...mo('Talking', f - 76, { noR: true, legs: false }), R: { a: 'holdUp', b: 'wave', t: osc(0.3) }, propR: 'pencil', look: tilt(f, 1, 0.15), headTilt: tilt(f, 5, 0.2) }, [100, 0, 0.35]); break;
    case 'sides': A('inv', { expr: 'sly', L: { a: 'point', b: 'hip', t: f < 124 ? 1 : 0 }, R: { a: 'point', b: 'hip', t: f < 130 ? 1 : 0 }, headTilt: tilt(f, 7, 0.3), look: tilt(f, 1, 0.22) }, [200, -1.15, -0.75], { g0: -3, s: 1.6 }); break;
    case 'press': A('inv', { expr: 'sly', L: 'hang', R: 'hang', look: 1, headTilt: 5 }, [199.55, -0.72, -1.3], { g0: -3 }); break;
    case 'locks': A('inv', { expr: f < 222 ? 'hungry' : f < 238 ? 'proud' : 'wink', ...(f < 238 ? { L: f < 221 ? 'up' : 'hip', R: f < 226 ? 'up' : 'hip' } : { L: 'thumb', R: 'thumb' }), squash: f >= 222 && f < 232 ? 0.03 : 0, headTilt: tilt(f, 6, 0.25) }, [100, 0, 0.35]); break;
    case 'crowd': { const P = []; [[0, 0.55, 3], [0.6, -0.35, 3], [1.2, -1.25, 4]].forEach(([y, z, n]) => { for (let i = 0; i < n; i++) P.push([(i - (n - 1) / 2) * 0.78, y, z]); });
      P.forEach(([x, y, z], k) => { const on = f >= 298 + k * 2.2, wise = k === 4; A('c' + k, on && !wise ? { expr: ['bored', 'sleepy', 'stern', 'bored', 'sad', 'think', 'sleepy', 'bored', 'stern', 'sad'][k], ...mo('Shrugging', (f - 298) * 1.2 + k * 7), headTilt: tilt(f, 5, 0.2, k) } : { expr: on ? 'beam' : 'smile', L: 'hip', R: on ? 'up' : 'holdUp', propR: 'fbox', headTilt: tilt(f, 5, 0.3, k) }, [400 + x, y + (f < 298 ? 0.06 * bob(k) : wise ? 0.14 * bob() : 0), z], { s: 0.88, g0: y, tint: on && !wise ? '#ffb0b0' : '#ffffff' }); }); break; }
    case 'ignore': A('woman', { expr: 'bored', L: 'hip', R: 'holdUp', propR: 'phone', look: 0.9, headTilt: r1(6 + 2 * Math.sin(f * 0.2)) }, [0.42, 0, 0.4]); break;
    case 'confused': A('man', { expr: f < 396 ? 'think' : 'dizzy', L: 'hold', R: { a: 'hold', b: 'chin', t: f < 392 ? 0 : 1 }, look: tilt(f, 1, 0.2), headTilt: tilt(f, 10, 0.16) }, [0, 0, 0.4]); globalThis.SPIN = -f * 0.35; if (f >= 396) out[out.length - 1].key += f; break;
    case 'peek': break;
    case 'pull': { const j = Math.max(0, Math.sin((f - 456) * 0.42)); A('man', { expr: f < 470 ? 'angry' : 'pain', L: pullArm(f), R: 'hip', headTilt: r1(4 + 9 * j), lean: 0 }, [PULLX + 0.05 * j, 0, 0.4], { roll: -0.1 * j }); break; }
    case 'eject': A('man', { expr: f < 540 ? 'nervous' : 'panic', ...(f < 556 ? { L: 'hold', R: 'hold' } : flap(f)), headTilt: tilt(f, 7, 0.5) }, [200 + 0.5 * smooth(ramp(f, 556, 566)) + (f < 556 ? 0.02 * Math.sin(f * 1.3) : 0), -0.15 + (f > 556 ? 0.1 * bob() : 0), -0.95], { g0: -3 }); break;
    case 'away': { const t = ramp(f, 580, 627); A('man', { expr: 'panic', ...run(f, 0), L: 'up', R: 'wave', headTilt: tilt(f, 7, 0.5) }, [0.5, 0.05 * bob(), lerp(1.95, 2.6, t)]); cat([lerp(-0.75, -0.42, t), 0, lerp(2.0, 3.5, smooth(t))], 'run', 0.5, true); break; }
    case 'again': break;
    case 'push2': A('woman', { expr: f < 736 ? 'think' : 'beam', L: 'hang', R: 'hang', headTilt: tilt(f, 6, 0.2), look: f < 736 ? tilt(f, 1, 0.2) : 0 }, [200, -1.15, -0.75], { g0: -3, s: 1.6 }); break;
    case 'xray': break;
    case 'lock': A('woman', { expr: f < 828 ? 'hungry' : 'laugh', ...(f < 828 ? { L: 'up', R: 'up' } : flap(f)), headTilt: tilt(f, 7, 0.35) }, [200, -0.35, -0.95], { g0: -3 }); break;
    case 'hand1': A('man', { expr: f < 885 ? 'smile' : 'bliss', L: pullArm(f), R: 'holdUp', propR: 'coffee', look: -0.5, headTilt: tilt(f, 5, 0.16) }, [PULLX, 0, 0.4]); break;
    case 'cut': A('man', { expr: f < 936 ? 'sly' : f < 952 ? 'beam' : 'wink', L: pullArm(f), R: 'holdUp', propR: 'coffee', headTilt: tilt(f, 6, 0.2) }, [PULLX, 0, 0.4]); if (f >= 940) cat([-0.56, 0.9 - 0.45 * (1 - back(ramp(f, 940, 950))), 0.62], 'sit', 0.5, true); break;
  }
  return out; };
const q2 = (x) => Math.round(x * 100) / 100;
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
export const fxAt = (f, T) => { const S = shotAt(f), out = [];
  const puff = (a, x, z, s = 1, n = 16, y = 0) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('puff' + t, (p) => { p.g.translate(150, 560); p.g.scale(1.4, 1.4); T.fxPuff(p, t); }, [x, y, z], s)); };
  const star = (a, b, x, y, z, s, seed = 0, c = '#ffe45c') => { if (f < a || f > b) return; const t = q2(Math.abs(Math.sin((f - a) * 0.22 + seed))); out.push(FX('st' + t + c, (p) => { const g = p.g; g.translate(300, 500); g.scale(t, t); g.beginPath(); for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4, r = i % 2 ? 60 : 230; g.lineTo(Math.cos(a) * r, Math.sin(a) * r); } g.closePath(); g.fillStyle = c; g.fill(); g.lineWidth = 22; g.lineJoin = 'round'; g.strokeStyle = '#2b1f1c'; g.stroke(); }, [x, y - s * 1.07, z], s)); };
  const pop = (a, x, y, z, s, n = 9, c = '#ffe45c') => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('pop' + t + c, (p) => { const g = p.g; g.translate(300, 500); g.lineCap = 'round'; for (const [w, k] of [[30, '#2b1f1c'], [15, c]]) { g.lineWidth = w; g.strokeStyle = k; for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6, r0 = 90 + 150 * t, r1 = r0 + 70 * (1 - t) + 4; g.beginPath(); g.moveTo(Math.cos(a) * r0, Math.sin(a) * r0); g.lineTo(Math.cos(a) * r1, Math.sin(a) * r1); g.stroke(); } } }, [x, y - s * 1.07, z], s)); };
  if (S.id === 'film') { puff(62, -0.05, 1.6, 0.35, 12, 0.9); pop(62, 0, 1.05, 1.55, 0.6); }
  if (S.id === 'sides') { star(128, 151, 199.55, 0.9, 0.5, 0.14, 0); star(126, 151, 200.5, 0.95, 0.5, 0.11, 2); }
  if (S.id === 'press') pop(172, 201.05, 0.36, 0.3, 0.26);
  if (S.id === 'locks') { pop(221, 99.4, 1.1, 1.35, 0.6); pop(226, 100.6, 1.1, 1.35, 0.6); star(236, 262, 99.5, 1.9, 0.9, 0.16, 1); star(238, 262, 100.55, 2.0, 0.9, 0.2, 2.2); }
  if (S.id === 'crowd') { star(300, 330, 399.72, 2.62, 0.1, 0.13, 0); star(300, 330, 400.3, 2.55, 0.1, 0.1, 1.5); }
  if (S.id === 'eject') { pop(556, 200, 0.6, 0.5, 1.3, 10); puff(556, 199.6, 0.4, 0.8, 16, 0.1); puff(557, 200.2, 0.4, 0.8, 16, 0.1); }
  if (S.id === 'away') { puff(590, -0.25, 2.2, 0.8); for (let i = 0; i < 5; i++) puff(594 + i * 7, 0.45 * (i % 2 ? 1 : -1), 2.3 + i * 0.25, 0.5); }
  if (S.id === 'push2') { pop(736, 199.16, 0.26, 0.2, 0.55); pop(736, 200.84, 0.26, 0.2, 0.55); star(738, 754, 199.6, 0.75, 0.4, 0.16, 0.6); star(738, 754, 200.45, 0.72, 0.4, 0.13, 1.6); }
  if (S.id === 'xray') pop(784, 200.56, 0.32, 0.31, 0.24);
  if (S.id === 'lock') { pop(828, 200, 0.65, 0.85, 0.95); star(832, 846, 199.45, 1.1, 0.6, 0.2, 0.6); star(832, 846, 200.55, 1.15, 0.6, 0.16, 1.4); }
  if (S.id === 'cut') { const H = worldAt(f).hand; pop(936, -0.22, 1.15, 1.35, 0.55); star(942, 968, H[0] - 0.22, H[1] - 0.05, H[2] + 0.2, 0.13, 0.4); star(944, 968, H[0] + 0.15, H[1] - 0.4, H[2] + 0.2, 0.1, 1.7); star(946, 968, -0.25, 1.28, 1.3, 0.1, 2.6); }
  return out; };
