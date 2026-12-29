// "Chips hiylasi": why chips bags are half empty. 38.48 s, 1155 frames. Shot cuts sit on the word starts (frames) from transcribe.py
export const FPS = 30, TOTAL = 1155;
export const SX = { fab: 0, park: 100, inside: 200, sky: 300, gate: 400, stage: 500, lair: 600, lab: 700, kit: 800, road: 900, seat: 1000, cargo: 1100, shop: 1200 };
export const SHOTS = [
  { id: 'open', a: 0, b: 43, set: 'fab' }, { id: 'half', a: 44, b: 135, set: 'fab' }, { id: 'gas', a: 136, b: 193, set: 'fab', flip: 1 }, { id: 'mad', a: 194, b: 241, set: 'park' }, { id: 'look', a: 242, b: 278, set: 'inside' },
  { id: 'float', a: 279, b: 322, set: 'sky' }, { id: 'laugh', a: 323, b: 367, set: 'gate' }, { id: 'mail', a: 368, b: 400, set: 'gate', flip: 1 }, { id: 'puppet', a: 401, b: 480, set: 'stage' }, { id: 'evil', a: 481, b: 543, set: 'lair' },
  { id: 'but', a: 544, b: 622, set: 'lab' }, { id: 'azot', a: 623, b: 681, set: 'lab', flip: 1 }, { id: 'oxy', a: 682, b: 735, set: 'inside' }, { id: 'soft', a: 736, b: 781, set: 'kit' }, { id: 'taste', a: 782, b: 816, set: 'kit', flip: 1 },
  { id: 'truck', a: 817, b: 900, set: 'road' }, { id: 'airbag', a: 901, b: 952, set: 'seat' }, { id: 'gap', a: 953, b: 1009, set: 'cargo' }, { id: 'bump', a: 1010, b: 1050, set: 'road' }, { id: 'crush', a: 1051, b: 1095, set: 'cargo' }, { id: 'flour', a: 1096, b: 1154, set: 'shop' } ];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
export const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
export const back = (t, s = 1.7) => { t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1; };
export const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
export const ramp = (f, a, b) => clamp((f - a) / (b - a));
// road bumps: a hop of 11 frames after each hit
export const HOPS = [[834, 0.22], [860, 0.26], [884, 0.24], [1016, 0.42], [1029, 0.36], [1041, 0.5]];
export const bumpY = (f) => HOPS.reduce((y, [t, h]) => { const u = (f - t) / 11; return y + (u > 0 && u < 1 ? h * Math.sin(u * Math.PI) : u >= 1 && u < 1.6 ? -0.05 * Math.sin((u - 1) / 0.6 * Math.PI) : 0); }, 0);
export const roadX = (f) => f * 0.3;
// customers hanging from their bags, puppets on strings
export const floatP = (f, i) => { const t = f - 279, b = [[0, 0.0, 0.5], [-0.95, 0.55, -0.7], [0.95, -0.35, -0.6]][i]; return [b[0], b[1] + (i ? 0.011 * t : 0) + 0.09 * Math.sin(f * 0.14 + i * 2), b[2]]; };
export const puppetHands = (f) => [-1, 1].map((s, i) => [s * 0.66, 2.62 + 0.1 * Math.sin(f * 0.3 + i * 2.6), -1.2]);
export const puppetP = (f, i) => { const b = [[-1.02, 0.75], [0, 1.05], [1.02, 0.75]][i]; return [b[0] + 0.05 * Math.sin(f * 0.15 + i), 0.06 + 0.16 * Math.abs(Math.sin(f * 0.3 + i * 1.3)), b[1]]; };

const BASE = { az: 118, el: 56, sky: '#dfe6ff', ground: '#a88a8a', hemi: 1.75, sun: '#fff0d2', sunI: 1.75, fog: '#eaf4ff', fogNear: 22, fogFar: 90,
  skyTop: '#3f80d4', skyHor: '#c3daf2', sat: 1.22, vig: 0.42, shadowExt: 9, bloom: 0.5, ao: 0.5, rim: 0.12 };
