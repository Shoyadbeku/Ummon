// "Samolyotdagi kuldon": why every airliner still has an ashtray in the lavatory. 39.61 s, 1189 frames.
export const FPS = 30, TOTAL = 1189;
export const OX = { cabin: 0, lav: 100, door: 200, hangar: 300, sky: 400, bin: 500, tray: 600, book: 700, studio: 800, swirl: 900 };
export const SEATS = [-1.5, -0.82, 0.82, 1.5], ROWS = [-6.4, -5.1, -3.8, -2.5, -1.2, 0.1, 1.4, 2.7]; export const X_ON = 1008;
export const SHOTS = [
  { id: 'hook', a: 0, b: 43, set: 'cabin' }, { id: 'ban', a: 44, b: 110, set: 'cabin' }, { id: 'eng', a: 111, b: 168, set: 'hangar' }, { id: 'lavin', a: 169, b: 214, set: 'lav' }, { id: 'ash', a: 215, b: 268, set: 'door' },
  { id: 'laughP', a: 269, b: 291, set: 'cabin' }, { id: 'laughD', a: 292, b: 336, set: 'studio' }, { id: 'sign', a: 337, b: 418, set: 'door' }, { id: 'both', a: 419, b: 476, set: 'door' }, { id: 'logic', a: 477, b: 540, set: 'swirl' },
  { id: 'book', a: 541, b: 625, set: 'book' }, { id: 'sneak', a: 626, b: 658, set: 'cabin' }, { id: 'smoke', a: 659, b: 695, set: 'lav' }, { id: 'toss', a: 696, b: 742, set: 'lav' }, { id: 'bin', a: 743, b: 795, set: 'bin' },
  { id: 'fire', a: 796, b: 865, set: 'sky' }, { id: 'think', a: 866, b: 887, set: 'hangar' }, { id: 'break', a: 888, b: 944, set: 'cabin' }, { id: 'bulb', a: 945, b: 975, set: 'hangar' }, { id: 'rule', a: 976, b: 1035, set: 'lav' },
  { id: 'tray', a: 1036, b: 1098, set: 'tray' }, { id: 'fleet', a: 1099, b: 1150, set: 'sky' }, { id: 'end', a: 1151, b: 1188, set: 'door' } ];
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


const LS = {
  cabin: { shadowExt: 7, az: 112, el: 58, hemi: 1.8 }, lav: { shadowExt: 4, az: 118, el: 50, hemi: 1.75 }, door: { shadowExt: 5, az: 125, el: 48 }, hangar: { shadowExt: 14, az: 120, el: 55, fogNear: 30, fogFar: 120 },
  sky: { shadowExt: 14, az: 70, el: 48, sky: '#d8ecff', ground: '#9fc4ee', hemi: 1.7, sunI: 2.0, fogNear: 60, fogFar: 200, skyTop: '#1f7fe8', skyHor: '#a9e0ff' }, bin: { shadowExt: 5, az: 100, el: 66, hemi: 1.25, sunI: 1.6, vig: 0.6 }, tray: { shadowExt: 5, az: 128, el: 48 },
  book: { shadowExt: 5, az: 125, el: 50, sky: '#c9a4e8', ground: '#4a2a5a', hemi: 1.15, sunI: 1.75, sun: '#ffd9b0', vig: 0.75 }, studio: { shadowExt: 6 }, swirl: { shadowExt: 4 } };
export const lightFor = (S, f) => ({ ...BASE, fog: '#eaf4ff', fogNear: 22, fogFar: 90, ...LS[S.set],
  ...(S.id === 'hook' || (S.id === 'ban' && f < 72) ? { gain: f % 24 < 12 ? '#fff0ea' : '#fffaf4', vig: 0.5 } : {}), ...(S.id === 'sneak' ? { sky: '#8f9cf0', hemi: 1.15, sunI: 0.95, sun: '#cfd8ff', vig: 0.65, gain: '#c4ccff' } : {}),
  ...(S.id === 'smoke' || S.id === 'toss' ? { hemi: 1.5, sunI: 1.4, gain: '#fff2dc', vig: 0.58 } : {}), ...(S.id === 'bin' ? { gain: f > 775 ? '#fff0dc' : '#ffffff' } : {}), ...(S.id === 'fire' && f > 833 ? { gain: '#fff0e2', vig: 0.55 } : {}), ...(S.id === 'think' ? { hemi: 1.4, sunI: 1.3, vig: 0.6 } : {}) });