const OUT = { fogNear: 60, fogFar: 260, fog: '#cfe4ff', shadowExt: 12, az: 100, sunI: 1.9, skyTop: '#3f8fe8', skyHor: '#cfeaff' };
const LS = { park: OUT, gate: OUT, road: { ...OUT, skyTop: '#2f9af0', skyHor: '#bfeaff', az: 70 }, sky: { ...OUT, fogNear: 40, fogFar: 140 }, inside: { hemi: 1.9, sunI: 1.3, az: 90, el: 40, shadowExt: 6 },
  stage: { sky: '#c4b0ff', ground: '#6a3a50', hemi: 1.3, sunI: 1.9, vig: 0.6, el: 62, az: 100, bloom: 0.7 }, lair: { sky: '#b48aff', ground: '#6a2a30', hemi: 1.25, sun: '#ffb070', sunI: 1.5, vig: 0.66, bloom: 0.9, az: 70, el: 40 },
  kit: { gain: '#fff6e4' }, seat: { ...OUT, shadowExt: 6 }, cargo: { hemi: 1.6, sunI: 1.5, vig: 0.55, az: 80, el: 48 }, lab: { hemi: 1.8 } };
export const lightFor = (S, f) => { const L = { ...BASE, ...(LS[S.set] || {}), ...(S.flip ? { az: 62 } : {}) };
  if (S.id === 'evil' && [486, 505, 518, 533].some((k) => f >= k && f < k + 4)) Object.assign(L, { sky: '#ffffff', hemi: 2.5, sunI: 0.6 });
  if (S.id === 'soft' && ((f - 736) / 15) % 1 >= 0.55) Object.assign(L, { sky: '#8a9aff', hemi: 1.15, sunI: 0.9, gain: '#e4e8ff' });
  if (S.id === 'oxy' && f > 692) { const p = 0.5 + 0.5 * Math.sin(f * 0.5); Object.assign(L, { sky: p > 0.5 ? '#ffb0a8' : '#ffc8c0', gain: '#fff0ec', vig: 0.55 }); }
  if (S.id === 'azot') Object.assign(L, { gain: '#f0faff' }); return L; };