export const worldAt = (f) => ({ });
const CAMS = {
  hook: [ { f: 0, pos: [0.42, 1.36, 4.35], look: [0.12, 1.42, 2.4], fov: 40, roll: -7 }, { f: 14, pos: [0.3, 1.35, 4.75], look: [0.08, 1.42, 2.4], fov: 46, roll: -3 }, { f: 43, pos: [-0.12, 1.45, 5.9], look: [0.0, 1.32, 2.0], fov: 52, roll: 2 } ],
  ban: [ { f: 44, pos: [0.3, 1.0, 6.7], look: [0, 1.45, 2.6], fov: 52, roll: 4 }, { f: 72, pos: [0.05, 1.3, 6.9], look: [0, 1.2, 2.6], fov: 50, roll: 0 }, { f: 110, pos: [-0.25, 1.4, 6.5], look: [0, 1.2, 2.6], fov: 48, roll: -2 } ],
  eng: [ { f: 111, pos: [-0.9, 1.0, 5.3], look: [0, 1.9, -2], fov: 56, roll: -4 }, { f: 145, pos: [0.1, 1.6, 5.0], look: [0, 1.7, -2], fov: 56, roll: 0 }, { f: 168, pos: [0.7, 2.3, 4.9], look: [0, 1.7, -3], fov: 58, roll: 2 } ],
  lavin: [ { f: 169, pos: [0.25, 1.4, 5.2], look: [0, 1.4, 0], fov: 50, roll: 3 }, { f: 184, pos: [0.1, 1.4, 4.4], look: [0, 1.35, 0], fov: 50, roll: 0 }, { f: 214, pos: [0.0, 1.45, 2.75], look: [-0.08, 1.15, -0.8], fov: 58, roll: -2 } ],
  ash: [ { f: 215, pos: [-0.5, 1.4, 5.0], look: [-0.1, 1.45, 0.2], fov: 46, roll: 4 }, { f: 226, pos: [0.0, 1.45, 4.5], look: [0, 1.45, 0.2], fov: 47, roll: 0 }, { f: 268, pos: [0.25, 1.5, 5.0], look: [0, 1.4, 0.2], fov: 48, roll: -2 } ],
  laughP: [ { f: 269, pos: [1.5, 1.3, 7.1], look: [1.16, 1.15, 2.2], fov: 42, roll: -4 }, { f: 291, pos: [1.0, 1.45, 6.5], look: [1.16, 1.2, 2.2], fov: 42, roll: 3 } ],
  laughD: [ { f: 292, pos: [0.5, 1.2, 5.1], look: [0, 1.4, 0], fov: 48, roll: 4 }, { f: 336, pos: [-0.35, 1.4, 4.6], look: [0, 1.4, 0], fov: 47, roll: -2 } ],
  sign: [ { f: 337, pos: [0.6, 1.3, 5.4], look: [0, 1.45, 0.2], fov: 47, roll: 4 }, { f: 375, pos: [0.1, 1.6, 5.0], look: [0, 1.5, 0.2], fov: 47, roll: 0 }, { f: 418, pos: [-0.2, 1.7, 5.1], look: [0, 1.6, 0.2], fov: 46, roll: -2 } ],
  both: [ { f: 419, pos: [-0.4, 1.5, 5.0], look: [0, 1.45, 0.2], fov: 47, roll: -4 }, { f: 447, pos: [0, 1.4, 5.0], look: [0, 1.45, 0.2], fov: 47, roll: 0 }, { f: 476, pos: [0.3, 1.4, 5.1], look: [0, 1.45, 0.2], fov: 47, roll: 3 } ],
  logic: [ { f: 477, pos: [0.2, 1.5, 5.4], look: [0, 1.5, 0], fov: 46, roll: -6 }, { f: 540, pos: [-0.1, 1.55, 4.8], look: [0, 1.5, 0], fov: 46, roll: 6 } ],
  book: [ { f: 541, pos: [0.9, 1.95, 3.4], look: [0.7, 2.0, 0], fov: 46, roll: 5 }, { f: 575, pos: [0.6, 1.8, 4.9], look: [0.35, 1.5, 0], fov: 48, roll: 1 }, { f: 625, pos: [-0.1, 1.6, 7.6], look: [0, 1.3, 0], fov: 48, roll: -3 } ],
  sneak: [ { f: 626, pos: [0.25, 1.1, 6.3], look: [0, 1.25, 0], fov: 50, roll: 4 }, { f: 658, pos: [-0.15, 1.3, 5.6], look: [0, 1.25, -1], fov: 50, roll: -2 } ],
  smoke: [ { f: 659, pos: [0.4, 1.4, 3.7], look: [0.05, 1.45, 0], fov: 46, roll: -4 }, { f: 695, pos: [-0.1, 1.5, 3.2], look: [0.05, 1.5, 0], fov: 46, roll: 2 } ],
  toss: [ { f: 696, pos: [-0.2, 1.45, 3.6], look: [0.2, 1.35, 0], fov: 48, roll: 2 }, { f: 718, pos: [0.1, 1.45, 3.4], look: [0.4, 1.3, 0], fov: 48, roll: 0 }, { f: 742, pos: [0.55, 1.6, 2.2], look: [0.9, 0.98, -0.2], fov: 48, roll: -5 } ],
  bin: [ { f: 743, pos: [0, 1.7, 4.2], look: [0.05, 3.1, 0], fov: 56, roll: -5 }, { f: 752, pos: [0.1, 1.7, 4.0], look: [0.1, 2.5, 0], fov: 55, roll: -2 }, { f: 763, pos: [0.15, 1.8, 3.8], look: [0.3, 1.1, 0.3], fov: 52, roll: 0 }, { f: 795, pos: [0.4, 2.0, 4.4], look: [0.25, 1.4, 0.3], fov: 54, roll: 4 } ],
  fire: [ { f: 796, pos: [2.6, 1.4, 11.4], look: [0.25, 1.8, 0], fov: 50, roll: -5 }, { f: 832, pos: [1.2, 2.0, 11.0], look: [0.1, 1.8, 0], fov: 50, roll: 0 }, { f: 865, pos: [-0.6, 2.6, 12.4], look: [-0.1, 1.5, 0], fov: 52, roll: 6 } ],
  think: [ { f: 866, pos: [0.3, 1.5, 4.7], look: [0, 1.4, 0], fov: 47, roll: 3 }, { f: 887, pos: [0, 1.5, 4.4], look: [0, 1.4, 0], fov: 46, roll: -1 } ],
  break: [ { f: 888, pos: [-0.35, 1.6, 7.3], look: [0, 1.2, 1.6], fov: 50, roll: -4 }, { f: 944, pos: [0.3, 1.8, 6.9], look: [0, 1.2, 1.6], fov: 50, roll: 3 } ],
  bulb: [ { f: 945, pos: [-0.2, 1.4, 5.0], look: [0, 1.65, 0.4], fov: 48, roll: -3 }, { f: 975, pos: [0.15, 1.6, 5.4], look: [0, 1.65, 0.4], fov: 48, roll: 2 } ],
  rule: [ { f: 976, pos: [0.1, 1.4, 4.2], look: [0.42, 1.3, 0], fov: 48, roll: 4 }, { f: 1006, pos: [0.45, 1.5, 4.0], look: [0.55, 1.25, 0], fov: 47, roll: 0 }, { f: 1035, pos: [0.7, 1.5, 3.9], look: [0.56, 1.22, 0], fov: 47, roll: -3 } ],
  tray: [ { f: 1036, pos: [1.6, 0.6, 5.6], look: [0, 0.2, 0], fov: 46, roll: -5 }, { f: 1066, pos: [0.4, 1.0, 5.6], look: [0, 0.25, 0], fov: 48, roll: 0 }, { f: 1098, pos: [-0.5, 0.8, 5.0], look: [0, 0.0, 0], fov: 47, roll: 3 } ],
  fleet: [ { f: 1099, pos: [1.2, 0.2, 8.6], look: [0, 0.9, 0], fov: 52, roll: 6 }, { f: 1150, pos: [-0.5, 1.1, 10.2], look: [0, 0.9, 0], fov: 54, roll: -3 } ],
  end: [ { f: 1151, pos: [-0.5, 1.35, 5.2], look: [0, 1.45, 0.2], fov: 47, roll: -4 }, { f: 1188, pos: [0.05, 1.5, 5.1], look: [0, 1.45, 0.2], fov: 46, roll: 1 } ] };