// camera keys in the local coordinates of each set
const K = (f, pos, look, fov, roll = 0) => ({ f, pos, look, fov, roll });
const CAMS = {
  open: [K(0, [0.1, 1.55, 3.0], [0, 1.65, 0], 50, -7), K(9, [0, 1.5, 3.5], [0, 1.6, 0], 52, -3), K(43, [-0.35, 1.75, 5.6], [0, 1.75, 0], 54, 2)],
  half: [K(44, [-0.8, 1.5, 5.2], [-0.2, 1.5, 0], 50, 3), K(96, [0.1, 1.65, 5.9], [-0.05, 1.6, 0], 50, 0), K(135, [0.2, 1.8, 5.4], [-0.08, 1.65, 0], 50, -3)],
  gas: [K(136, [-1.2, 1.55, 4.3], [0, 1.45, 0], 52, -4), K(193, [0.6, 1.75, 4.7], [-0.05, 1.5, 0], 54, 3)],
  mad: [K(194, [0.5, 1.3, 5.0], [0, 1.55, 0.4], 52, 4), K(241, [-0.3, 1.45, 4.3], [0, 1.5, 0.4], 50, -2)],
  look: [K(242, [0.2, 1.1, 3.9], [0, 1.95, -3], 54, -6), K(278, [-0.15, 1.45, 2.6], [0, 2.05, -3], 56, 4)],
  float: [K(279, [0.6, 0.0, 5.4], [0, 1.6, 0], 54, -5), K(322, [-0.5, 2.6, 5.9], [0, 1.95, 0], 58, 5)],
  laugh: [K(323, [0.4, 1.35, 7.9], [0, 1.6, 2], 52, -3), K(367, [-0.4, 1.6, 8.8], [0, 2.3, 1], 56, 2)],
  mail: [K(368, [0.8, 1.7, 6.2], [0, 1.35, 2.5], 48, 4), K(400, [-0.2, 1.5, 5.4], [0, 1.25, 2.5], 48, -2)],
  puppet: [K(401, [0.7, 0.9, 4.6], [0, 1.25, 0.4], 54, 4), K(434, [0.2, 1.5, 6.0], [0, 1.95, 0], 54, 0), K(480, [-0.4, 1.9, 5.2], [0, 2.15, 0], 54, -3)],
  evil: [K(481, [-0.7, 0.7, 4.8], [0, 1.6, 0], 52, 5), K(520, [0.3, 0.8, 4.3], [0.1, 1.6, 0], 52, -3), K(543, [0.1, 1.2, 3.2], [0, 1.65, 0.2], 48, -7)],
  but: [K(544, [-0.7, 1.55, 2.5], [-0.55, 1.5, 0.4], 46, -6), K(568, [-0.2, 1.5, 5.7], [0.03, 1.4, 0.4], 48, 0), K(622, [0.35, 1.45, 5.2], [0.05, 1.4, 0.4], 48, 3)],
  azot: [K(623, [-0.6, 1.5, 5.9], [-0.02, 1.6, 0.2], 50, -3), K(681, [0.4, 1.6, 5.5], [0, 1.6, 0.3], 50, 3)],
  oxy: [K(682, [0.3, 1.35, 4.0], [0, 1.25, 0], 52, -3), K(735, [-0.25, 1.75, 4.9], [0, 1.55, 0], 56, 4)],
  soft: [K(736, [0.4, 1.95, 2.9], [0, 1.85, 0], 46, 2), K(781, [-0.2, 1.85, 2.35], [0, 1.72, 0], 46, -3)],
  taste: [K(782, [-0.3, 1.6, 4.0], [0, 1.5, 1], 46, -3), K(816, [0.2, 1.6, 3.1], [0, 1.55, 1], 46, 5)],
  truck: [K(817, [-1.9, 1.7, 4.9], [-0.9, 1.75, 0], 46, -2), K(846, [-0.4, 1.9, 6.4], [-0.5, 1.75, 0], 50, 1), K(900, [5.6, 1.9, 9.6], [0.3, 1.6, 0], 46, -2)],
  airbag: [K(901, [0.4, 1.7, 5.5], [0.02, 1.6, 0], 44, 2), K(911, [0.3, 1.7, 5.2], [0.02, 1.6, 0], 44, 0), K(952, [-0.3, 1.75, 4.6], [-0.05, 1.6, 0], 44, -3)],
  gap: [K(953, [0.6, 1.5, 5.4], [0, 1.0, 0.4], 46, 3), K(1009, [-0.4, 1.35, 4.5], [0, 0.8, 0.5], 46, -3)],
  bump: [K(1010, [7.2, 1.1, 7.6], [0.4, 1.7, 0], 46, 4), K(1050, [5.0, 1.4, 9.6], [0.2, 1.7, 0], 46, -5)],
  crush: [K(1051, [-0.4, 1.5, 5.6], [0, 1.15, 0.4], 45, -3), K(1095, [0.4, 1.9, 4.9], [0, 0.8, 0.7], 45, 3)],
  flour: [K(1096, [0.4, 1.95, 5.6], [0.08, 1.85, 0.8], 47, 3), K(1130, [0.05, 1.95, 5.2], [0.05, 1.85, 0.8], 48, 0), K(1154, [-0.1, 1.85, 3.9], [-0.05, 1.6, 0.6], 46, -3)] };