const FOCUS = { hook: [0, 1.4, 2.6], ban: [0, 1.2, 3.2], eng: [0, 1.4, 0.4], lavin: [0, 1.2, 0], ash: [0, 1.4, 0.4], laughP: [0, 1.1, 1.8], laughD: [0, 1.3, 0.6], sign: [0, 1.6, 0.4], both: [0, 1.5, 0.4], logic: [0, 1.5, 0.2], book: [0.3, 1.4, 0], sneak: [0, 1.2, 1], smoke: [0, 1.4, 0.4], toss: [0.4, 1.2, 0.3], bin: [0.3, 1, 0.6], fire: [0, 1, 0], think: [0, 1.4, 0.4], break: [0, 1.2, 2.0], bulb: [0, 1.4, 0.4], rule: [0.4, 1.2, 0.3], tray: [0, 0, 0.3], fleet: [0, 0, 0], end: [0, 1.4, 0.4] };
const KICKS = [{ f: 71, a: 0.05 }, { f: 226, a: 0.045 }, { f: 375, a: 0.045 }, { f: 400, a: 0.02 }, { f: 411, a: 0.02 }, { f: 447, a: 0.045 }, { f: 763, a: 0.03 }, { f: 833, a: 0.06 }, { f: 842, a: 0.03 }, { f: 853, a: 0.03 }, { f: 947, a: 0.025 }, { f: X_ON, a: 0.05 }, { f: 1084, a: 0.02 }, { f: 1092, a: 0.03 }];
const keyed = (K, f) => {
  if (f <= K[0].f) return { ...K[0] };
  if (f >= K[K.length - 1].f) return { ...K[K.length - 1] };
  for (let i = 0; i < K.length - 1; i++) if (f >= K[i].f && f <= K[i + 1].f) {
    const t = smooth((f - K[i].f) / (K[i + 1].f - K[i].f)), a = K[i], b = K[i + 1];
    return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll || 0, b.roll || 0, t) };
  }
};



export const camAt = (f) => { const S = shotAt(f), ox = OX[S.set], c = keyed(CAMS[S.id], f);
  c.pos = [ox + c.pos[0] + 0.012 * Math.sin(f * 0.13), c.pos[1] + 0.010 * Math.sin(f * 0.17 + 1), c.pos[2]]; c.look = [ox + c.look[0], c.look[1], c.look[2]]; c.roll = c.roll || 0;
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 8 && k.f >= S.a) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 8); c.look = [c.look[0], c.look[1] + s * 2, c.look[2]]; c.roll += s * 22; } }
  c.flash = Math.max(0, ...SHOTS.slice(1).map((s) => (f >= s.a && f < s.a + 2 ? 0.07 * (1 - (f - s.a) / 2) : 0)));
  const F = FOCUS[S.id]; c.F = [ox + F[0], F[1], F[2]]; c.shadowAt = [ox + F[0], ['sky', 'tray'].includes(S.set) ? F[1] : 0, F[2]]; return c; };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f); return { focus: dist(C.pos, C.F), cinf: S.set === 'sky' ? 0 : ['cabin', 'hangar'].includes(S.set) && S.id !== 'eng' ? 11 : 5, near: 0.12 }; };
/** cigarette thrown over the shoulder into the overfull bin: [x,y,z, + two smoke dots] */
const tossP = (t) => [lerp(0.42, 0.98, t), lerp(1.42, 1.18, t) + 1.5 * t * (1 - t), lerp(0.6, -0.1, t)];
export const tossAt = (f) => { if (f < 716 || f > 737) return null; const t = (f - 716) / 21; return [...tossP(t), ...tossP(clamp(t - 0.12)), ...tossP(clamp(t - 0.22))]; };
export const buttFall = (f) => { const t = clamp((f - 743) / 20), b = f > 763 ? 0.14 * Math.abs(Math.sin((f - 763) * 0.42)) * Math.exp(-(f - 763) / 5) : 0; return { p: [lerp(-0.1, 0.32, t), 4.35 - 3.23 * Math.pow(t, 1.7) + b, 0.85], r: 0.12 + 7 * (1 - t) }; };
const CAST = {
  chek: { outfit: 'hawaii', top: '#e8472f', hairStyle: 'quiff', hair: '#4a2a1c', goatee: '#4a2a1c' },
  muh: { outfit: 'lab', shirt: '#ffc62e', tie: '#e2362c', hat: 'hardhat', hatCol: '#ffb71a', glasses: 'round', moustache: '#8a8a92' },
  mub: { outfit: 'vest', top: '#ff7a1f', hat: 'hardhat', hatCol: '#f4f6fa', hairStyle: 'pigtails', hair: '#5a2f1a' },
  muc: { outfit: 'vest', top: '#2f8fe8', hat: 'hardhat', hatCol: '#3fae4a', goatee: '#2b1d18' },
  stew: { outfit: 'stew', hat: 'steward', hairStyle: 'bun', hair: '#c4502a' },
  buvi: { outfit: 'dress', top: '#b05cc0', hairStyle: 'bun', hair: '#dfe2ea', glasses: 'round' },
  chol: { outfit: 'suit', top: '#3f8a6a', tie: '#ffc62e', hairStyle: 'bald', hair: '#c9ccd6', moustache: '#c9ccd6' },
  bola: { outfit: 'tee', top: '#ffc62e', hat: 'cap', hatCol: '#19b5b0' },
  sar: { outfit: 'hoodie', top: '#ff5f8a', hairStyle: 'pigtails', hair: '#f2b632' },
  yig: { outfit: 'tee', top: '#19b5b0', hat: 'beanie', hatCol: '#ff7a1f' },
  jin: { outfit: 'school', top: '#7fd0ff', tie: '#8a4fe0', hairStyle: 'curly', hair: '#e0762a' },
  dizA: { outfit: 'tee', top: '#25232e', pants: '#8a4fe0', hat: 'beret', hatCol: '#e2362c', hairStyle: 'hair', hair: '#2a1f24', moustache: '#2a1f24' },
  dizB: { outfit: 'dress', top: '#19a59f', hairStyle: 'bun', hair: '#8a4fe0', glasses: 'round' },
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


const tilt = (f, a, w, k = 0) => r1(a * Math.sin(f * w + k)), flap = (f, k = 0) => ((Math.floor(f / 3) + k) % 2 ? { L: 'up', R: 'wave' } : { L: 'wave', R: 'up' });
const run = (f, dir, k = 0) => { const w = mo('Walking', f * 2.0 + k * 9, { amp: 1.7 }); w.mo.lean = 9 * dir; return w; };
const CIGM = ['cigM', 14, 44, 1.0], PAX = ['buvi', 'bola', 'chol', 'sar', 'yig', 'jin'];
export const actorsAt = (f, T) => {
  const S = shotAt(f), out = [], ox = OX[S.set];
  const A = (who, opts, pos, extra = {}) => { const o = { blink: blinkAt(f, who.length * 7 + who.charCodeAt(0)), ...opts }, cy = extra.cy ?? 975;
    out.push({ key: who + JSON.stringify(o) + cy + (extra.pk || ''), draw: (p) => { const g = p.g; g.save(); g.translate(300, cy); g.scale(CS, CS); T.rick(g, CAST[who], o); g.restore(); }, y: pos[1], z: pos[2], ground: extra.g0 ?? 0, ...extra, x: ox + pos[0] }); };
  const sit = (who, opts, x, z, dy = 0, extra = {}) => A(who, { pose: 'sit', ...opts }, [x, 0.03 + dy, z + 0.16], { cy: SEAT, ...extra });
  const bob = (k = 0) => Math.abs(Math.sin(f * 0.4 + k)), osc = (w, k = 0) => r1(0.5 + 0.5 * Math.sin(f * w + k));
  // rows of passengers behind the action
  const pax = (rows, fn) => rows.forEach((z, j) => SEATS.forEach((x, i) => { if (Math.abs(x) > 1.2 && z > 0 && S.id !== 'laughP') return; const k = (i * 5 + j * 3) % 6; sit(PAX[k], fn(k, i, j), x, z, 0); }));
  switch (S.id) {
    case 'hook': { A('chek', { expr: f < 16 ? 'bliss' : 'sly', L: 'hip', R: 'up', headTilt: tilt(f, 4, 0.2) }, [0, 0, 2.4]);
      pax([1.4, 0.1], (k) => ({ expr: ['shock', 'panic', 'pain'][k % 3], ...(f > 10 ? flap(f, k) : { L: 'mouth', R: 'up' }), headTilt: tilt(f, 7, 0.45, k) })); break; }
    case 'ban': { const hit = f >= 71; A('chek', { expr: hit ? 'panic' : f < 58 ? 'sly' : 'shock', ...(hit ? { L: 'up', R: 'up' } : { L: 'hip', R: f < 58 ? 'hip' : 'up' }), headTilt: hit ? tilt(f, 6, 0.7) : tilt(f, 4, 0.2), look: f >= 58 && !hit ? 0 : 0 }, [0, hit ? 0.26 * Math.max(0, Math.sin((f - 71) / 12 * Math.PI)) * (f < 83 ? 1 : 0) : 0, 2.4]);
      const t = smooth(ramp(f, 76, 90)); if (f >= 76) A('stew', { expr: 'stern', ...(t < 1 ? run(f, 1) : {}), L: 'hip', R: t < 1 ? 'wave' : { a: 'point', b: 'wave', t: osc(0.5) }, talk: talk(f, 90, 110), headTilt: tilt(f, 5, 0.35) }, [lerp(-1.9, -0.62, t), 0.04 * bob(), 3.3]);
      pax([1.4, 0.1], (k) => ({ expr: hit ? 'laugh' : 'shock', ...(hit && k % 2 ? flap(f, k) : { L: 'hold', R: 'hold' }), headTilt: tilt(f, 5, 0.35, k) })); break; }
    case 'eng': { A('muh', { expr: f < 134 ? 'proud' : 'smile', L: f < 134 ? 'hip' : 'wave', R: { a: 'point', b: 'up', t: osc(0.22) }, talk: talk(f, 113, 165), headTilt: tilt(f, 5, 0.22) }, [0, 0, 0.35]); A('mub', { expr: 'beam', ...mo('Talking', f - 111, { noL: true }), L: 'hold', propL: 'clipboard', headTilt: tilt(f, 5, 0.25, 1) }, [-0.92, 0, 0.0]); A('muc', { expr: 'grin', L: 'up', R: 'holdUp', propR: 'wrench', headTilt: tilt(f, 5, 0.25, 2) }, [0.92, 0, 0.0]); break; }
    case 'lavin': { const t = f >= 188; if (f > 176) A('mub', { expr: t ? 'beam' : 'smile', L: 'point', R: t ? 'up' : 'hip', headTilt: tilt(f, 6, 0.3) }, [0.4, 0, 0.0]); break; }
    case 'ash': { const h = f >= 226; A('muc', { expr: h ? 'proud' : 'chomp', L: h ? 'thumb' : 'hip', R: h && f < 252 ? { a: 'point', b: 'holdUp', t: osc(1.1) } : 'holdUp', propR: 'wrench', headTilt: tilt(f, 6, 0.4) }, [-0.78, 0, 0.7]); const t = smooth(ramp(f, 240, 252)); if (f > 240) A('muh', { expr: 'stern', L: { a: 'point', b: 'up', t: osc(0.45) }, R: 'hip', talk: talk(f, 251, 268), headTilt: tilt(f, 5, 0.4) }, [lerp(2.2, 0.8, t), 0.03 * bob(), 0.7]); break; }
    case 'laughP': { pax([2.7, 1.4, 0.1], (k, i, j) => ({ expr: k % 3 === 1 ? 'proud' : 'laugh', ...(k % 2 ? flap(f, k) : { L: 'hold', R: 'point' }), headTilt: tilt(f, 9, 0.6, k) })); break; }
    case 'laughD': { A('dizA', { expr: 'laugh', L: 'hold', R: { a: 'point', b: 'hold', t: osc(0.3) }, headTilt: tilt(f, 9, 0.5), squash: r1(0.4 * Math.sin(f * 0.9)) / 10 }, [-0.62, 0.05 * bob(), 0.35]); A('dizB', { expr: f < 314 ? 'laugh' : 'proud', ...(f < 314 ? flap(f, 1) : { L: 'point', R: 'mouth' }), headTilt: tilt(f, 9, 0.55, 2) }, [0.62, 0.05 * bob(1), 0.35]); break; }
    case 'sign': { const h = (f >= 394 && f < 416), sw = h ? Math.sin((f - 394) / 11 * Math.PI * 2) : 0; globalThis.HAM = r1(h ? 0.5 + 0.7 * sw : 0.2); A('stew', { expr: f < 362 ? 'stern' : f < 392 ? 'smugsmile' : 'chomp', L: 'hip', R: f < 362 ? { a: 'wave', b: 'up', t: osc(0.7) } : h ? { a: 'up', b: 'wave', t: r1(0.5 + 0.5 * sw) } : 'wave', ...(f > 385 ? { propR: 'hammer', ham: globalThis.HAM } : {}), talk: talk(f, 339, 372), headTilt: tilt(f, 5, 0.3) }, [-0.78, 0, 0.75]); const H = globalThis.HAM, o = out[out.length - 1], d0 = o.draw; o.draw = (p) => { globalThis.HAM = H; d0(p); }; A('chol', { expr: f < 375 ? 'think' : 'shock', L: f < 375 ? 'chin' : 'up', R: 'hang', look: -0.8, headTilt: tilt(f, 5, 0.25, 1) }, [0.78, 0, 0.7]); break; }
    case 'both': { const t = smooth(ramp(f, 419, 434)); A('stew', { expr: f < 447 ? 'think' : 'shock', L: f < 447 ? 'hip' : 'up', R: f < 447 ? 'chin' : 'up', look: 0.7, headTilt: tilt(f, 6, 0.4) }, [-0.78, 0, 0.7]); A('muc', { expr: f < 447 ? 'sly' : 'proud', ...(t < 1 ? run(f, -1) : {}), L: f < 447 ? 'point' : 'thumb', R: 'hip', ...(f < 438 ? { L: 'holdUp', propL: 'ashP' } : {}), headTilt: tilt(f, 6, 0.35, 1) }, [lerp(2.1, 0.78, t), 0.03 * bob(), 0.75]); break; }
    case 'logic': { globalThis.SPIN = -f * 0.35; A('dizA', { expr: f < 497 ? 'think' : 'dizzy', L: f < 497 ? 'chin' : 'up', R: f < 497 ? 'hip' : 'wave', look: f < 497 ? tilt(f, 1, 0.4) : 0, headTilt: tilt(f, 10, 0.35), ...(f >= 497 ? { sp: f } : {}) }, [0, 0, 0]); break; }
    case 'sneak': { pax([1.4, 0.1, -1.2], (k) => ({ expr: 'sleepy', L: 'hold', R: 'hold', headTilt: r1(10 * (k % 2 ? 1 : -1) + 2 * Math.sin(f * 0.12 + k)) })); const z = lerp(3.1, 1.9, ramp(f, 626, 658)); A('chek', { expr: 'sly', ...mo('Walking', (f - 626) * 0.9), L: 'holdUp', R: 'holdUp', over: CIGM, look: tilt(f, 1, 0.3), headTilt: tilt(f, 6, 0.3) }, [0, 0.05 * bob(), z]); break; }
    case 'smoke': A('chek', { expr: f < 678 ? 'bliss' : 'smirk', L: 'hip', R: f < 678 ? 'wave' : 'chin', over: CIGM, headTilt: tilt(f, 6, 0.2) }, [0.02, 0, 0.4]); break;
    case 'toss': A('chek', { expr: f < 712 ? 'sly' : 'bored', L: 'hip', R: f < 708 ? 'holdUp' : f < 716 ? { a: 'holdUp', b: 'up', t: r1(ramp(f, 708, 714)) } : 'point', ...(f < 716 ? { propR: 'cig' } : {}), look: f < 712 ? 0.6 : -0.6, headTilt: tilt(f, 5, 0.25) }, [-0.12, 0, 0.35]); break;
    case 'think': A('muh', { expr: 'sad', L: 'hip', R: 'chin', headTilt: tilt(f, 6, 0.25) }, [-0.55, 0, 0.3]); A('mub', { expr: 'think', L: 'chin', R: 'hip', look: -0.6, headTilt: tilt(f, 6, 0.25, 2) }, [0.55, 0, 0.3]); break;
    case 'break': { // whack-a-mole: smokers keep popping up
      [[0.82, 2.7, 'yig', 890], [-0.82, 2.7, 'chol', 902], [0.82, 1.4, 'sar', 912], [-0.82, 1.4, 'jin', 922], [0.82, 0.1, 'buvi', 930]].forEach(([x, z, w, t0], k) => { const t = back(ramp(f, t0, t0 + 9)); if (f < t0) { sit(w, { expr: 'smugsmile', L: 'hold', R: 'hold', headTilt: tilt(f, 4, 0.2, k) }, x, z); return; } sit(w, { expr: ['sly', 'bliss', 'smirk', 'proud', 'sly'][k], L: 'hold', R: 'wave', over: CIGM, look: tilt(f, 1, 0.25, k), headTilt: tilt(f, 6, 0.3, k) }, x, z, 0.16 * t * (1 - 0.35 * bob(k))); });
      sit('bola', { expr: 'shock', L: 'mouth', R: 'up' }, -0.82, 0.1); const s = f < 912 ? 1 : f < 924 ? -1 : 0; A('stew', { expr: f < 902 ? 'angry' : f < 926 ? 'panic' : 'pain', ...(f < 926 ? { L: s < 0 ? 'point' : 'hip', R: s > 0 ? 'point' : 'hip' } : { L: 'up', R: 'up' }), look: s, headTilt: tilt(f, 9, 0.6) }, [0, 0.05 * bob(), 1.9]); break; }
    case 'bulb': { const h = f >= 947; A('muh', { expr: h ? 'beam' : 'think', L: 'hip', R: h ? 'up' : 'chin', talk: 0, headTilt: tilt(f, 5, 0.4) }, [0, h ? 0.05 * bob() : 0, 0.3]); A('mub', { expr: h ? 'grin' : 'think', ...(h ? flap(f, 1) : { L: 'chin', R: 'hip' }), headTilt: tilt(f, 6, 0.4, 1) }, [-0.92, 0, 0.0]); A('muc', { expr: h ? 'laugh' : 'think', ...(h ? flap(f) : { L: 'hip', R: 'chin' }), headTilt: tilt(f, 6, 0.4, 2) }, [0.92, 0, 0.0]); break; }
    case 'rule': { const x = f >= X_ON; A('chek', { expr: x ? 'shock' : 'sly', L: x ? 'up' : 'hip', R: x ? { a: 'holdUp', b: 'wave', t: r1(ramp(f, X_ON, X_ON + 5)) } : f < 990 ? 'holdUp' : { a: 'holdUp', b: 'point', t: r1(smooth(ramp(f, 990, 1003))) }, propR: 'cig', look: 0.7, headTilt: x ? tilt(f, 6, 0.6) : tilt(f, 5, 0.25), squash: x && f < X_ON + 8 ? -0.05 : 0 }, [-0.1, x ? 0.16 * Math.max(0, Math.sin((f - X_ON) / 9 * Math.PI)) * (f < X_ON + 9 ? 1 : 0) : 0, 0.35]); break; }
    case 'end': { A('chek', { expr: f < 1166 ? 'nervous' : 'smile', L: 'hip', R: f < 1168 ? 'mouth' : 'thumb', look: -0.6, headTilt: tilt(f, 5, 0.3) }, [0.78, 0, 0.7]); A('muh', { expr: f < 1168 ? 'proud' : 'wink', L: f < 1168 ? 'hip' : 'thumb', R: f < 1168 ? { a: 'point', b: 'holdUp', t: osc(0.5) } : 'point', talk: talk(f, 1152, 1170), headTilt: tilt(f, 5, 0.25, 1) }, [-0.78, 0, 0.7]); break; }
  }
  return out; };
const q2 = (x) => Math.round(x * 100) / 100;
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
export const fxAt = (f, T) => { const S = shotAt(f), out = [], ox = OX[S.set];
  const burst = (a, x, y, z, s, n = 10) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('b' + t, (p) => { p.g.translate(50, 450); T.fxBurst(p, t, '#ffe45c', 12, 60, 240); }, [ox + x, y, z], s)); };
  if (S.id === 'sign') { burst(400, -0.02, 1.35, 0.6, 0.5, 7); burst(411, -0.02, 1.35, 0.6, 0.5, 7); }
  if (S.id === 'bin') burst(763, 0.6, 0.0, 1.4, 1.0, 8);
  return out; };