const FOCUS = { open: [0, 1.5, 0.9], half: [0, 1.5, 0.2], gas: [0, 1.3, 0], mad: [0, 1.4, 0.6], look: [0, 2, -3], float: [0, 1.5, 0.3], laugh: [0, 1.4, 3], mail: [0, 1.4, 2.6], puppet: [0, 1.5, 0.6], evil: [0, 1.5, 0.3], but: [0, 1.4, 0.4], azot: [0.3, 1.5, 0.4], oxy: [0, 1.4, 0.5], soft: [0, 1.7, 0.1], taste: [0, 1.5, 1], truck: [0, 1.5, 0.5], airbag: [0, 1.5, 0.2], gap: [0, 1, 0.5], bump: [0.5, 1.5, 0.5], crush: [0, 1, 0.5], flour: [0, 1.4, 0.9] };
const KICKS = [[7, 0.06], [68, 0.02], [180, 0.02], [207, 0.02], [505, 0.03], [518, 0.03], [546, 0.04], [609, 0.05], [692, 0.02], [834, 0.02], [860, 0.02], [912, 0.06], [1021, 0.03], [1034, 0.03], [1046, 0.04], [1052, 0.06], [1064, 0.05], [1078, 0.06]];
const keyed = (Q, f) => { if (f <= Q[0].f) return { ...Q[0] }; if (f >= Q[Q.length - 1].f) return { ...Q[Q.length - 1] };
  for (let i = 0; i < Q.length - 1; i++) if (f <= Q[i + 1].f) { const u = (f - Q[i].f) / (Q[i + 1].f - Q[i].f), t = Q.length === 2 ? lerp(u, smooth(u), 0.5) : smooth(u), a = Q[i], b = Q[i + 1]; return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll, b.roll, t) }; } };
export const camAt = (f) => { const S = shotAt(f), o = SX[S.set], c = keyed(CAMS[S.id], f); c.pos = [c.pos[0] + o + 0.012 * Math.sin(f * 0.13), c.pos[1] + 0.010 * Math.sin(f * 0.17 + 1), c.pos[2]]; c.look = [c.look[0] + o, c.look[1], c.look[2]];
  for (const [t, a] of KICKS) { const d = f - t; if (d >= 0 && d < 8) { const s = (d % 2 ? -1 : 1) * a * (1 - d / 8); c.look[1] += s * 2; c.roll += s * 22; } }
  c.flash = Math.max(0, ...SHOTS.slice(1).map((s) => (f >= s.a && f < s.a + 2 ? 0.07 * (1 - (f - s.a) / 2) : 0)), f >= 7 && f < 11 ? 0.35 * (1 - (f - 7) / 4) : 0, f >= 912 && f < 915 ? 0.3 * (1 - (f - 912) / 3) : 0);
  const F = FOCUS[S.id]; c.F = [F[0] + o, F[1], F[2]]; c.shadowAt = [c.F[0], 0, F[2]]; return c; };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f); return { focus: dist(C.pos, C.F), cinf: ['gate', 'road', 'sky'].includes(S.set) ? 0 : ['fab', 'cargo', 'inside', 'stage'].includes(S.set) ? 7 : 11, near: 0.12 }; };
const CAST = {
  boss: { outfit: 'suit', top: '#b81f6a', tie: '#ffcf2e', shirt: '#fff4dc', hairStyle: 'bald', hair: '#e0702a', moustache: '#e0702a' },
  devil: { outfit: 'suit', top: '#c8182c', tie: '#1a1020', shirt: '#3a1430', hat: 'horns', hair: '#e0702a', moustache: '#e0702a' },
  ish1: { outfit: 'overalls', top: '#fff4dc', pants: '#1f86e8', hat: 'hairnet', hatCol: '#bfe8ff' }, ish2: { outfit: 'overalls', top: '#fff4dc', pants: '#ff8a14', hat: 'hardhat', hatCol: '#ffd42e' },
  olima: { outfit: 'lab', shirt: '#8a5af0', hairStyle: 'lola', hair: '#20304a', glasses: 'round' },
  rustam: { outfit: 'tee', top: '#ff8a14', pants: '#2b4a8a', hairStyle: 'spiky', hair: '#20242e' }, malika: { outfit: 'dress', top: '#12a89a', hairStyle: 'lola', hair: '#8a2a1a' },
  tohir: { outfit: 'hoodie', top: '#e8323c', hat: 'beanie', hatCol: '#2b66d8' }, buvi: { outfit: 'dress', top: '#7a4fd0', hairStyle: 'bun', hair: '#d8dce6', glasses: 'round' },
  anvar: { outfit: 'apron', top: '#2f9be8', hat: 'flatcap', hatCol: '#5a7a3a', moustache: '#3a2a22' }, gulya: { outfit: 'school', top: '#fff', tie: '#e8323c', pants: '#2f5ac8', hairStyle: 'curly', hair: '#c8641e' },
};
const blinkAt = (f, seed) => ((f + seed * 13) % (38 + (seed * 17) % 31) < 4 ? 1 : 0);
const CS = 1.25, talk = (f, a, b) => (f >= a && f <= b && Math.floor(f / 3) % 2 ? 1 : 0);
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
  const S = shotAt(f), ox = SX[S.set], out = [];
  const A = (who, opts, pos, extra = {}) => { const o = { blink: blinkAt(f, who.length * 7), ...opts }, cy = extra.cy ?? 975;
    out.push({ key: who + JSON.stringify(o) + cy + (extra.pk || ''), draw: (p) => { const g = p.g; g.save(); g.translate(300, cy); g.scale(extra.cs || CS, extra.cs || CS); T.rick(g, CAST[who], o); if (extra.post) extra.post(g); g.restore(); }, ground: extra.g0 ?? 0, ...extra, x: pos[0] + ox, y: pos[1], z: pos[2] }); };
  const bob = (k = 0) => Math.abs(Math.sin(f * 0.4 + k)), osc = (w, k = 0) => r1(0.5 + 0.5 * Math.sin(f * w + k));
  const over = (n, dx, dy, s) => ({ over: [n, dx, dy, s] });
  switch (S.id) {
    case 'open': { const t = f - 7; A('boss', { expr: t < 0 ? 'nervous' : t < 6 ? 'panic' : 'laugh', ...(t < 0 ? { L: 'up', R: 'up' } : flap(f)), headTilt: tilt(f, t < 0 ? 3 : 7, t < 0 ? 2.2 : 0.4) }, [0, t < 0 ? 0 : 0.42 * Math.sin(Math.PI * clamp(t / 13)) + (t > 13 ? 0.1 * bob() : 0), lerp(0.95, 1.25, clamp(t / 12))]);
      [['ish1', -1.35, 0.1], ['ish2', 1.35, 0.1]].forEach(([w, x, z], k) => A(w, { expr: t < 0 ? 'shock' : 'panic', ...(t < 0 ? { L: 'hold', R: 'hold' } : flap(f, k)), headTilt: tilt(f, 6, 0.5, k) }, [x * (1 + 0.18 * clamp(t / 10)), 0.08 * bob(k), z])); break; }
    case 'half': { const p = f >= 56 && f < 74; A('boss', { expr: f < 72 ? 'sly' : f < 92 ? 'proud' : f < 118 ? 'wink' : 'sly', L: 'hip', R: p ? 'point' : f < 92 ? 'hip' : f < 118 ? 'mouth' : { a: 'point', b: 'wave', t: osc(0.3) }, look: f < 92 ? 0.6 : 0, headTilt: tilt(f, 5, 0.2) }, [-0.88, 0, 1.0]); break; }
    case 'gas': { A('boss', { expr: f < 170 ? 'stern' : 'proud', L: 'hip', R: f < 170 ? { a: 'point', b: 'up', t: osc(0.5) } : 'point', talk: talk(f, 138, 190), look: 0.5, headTilt: tilt(f, 6, 0.3) }, [-0.72, 0, 0.95]); A('ish1', { expr: 'nervous', ...mo('Pick_Fruit', (f - 136) * 1.6, { amp: 1.5 }), headTilt: tilt(f, 5, 0.35) }, [0.8, 0.62, -0.95], { g0: 0, blob: false }); break; }
    case 'mad': { const t = f >= 206; A('rustam', { expr: t ? 'angry' : 'hungry', L: 'up', R: 'up', headTilt: tilt(f, 6, t ? 0.8 : 0.3), look: 0 }, [0, 0.02 * bob(), 0.35]); A('malika', { expr: f < 214 ? 'shock' : 'angry', L: f < 214 ? 'hang' : { a: 'wave', b: 'up', t: osc(0.7) }, R: 'point', look: 0.5, headTilt: tilt(f, 7, 0.4) }, [-0.98, 0, -0.35]); A('tohir', { expr: f < 218 ? 'shock' : 'stern', R: f < 218 ? 'hang' : { a: 'wave', b: 'up', t: osc(0.7, 2) }, L: 'point', look: -0.5, headTilt: tilt(f, 7, 0.4, 2) }, [0.98, 0, -0.35]); break; }
    case 'look': { [['malika', -0.95, -0.85, -4.3], ['tohir', 0.95, -0.85, -4.3], ['rustam', 0, -1.15, -4.0]].forEach(([w, x, y, z], k) => A(w, { expr: f < 252 ? 'think' : f < 264 ? 'shock' : 'angry', L: 'hang', R: 'hang', talk: k === 2 ? talk(f, 244, 268) : 0, headTilt: r1((f > 260 ? 9 : 4) * Math.sin(f * (f > 260 ? 0.6 : 0.25) + k)) }, [x, y + 0.03 * Math.sin(f * 0.3 + k), z], { blob: false, s: 1.95 })); break; }
    case 'float': ['rustam', 'malika', 'tohir'].forEach((w, i) => { const [x, y, z] = floatP(f, i), lg = Math.sin(f * 0.35 + i); A(w, { expr: ['panic', 'shock', 'pain'][i], L: 'up', R: 'up', ...{ mo: { root: [0, 0], lean: r1(6 * lg), legs: [[[r1(-14 + 16 * lg), 118], [r1(-22 + 10 * lg), 112]], [[r1(14 + 16 * lg), 118], [r1(24 + 10 * lg), 108]]] } }, headTilt: r1(6 * lg) }, [x, y + 0.36, z], { blob: false }); }); break;
    case 'laugh': { A('boss', { expr: f < 348 ? 'stern' : 'nervous', L: 'hip', R: f < 350 ? 'hip' : 'mouth', headTilt: tilt(f, 5, 0.3) }, [0, 0.02, 0.95]);
      [['malika', -1.15, 3.6, 0], ['tohir', 1.15, 3.7, 1], ['buvi', -0.75, 2.5, 2], ['gulya', 0.72, 2.45, 3], ['rustam', -1.75, 2.7, 4], ['anvar', 1.75, 2.8, 5]].forEach(([w, x, z, k]) => A(w, { expr: 'laugh', ...(k % 3 === 2 ? mo('Laughing', f * 1.3 + k * 20, { amp: 1.5 }) : x < 0 ? { R: 'point', L: k % 2 ? 'mouth' : { a: 'hip', b: 'wave', t: osc(0.4, k) } } : { L: 'point', R: k % 2 ? 'mouth' : { a: 'hip', b: 'wave', t: osc(0.4, k) } }), look: x < 0 ? 0.6 : -0.6, headTilt: tilt(f, 9, 0.5, k) }, [x, 0.09 * bob(k), z])); break; }
    case 'mail': A('boss', { expr: f < 378 ? 'shock' : 'panic', ...flap(f), headTilt: tilt(f, 8, 0.5) }, [0, 0.03 * bob(), 2.35]); break;
    case 'puppet': { A('boss', { expr: f < 440 ? 'sly' : 'grin', L: 'holdUp', R: 'holdUp', look: tilt(f, 0.8, 0.12), headTilt: tilt(f, 6, 0.18) }, [0, 0.02 * bob(), -1.4], { s: 2.15, blob: false });
      ['malika', 'rustam', 'tohir'].forEach((w, i) => { const [x, y, z] = puppetP(f, i); A(w, { expr: 'dizzy', L: { a: 'holdUp', b: 'wave', t: osc(0.3, i) }, R: { a: 'wave', b: 'holdUp', t: osc(0.3, i) }, ...(i === 1 ? { propR: 'qadoq' } : { propL: 'qadoq' }), headTilt: tilt(f, 10, 0.3, i) }, [x, y, z], { s: 0.72 }); }); break; }
    case 'evil': { A('devil', { expr: f < 500 ? 'sly' : 'laugh', ...(f < 500 ? { L: 'hold', R: 'hold' } : { L: { a: 'up', b: 'wave', t: osc(0.5) }, R: { a: 'wave', b: 'up', t: osc(0.5) } }), headTilt: tilt(f, 7, f < 500 ? 0.2 : 0.5) }, [0, 0.05 * (f < 500 ? 0 : bob()), 0.35]); break; }
    case 'but': { A('olima', { expr: f < 566 ? 'stern' : f < 600 ? 'smile' : 'stern', L: 'hip', R: f < 566 ? 'up' : 'point', look: f < 566 ? 0 : 0.7, talk: talk(f, 548, 618), headTilt: f < 566 ? tilt(f, 4, 0.5) : f > 600 ? r1(8 * Math.sin(f * 0.6)) : tilt(f, 5, 0.25) }, [-0.58, 0, 0.75]); break; }
    case 'azot': { A('olima', { expr: 'beam', L: 'hip', R: f < 650 ? 'point' : 'thumb', talk: talk(f, 624, 676), look: 0.6, headTilt: tilt(f, 6, 0.28) }, [-0.72, 0, 1.1]); break; }
    case 'taste': { const g = f >= 792; A('gulya', { expr: f < 789 ? 'hungry' : f < 794 ? 'chew' : f < 802 ? 'shock' : 'dizzy', L: f < 794 ? 'hip' : { a: 'wave', b: 'up', t: osc(0.6) }, R: f < 794 ? 'mouth' : 'chin', ...(f < 790 ? { propR: 'eskichip' } : {}), headTilt: tilt(f, g ? 9 : 4, g ? 0.7 : 0.3) }, [0, 0, 1.0], { tint: g ? `rgb(${Math.round(lerp(255, 176, ramp(f, 794, 806)))},255,${Math.round(lerp(255, 150, ramp(f, 794, 806)))})` : '#ffffff' }); globalThis.SPIN = -f * 0.35; if (f >= 802) out[0].key += f; break; }
    case 'flour': { const w = f >= 1122; A('rustam', { expr: f < 1108 ? 'hungry' : f < 1134 ? 'shock' : f < 1146 ? 'sad' : 'bored', ...(f < 1134 ? { L: 'hip', R: 'wave' } : { L: 'hang', R: 'hang' }), headTilt: tilt(f, f < 1134 ? 5 : 3, f < 1134 ? 0.5 : 0.15) }, [-0.52, 0.22, 0.42], { g0: 0, pk: w ? 'un' : '', post: w ? (g) => T.drawProp(g, 'un', 0, -542, 1) : null }); A('anvar', { expr: f < 1112 ? 'smile' : f < 1134 ? 'shock' : 'nervous', L: f < 1112 ? 'hip' : 'mouth', R: f < 1134 ? 'hip' : 'mouth', look: -0.7, headTilt: tilt(f, 5, 0.25, 1) }, [1.02, 0.1, -0.55], { g0: 0 }); break; }
  }
  return out; };
const q2 = (x) => Math.round(x * 100) / 100;
export const fxAt = (f, T) => { const S = shotAt(f), ox = SX[S.set], out = [], FX = (key, draw, pos, s, extra = {}) => out.push({ key, draw, x: pos[0] + ox, y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
  const puff = (a, x, y, z, s = 1, n = 16) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); FX('puff' + t, (p) => { p.g.translate(150, 560); p.g.scale(1.4, 1.4); T.fxPuff(p, t); }, [x, y, z], s); };
  const burst = (a, x, y, z, s, n = 10, c = '#ffe45c') => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); FX('b' + t + c, (p) => { p.g.translate(50, 450); T.fxBurst(p, t, c, 12, 60, 240); }, [x, y, z], s); };
  if (S.id === 'open') { burst(7, 0, 0.6, 0.2, 2.2, 9); puff(7, -0.9, 0.5, 0.3, 1.4); puff(8, 0.9, 0.5, 0.3, 1.4); }
  if (S.id === 'half') { for (let i = 0; i < 5; i++) puff(74 + i * 8, 0.42 + (i % 2 ? 0.25 : -0.25), 2.05, 0.3, 0.45, 12); burst(121, 0.42, 1.0, 0.7, 1.2, 10); }
  if (S.id === 'gas') for (let i = 0; i < 4; i++) { const a = Math.round(136 + i * 14.5); puff(a + 1, -0.2, 1.35, 0.3, 0.55, 12); puff(a + 3, 0.25, 1.35, 0.3, 0.5, 12); }
  if (S.id === 'mad') { puff(205, 0, 1.0, 0.75, 0.8, 18); puff(209, 0.1, 0.8, 0.75, 0.7, 18); }
  if (S.id === 'but') burst(609, 0.62, 0.5, 1.2, 1.4, 10, '#ff8a7a');
  if (S.id === 'azot') burst(666, 0.55, 0.7, 0.95, 1.6, 12, '#aef0ff');
  if (S.id === 'taste') { for (let i = 0; i < 3; i++) puff(796 + i * 6, 0.2 + i * 0.12, 0.9, 1.3, 0.4, 12); }
  if (S.id === 'truck' || S.id === 'bump') for (const [t] of HOPS) { puff(t + 11, -1.8, -0.3, 1.0, 0.9); puff(t + 12, 1.4, -0.3, 1.1, 0.8); }
  if (S.id === 'airbag') { burst(911, 0.35, 0.7, 0.5, 1.7, 9); }
  if (S.id === 'gap') for (let i = 0; i < 3; i++) { puff(971 + i * 6, [-0.95, 0.95, 0][i], 0.9, 0.9, 0.6); puff(976 + i * 6, [-0.7, 0.7, 0.3][i], 1.1, 0.9, 0.5); }
  if (S.id === 'crush') [1052, 1064, 1078].forEach((t, i) => { burst(t, [-0.95, 0.95, 0][i], -0.15, [0.8, 0.8, 1.4][i], 1.3, 9); puff(t, [-1.2, 1.2, -0.4][i], -0.1, 1.2, 0.9); puff(t + 1, [-0.6, 0.6, 0.4][i], -0.1, 1.3, 0.9); });
  if (S.id === 'flour') { for (let i = 0; i < 6; i++) puff(1109 + i * 4, (i % 2 ? 0.6 : 0), 0.75, 1.3, 0.55); puff(1121, -0.35, 1.0, 1.35, 1.4, 20); puff(1132, -0.5, 0.9, 1.3, 1.1, 20); puff(1132, 0.5, 0.9, 1.3, 1.1, 20); puff(1146, 0.0, 1.05, 1.0, 0.4, 9); }
  return out; };
